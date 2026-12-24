"""
Sim 2.0 step (e1) tests: enemy shapers with their real kits
(tools/enemy_kits.py). Run from the repo folder:
    python -m pytest tools/tests -q

  - kit numbers match the data files (spot checks)
  - a stun on our jungler stops his actions for its length; a root stops
    only his moving; a silence holds his abilities but not his basics
  - a dash moves the enemy out of his abilities' range
  - the default enemy (None) gives the old numbers (gank + duel)
  - the hold-to-bait knob runs both ways; it changes nothing against an
    enemy without a dash
"""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, TOOLS)

import basko as bk  # noqa: E402
import enemy_kits as ek  # noqa: E402
import late_game as lg  # noqa: E402
import search2  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402

DATA = os.path.join(os.path.dirname(TOOLS), "data")


def _raw(name):
    rows = []
    for fn in ("shapers_A-K.json", "shapers_L-Z.json"):
        with open(os.path.join(DATA, fn), encoding="utf-8") as fh:
            rows += json.load(fh)
    return next(r for r in rows if r["name"] == name)


def _fight(level=3, enemy="Vex", gap=100.0, mode="gank"):
    eng = sim.make_engine(search2.shaper_setup("basko"), level=level)
    eng.flasks_pending = []
    tgt = ek.make_enemy(enemy, level)
    tgt.immortal = True
    eng.enemies = [tgt]
    eng.in_combat = True
    eng.gap = gap
    eng._last_max_hp = eng.stats().max_hp
    return eng, tgt, ek.Fight(eng, tgt, mode)


# ------------------------------------------------------------ kit numbers
def test_vex_numbers_from_data():
    raw = _raw("Vex")
    q = next(a for a in raw["abilities"] if a["slot"] == "Q")["ranks"]
    assert ek.VEX["Q_DMG"] == q["physical_damage"] == [60, 95, 130, 165, 200]
    assert ek.VEX["Q_CD"] == [12, 11, 10, 9, 8]
    assert ek.VEX["E_SLOW"] == [0.30, 0.35, 0.40, 0.45, 0.50]
    assert ek.VEX["W_PCT"][0] == 0.03 and ek.VEX["W_PCT"][4] == 0.05
    b = ek.base_stats("Vex")
    assert b["hp"] == (raw["base_stats"]["Health"]["base"], raw["base_stats"]["Health"]["per_level"]) == (520, 77)
    assert b["move"] == 370 and b["range"] == 550 and b["interval"] == 1.4


def test_amarynth_numbers_from_data_and_scripts():
    raw = _raw("Amarynth")
    e = next(a for a in raw["abilities"] if a["name"] == "Tidal Prison")
    assert ek.AMA["E_SLOW"] == [v / 100 for v in e["rank_values"][0]["values"]] == [0.35, 0.40, 0.45, 0.50, 0.55]
    assert ek.AMA["E_CD"] == [13, 12, 11, 10, 9]
    assert ek.AMA["W_DASH"] == 15.0 * 34          # E_Charge chargeDistance 15 m
    assert ek.AMA["R_DMG"] == [200, 325, 450]
    assert ek.AMA["R_KNOCKUP"] == 0.75
    assert round(ek.AMA["Q_RANGE"]) == 625


def test_zeri_and_freia_numbers():
    raw = _raw("Zeri")
    e = next(a for a in raw["abilities"] if a["slot"] == "E")["ranks"]
    assert ek.ZERI["E_DMG"] == e["magic_damage"] == [55, 100, 145, 190, 235]
    assert round(ek.ZERI["E_RANGE"]) == 600 and ek.ZERI["E_CD"] == [10]
    assert ek.ZERI["R_HP"] == [300, 400, 500]
    z = ek.make_enemy("Zeri", 3)                 # W at level 3: +8 Power
    assert z.ability_power == 8
    assert ek.FRE["W_DASH"] == 600 and ek.FRE["E_STUN"] == 1.0 and ek.FRE["R_FEAR"] == 1.5


def test_enemy_ranks_follow_the_knob_order():
    v = ek.make_enemy("Vex", 3)
    assert v.ranks == {"Q": 1, "W": 1, "E": 1, "R": 0}
    v6 = ek.make_enemy("Vex", 6)
    assert v6.ranks["R"] == 1 and v6.ranks["Q"] == 3


