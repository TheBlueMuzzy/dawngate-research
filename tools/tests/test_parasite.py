"""Sim 2.0 step (d): the Parasite (tools/parasite.py, data/parasite.json).
Numbers: notes/sim2/map_vim.md section 3 and the game scripts named in the JSON."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import desecrator as ds  # noqa: E402
import gamedata  # noqa: E402
import parasite as P  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402

SETUP = {"page": {}, "passive": None, "items": ["Resilience"], "consumables": [],
         "order": "QEWQQ", "shaper": "basko"}


@pytest.fixture
def knobs():
    old = dict(KNOBS)
    yield KNOBS
    KNOBS.clear()
    KNOBS.update(old)


# ------------------------------------------------------------ level and stats
@pytest.mark.parametrize("t,hp", [(300, 4000), (480, 5350), (600, 6250), (870, 8275), (899, 8275)])
def test_health_by_match_time(t, hp):
    assert P.stats_at(t)["hp"] == hp


@pytest.mark.parametrize("t,level", [(300, 1), (329.9, 1), (330, 2), (359.9, 2), (360, 3), (870, 20), (899, 20)])
def test_level_by_match_time(t, level):
    assert P.level_at(t) == level


@pytest.mark.parametrize("t,vim", [(300, 150), (480, 180), (600, 200), (870, 245)])
def test_vim_reward_by_level(t, vim):
    assert P.stats_at(t)["vim"] == vim


def test_stages_and_not_up_before_5():
    assert P.stage_at(299) is None and P.level_at(299) == 0
    assert P.stats_at(900)["stage"] == 2 and P.stats_at(900)["hp"] == 8500
    assert P.stats_at(1500)["stage"] == 3 and P.stats_at(1500)["hp"] == 15000
    with pytest.raises(ValueError):
        P.stats_at(200)


def test_data_agrees_with_jungle_json():
    """data/parasite.json and the audited data/jungle.json give the same stage numbers."""
    with open(os.path.join(gamedata.ROOT, "data", "jungle.json"), encoding="utf-8") as f:
        J = json.load(f)["parasite"]["stages"]
    for mine, theirs in zip(P.DATA["stages"], J):
        for a, b in (("health", "health"), ("armor", "armor"), ("mr", "spell_armor"), ("power", "power"),
                     ("vim", "vim"), ("xp", "experience")):
            assert mine[a] == [theirs[b]["base"], theirs[b]["per_level"]], (mine["stage"], a)
        assert mine["basic"] == theirs["attack_damage_by_stage"][mine["stage"] - 1]


def test_aggro_range_is_data():
    assert P.AGGRO_RANGE_M == 27.0
    # the fan server Muzzy plays on: it fights only its attackers
    assert P.AGGRO_ON_SIGHT is False


def test_take_time_counts_wait_and_prep():
    """Arriving before 5:00 and a recall + shop first both cost him time."""
    import search2
    r = P.parasite_take(search2.shaper_setup("freia"), minute=4, level=18,
                        from_place="lane-top", prep_s=20.0)
    assert r["wait_s"] > 0
    assert r["take_s"] == pytest.approx(r["prep_s"] + r["walk_in_s"] + r["wait_s"]
                                        + r["fight_s"] + r["walk_out_s"])
    assert r["prep_s"] == 20.0
    # the engine handed back for step (e) doesn't keep the "parasite" camp type
    assert r["engine"].camp_type is None


# ------------------------------------------------------------ fire stacks
def _eng():
    e = sim.make_engine(dict(SETUP), level=6, t=480.0)
    e._last_max_hp = e.stats().max_hp
    return e


def test_fire_first_hit_has_no_fire_then_stacks_times_10(knobs):
    knobs["parasite_mortal_strike"] = False
    e, p = _eng(), P.Parasite(480.0)
    e.hp = 1e6
    e._last_max_hp = 1e6
    e.parasite_fire_dmg = 0.0
    p.swing_at(e, e.stats())
    assert P.fire_stacks(e, e.t) == 1 and e.parasite_fire_dmg == 0.0
    e.t += 1.6
    mr = e.stats().mr
    p.swing_at(e, e.stats())
    assert P.fire_stacks(e, e.t) == 2
    assert e.parasite_fire_dmg == pytest.approx(20 * 100 / (100 + mr))


def test_fire_cap_30_with_refresh(knobs):
    knobs["parasite_fire_refresh"] = True
    e = _eng()
    for i in range(40):
        P.add_fire_stack(e, i * 1.6)
    assert P.fire_stacks(e, 39 * 1.6) == 30
    assert e.parasite_fire_peak == 30


def test_fire_expires_after_3_s(knobs):
    knobs["parasite_fire_refresh"] = True
    e = _eng()
    for i in range(5):
        P.add_fire_stack(e, i * 1.6)
    last = 4 * 1.6
    assert P.fire_stacks(e, last + 2.99) == 5
    assert P.fire_stacks(e, last + 3.01) == 0          # the whole pile drops together


def test_fire_without_refresh_keeps_two_at_most(knobs):
    """Each stack its own 3 s: with a swing every 1.6 s only 2 are ever up."""
    knobs["parasite_fire_refresh"] = False
    e = _eng()
    for i in range(20):
        P.add_fire_stack(e, i * 1.6)
    assert P.fire_stacks(e, 19 * 1.6) == 2
    assert e.parasite_fire_peak == 2


def test_mortal_strike_halves_healing_while_burning(knobs):
    knobs["parasite_mortal_strike"] = True
    e = _eng()
    e.hp = 100.0
    P.add_fire_stack(e, e.t)
    e.heal(100.0)
    assert e.hp == pytest.approx(150.0)
    e.t += 3.1                                          # fire gone
    e.heal(100.0)
    assert e.hp == pytest.approx(250.0)


# ------------------------------------------------------------ rules in the fight
def test_deathfog_capped_on_the_parasite():
    """A non-player: Deathfog's per-tick cap (125/200/275) holds on its 8275 Health."""
    p = P.Parasite(870.0)
    for rank, cap in ((1, 125), (2, 200), (3, 275)):
        assert ds.r_tick(rank, 0.0, p.max_hp, p.is_shaper) == cap


