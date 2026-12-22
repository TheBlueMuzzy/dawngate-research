"""Engine-wide and Petrus rules from the game's own files (2026-12-22,
.scratch/dg_scripts/audit_kits.md)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import basko as bk  # noqa: E402
import sim  # noqa: E402

PETRUS = {"page": {}, "passive": None, "items": [], "consumables": [],
          "order": "EQWQQ", "shaper": "petrus"}


def test_levels_10_and_20_give_no_ability_rank():
    r9, r10 = bk.ranks_at("QWEQQ", 9), bk.ranks_at("QWEQQ", 10)
    assert r9 == r10
    r19, r20 = bk.ranks_at("QWEQQ", 19), bk.ranks_at("QWEQQ", 20)
    assert r19 == r20
    assert sum(bk.ranks_at("QWEQQ", 11).values()) == sum(r10.values()) + 1   # R at 11


def test_fastest_basic_attack_is_0_4_s():
    st = bk.compute_stats(18, {}, {"flat": {"Haste": 400}, "fx": {}, "names": []}, {})
    assert st.attack_interval == 0.4


def test_move_speed_soft_caps_join_up():
    assert bk.soft_cap_move(400) == 400
    assert abs(bk.soft_cap_move(510) - (2.42 + 0.8 * 15) * 34) < 1e-9
    assert abs(bk.soft_cap_move(600) - (6.92 + 0.5 * 600 / 34) * 34) < 1e-9
    assert abs(bk.soft_cap_move(510.0001) - bk.soft_cap_move(509.9999)) < 0.01
    assert abs(bk.soft_cap_move(200) - (3.24 + 0.5 * 200 / 34) * 34) < 1e-9


def test_petrus_e_holds_q_w_r_for_half_a_second():
    eng = sim.make_engine(PETRUS, level=6)
    eng.enemies = [sim.Enemy("Big", 1e5, 0, 0, attack=0, interval=1e9)]
    eng._last_max_hp = eng.stats().max_hp
    eng.ready["Q"] = eng.t + 0.2
    eng.ready["W"] = eng.t + 3.0
    eng.cast_E(eng.stats())
    assert eng.ready["Q"] == eng.t + 0.5
    assert eng.ready["W"] == eng.t + 3.0


def test_petrus_wind_ups():
    eng = sim.make_engine(PETRUS, level=6)
    tgt = sim.Enemy("Big", 1e5, 0, 0, attack=0, interval=1e9)
    eng.enemies = [tgt]
    eng.cast_Q(tgt, eng.stats())
    assert abs(eng.cast_lock - (eng.t + 0.2)) < 1e-9
    eng.cast_W(eng.stats())
    assert abs(eng.cast_lock - (eng.t + 0.4)) < 1e-9