# ------------------------------------------------------------ CC on the jungler
def test_stun_stops_his_actions_for_its_length():
    eng, tgt, f = _fight(gap=100.0)
    f.stun(1.0)
    t0 = eng.t
    while eng.t < t0 + 0.95:
        eng.step(KNOBS["dt"])
    assert eng.dmg_dealt == 0.0                   # nothing while stunned
    assert f.move_mult() == 0.0 or eng.t >= f.stun_until
    while eng.t < t0 + 3.0:
        eng.step(KNOBS["dt"])
    assert eng.dmg_dealt > 0.0                    # acts again after


def test_root_stops_moving_not_casting():
    """Rooted next to the target he still casts (not only basic attacks);
    the gap-closer side is test_enemy_root_stops_his_dashes_and_leaps."""
    eng, tgt, f = _fight(gap=100.0)
    f.root(1.0)
    assert f.move_mult() == 0.0
    t0 = eng.t
    while eng.t < t0 + 0.9:
        eng.step(KNOBS["dt"])
    assert eng.casts.get("W", 0) >= 1              # Basko's W: no movement, allowed
    assert eng.dmg_dealt > 0.0


def test_silence_holds_abilities_not_basics():
    eng, tgt, f = _fight(gap=100.0)
    f.silence(1.0)
    assert all(v >= eng.t + 1.0 - 1e-9 for v in eng.ready.values())
    t0 = eng.t
    while eng.t < t0 + 0.9:
        eng.step(KNOBS["dt"])
    assert sum(eng.casts.values()) == 0           # no Q/W/E/R
    assert eng.dmg_dealt > 0.0                    # but basic attacks


def test_slow_and_zone_cut_his_speed():
    eng, tgt, f = _fight(gap=300.0)
    f.slow(0.4, 2.0)
    assert abs(f.move_mult() - 0.6) < 1e-9
    f.zone(100.0, 3.0, slow=0.5)
    assert abs(f.move_mult() - 0.3) < 1e-9


# ------------------------------------------------------------ dash
def test_dash_moves_the_enemy_out_of_range():
    eng, tgt, f = _fight(enemy="Amarynth", gap=200.0)
    t = eng.t
    tgt.next_swing = t
    assert tgt.dash_ready(t)
    assert tgt.act(f) == "dash"
    assert tgt.dash_used_at == t
    moved = tgt.run_speed(t) * (tgt.dash_until - t)
    assert abs(moved - ek.AMA["W_DASH"]) < 1e-6
    assert 200.0 + moved > bk.W_RANGE             # Basko's W (500) can't reach now


def _no_dash():
    """Knobs that stop every enemy from dashing (restore with the result)."""
    old = (KNOBS["enemy_dash_gap_units"], KNOBS["enemy_dash_below_hp"])
    KNOBS["enemy_dash_gap_units"], KNOBS["enemy_dash_below_hp"] = -1, -1
    return old


def test_gank_vs_a_dasher_uses_the_dash():
    """In the real gank loop the dash gets the enemy to its tower sooner
    and he deals less (the same gank with the dash switched off)."""
    s = search2.shaper_setup("freia")
    for enemy in ("Amarynth", "Freia"):
        r = ek.gank_result(s, enemy, 3)
        old = _no_dash()
        try:
            nd = ek.gank_result(s, enemy, 3)
        finally:
            KNOBS["enemy_dash_gap_units"], KNOBS["enemy_dash_below_hp"] = old
        assert r["dash_used_at"] is not None and nd["dash_used_at"] is None
        assert r["enemy_escaped"] and nd["enemy_escaped"]
        assert r["chase_s"] < nd["chase_s"] and r["pct"] < nd["pct"], enemy


def test_enemy_cc_reaches_the_jungler_in_a_gank():
    s = search2.shaper_setup("basko")
    r = ek.gank_result(s, "Desecrator", 3)
    kinds = {c[1] for c in r["cc_on_jungler"]}
    assert "knock-up" in kinds and "root" in kinds


