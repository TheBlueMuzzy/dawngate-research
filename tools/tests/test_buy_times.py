"""Stacking items count from their buy time (2026-12-21, Muzzy: Prosperity and
Strife "take a while to charge up, so the earlier the better"). Before this,
Prosperity was fully stacked from 10:00 and Strife counted every kill."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import items as itm  # noqa: E402
import sim  # noqa: E402

SETUP = {"page": {}, "passive": None, "items": ["Resilience"], "consumables": [],
         "order": "QEWQQ", "shaper": "basko"}


def test_prosperity_stacks_from_its_buy():
    old = itm.profile(["Prosperity"], game_time_s=1500)["flat"]["Health"]
    late = itm.profile(["Prosperity"], game_time_s=1500, bought_at={"Prosperity": 1200})["flat"]["Health"]
    assert old - late == 25 * 5            # 10 stacks vs 5 stacks
    none = itm.profile(["Prosperity"], game_time_s=1500, bought_at={"Prosperity": 1490})["flat"]["Health"]
    assert old - none == 25 * 10


def test_strife_counts_kills_since_its_buy_and_keeps_mights():
    s = dict(SETUP, items=["Strife"], soul_kills0=20, soul_master_kills0=100)
    eng = sim.make_engine(s, level=10)
    eng.kills = 100                        # just bought: Might's 30 stacks carried, no Soul Master yet
    assert eng.temp()["hp_flat_perm"] == 4 * 30
    eng.kills = 110
    assert abs(eng.temp()["hp_flat_perm"] - (120 + 3 * (10 - 0.0025 * 10 * 9))) < 1e-9


def test_without_buy_times_nothing_changes():
    eng = sim.make_engine(dict(SETUP, items=["Strife"]), level=10)
    eng.kills = 40
    assert abs(eng.temp()["hp_flat_perm"] - 3 * (40 - 0.0025 * 40 * 39)) < 1e-9


def test_lockdown_slows_the_attacker_after_5_physical_hits():
    """Adamance Lockdown (2026-12-21): 5 physical hits from shapers within 4 s
    of each other -> nearby enemies -40% attack speed for 3 s."""
    eng = sim.make_engine(dict(SETUP, items=["Adamance"]), level=10)
    e = sim.Enemy("x", 5000, 0, 0, attack=50, interval=1.0, is_shaper=True)
    eng.enemies = [e]
    st = eng.stats()
    for i in range(4):
        eng.t = float(i)
        eng.take_hit(e, st)
    assert e.stacks("lockdown", eng.t) == 0
    eng.t = 4.0
    eng.take_hit(e, st)
    assert e.stacks("lockdown", 4.5) == 1 and e.stacks("lockdown", 7.5) == 0
