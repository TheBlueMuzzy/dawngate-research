"""Sim 2.0 step (b): vim values, stage 1, the robustness grid maths, goal
filters and the enemy damage-mix knob (tools/search2.py, data/goals.json)."""
import itertools
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import items as itm  # noqa: E402
import items_search as isr  # noqa: E402
import late_game as lg  # noqa: E402
import search2 as s2  # noqa: E402
from knobs import KNOBS, enemy_damage_split  # noqa: E402

PETRUS = {"page": {}, "passive": None, "items": [], "consumables": [], "order": "EQWQQ", "shaper": "petrus"}


# ------------------------------------------------------------ vim of stats
def pure_stat_items():
    return [n for n in isr.LEGENDARY + isr.ADVANCED if not itm.item(n)["passives"]]


def test_pure_stat_items_cost_their_stats():
    """Items with no passive cost exactly their stats at the knobs' shop
    rates (Desire: Armor's rate is UNSURE, 15 of 15-21.6, so 86%)."""
    names = pure_stat_items()
    assert "Supremacy" in names and "Clarity" in names
    for n in names:
        ratio = s2.price_vim(s2.item_stats(n)) / itm.full_cost(n)
        if n == "Desire":
            assert 0.8 < ratio < 1.0
        else:
            assert ratio == pytest.approx(1.0, abs=0.01), n


def test_bundle_costs_what_it_says():
    assert s2.price_vim(s2.bundle(1000)) == pytest.approx(1000.0)
    assert s2.price_vim(s2.bundle(2850)) == pytest.approx(2850.0)


def test_pure_stat_item_has_no_passive_value():
    """The item and its stats alone play the same fight, so the passive is
    worth 0 and the item is worth exactly its stats (= its price)."""
    KNOBS["dt"] = 0.05
    ctx = {"key": "t", "level": 11, "t": 900.0, "kills": 150.0, "enemy_vim": 5000.0}
    ref = dict(PETRUS, page=s2.bundle(5000))
    with_item = s2.eval_job(dict(PETRUS, items=["Supremacy"], page=s2.bundle(2300)), ref, ctx, ("duel", "kill"), 0.05)
    stats_only = s2.eval_job(dict(PETRUS, page=s2.add_stats(s2.bundle(2300), s2.item_stats("Supremacy"))),
                             ref, ctx, ("duel", "kill"), 0.05)
    for k in ("duel", "kill"):
        assert with_item[k] == pytest.approx(stats_only[k], abs=1e-9)


def test_monotone_ladder():
    ys = s2.monotone([0.0, 0.3, 0.2, 0.5, 0.4, 0.9])
    assert all(b >= a - 1e-12 for a, b in zip(ys, ys[1:]))
    assert ys.mean() == pytest.approx(np.mean([0.0, 0.3, 0.2, 0.5, 0.4, 0.9]))


# ------------------------------------------------------------ stage 1
def fake_values(names, base=3000.0):
    """A vim_values-like table: every item worth `base` everywhere."""
    anchors = KNOBS["sim2_anchors"]
    A = len(anchors)
    cell = {k: base for k in s2.JUDGES}
    return {"anchors": anchors,
            "slope_per_vim": {str(j): {k: 1e-4 for k in s2.JUDGES} for j in range(A)},
            "items": {n: {"with": {f"{j}/{i}": dict(cell) for j in range(A) for i in range(j + 1)}} for n in names}}


CURVES = {"vim": [(0.0, 0.0), (300.0, 1500.0), (600.0, 3600.0), (1500.0, 17100.0)],
          "level": [(0.0, 1.0), (600.0, 9.0), (900.0, 11.0), (1500.0, 16.0), (1800.0, 18.0)],
          "kills": [(0.0, 0.0), (600.0, 80.0), (1500.0, 250.0)], "fb_t": 300.0}


