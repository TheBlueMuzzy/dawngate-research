"""
Sim 2.0 step (e1b) tests: enemy pools, the new kits, behaviour presets,
the comp sampler and the gank value. Run from the repo folder:
    python -m pytest tools/tests -q

  - both pools load; every shaper who can stand in a lane has a kit
  - kit numbers match the data files (spot checks)
  - presets change behaviour as their data says (vision starts the gank
    farther back; "fight when it pays" runs when it is losing)
  - the sampler is deterministic and meets its coverage
  - step e1's numbers are unchanged with the new options left out
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, TOOLS)

import enemy_kits as ek  # noqa: E402
import enemy_pools as ep  # noqa: E402
import search2  # noqa: E402
import sim  # noqa: E402

DATA = os.path.join(os.path.dirname(TOOLS), "data")


def _raw(name):
    rows = []
    for fn in ("shapers_A-K.json", "shapers_L-Z.json"):
        with open(os.path.join(DATA, fn), encoding="utf-8") as fh:
            rows += json.load(fh)
    return next(r for r in rows if r["name"] == name)


def _ranks(name, slot):
    return next(a for a in _raw(name)["abilities"] if a["slot"] == slot)["ranks"]


# ------------------------------------------------------------ pools
def test_pools_load_and_every_lane_shaper_has_a_kit():
    d = ep.load_pools()
    kits = ek.all_kits()
    for pool in ("bots", "human2014"):
        for s in ep.lane_shapers(pool, d):
            assert s in kits, s
            assert 0.0 <= d["shapers"][s]["phys"] <= 1.0
    assert d["pools"]["bots"]["jungle"] == ["Freia"]          # the bots' jungler in every logged draft
    assert "Freia" not in ep.lane_shapers("bots", d)


def test_bot_lanes_are_one_carry_and_one_tactician():
    d = ep.load_pools()
    g = set(d["pools"]["bots"]["gladiators"])
    for c in ep.enumerate_comps("bots", d):
        for lane in c["lanes"]:
            assert sum(1 for s in lane if s in g) == 1
    assert len(ep.enumerate_comps("bots", d)) == 90
    assert len(ep.enumerate_comps("human2014", d)) == 486


def test_bot_comps_are_never_magic_heavy():
    assert all(c["mix"] != "magic-heavy" for c in ep.enumerate_comps("bots"))


# ------------------------------------------------------------ kit numbers
def test_nissa_numbers_from_data():
    sp = ek.all_kits()["Nissa"].SPEC
    q = _ranks("Nissa", "Q")
    assert sp["Q"]["dmg"] == q["physical_damage"]
    assert sp["Q"]["cd"] == q["cooldown_s"]
    assert round(sp["Q"]["range"]) == q["range"][0]
    assert sp["R"]["dmg"] == _ranks("Nissa", "R")["physical_damage"]
    e = _ranks("Nissa", "E")
    assert [round(x * 100) for x in sp["E"]["zone"]["slow"]] == e["slow_pct"]
    # 8 ticks of damagePerTick = the shaper file's total
    assert [round(x * 8) for x in sp["E"]["zone"]["per_tick"]] == e["physical_damage_total"]


def test_raina_and_viyana_numbers_from_data():
    sp = ek.all_kits()["Raina"].SPEC
    assert sp["Q"]["cd"] == _ranks("Raina", "Q")["cooldown_s"]
    assert sp["E"]["cd"] == _ranks("Raina", "E")["cooldown_s"]
    assert round(sp["R"]["range"]) == _ranks("Raina", "R")["range"][0]
    assert sp["R"]["cd"] == _ranks("Raina", "R")["cooldown_s"]
    vy = ek.all_kits()["Viyana"].SPEC
    assert vy["Q"]["cd"] == _ranks("Viyana", "Q")["cooldown_s"]
    assert vy["R"]["cd"] == _ranks("Viyana", "R")["cooldown_s"]
    assert vy["R"]["lock"] == _ranks("Viyana", "R")["duration_s"][0]


def test_every_new_kit_runs_a_gank():
    import enemy_kits_more as ekm
    s = search2.shaper_setup("basko")
    for name in ekm.KITS_MORE:
        r = ek.gank_result(s, name, 3)
        assert r["outcome"] in ("kill", "safe", "died", "time")


# ------------------------------------------------------------ presets
def test_presets_load_with_a_why_for_every_value():
    with open(os.path.join(DATA, "enemy_behaviour.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    for name in ("human", "passive", "aggressive"):
        for k, v in d["presets"][name].items():
            if k == "what":
                continue
            assert "value" in v and v.get("why"), (name, k)
    assert ek.behaviour(None) is None and ek.behaviour("e1") is None
    assert ek.behaviour("human")["accuracy"] < 1.0


def test_a_seen_gank_is_called_off():
    # e1b review A1: the lane sees him coming -> he turns back. Before the fix
    # he walked in anyway and the partner hit him for 17-35% of his Health.
    s = search2.shaper_setup("viridian")
    for mode in ("help", "peel", "leave"):
        kw = dict(preset="human", partner="Desecrator", partner_mode=mode, seed=3)
        seen = ek.run_kit_gank(s, 6, "Vex", "finisher", **kw, seen=True)
        blind = ek.run_kit_gank(s, 6, "Vex", "finisher", **kw, seen=False)
        assert seen["ward_seen"] and not blind["ward_seen"]
        assert seen["called_off"] and seen["outcome"] == "called off"
        assert not blind["called_off"]
        assert seen["net"] == ek.KNOBS["gank_seen_value"]
        assert seen["lost_pct"] == 0.0 and seen["pct"] == 0.0 and seen["partner_dealt"] == 0.0
        assert seen["hp_end"] == 1.0
        assert seen["walk_s"] == sim.gank_approach(s, 6)["walk_s"] > 0


def test_the_partner_walks_at_its_own_speed_and_can_fall_behind():
    # e1b review A4: before, its distance to him only ever shrank
    s = search2.shaper_setup("freia")
    r = ek.run_kit_gank(s, 6, "Vex", "finisher", partner="Desecrator", partner_mode="help")
    assert r["partner_gap_end"] > ek.make_enemy("Desecrator", 6).attack_range + 100   # left behind
    kp = ek.make_enemy("Raina", 6)
    t = 10.0
    assert ek.partner_speed(kp, t) == kp.move
    kp.slow_pct, kp.slow_until = 0.4, t + 1
    assert abs(ek.partner_speed(kp, t) - 0.6 * kp.move) < 1e-9          # a slow on it applies
    kp.rooted_until = t + 1
    assert ek.partner_speed(kp, t) == 0.0                                 # rooted: no walking


def test_the_escape_partner_uses_its_kit():
    # e1b review A2: before, the kit partner chased him out with basics only
    s = search2.shaper_setup("basko")
    cast_in_escape = []
    for tgt, partner in (("Vex", "Raina"), ("Nissa", "Renzo"), ("Vex", "Cerulean")):
        r = ek.run_kit_gank(s, 6, tgt, "finisher", partner=partner, partner_mode="help")
        assert r["outcome"] == "safe"
        late = [c for c in r["partner_casts"] if c[0] > r["chase_s"]]
        if late:
            cast_in_escape.append(partner)
            assert r["escape_lost_pct"] > 0.03
    assert cast_in_escape
    # a partner that left does nothing in the escape (the walk only)
    r2 = ek.run_kit_gank(s, 6, "Mikella", "finisher", partner="Renzo", partner_mode="leave")
    assert r2["partner_casts"] == [] and r2["escape_lost_pct"] < 0.02


def test_gank_value_charges_vision_once(monkeypatch):
    # e1b review A1: under a preset the ward is in net already (called-off
    # ganks); ev must not take p_seen off a second time.
    # (e2a: pinned to the old flat ward_chance and gank value v2, the path
    # this test was written for; the ward model's version is in test_vision)
    monkeypatch.setitem(ek.KNOBS, "vision_model", "flat")
    monkeypatch.setitem(ek.KNOBS, "gank_value_version", "v2")
    s = search2.shaper_setup("basko")
    v = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="human", seeds=1)
    assert v["ev"] == v["net"]
    assert abs(v["p_seen"] - v["called_off"]) < 1e-12
    assert abs(v["called_off"] - 0.5) < 1e-9          # human ward_chance, no Nissa in the lane
    e1 = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="e1", seeds=1)
    p = sim.gank_approach(s, 3)["p_seen"]
    assert e1["called_off"] == 0.0
    assert abs(e1["ev"] - ((1 - p) * e1["net"] + p * ek.KNOBS["gank_seen_value"])) < 1e-12


def _fight(level=3, enemy="Vex", preset="human"):
    eng = sim.make_engine(search2.shaper_setup("basko"), level=level)
    eng.flasks_pending = []
    tgt = ek.make_enemy(enemy, level)
    tgt.immortal = True
    tgt.beh = ek.behaviour(preset)
    import random
    tgt.rng = random.Random(0)
    eng.enemies = [tgt]
    eng.in_combat = True
    eng.gap = 120.0
    eng._last_max_hp = eng.stats().max_hp
    f = ek.Fight(eng, tgt, "gank")
    f.t0, f.hp0, f.flee, f.closer_used = eng.t - 2.0, eng.hp, 1200.0, False
    return eng, tgt, f


def test_fight_only_when_it_pays_runs_when_losing():
    eng, tgt, f = _fight()
    # losing: it took a lot, he took nothing -> it runs (not cornered: far from caught)
    eng.dmg_dealt = 0.6 * tgt.base_max_hp
    tgt.hp = 0.4 * tgt.base_max_hp
    f.run = 0.0
    assert not tgt.fight_pays(f)
    # winning: he is nearly dead and it is untouched -> it fights
    eng.dmg_dealt = 1.0
    tgt.hp = tgt.base_max_hp
    eng.hp = 0.1 * eng.stats().max_hp
    assert tgt.fight_pays(f)
    assert tgt.wants_fight(f)


def test_human_holds_its_dash_for_his_gap_closer():
    eng, tgt, f = _fight(enemy="Amarynth")
    tgt.hp = tgt.base_max_hp
    eng.gap = 100.0
    assert not tgt.wants_dash(f)           # close, but he has not used his closer
    f.closer_used = True
    assert tgt.wants_dash(f)
    _, tgt2, f2 = _fight(enemy="Amarynth", preset="passive")
    f2.eng.gap = 600.0
    assert tgt2.wants_dash(f2)             # passive dashes early (inside 700)


def test_same_seed_same_gank_and_partner_modes_differ():
    s = search2.shaper_setup("freia")
    a = ek.run_kit_gank(s, 6, "Vex", preset="human", partner="Desecrator", seed=5)
    b = ek.run_kit_gank(s, 6, "Vex", preset="human", partner="Desecrator", seed=5)
    assert a == b
    help_ = ek.run_kit_gank(s, 6, "Vex", preset="human", partner="Desecrator", seed=5, seen=False,
                            partner_mode="help")
    leave = ek.run_kit_gank(s, 6, "Vex", preset="human", partner="Desecrator", seed=5, seen=False,
                            partner_mode="leave")
    assert help_["partner_casts"] and not leave["partner_casts"]


# ------------------------------------------------------------ sampler
def test_sampler_is_deterministic_and_covers():
    for pool in ("bots", "human2014", "both"):
        a = ep.sample_comps(pool, 40, seed=1)
        b = ep.sample_comps(pool, 40, seed=1)
        assert a == b
        cv = ep.coverage(a, pool)
        assert min(cv["shapers"].values()) >= ep.MIN_PER_SHAPER, pool
        assert min(cv["pairs"].values()) >= 1, pool           # every lane pair at least once
    assert ep.sample_comps("human2014", 40, seed=1) != ep.sample_comps("human2014", 40, seed=2)


def test_sampler_follows_the_damage_mix_weights():
    cv = ep.coverage(ep.sample_comps("human2014", 40, seed=1), "human2014")
    assert cv["mix"] == {"physical-heavy": 14, "mixed": 16, "magic-heavy": 10}     # .35 / .40 / .25


def test_gank_value_on_one_lane():
    s = search2.shaper_setup("basko")
    v = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="passive", seeds=1)
    assert v["n"] == 1 and v["sd"] == 0.0
    assert v["by_comp"][0]["lanes"][0]["target"] in ("Vex", "Desecrator")
    for k in ("net", "kill", "died", "hp_end", "ev", "p_seen"):
        assert k in v


# ------------------------------------------------------------ old results unchanged
# Step e1's kit ganks before e1b (from .scratch/dawngate-e1b/base_kits.json,
# made on the code before this step): no preset, no partner = these.
GOLDEN_E1_KITS = {   # (jungler, level, enemy): (net, pct, hp_end, outcome)
    ("basko", 3, "Vex"): (-0.23316685175985985, 0.6823652993455571, 0.08446784889458306, "safe"),
    ("basko", 6, "Amarynth"): (-0.6771963963331622, 0.0489248599205019, 0.273878743746336, "safe"),
    ("basko", 6, "Zeri"): (0.17711241308108738, 0.9531895529868644, 0.22392286009422308, "safe"),
    ("freia", 3, "Zeri"): (0.584838303405129, 1.0, 0.08483830340512896, "kill"),
    ("freia", 6, "Vex"): (0.7233968228611924, 1.0, 0.22339682286119242, "kill"),
    ("freia", 6, "Amarynth"): (-0.6294354923426032, 0.08513068306611025, 0.28543382459128647, "safe"),
}


def test_e1_kit_ganks_unchanged_without_preset_or_partner():
    for (sh, lv, en), want in GOLDEN_E1_KITS.items():
        r = ek.gank_result(search2.shaper_setup(sh), en, lv, hold=False)
        assert (r["net"], r["pct"], r["hp_end"], r["outcome"]) == want, (sh, lv, en)
        r2 = ek.gank_result(search2.shaper_setup(sh), en, lv, hold=False, preset="e1")
        assert r2["net"] == want[0]
        assert "preset" not in r                     # no new keys on the old path


# ------------------------------------------------------------ e1b review: small code bugs
def test_minas_hop_needs_her_partner_near_her(monkeypatch):
    # partner 200 from him but 800 from Mina: no hop (before: it read the
    # partner's distance to HIM, so she could always hop)
    beh = dict(ek.behaviour("human"), dash="early", dash_gap_units=1100, partner_start_units=200)
    monkeypatch.setattr(ek, "behaviour", lambda p: None if p in (None, "e1") else dict(beh))
    monkeypatch.setitem(ek.KNOBS, "gank_reveal_gap_units", 1000)
    s = search2.shaper_setup("basko")
    r = ek.run_kit_gank(s, 6, "Mina", "finisher", preset="human", partner="Raina", partner_mode="help",
                        seen=False, seed=1)
    assert not any("hop" in c[1] for c in r["enemy_casts"]), r["enemy_casts"]
    beh["partner_start_units"] = 900          # now beside her (100 away): she hops
    r = ek.run_kit_gank(s, 6, "Mina", "finisher", preset="human", partner="Raina", partner_mode="help",
                        seen=False, seed=1)
    assert any("hop" in c[1] for c in r["enemy_casts"]), r["enemy_casts"]


def test_bad_dreams_triggers_on_an_allys_basic():
    eng, tgt, f = _fight(level=6, enemy="Vex")
    dibs = ek.make_enemy("Dibs", 6)
    f.bad_dreams = (100.0, f.t + 5.0, dibs)
    tgt.next_swing = f.t
    hp = eng.hp
    tgt.swing(f)
    plain = ek.make_enemy("Vex", 6)
    eng2, _, f2 = _fight(level=6, enemy="Vex")
    hp2 = eng2.hp
    plain.swing(f2)
    assert f.bad_dreams is None
    assert (hp - eng.hp) > (hp2 - eng2.hp) + 50          # the basic carried the bonus


def test_viyanas_peel_needs_her_bolt_to_hit_him_near_the_target():
    eng, tgt, f = _fight(level=6, enemy="Vex")
    viy = ek.make_enemy("Viyana", 6)
    viy.beh, viy.rng = ek.behaviour("human"), __import__("random").Random(0)
    tgt.hp = 0.3 * tgt.base_max_hp
    eng.gap = 1200.0                                     # the target is 1200 from him (> 986)
    pv = ek.PartnerView(f, viy, lambda: 300.0, lambda: 1000.0)
    assert viy.help_q(pv, tgt) is None                # no heal bolt can reach her ally
    eng.gap = 400.0
    viy.rng = type("R", (), {"random": lambda self: 0.99})()   # the bolt misses
    hp = tgt.hp
    assert viy.help_q(pv, tgt) == "Q"
    for _ in range(20):
        eng.t += 0.05
        f.update()
    assert tgt.hp == hp                                  # missed him: no heal


def test_minas_empower_rides_her_next_basic():
    eng, tgt, f = _fight(level=6, enemy="Mina")
    tgt.empowered_until = f.t + 4.0
    tgt.deal(f, 50.0, "magic")                           # an ability hit does not use it
    assert tgt.empowered_until > f.t
    n = len(f.slows)
    tgt.swing(f)
    assert tgt.empowered_until == -1.0 and len(f.slows) == n + 1


def test_viyanas_drain_stops_when_she_dies():
    eng, tgt, f = _fight(level=6, enemy="Viyana")
    assert tgt.use("R", f)
    tgt.hp = 0.0
    hp = eng.hp
    for _ in range(60):
        eng.t += 0.05
        f.update()
    assert eng.hp == hp and tgt.hp == 0.0


# ------------------------------------------------------------ e1b review: kit numbers vs the scripts
def test_kit_numbers_from_the_scripts():
    K = ek.all_kits()
    U = ek.U
    fe = K["Faris"].SPEC["E"]["escape"]
    assert fe["speed"] == 75 * U and fe["windup"] == 0.25          # chargeSpeed 75, timeToRelease 0.25
    dr = K["Dibs"].SPEC["R"]["escape"]
    assert dr["speed"] == 80 * U and dr["windup"] == 0.5           # flySpeed 80, teleportCastTime 0.5
    fr = K["Fenmore"].SPEC["R"]
    assert fr["aura"]["r"] == 17.77 * U and fr["range"] == 17.77 * U   # WolfPackHandler range
    assert K["Mikella"].SPEC["R"]["lock"] == 2.0                    # R_Barrage timetorelease 2
    assert K["Nissa"].SPEC["Q"]["delay"] == 0.15
    assert K["Raina"].SPEC["E"]["delay"] == 0.18
    assert K["Raina"].SPEC["R"]["delay"] == 0.16
    assert K["Viyana"].SPEC["W"]["cd"] == 0.5 and K["Viyana"].SPEC["W"]["range"] == 22.8 * U


def test_faris_stands_before_his_dash():
    eng, tgt, f = _fight(level=6, enemy="Faris")
    t = f.t
    tgt.dash(f)
    assert tgt.dash_start == t + 0.25
    assert tgt.run_speed(t + 0.1) == tgt.move                       # wind-up: not dashing yet
    assert tgt.run_speed(t + 0.3) == 75 * ek.U
    assert abs(tgt.dash_until - (t + 0.25 + 16.92 * ek.U / (75 * ek.U))) < 1e-9


def test_mikella_passive_is_16_plus_4_per_level():
    eng, tgt, f = _fight(level=6, enemy="Mikella")
    hp = eng.hp
    for _ in range(4):
        tgt.on_hit(f, "basic")
    lost = hp - eng.hp
    raw = 16 + 4 * tgt.lvl
    want = raw * 100.0 / (100.0 + eng.stats().armor)
    assert abs(lost - want) < 1e-6


def test_viyana_leech_shields_herself_and_cuts_its_cooldown():
    eng, tgt, f = _fight(level=6, enemy="Viyana")
    t0 = f.t
    tgt.use("E", f)
    ready0 = tgt.ready["E"]
    hp0 = tgt.hp
    for _ in range(20):                       # 1 s: the first ticks
        eng.t += 0.05
        f.update()
    assert tgt.ready["E"] < ready0             # -0.5 s a shield
    assert tgt.hp > hp0                       # a shield on herself
    # as the partner: the shield goes on the gank target
    eng2, ally, f2 = _fight(level=6, enemy="Vex")
    viy = ek.make_enemy("Viyana", 6)
    viy.ally = ally
    pv = ek.PartnerView(f2, viy, lambda: 300.0, lambda: 200.0)
    a0 = ally.hp
    viy.use("E", pv)
    for _ in range(20):
        eng2.t += 0.05
        f2.update()
    assert ally.hp > a0


def test_viyana_throws_an_orb_every_half_second_and_repeats_hit_for_60_percent():
    eng, tgt, f = _fight(level=6, enemy="Viyana")
    assert tgt.orbs == tgt.ORBS_AT_START == 2
    assert tgt.has("W", f.t)
    tgt.rng = type("R", (), {"random": lambda self: 0.0})()       # every orb lands
    hits = []
    for _ in range(40):
        t = f.t
        if tgt.has("W", t):
            tgt.use("W", f)
        before = eng.hp
        eng.t += 0.05
        f.update()
        if eng.hp < before:
            hits.append(before - eng.hp)
    assert tgt.orbs == 0 and len(hits) == 2
    assert abs(hits[1] / hits[0] - 0.6) < 1e-6
    assert not tgt.has("W", f.t)               # no orbs held: no W


def test_viyana_pulse_heals_more_when_low():
    v = ek.make_enemy("Viyana", 6)
    assert v.pulse() == 1.0
    v.hp = 0.0 * v.base_max_hp + 1e-9
    assert abs(v.pulse() - 1.25) < 1e-6


# ------------------------------------------------------------ e1b review: the 8 kits with no spot check yet
def _pct_of(s):
    return float(str(s).rstrip("%")) / 100.0


def test_mikella_varion_renzo_mina_numbers_from_data():
    K = ek.all_kits()
    mk = K["Mikella"].SPEC
    q = _ranks("Mikella", "Q")
    assert mk["Q"]["dmg"] == q["physical_damage"] and mk["Q"]["cd"] == q["cooldown_s"]
    assert round(mk["Q"]["range"]) == q["range"][0]
    r = _ranks("Mikella", "R")
    assert [6 * d for d in mk["R"]["dmg"]] == r["total_physical_damage"]
    assert abs(6 * mk["R"]["ratio"] - _pct_of(r["power_ratio"][0])) < 1e-3
    assert mk["E"]["cd"] == _ranks("Mikella", "E")["cooldown_s"]
    assert K["Mikella"].W_CD == _ranks("Mikella", "W")["cooldown_s"]
    vr = K["Varion"]
    q = _ranks("Varion", "Q")
    assert vr.SPEC["Q"]["dmg"] == q["physical_damage"] and vr.SPEC["Q"]["cd"] == q["cooldown_s"]
    assert vr.SPEC["Q"]["ratio"] == _pct_of(q["power_ratio"][0])
    w = _ranks("Varion", "W")
    assert vr.SPEC["W"]["cd"] == w["cooldown_s"] and round(vr.SPEC["W"]["escape"]["dist"]) == w["range"][0]
    r = _ranks("Varion", "R")
    assert [10 * d for d in vr.SPEC["R"]["dot"]["per_tick"]] == r["physical_damage_total"]
    e = _ranks("Varion", "E")
    assert vr.E_BONUS == e["bonus_physical_damage"] and vr.E_AS == e["haste_per_stack"]
    rz = K["Renzo"].SPEC
    for slot, key in (("Q", "physical_damage"), ("E", "physical_damage"), ("R", "physical_damage")):
        assert rz[slot]["dmg"] == _ranks("Renzo", slot)[key], slot
        assert rz[slot]["cd"] == _ranks("Renzo", slot)["cooldown_s"], slot
    w = _ranks("Renzo", "W")
    assert rz["W"]["shield"]["hp"] == w["shield"] and rz["W"]["shield"]["armor"] == w["armor_bonus"]
    assert rz["R"]["zone"]["slow"] == [p / 100 for p in _ranks("Renzo", "R")["slow_pct"]]
    mn = K["Mina"].SPEC
    for slot in ("Q", "E", "R"):
        assert mn[slot]["dmg"] == _ranks("Mina", slot)["magic_damage"], slot
        assert mn[slot]["cd"] == _ranks("Mina", slot)["cooldown_s"], slot
        assert mn[slot]["ratio"] == _pct_of(_ranks("Mina", slot)["power_ratio"][0]), slot
    assert mn["W"]["range"] == _ranks("Mina", "W")["range"][0]


# Cerulean, Faris, Fenmore, Dibs: the shaper file has no rank data; the
# numbers are the scripts' (.scratch/dg_scripts/data.json), copied here.
SCRIPT = {
    ("Cerulean", "Q"): ([60, 100, 140, 180, 220], 0.55, [9, 8, 7, 6, 5]),        # ability_Warden_Q_Spin
    ("Cerulean", "E"): ([70, 115, 160, 205, 250], 0.6, 12),                      # ability_Warden_E_Flip
    ("Cerulean", "R"): ([240, 360, 480], 0.8, [110, 100, 90]),                   # ability_Warden_R_Execute
    ("Faris", "R"): ([75, 120, 165], 0.25, [130, 115, 100]),                     # ability_Golem_R_Barrage
    ("Fenmore", "Q"): ([65, 115, 165, 215, 265], 0.65, [11, 9.5, 8, 6.5, 5]),    # ability_Alpha_Q_SoulTear
    ("Fenmore", "E"): ([40, 70, 100, 130, 160], 0.5, [14, 12.5, 11, 9.5, 8]),    # ability_Alpha_E_HealWolf
    ("Dibs", "Q"): ([60, 100, 140, 180, 220], 0.5, [6, 5.5, 5, 4.5, 4]),         # ability_Dreamer_Q_Nightmare
    ("Dibs", "E"): ([75, 125, 175, 225, 275], 0.6, [13, 12, 11, 10, 9]),         # ability_Dreamer_E_Bump
}


def test_cerulean_faris_fenmore_dibs_numbers_from_the_scripts():
    K = ek.all_kits()
    for (name, slot), (dmg, ratio, cd) in SCRIPT.items():
        sp = K[name].SPEC[slot]
        assert (sp["dmg"], sp["ratio"], sp["cd"]) == (dmg, ratio, cd), (name, slot)
    U = ek.U
    fw = K["Faris"].SPEC["W"]
    assert fw["dot"]["per_tick"] == [12, 17, 22, 27, 32] and fw["dot"]["ratio"] == 0.07     # shotDamage
    assert fw["dot"]["ticks"] == 10 and fw["dot"]["every"] == 0.2 and fw["cd"] == [14, 13, 12, 11, 10]
    assert K["Faris"].SPEC["R"]["hits"][0]["mult"] == 3.0
    assert K["Cerulean"].SPEC["R"]["range"] == 17.21 * U
    assert K["Fenmore"].SPEC["W"]["hp_cost"] == [25, 40, 55, 70, 85]
    assert K["Dibs"].SPEC["E"]["slow"] == [0.40, 0.45, 0.50, 0.55, 0.60]


# ------------------------------------------------------------ e1b review: what a gank and gank_value do
def test_the_partners_damage_reaches_the_jungler():
    s = search2.shaper_setup("basko")
    kw = dict(preset=None, partner="Desecrator")
    helped = ek.run_kit_gank(s, 6, "Vex", "finisher", partner_mode="help", **kw)
    alone = ek.run_kit_gank(s, 6, "Vex", "finisher", partner_mode="leave", **kw)
    assert helped["partner_dealt"] > 0.1 * helped["lost"] and alone["partner_dealt"] == 0.0
    assert helped["lost"] >= helped["partner_dealt"] - 1e-9         # counted in what he lost
    kinds = {c[1] for c in helped["partner_casts"]}
    assert kinds & {"Q", "E", "W"}                           # its abilities, not only basics


def test_gank_value_on_one_comp_and_a_pool():
    s = search2.shaper_setup("basko")
    comp = ep.enumerate_comps("bots")[0]
    v = ep.gank_value(s, 3, comp=comp, preset="passive", seeds=1)
    assert v["n"] == 1 and v["sd"] == 0.0 and len(v["by_comp"][0]["lanes"]) == 2
    lanes = v["by_comp"][0]["lanes"]
    assert abs(v["net"] - sum(l["net"] for l in lanes) / 2) < 1e-12
    for l in lanes:                                          # he hit the better laner of each lane
        assert {l["target"], l["partner"]} in [set(x) for x in comp["lanes"]]
    p = ep.gank_value(s, 3, pool="bots", n=2, preset="passive", seeds=1)
    assert p["n"] == 2 and p["pool"] == "bots"
    assert abs(p["net"] - sum(c["net"] for c in p["by_comp"]) / 2) < 1e-12
    assert p["ev"] == p["net"] and p["walk_s"] > 0