def test_desecrator_and_freia_use_r_on_the_parasite_only_from_6():
    import search2
    for sh in ("desecrator", "freia"):
        s = search2.shaper_setup(sh)
        r5 = P.parasite_take(s, minute=8, level=5, from_place="lane-top")
        r7 = P.parasite_take(s, minute=8, level=7, from_place="lane-top")
        assert r5["r_casts"] == 0, sh
        assert r7["r_casts"] >= 1, sh


def test_hunter_bonus_on_the_parasite_is_a_knob(knobs):
    e = _eng()
    knobs["parasite_hunter"] = True
    p = P.Parasite(480.0)
    on = e.hit(p, 100.0, "true", "item", procs=False)
    knobs["parasite_hunter"] = False
    p = P.Parasite(480.0)
    off = e.hit(p, 100.0, "true", "item", procs=False)
    assert on == pytest.approx(off * sim.HUNTER_DMG)


def test_jungler_at_zero_health_loses():
    r = P.parasite_take(dict(SETUP), minute=14, level=1, start_health=1, from_place="lane-top")
    assert not r["won"] and r["hp_left"] == 0 and r["vim"] == 0 and r["parasite_hp_left_share"] > 0.9


def test_a_win_pays_vim_and_xp(knobs):
    knobs["parasite_hunter"] = False
    import search2
    r = P.parasite_take(search2.shaper_setup("freia"), minute=8, level=18, from_place="lane-top")
    assert r["won"]
    assert r["vim"] == pytest.approx(r["team_vim"] / 5)
    assert r["vim"] == P.stats_at(r["start_t"])["vim"]
    assert r["take_s"] == pytest.approx(r["walk_in_s"] + r["fight_s"] + r["walk_out_s"])


def test_the_parasite_does_not_level_mid_fight():
    p = P.Parasite(329.0)
    assert p.level == 1 and p.max_hp == 4000


# ------------------------------------------------------------ stages 2 and 3 (step d2)
@pytest.mark.parametrize("t,stage,level,hp", [
    (900, 2, 1, 8500), (930, 2, 2, 8825), (1170, 2, 10, 11425), (1470, 2, 20, 14675), (1499, 2, 20, 14675),
    (1500, 3, 1, 15000), (1530, 3, 2, 15165), (1920, 3, 15, 17310), (2370, 3, 30, 19785), (3000, 3, 30, 19785)])
def test_stage_2_3_health_by_level(t, stage, level, hp):
    """map_vim section 3: stage 2 8500 +325, 2 at 15:30, max 20; stage 3 15000 +165, 2 at 25:30, max 30."""
    s = P.stats_at(t)
    assert (s["stage"], s["level"], s["hp"]) == (stage, level, hp)