# ------------------------------------------------------------ old results kept
# Golden numbers saved from the code BEFORE step (e1) (commit 7fec8a3,
# .scratch/dawngate-e1-fix/golden.py). enemy=None must give exactly these.
GOLDEN_GANK = {   # (jungler, level): (net, pct, lost_pct, chase_s)
    ("basko", 3): (0.1519764567101177, 0.5323562069995973, 0.3803797502894795, 5.126470588235283),
    ("freia", 6): (0.4111027574960435, 0.8215094578555528, 0.4104067003595093, 4.883823529411755),
    ("salous", 4): (0.06319286639350964, 0.5215206186500204, 0.4583277522565108, 4.988235294117637),
}
GOLDEN_DUEL = {   # (jungler, phase, dmg_mult): (margin, ttk)
    ("basko", "core_phase", 1.0): (0.6034211828652862, 8.699999999992087),
    ("petrus", "full_phase", 1.7): (0.22957158787124182, 8.749999999992042),
}
GOLDEN_CLEAR = {  # jungler: (clear_time, hp_left, lowest_hp)
    "basko": (239.5877115384888, 763.5187520075896, 549.5),
    "viridian": (257.76433991857175, 869.8, 557.8),
}


def _same(a, b):
    return abs(a - b) <= 1e-12 * max(1.0, abs(b))


@pytest.mark.usefixtures("old_haste")   # recorded on the step b-g Haste (g review)
def test_default_enemy_gives_the_numbers_from_before_e1():
    """enemy=None (and no enemy at all) = the pre-e1 code's exact numbers."""
    for (sh, lv), want in GOLDEN_GANK.items():
        for g in (sim.best_gank(search2.shaper_setup(sh), lv),
                  sim.best_gank(search2.shaper_setup(sh), lv, enemy=None)):
            got = (g["net"], g["pct"], g["lost_pct"], g["chase_s"])
            assert all(_same(x, y) for x, y in zip(got, want)), (sh, lv, got)
    dt = KNOBS["dt"]
    try:
        for (sh, ph, m), want in GOLDEN_DUEL.items():
            d = lg.duel(search2.shaper_setup(sh), dict(KNOBS[ph], dmg_mult=m), dt, enemy=None)
            KNOBS["dt"] = dt
            assert _same(d["margin"], want[0]) and _same(d["ttk"], want[1]), (sh, ph, m)
    finally:
        KNOBS["dt"] = dt
    for sh, want in GOLDEN_CLEAR.items():
        c = sim.run_clear(search2.shaper_setup(sh), recall=True)
        got = (c["clear_time"], c["hp_left"], c["lowest_hp"])
        assert all(_same(x, y) for x, y in zip(got, want)), (sh, got)
    assert sim.make_target(3).name == "Average shaper"


def test_named_enemy_is_a_different_fight():
    s = search2.shaper_setup("basko")
    old = sim.best_gank(s, 3)
    new = sim.best_gank(s, 3, enemy="Vex")
    assert new["enemy"] == "Vex" and new["lost_pct"] != old["lost_pct"]
    d = lg.run_duel(s, dict(KNOBS["core_phase"]), enemy="Zeri")
    assert d["enemy"] == "Zeri" and d["enemy_dealt"] > 0


def test_kit_enemy_is_never_swung_by_the_engine():
    """The engine swings aggro enemies with attack > 0 on its own clock;
    the kit swings itself, so its attack stays 0 outside swing()."""
    for n in ek.ENEMY_NAMES:
        e = ek.make_enemy(n, 4)
        assert e.attack == 0.0 and e.aggro and e.basic_ad > 0


# ------------------------------------------------------------ hold to bait
def _gank_casts(monkeypatch, setup, enemy, level, hold):
    """run_kit_gank plus the jungler's casts as (seconds from the gank's
    start, slot), read off the engine the gank builds."""
    made = []
    real = sim.make_engine

    def spy(*a, **k):
        eng = real(*a, **k)
        eng.cast_log, eng.log_start = [], eng.t
        inner = eng.used_ability

        def used(slot, st):
            eng.cast_log.append((eng.t - eng.log_start, slot))
            return inner(slot, st)
        eng.used_ability = used
        made.append(eng)
        return eng
    monkeypatch.setattr(sim, "make_engine", spy)
    r = ek.run_kit_gank(setup, level, enemy, approach=sim.gank_approach(setup, level), hold=hold)
    monkeypatch.undo()
    return r, made[-1].cast_log


