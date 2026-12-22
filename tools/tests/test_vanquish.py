"""Vanquish (smite) in the jungle clear."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402

SETUP = {"page": {}, "passive": None, "items": ["Resilience"], "consumables": ["Vitality Potion"] * 3,
         "order": "QEWQQ", "shaper": "basko"}


def clear(on):
    old = KNOBS["vanquish"]
    KNOBS["vanquish"] = on
    try:
        return sim.run_clear(dict(SETUP), recall=False)
    finally:
        KNOBS["vanquish"] = old


def test_vanquish_used_and_faster():
    on, off = clear(True), clear(False)
    assert on["dealt_by"].get("spell", 0) > 0
    assert "spell" not in off["dealt_by"]
    assert on["clear_time"] < off["clear_time"]


def test_vanquish_cooldown():
    eng = sim.make_engine(dict(SETUP))
    camp = sim.camps_for(dict(SETUP))[0]["camp"]["creatures"][0]
    e1 = [sim.make_creature(camp["creature_id"], 0.0)]
    first = eng.vanquish(e1)
    # 330 at level 1, +10% Hunter bonus vs creatures = 363 (the game's log, match 4)
    assert abs(first - min(e1[0].max_hp, 363.0)) < 1e-6 or not e1[0].alive
    e2 = [sim.make_creature(camp["creature_id"], 0.0)]
    eng.t = 74.0
    assert eng.vanquish(e2) == 0.0
    eng.t = 75.0
    assert eng.vanquish(e2) > 0.0


def test_vanquish_only_on_listed_camp_types():
    camp = sim.camps_for(dict(SETUP))[0]["camp"]["creatures"][0]
    eng = sim.make_engine(dict(SETUP))
    assert eng.vanquish([sim.make_creature(camp["creature_id"], 0.0)], "minor") == 0.0
    assert eng.vanquish([sim.make_creature(camp["creature_id"], 0.0)], "buff") > 0.0