def test_stage_2_3_basic_and_fire_numbers():
    assert P.stats_at(960)["basic"] == 85 and P.stats_at(960)["fire_per_stack"] == 20
    assert P.stats_at(1560)["basic"] == 120 and P.stats_at(1560)["fire_per_stack"] == 30
    assert P.BREATH["damage"][1:] == [60, 100] and P.BREATH["power_ratio"] == 0.1 and P.BREATH["ticks"] == 8
    assert P.ORBS["damage"] == 450 and P.ORBS["power_ratio"] == 0.25


def test_greater_fire_is_never_applied():
    """The files: Breath and Orbs store GreaterFire as fireMod and never request it."""
    g = P.DATA["greater_fire"]
    assert g["applied"] is False and g["tick_s"] == 0.5 and g["max_stacks"] == 30


def _late(t, shapers=("basko",)):
    return [sim.make_engine(dict(SETUP, shaper=s), level=18, t=t) for s in shapers]


def test_stage_2_pattern_four_basics_then_breath():
    r = P.team_fight(_late(960.0))
    kinds = [x[1] for x in r["log"] if x[1] != "dies"]
    assert r["stage"] == 2
    assert kinds[:10] == ["basic"] * 4 + ["breath"] + ["basic"] * 4 + ["breath"]


def test_stage_3_pattern_orbs_then_breath_in_turn():
    r = P.team_fight(_late(1560.0, ("basko", "petrus")))
    kinds = [x[1] for x in r["log"] if x[1] != "dies"]
    assert r["stage"] == 3
    assert kinds[:10] == ["basic"] * 4 + ["orbs"] + ["basic"] * 4 + ["breath"]


def test_stage_1_has_no_specials():
    r = P.team_fight(_late(600.0, ("basko", "petrus")))
    assert {x[1] for x in r["log"]} <= {"basic", "dies"}


def test_basics_and_fire_only_on_the_front_one(knobs):
    knobs["parasite_front"] = "petrus"
    r = P.team_fight(_late(960.0, ("basko", "petrus")), max_s=8.0)
    front = [m for m in r["members"] if m["front"]]
    assert [m["shaper"] for m in front] == ["petrus"]
    basko = r["members"][0]
    assert basko["fire_peak"] == 0 and basko["taken_phys"] == 0 and basko["taken_fire"] == 0
    assert basko["taken_zone"] > 0                     # but Breath reaches him


def test_zone_share_sums_to_the_crowd(knobs):
    knobs["parasite_zone_crowd"] = 2
    assert P.zone_share(0, 0, 1) == 1.0
    assert P.zone_share(0, 0, 2) == pytest.approx(1.0) and P.zone_share(1, 0, 2) == pytest.approx(1.0)
    assert P.zone_share(0, 0, 5) == pytest.approx(0.5)            # the nearest: twice as likely a target
    assert P.zone_share(3, 0, 5) == pytest.approx(0.375)
    assert sum(P.zone_share(i, 0, 5) for i in range(5)) == pytest.approx(2.0)


def test_breath_ticks_and_orb_dodge_are_knobs(knobs):
    a = P.team_fight(_late(1560.0, ("basko", "petrus")), max_s=12.0)
    knobs["parasite_orb_dodge"] = True
    knobs["parasite_breath_ticks"] = 2
    b = P.team_fight(_late(1560.0, ("basko", "petrus")), max_s=12.0)
    za = sum(m["taken_zone"] for m in a["members"])
    zb = sum(m["taken_zone"] for m in b["members"])
    assert za > 0 and zb < za


def test_stage_change_waits_and_a_fight_keeps_its_stage():
    assert P.stage_for_fight(898.0) == (1, 898.0)            # before the change starts
    assert P.stage_for_fight(899.0) == (2, pytest.approx(901.33))   # in the change: wait, new stage
    assert P.stage_for_fight(902.0) == (2, 902.0)
    assert P.stage_for_fight(1499.0) == (3, pytest.approx(1501.33))
    # a fight that starts at 14:57 stays stage 1 (level 20) past 15:00: combat holds the change
    r = P.team_fight(_late(897.0, ("basko", "petrus")), max_s=8.0)
    assert r["stage"] == 1 and r["parasite_level"] == 20 and r["start_t"] + r["fight_s"] > 900