def test_hold_knob_runs_both_ways(monkeypatch):
    s = search2.shaper_setup("basko")
    for n in ek.ENEMY_NAMES:
        off = ek.gank_result(s, n, 4, hold=False)
        on = ek.gank_result(s, n, 4, hold=True)
        assert off["hold"] is False
        if ek.KITS[n].HAS_DASH:
            assert on["hold"] is True and on["hold_slot"] == "W"
        else:                                     # nothing to bait: the same gank
            assert on["hold"] is False
            assert on["net"] == off["net"] and on["hp_end"] == off["hp_end"]
    # held = Basko's W is not cast before the release (the enemy's dash or
    # 3 s); without the hold it goes out earlier than that
    for n in ("Amarynth", "Freia"):
        on, log_on = _gank_casts(monkeypatch, s, n, 4, True)
        off, log_off = _gank_casts(monkeypatch, s, n, 4, False)
        rel = on["hold_released_at"]
        assert rel is not None and off["hold_released_at"] is None
        assert all(t >= rel - 1e-9 for t, slot in log_on if slot == "W"), (n, log_on, rel)
        w_off = [t for t, slot in log_off if slot == "W"]
        assert w_off and w_off[0] < rel, (n, w_off, rel)


def test_hold_knob_default_off():
    assert KNOBS["gank_hold_bait"] is False
    s = search2.shaper_setup("petrus")
    assert ek.run_kit_gank(s, 4, "Amarynth")["hold"] is False


# ------------------------------------------------------------ e1 review fixes
def _fight_as(shaper, level=3, enemy="Vex", gap=100.0, mode="gank"):
    """_fight with another jungler."""
    eng = sim.make_engine(search2.shaper_setup(shaper), level=level)
    eng.flasks_pending = []
    tgt = ek.make_enemy(enemy, level)
    tgt.immortal = True
    eng.enemies = [tgt]
    eng.in_combat = True
    eng.gap = gap
    eng._last_max_hp = eng.stats().max_hp
    return eng, tgt, ek.Fight(eng, tgt, mode)


def test_our_root_lets_the_enemy_cast_and_swing():
    """Fix 1: Salous E roots a kit enemy: it can't run or dash, but it
    still casts and basic-attacks (only stuns / knock-ups stop that)."""
    eng, tgt, f = _fight_as("salous", level=3, enemy="Vex", gap=100.0)
    t = eng.t
    eng.cast_E(tgt, eng.stats())
    tgt.next_swing = t
    assert tgt.can_act(t)
    assert tgt.act(f) in ("E", "Q", "basic")      # Vex fights back while rooted
    assert tgt.stunned_until <= t and tgt.rooted(t + 0.1)
    # a rooted dasher does not dash, even with him on top of it
    eng, tgt, f = _fight_as("salous", level=3, enemy="Amarynth", gap=100.0)
    eng.cast_E(tgt, eng.stats())
    assert tgt.dash_ready(eng.t) and tgt.act(f) != "dash"


def test_desecrator_root_is_a_root_on_any_enemy():
    """Fix 1: our Desecrator's E root sets rooted_until, not a stun."""
    eng, tgt, f = _fight_as("desecrator", level=3, enemy="Zeri", gap=100.0)
    eng.e_pending = [(eng.t, 1)]
    eng.e_land(eng.stats())
    assert tgt.stunned_until < eng.t and tgt.rooted_until > eng.t


def _rooted_steps(eng, f, seconds):
    """Step the engine `seconds` the way the gank loop does while rooted
    (his walk is 0: move_mult)."""
    assert f.move_mult() == 0.0
    t0 = eng.t
    while eng.t < t0 + seconds - 1e-9:
        eng.step(KNOBS["dt"])


def test_enemy_root_stops_his_dashes_and_leaps():
    """Fix 2: rooted, Basko casts W (chains, no movement) but not Q (rush),
    E (step / leap) or R (pull), and the gap stays. Free again, he closes."""
    eng, tgt, f = _fight_as("basko", level=6, enemy="Vex", gap=240.0)
    f.root(1.0)
    _rooted_steps(eng, f, 0.95)
    assert eng.gap == 240.0
    assert eng.casts.get("W", 0) == 1
    assert sum(eng.casts.get(s, 0) for s in ("Q", "E", "R")) == 0
    while eng.t < f.root_until + 0.5:
        eng.step(KNOBS["dt"])
    assert eng.gap <= bk.ATTACK_RANGE                # the rush / leap goes once free


