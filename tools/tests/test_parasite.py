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