def test_respawn_level_by_match_time_and_stage_change_at_respawn():
    a = P.respawn(400.0, 1)                       # killed 6:40: back 11:40, spawn animation 2 s
    assert a["alive_t"] == 700.0 and a["targetable_t"] == 702.0 and a["stage"] == 1
    assert a["level"] == P.level_at(702.0) == 14  # by the clock, not half
    b = P.respawn(700.0, 1)                       # back at 16:40: the stage change fell due
    assert b["stage"] == 2 and b["targetable_t"] == pytest.approx(1000 + 2 + 2.66)
    assert b["level"] == P.level_at(b["targetable_t"]) == 4
    c = P.respawn(1300.0, 2)
    assert c["stage"] == 3 and c["targetable_t"] == pytest.approx(1600 + 5 + 2.66) and c["level"] == 4


def test_team_rewards_vim_each_xp_shared_buff(knobs):
    knobs["parasite_hunter"] = False
    import search2
    engs = [sim.make_engine(search2.shaper_setup(s), level=18, t=960.0) for s in ("freia", "petrus", "desecrator")]
    vim0 = [e.vim for e in engs]
    r = P.team_fight(engs)
    assert r["won"]
    p = P.stats_at(r["start_t"])
    for e, v0, m in zip(engs, vim0, r["members"]):
        assert e.vim - v0 == pytest.approx(p["vim"]) and m["vim"] == pytest.approx(p["vim"])
        assert m["xp"] == pytest.approx(p["xp"] * 0.43)          # 3 near: 43% each
    assert r["team_vim"] == p["vim"] * 5
    assert r["buff"]["power"] == 25 and r["buff"]["regen_max_hp_share_per5"] == 0.03 and r["buff"]["duration_s"] == 120
    assert P.DATA["reward"]["buffs"]["3"]["power"] == 50 and P.DATA["reward"]["buffs"]["3"]["duration_s"] == 180
    assert P.buff_vim(2) == pytest.approx(25 * 38) and P.buff_vim(3) == pytest.approx(50 * 38)


def test_solo_take_at_stage_2_uses_the_team_fight():
    import search2
    r = P.parasite_take(search2.shaper_setup("freia"), minute=20, level=18, from_place="lane-top")
    assert r["stage"] == 2 and "taken_zone" in r and r["parasite_level"] == P.level_at(r["start_t"])


def test_cc_immune_is_the_default():
    """The files (modifier_Parasite_Passive.txt:351-405): immune; False is a what-if."""
    from knobs import KNOBS
    assert KNOBS["parasite_cc_immune"] is True


def test_cc_immune_knob_ignores_pushes(knobs):
    knobs["parasite_cc_immune"] = True
    p = P.Parasite(480.0)
    p.next_swing = 5.0              # the first schedule counts
    p.next_swing = 9.0              # a stun's push: ignored
    assert p.next_swing == 5.0
    p._own_swing = True             # its own reschedule after a swing counts
    p.next_swing = 6.6
    assert p.next_swing == 6.6
    knobs["parasite_cc_immune"] = False
    q = P.Parasite(480.0)
    q.next_swing = 5.0
    q.next_swing = 9.0
    assert q.next_swing == 9.0


def test_team_vim_reaches_a_member_who_died(knobs):
    """Vim goes to every teammate, dead or alive; XP only to those alive (review sim2d2-review)."""
    knobs["parasite_hunter"] = False
    import search2
    engs = [sim.make_engine(search2.shaper_setup(s), level=18, t=960.0) for s in ("freia", "petrus", "desecrator")]
    front = P.front_index(engs, [0, 1, 2])
    engs[front].hp = 1.0             # the front member goes in on 1 Health: the first basic kills him
    vim0 = [e.vim for e in engs]
    r = P.team_fight(engs)
    assert r["won"]
    dead = [m for m in r["members"] if not m["alive"]]
    assert dead, "the 1-Health member should die"
    p = P.stats_at(r["start_t"])
    for m in dead:
        assert m["vim"] == pytest.approx(p["vim"]) and m["xp"] == 0.0


def test_back_keeps_six_item_slots():
    import second_loop
    for sh in ("petrus", "freia"):
        eng, _, _ = P.farm_state(sh, 32)
        assert len(P.fresh_back(sh, eng).setup["items"]) <= KNOBS["item_slots"]