def test_enemy_root_stops_every_junglers_gap_closer():
    """Fix 2: Petrus W, Freia W, Viridian W, Salous lunge: none moves him."""
    for sh, gap in (("petrus", 400.0), ("freia", 500.0), ("viridian", 450.0), ("salous", 600.0)):
        eng, tgt, f = _fight_as(sh, level=4, enemy="Vex", gap=gap)
        f.root(1.0)
        _rooted_steps(eng, f, 0.95)
        assert eng.gap == gap, sh


def _phys_taken(setup_fx):
    """Damage a 200 physical kit hit does, and what it would be after his
    Armor alone (Avatar also raises his Armor, so take it at the hit)."""
    eng, tgt, f = _fight_as("basko", level=6, enemy="Vex", gap=100.0)
    setup_fx(eng, tgt)
    hp = eng.hp
    armor_only = 200.0 * 100.0 / (100.0 + f.jungler_stats().armor)
    f.phys(200.0)
    return hp - eng.hp, armor_only


def test_physical_ability_damage_gets_the_all_damage_cuts():
    """Fix 3: Avatar (Hope) and Power Lock cut a kit's physical ability
    damage by 10% each, as they do magic and basics."""
    plain, plain_armor = _phys_taken(lambda e, t: None)
    avatar, avatar_armor = _phys_taken(lambda e, t: setattr(e, "avatar_until", e.t + 3))
    lock, lock_armor = _phys_taken(lambda e, t: t.debuff.__setitem__("power_lock", (1, e.t + 3)))
    assert plain > 0 and abs(plain - plain_armor) < 1e-9
    assert abs(avatar - 0.9 * avatar_armor) < 1e-9
    assert abs(lock - 0.9 * lock_armor) < 1e-9


def test_power_debuffs_cut_kit_ability_power():
    """Fix 3: Subdue / Power Down / Power Lock take 10 Power off its
    abilities, as they do off its basics."""
    v = ek.make_enemy("Vex", 6, items={"Power": 50.0})
    assert v.power_now(0.0) == 50.0
    for name in ("subdue", "power_down", "power_lock"):
        v.debuff = {name: (1, 5.0)}
        assert v.power_now(1.0) == 40.0
        assert v.power_now(6.0) == 50.0           # worn off


def test_power_debuff_lowers_a_kit_hit():
    """Fix 3: the same Vex Q does less with Subdue on Vex."""
    def q_dmg(debuffed):
        eng, tgt, f = _fight_as("basko", level=6, enemy="Vex", gap=100.0)
        tgt.ability_power = 50.0
        if debuffed:
            tgt.debuff["subdue"] = (1, eng.t + 3)
        hp = eng.hp
        tgt.use("Q", f)
        return hp - eng.hp
    assert q_dmg(True) < q_dmg(False)


def test_no_hold_before_the_enemy_has_its_dash():
    """Fix 4: Amarynth learns her dash (W) at 3, Freia at 2. Before that
    there is nothing to bait, so holding changes nothing."""
    s = search2.shaper_setup("desecrator")
    for enemy, lv in (("Amarynth", 1), ("Amarynth", 2), ("Freia", 1)):
        assert ek.make_enemy(enemy, lv).ranks["W"] == 0
        off = ek.gank_result(s, enemy, lv, hold=False)
        on = ek.gank_result(s, enemy, lv, hold=True)
        assert on["hold"] is False and on["hold_released_at"] is None
        assert on["pct"] == off["pct"] and on["hp_end"] == off["hp_end"]


def test_no_hold_of_a_slot_he_has_not_learned():
    """Fix 4: Viridian's hold slot is R, learned at 6: at 4 nothing is held."""
    s = search2.shaper_setup("viridian")
    assert ek.gank_result(s, "Freia", 4, hold=True)["hold"] is False
    assert ek.gank_result(s, "Freia", 6, hold=True)["hold"] is True


