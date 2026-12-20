"""Soul Collector (Might, Decay): +4 Health and +0.5 Power per kill, up to 30,
counting only kills made AFTER the item is bought (bug found 2026-12-20: the
sim gave stacks for every kill since 0:00, so Might looked free at the first back)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import second_loop as sl  # noqa: E402
import sim  # noqa: E402

SETUP = {"page": {}, "passive": None, "items": ["Resilience"], "consumables": [],
         "order": "QEWQQ", "shaper": "basko"}


def test_stacks_start_at_the_buy():
    eng = sim.make_engine(dict(SETUP), level=4)
    eng.kills = 22                       # the first clear's Farm
    sl.set_items(eng, ["Resilience", "Might"])
    assert eng.temp().get("hp_flat_perm", 0) == 0
    eng.kills = 27                       # 5 kills after buying
    assert eng.temp()["hp_flat_perm"] == 20
    assert eng.temp()["power_perm"] == 2.5


def test_upgrading_keeps_the_stacks():
    eng = sim.make_engine(dict(SETUP), level=6)
    eng.kills = 10
    sl.set_items(eng, ["Resilience", "Might"])
    eng.kills = 50
    sl.set_items(eng, ["Resilience", "Decay"])   # Might -> Decay: same passive, stacks kept
    assert eng.temp()["hp_flat_perm"] == 4 * 30


def test_owned_from_the_start_counts_every_kill():
    eng = sim.make_engine(dict(SETUP, items=["Resilience", "Might"]), level=6)
    eng.kills = 12
    assert eng.temp()["hp_flat_perm"] == 48