def test_stage1_is_monotone_in_added_stats():
    pool = ["Supremacy", "Justice", "Faith", "Ambition", "Rampancy", "Rebirth", "Defiance"]
    goal = {"pool": pool, "required": [], "forbidden": [], "first": [], "judge": {"duel": 1.0, "gank": 1.0}}
    vv = fake_values(pool)
    before = dict(s2.stage1(goal, vv, CURVES, log=lambda *_: None))
    for cell in vv["items"]["Faith"]["with"].values():
        for k in cell:
            cell[k] += 500.0          # Faith gets 500 vim more stats
    after = dict(s2.stage1(goal, vv, CURVES, log=lambda *_: None))
    for o, est in before.items():
        if "Faith" in o:
            assert after[o] > est
        else:
            assert after[o] == pytest.approx(est)


def test_stage1_pair_interaction_counts_only_when_both_are_held():
    pool = ["Supremacy", "Justice", "Faith", "Ambition", "Rampancy", "Rebirth", "Defiance"]
    goal = {"pool": pool, "required": [], "forbidden": [], "first": [], "judge": {"duel": 1.0}}
    vv = fake_values(pool)
    before = dict(s2.stage1(goal, vv, CURVES, log=lambda *_: None))
    A = len(vv["anchors"])
    vv["pairs"] = {s2.pair_key("Faith", "Rampancy"): {str(j): {k: 3000.0 + 3000.0 + 800.0 for k in s2.JUDGES}
                                                      for j in range(A)}}
    after = dict(s2.stage1(goal, vv, CURVES, log=lambda *_: None))
    for o, est in before.items():
        if "Faith" in o and "Rampancy" in o:
            assert after[o] > est
        else:
            assert after[o] == pytest.approx(est)


def test_checkpoints_follow_the_vim_curve():
    order = ["Strife", "Subjugation", "Justice", "Decay", "Rampancy", "Faith"]
    on = s2.checkpoints(order, CURVES)
    late = s2.checkpoints(order, CURVES, timing=0.85)
    ts = [c["t"] for c in on]
    assert ts == sorted(ts) and len(on) == 6
    assert all(b["t"] > a["t"] for a, b in zip(on, late))           # poorer -> every buy later
    assert on[0]["cost"] == itm.full_cost("Strife")
    assert on[-1]["items"] == order


# ------------------------------------------------------------ the grid maths
def test_top_share_and_pick_on_a_hand_table():
    T = {("A",): [1.00, 0.50, 0.20, 0.90],
         ("B",): [0.98, 0.60, 0.30, 0.70],
         ("C",): [0.50, 0.59, 0.31, 0.95]}
    st = s2.top_share_table(T, tie=0.04)
    # best per scenario: 1.00, 0.60, 0.31, 0.95
    assert st[("A",)]["top_share"] == pytest.approx(1 / 4)     # only scenario 1
    assert st[("B",)]["top_share"] == pytest.approx(3 / 4)     # 1, 2, 3
    assert st[("C",)]["top_share"] == pytest.approx(3 / 4)     # 2, 3, 4
    assert st[("A",)]["worst"] == pytest.approx(0.20)
    assert st[("B",)]["mean"] == pytest.approx(np.mean([0.98, 0.60, 0.30, 0.70]))
    # B and C tie on top share -> the higher mean wins (B 0.645 > C 0.5875)
    assert s2.robust_pick(st) == ("B",)


def test_slot_confidence_on_a_hand_table():
    core = ("a", "b", "c")
    T = {core + ("x", "y", "z"): [1.0, 1.0, 1.0, 0.5],
         core + ("x", "z", "y"): [0.9, 0.9, 0.9, 0.4],
         core + ("w", "y", "z"): [0.5, 0.5, 0.5, 1.0],
         ("q", "b", "c", "x", "y", "z"): [9.0, 9.0, 9.0, 9.0]}       # other core: ignored
    scen = [{"mix": 0.3}, {"mix": 0.5}, {"mix": 0.7}, {"mix": 0.7}]
    out = s2.slot_confidence(T, scen, core, share_needed=0.7)
    assert out[4]["item"] == "x" and out[4]["share"] == pytest.approx(0.75) and out[4]["confident"]
    assert out[5]["item"] == "y" and out[5]["share"] == pytest.approx(1.0)
    out2 = s2.slot_confidence(T, scen, core, share_needed=0.8)
    assert not out2[4]["confident"]
    opts = {o["item"]: o for o in out2[4]["options"]}
    assert set(opts) == {"x", "w"}
    assert opts["w"]["wins_by"]["mix=0.7"] == "1/2"