def test_gank_result_can_start_low():
    """Fix 5: start_health (share of max) starts the gank that low; None =
    full; above 1 is capped; the setup passed in is not changed."""
    import copy
    for enemy in ("Vex", None):
        s = search2.shaper_setup("basko")
        s0 = copy.deepcopy(s)
        full = ek.gank_result(s, enemy, 4)
        same = ek.gank_result(s, enemy, 4, start_health=None)
        capped = ek.gank_result(s, enemy, 4, start_health=1.5)
        low = ek.gank_result(s, enemy, 4, start_health=0.4)
        assert s == s0
        assert same == full and capped["hp_end"] == full["hp_end"] and capped["net"] == full["net"]
        assert low["hp_end"] <= 0.4 + 1e-9 and low["hp_end"] < full["hp_end"]
    try:
        ek.gank_result(search2.shaper_setup("basko"), "Vex", 4, start_health=0.0)
        assert False, "start_health 0 should raise"
    except ValueError:
        pass


def test_a_death_scores_below_any_survival():
    """Fix 6: Salous L6 vs Vex dies in the escape. Before, it scored -0.26,
    better than surviving at 7% (-0.23 was close) and said "time". Now a
    death costs all a gank can earn plus knob gank_death_penalty."""
    assert KNOBS["gank_death_penalty"] > 0
    dead = ek.gank_result(search2.shaper_setup("salous"), "Vex", 6)
    assert dead["died"] and dead["outcome"] == "died" and dead["hp_end"] == 0.0
    assert dead["net"] <= -KNOBS["gank_hp_weight"] * dead["lost_pct"] - KNOBS["gank_death_penalty"] + 1e-9
    lived = [ek.gank_result(search2.shaper_setup(sh), en, 6)
             for sh in ("basko", "petrus", "freia") for en in ("Vex", "Zeri")]
    lived = [r for r in lived if not r["died"]]
    assert lived and dead["net"] < min(r["net"] for r in lived)


def test_outcome_never_safe_when_he_died():
    """Fix 6: starting very low he dies in the chase or the escape; the
    outcome says "died" (enemy_escaped still tells whether it got away)."""
    for enemy in ("Vex", "Freia", None):
        r = ek.gank_result(search2.shaper_setup("basko"), enemy, 4, start_health=0.03)
        assert r["died"] is True and r["outcome"] == "died", enemy
        assert r["net"] < -KNOBS["gank_death_penalty"]


def test_gank_result_has_the_same_keys_for_every_enemy():
    """Fix 7: enemy None returns every key a named enemy does (empty / 0
    where the old target does nothing), so r["cc_on_jungler"] never fails."""
    s = search2.shaper_setup("basko")
    for lv in (3, 6):
        keys = set(ek.gank_result(s, "Vex", lv))
        old = ek.gank_result(s, None, lv)
        assert set(old) == keys
        assert old["cc_on_jungler"] == [] and old["enemy_casts"] == [] and old["enemy_dealt"] == 0.0
        for n in ek.ENEMY_NAMES:
            assert set(ek.gank_result(s, n, lv)) == keys


def test_gank_result_follows_the_hold_knob():
    """Fix 8: gank_result's default hold reads knob gank_hold_bait, as
    sim.best_gank(enemy=...) does."""
    s = search2.shaper_setup("basko")
    assert ek.gank_result(s, "Freia", 4)["hold"] is False
    KNOBS["gank_hold_bait"] = True
    try:
        assert ek.gank_result(s, "Freia", 4)["hold"] is True
        assert ek.gank_result(s, "Freia", 4)["hold"] == sim.best_gank(s, 4, enemy="Freia")["run"]["hold"]
        assert ek.gank_result(s, "Freia", 4, hold=False)["hold"] is False
    finally:
        KNOBS["gank_hold_bait"] = False


def test_kit_duel_refuses_calibration_multipliers():
    """Fix 9: dmg_mult / hp_mult were silently ignored with a kit enemy;
    now anything but 1 raises (1 or missing is fine)."""
    s = search2.shaper_setup("basko")
    for k in ("dmg_mult", "hp_mult"):
        try:
            lg.run_duel(s, dict(KNOBS["core_phase"], **{k: 1.3}), enemy="Vex")
            assert False, k + " should raise"
        except ValueError:
            pass
    d = lg.run_duel(s, dict(KNOBS["core_phase"], dmg_mult=1.0, hp_mult=1.0), enemy="Vex")
    assert d["enemy"] == "Vex"
