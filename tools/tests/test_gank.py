"""
Gank model tests (approach model, 2026-12-19). Run from the repo folder:
    python -m pytest tools/tests -q

  - the walk to the lane is shorter with Outrider (and only after its 5 s)
  - Adventurer shortens the walk only when some of it is in tall grass
  - fewer seconds in sight -> lower chance of being seen (the formula)
  - expected value: P(not seen) x value + P(seen) x seen value
  - tempo: a trip half as long counts its gank value twice
  - escape: faster = out sooner and hit less; a slow partner falls behind
  - the chase stops when the target reaches its tower
  - the classic model is still the old one
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import evaluate as ev  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402

ROUTE = ['buff-fish-s', 'fish-se', 'fish-s', 'fungus-ssw', 'buff-fungus-sw', 'fungus-wsw',
         'fungus-w', 'ugger-w', 'ugger-wnw', 'buff-ugger-w']


def setup(passive=None, shaper="basko"):
    return {"page": {}, "passive": passive, "items": [], "consumables": [], "order": "QEWQQ",
            "route": ROUTE, "shaper": shaper}


def test_outrider_shortens_the_approach():
    plain = sim.gank_approach(setup(), 3)
    fast = sim.gank_approach(setup("outrider"), 3)
    assert fast["walk_s"] < plain["walk_s"]
    assert fast["exposed_s"] < plain["exposed_s"]
    assert fast["p_seen"] < plain["p_seen"]
    # Outrider is off for the first 5 s after the camp, so the saving is
    # less than a full 10% of the walk
    assert plain["walk_s"] - fast["walk_s"] < 0.10 * plain["walk_s"]


def test_adventurer_needs_grass():
    old = KNOBS["grass_fraction_of_travel"]
    try:
        KNOBS["grass_fraction_of_travel"] = 0.0
        assert sim.gank_approach(setup("adventurer"), 3)["walk_s"] == \
            sim.gank_approach(setup(), 3)["walk_s"]
        KNOBS["grass_fraction_of_travel"] = 0.5
        assert sim.gank_approach(setup("adventurer"), 3)["walk_s"] < \
            sim.gank_approach(setup(), 3)["walk_s"]
    finally:
        KNOBS["grass_fraction_of_travel"] = old


def test_seen_chance_formula():
    ap = sim.gank_approach(setup(), 3)
    expect = 1 - math.exp(-KNOBS["gank_spot_rate_per_s"] * ap["exposed_s"])
    assert abs(ap["p_seen"] - expect) < 1e-12
    old = KNOBS["gank_exposed_m"]
    try:
        KNOBS["gank_exposed_m"] = 0.0          # nothing in sight -> never seen
        assert sim.gank_approach(setup(), 3)["p_seen"] == 0.0
    finally:
        KNOBS["gank_exposed_m"] = old


def test_expected_value_maths():
    g = sim.best_gank(setup(), 3)
    p = g["p_seen"]
    assert 0 < p < 1
    assert abs(g["ev"] - ((1 - p) * g["net"] + p * KNOBS["gank_seen_value"])) < 1e-12
    assert abs(g["ev_dealt"] - (1 - p) * g["pct"]) < 1e-12
    # value if not seen = damage + kill bonus - Health lost, per target speed
    for r in g["by_speed"]:
        kill = KNOBS["gank_kill_bonus"] if r["killed"] else 0.0
        assert abs(r["net"] - (r["pct"] + kill - KNOBS["gank_hp_weight"] * r["lost_pct"])) < 1e-12
        assert r["pct"] <= 1.0


def test_tempo_and_gank_part():
    class Ref:
        model = "approach"
        ev, ev_dealt, cycle = 0.1, 0.4, 70.0
    same = {"ev": 0.1, "cycle_s": 70.0}
    assert ev.gank_part(same, Ref) == 0.0
    twice_as_often = {"ev": 0.1, "cycle_s": 35.0}
    assert abs(ev.gank_part(twice_as_often, Ref) - (0.2 - 0.1) / 0.4) < 1e-12
    old = KNOBS["gank_tempo"]
    try:
        KNOBS["gank_tempo"] = False
        assert ev.gank_part(twice_as_often, Ref) == 0.0
    finally:
        KNOBS["gank_tempo"] = old


def escape_run(move_pct=0.0, partner_speed_scale=1.0):
    eng = sim.make_engine(setup(), level=3)
    eng.page = {"MoveSpeed_pct": move_pct}
    p_dmg, p_int = sim.partner_attack(3)
    partner = sim.Enemy("Lane partner", 1e9, 0, 0, attack=p_dmg, interval=p_int, is_shaper=True)
    partner.next_swing = 0.0
    hp0 = eng.hp
    real = sim.partner_move
    sim.partner_move = lambda: real() * partner_speed_scale
    try:
        r = sim.escape(eng, 900, partner, p_int, p_dmg / p_int, 1)
    finally:
        sim.partner_move = real
    return r, hp0 - eng.hp


def test_escape_faster_is_shorter_and_safer():
    slow, lost_slow = escape_run()
    fast, lost_fast = escape_run(move_pct=30.0)
    assert slow["escaped"] and fast["escaped"]
    assert fast["escape_s"] < slow["escape_s"]
    assert lost_fast < lost_slow
    # about distance / speed (390 base speed, 900 units)
    assert abs(slow["escape_s"] - 900 / 390.0) < 0.1


def test_escape_slow_partner_falls_behind():
    _, lost_even = escape_run()
    _, lost_slow_partner = escape_run(partner_speed_scale=0.5)
    assert lost_slow_partner < lost_even


def test_chase_ends_at_the_tower():
    ap = sim.gank_approach(setup(), 3)
    r = sim.run_gank(setup(), 3, 400, approach=ap)
    assert r["outcome"] in ("safe", "kill", "time")
    if r["outcome"] == "safe":
        assert r["run_units"] >= ap["flee_units"]
    # a closer tower -> a shorter chase
    old = KNOBS["gank_tower_range_units"]
    try:
        KNOBS["gank_tower_range_units"] = old + 400
        near = sim.run_gank(setup(), 3, 400, approach=sim.gank_approach(setup(), 3))
        assert near["chase_s"] < r["chase_s"]
    finally:
        KNOBS["gank_tower_range_units"] = old


def test_classic_model_unchanged():
    old = KNOBS["gank_model"]
    try:
        KNOBS["gank_model"] = "classic"
        a = sim.run_gank(setup(), 3, 380)
        b = sim.run_gank_classic(setup(), 3, 380)
        assert a == b
        assert "ev" not in sim.best_gank(setup(), 3)
    finally:
        KNOBS["gank_model"] = old