# ------------------------------------------------------------ goals
def test_goals_file_filters():
    goals = s2.load_goals()
    assert {"petrus_armor", "petrus_scaling", "petrus_burst", "freia_onhit"} <= set(goals)
    for key, g in goals.items():
        sets = s2.legal_sets(g)
        assert sets, key
        for s in sets:
            assert not set(g.get("forbidden", [])) & set(s), key
            assert set(g.get("required", [])) <= set(s), key
            assert not isr.same_passive_clash(list(s))
        first = g.get("first", [])
        for o in itertools.islice(s2.orders_of(sets[0], g), 50):
            assert list(o[:len(first)]) == first
            assert s2.legal(o, g)


def test_goal_rules_reject_bad_builds():
    g = s2.load_goals()["petrus_burst"]
    ok = ("Potency", "Judgement", "Destruction", "Conquest", "Divinity", "Rage")
    assert s2.legal(ok, g)
    assert not s2.legal(("Potency", "Judgement", "Destruction", "Conquest", "Divinity", "Decay"), g)   # forbidden
    assert not s2.legal(("Potency", "Destruction", "Conquest", "Divinity", "Rage", "Justice"), g)     # no Judgement
    sc = s2.load_goals()["petrus_scaling"]
    assert not s2.legal(("Subjugation", "Strife", "Justice", "Decay", "Rampancy", "Faith"), sc)        # first 2 fixed
    assert s2.legal(("Strife", "Subjugation", "Justice", "Decay", "Rampancy", "Faith"), sc)


def test_stage1_obeys_the_goal():
    g = s2.load_goals()["petrus_scaling"]
    vv = fake_values(s2.goal_pool(g))
    ranked = s2.stage1(g, vv, CURVES, log=lambda *_: None)
    assert ranked
    for o, _ in ranked:
        assert s2.legal(o, g)


# ------------------------------------------------------------ the damage-mix knob
def test_magic_share_knob_sets_the_split():
    old = dict(KNOBS)
    try:
        KNOBS["enemy_magic_share"] = None
        assert enemy_damage_split() == (1.0, KNOBS["enemy_ability_dps_ratio"])
        KNOBS["enemy_ability_dps_ratio"] = 1.0
        totals = set()
        for share in (0.3, 0.5, 0.7):
            KNOBS["enemy_magic_share"] = share
            phys, magic = enemy_damage_split()
            assert magic / (phys + magic) == pytest.approx(share)     # magic part of all damage
            totals.add(round(phys + magic, 9))
        assert totals == {2.0}                                       # same total, only the split moves
        KNOBS["enemy_magic_share"] = 0.5
        assert enemy_damage_split() == (1.0, 1.0)                    # 50/50 = the enemy as before
    finally:
        KNOBS.clear()
        KNOBS.update(old)


def test_magic_share_really_shifts_the_duel():
    """More magic in the enemy's damage -> Magic Resist helps more, Armor less."""
    old = dict(KNOBS)
    try:
        KNOBS["dt"] = 0.05
        chk = {"level": 11, "game_time_s": 900, "creature_kills": 150, "enemy_vim": 8000, "dmg_mult": 1.5}
        base = dict(PETRUS, items=["Justice"])
        gain = {}
        for share in (0.3, 0.7):
            KNOBS["enemy_magic_share"] = share
            m0 = lg.run_duel(base, chk)["margin"]
            mr = lg.run_duel(dict(base, page={"MagicResist": 60}), chk)["margin"] - m0
            ar = lg.run_duel(dict(base, page={"Armor": 60}), chk)["margin"] - m0
            gain[share] = (mr, ar)
        assert gain[0.7][0] > gain[0.3][0]      # MR worth more vs magic
        assert gain[0.7][1] < gain[0.3][1]      # Armor worth less
    finally:
        KNOBS.clear()
        KNOBS.update(old)


