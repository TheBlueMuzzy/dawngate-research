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