# ------------------------------------------------------------ the Haste model (one helper)
import basko as bk  # noqa: E402
import freia as fr  # noqa: E402


def _stats(haste, cdr=0.0, coef=0.6):
    s = bk.Stats()
    s.haste, s.cdr, s.cdr_coef = haste, cdr, coef
    return s


@pytest.fixture
def haste_knobs():
    old = {k: KNOBS.get(k) for k in ("haste_model", "haste_cut_cap", "haste_cap_attacks", "fastest_attack_s")}
    yield KNOBS
    KNOBS.update(old)


def test_haste_flat_pct(haste_knobs):
    KNOBS["haste_model"], KNOBS["haste_cut_cap"] = "flat_pct", None
    assert bk.haste_cooldown(10.0, _stats(50)) == pytest.approx(7.0)          # 50 Haste x 0.6 = 30% off
    assert bk.haste_cooldown(10.0, _stats(50, coef=0.2)) == pytest.approx(9.0)  # Freia's 0.2
    assert bk.haste_cooldown(10.0, _stats(20, cdr=0.1)) == pytest.approx(7.8)   # CDR adds to the same total


def test_haste_ratio(haste_knobs):
    KNOBS["haste_model"], KNOBS["haste_cut_cap"] = "ratio", None
    assert bk.haste_cooldown(10.0, _stats(50)) == pytest.approx(10.0 * 100 / 130)
    assert bk.haste_cooldown(10.0, _stats(50, cdr=0.1)) == pytest.approx(10.0 * 100 / 130 * 0.9)


def test_haste_cap_in_both_models(haste_knobs):
    KNOBS["haste_cut_cap"] = 0.4
    KNOBS["haste_model"] = "flat_pct"
    assert bk.haste_cooldown(10.0, _stats(66)) == pytest.approx(10.0 * (1 - 0.396))   # just under the cap
    assert bk.haste_cooldown(10.0, _stats(100)) == pytest.approx(6.0)                 # capped at 40% off
    assert bk.haste_cooldown(10.0, _stats(30, cdr=0.5)) == pytest.approx(6.0)         # CDR counts toward it
    KNOBS["haste_model"] = "ratio"
    assert bk.haste_cooldown(10.0, _stats(500)) == pytest.approx(6.0)
    assert bk.haste_cooldown(10.0, _stats(50)) == pytest.approx(10.0 * 100 / 130)     # under the cap: unchanged


def test_freia_uses_the_same_helper(haste_knobs):
    KNOBS["haste_model"], KNOBS["haste_cut_cap"] = "flat_pct", 0.4
    s = _stats(100, coef=fr.CD_RATIO)
    assert fr.ability_cooldown(10.0, s) == bk.haste_cooldown(10.0, s) == pytest.approx(8.0)


def test_attack_interval_ratio_shape_and_floor(haste_knobs):
    KNOBS["haste_cap_attacks"], KNOBS["fastest_attack_s"] = False, 0.4
    assert bk.haste_attack_interval(1.4, 0.6, 50) == pytest.approx(1.4 / 1.3)
    assert bk.haste_attack_interval(1.0, 0.6, 1000) == 0.4                         # the 0.4 s floor
    KNOBS["haste_cap_attacks"], KNOBS["haste_cut_cap"] = True, 0.4
    assert bk.haste_attack_interval(1.4, 0.6, 200) == pytest.approx(1.4 * 0.6)
