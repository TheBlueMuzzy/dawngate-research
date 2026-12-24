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
    old = {k: KNOBS.get(k) for k in ("haste_model", "haste_cut_cap", "haste_cap_attacks", "fastest_attack_s",
                               "attack_speed_sum")}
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


# ------------------------------------------------------------ g review: the engine's Haste (Dawngate.exe)
def test_the_engine_haste_is_the_default():
    import knobs
    if os.environ.get("DG_HASTE") == "old":
        pytest.skip("run with DG_HASTE=old")
    assert {k: KNOBS[k] for k in knobs.ENGINE_HASTE} == knobs.ENGINE_HASTE
    assert knobs.ENGINE_HASTE == {"haste_model": "ratio", "haste_cut_cap": None, "attack_speed_sum": True}
    assert knobs.haste_name() == "engine"
    # the CooldownReductionPercent getter (0x008DAF00): 50 Haste on a 0.6 shaper = 23.1% off, not 30%
    assert 1 - bk.haste_cooldown(10.0, _stats(50)) / 10.0 == pytest.approx(0.2308, abs=1e-4)
    # no 40% cap: 200 Haste = 1 / 2.2 of the cooldown
    assert bk.haste_cooldown(10.0, _stats(200)) == pytest.approx(10.0 / 2.2)
    # CDR multiplies: (1 - CDR) / (1 + coef x Haste / 100)
    assert bk.haste_cooldown(10.0, _stats(50, cdr=0.1)) == pytest.approx(10.0 * 0.9 / 1.3)


def test_the_engine_cooldown_floor_is_one_percent(haste_knobs):
    KNOBS["haste_model"], KNOBS["haste_cut_cap"] = "ratio", None
    assert bk.haste_cooldown(10.0, _stats(1e6)) == pytest.approx(0.1)            # max(0.01, ...)


def test_engine_attack_speed_adds_level_and_haste(haste_knobs):
    KNOBS["haste_cap_attacks"], KNOBS["fastest_attack_s"] = False, 0.4
    KNOBS["attack_speed_sum"] = True
    # 0x008D8770: 1 / (1 + coef x H / 100 + level growth): one sum
    assert bk.haste_attack_interval(1.4, 0.6, 50, 0.2) == pytest.approx(1.4 / (1 + 0.3 + 0.2))
    assert bk.haste_attack_interval(1.4, 0.6, 0, 0.2) == pytest.approx(1.4 / 1.2)   # no Haste: the level alone
    KNOBS["attack_speed_sum"] = False                                           # the old product
    assert bk.haste_attack_interval(1.4, 0.6, 50, 0.2) == pytest.approx(1.4 / 1.2 / 1.3)


def test_stats_use_the_sum_and_move_speed_from_haste(haste_knobs):
    """basko.stats on a real shaper: the attack interval is the engine's sum;
    move speed gains Haste / 68 m/s (0.5 units a point) before the soft caps."""
    import sim
    KNOBS["attack_speed_sum"] = True
    st = lambda h, lv: sim.make_engine(dict(s2.shaper_setup("basko"), page={"Haste": h}), level=lv).stats()  # noqa: E731
    bs = bk.BS
    lv = 11
    g = bs["attack_speed_growth_pct_per_level"] / 100.0 * (lv - 1)
    s0, s1 = st(0, lv), st(60, lv)
    h0, h1 = s0.haste, s1.haste
    assert s1.attack_interval == pytest.approx(max(0.4, bs["base_attack_time_seconds"] / (1 + g + bs["attack_speed_per_haste_point"] * h1 / 100)))
    # AttributeTuning.moveSpeedFromHasteRating 68: Haste / 68 m/s = Haste x 34 / 68 sim units
    assert s1.move == pytest.approx(bk.soft_cap_move(bs["movement_speed"] + h1 * 34 / 68))
    assert s0.move == pytest.approx(bk.soft_cap_move(bs["movement_speed"] + h0 * 34 / 68))


def test_other_haste_is_the_old_set_on_the_engine(haste_knobs):
    import knobs
    KNOBS.update(knobs.ENGINE_HASTE)
    assert knobs.other_haste() == ("old", knobs.OLD_HASTE)
    KNOBS.update(knobs.OLD_HASTE)
    assert knobs.other_haste() == ("ratio", {"haste_model": "ratio"})               # exactly as before the review
    assert knobs.haste_name() == "old"


# ------------------------------------------------------------ playstyle layer + gap flags
def test_stacked_stat_threshold():
    # burst Petrus: Power 64% of its stat vim, 3.3x Mastery -> stacked
    assert s2.stacked_stat(["Divinity", "Destruction", "Judgement", "Rage", "Potency", "Wisdom"])[0] == "Power"
    # the armor Petrus pick spreads Health / Power / Armor -> not stacked
    assert s2.stacked_stat(["Decay", "Glory", "Faith", "Justice", "Adamance", "Defiance"]) is None


def test_haste_past_cap_both_models(haste_knobs):
    KNOBS["haste_cut_cap"] = 0.4
    KNOBS["haste_model"] = "flat_pct"
    cap, past = s2.haste_past_cap(155, 0.0, 0.6)
    assert cap == pytest.approx(66.667, abs=1e-3) and past == pytest.approx(88.333, abs=1e-3)
    assert s2.haste_past_cap(140, 0.0, 0.2) == (pytest.approx(200.0), 0.0)
    assert s2.haste_past_cap(50, 0.1, 0.6)[0] == pytest.approx(50.0)      # CDR uses up part of the cap
    KNOBS["haste_model"] = "ratio"
    cap, _ = s2.haste_past_cap(0, 0.0, 0.6)
    assert 100 / (100 + 0.6 * cap) == pytest.approx(0.6)                   # the ratio model hits 40% off there


def test_damage_sources_and_identity():
    src = s2.damage_sources({"basic:basic_attack>choose_and_act": 60.0, "item:on_hit>basic_attack": 25.0,
                             "ability:ability_hit>cast_Q2>choose_and_act": 10.0, "item:tick>step": 5.0})
    assert src["attacks"] == pytest.approx(0.85) and src["Q"] == pytest.approx(0.10)
    assert src["item_dot"] == pytest.approx(0.05) and src["on_hit_part"] == pytest.approx(25 / 85)
    text, clarity, parts = s2.identity(src, 1.0, 1.0, 0.3, {"Q": "Gouge"})
    assert text == "on-hit bruiser with sustain" and clarity == pytest.approx(0.85)
    spin = s2.damage_sources({"ability:ability_hit>spin_tick>step": 70.0, "basic:basic_attack": 30.0})
    assert s2.identity(spin, 1.3, 1.0, 0.0)[0] == "spin-to-win tank"
    q = s2.damage_sources({"ability:ability_hit>cast_Q>x": 50.0, "ability:ability_hit>cast_R>x": 50.0})
    assert s2.identity(q, 0.8, 1.5, 0.0, {"Q": "Reprimand", "R": "Maridian Education"})[0].endswith("assassin")
    flat = s2.damage_sources({"basic:a": 30.0, "ability:ability_hit>cast_Q>x": 30.0,
                              "ability:ability_hit>cast_W>x": 20.0, "item:tick>s": 20.0})
    assert s2.identity(flat, 1.0, 1.0, 0.0)[0] == "all-round bruiser"


def test_power_spikes_hand_curve():
    a = [{"t": 400, "k": 1, "score": 0.0}, {"t": 700, "k": 2, "score": 0.3}, {"t": 1000, "k": 3, "score": 0.3}]
    b = [{"t": 400, "k": 1, "score": 0.1}, {"t": 700, "k": 2, "score": 0.1}, {"t": 1000, "k": 3, "score": 0.2}]
    c = [{"t": 400, "k": 1, "score": 0.0}, {"t": 700, "k": 2, "score": 0.1}, {"t": 1000, "k": 3, "score": 0.1}]
    spikes, peak = s2.power_spikes(a, {"a": a, "b": b, "c": c})
    # field median at 700 = 0.1, so a jumps from -0.1 vs the field (at 400... median 0.0 -> 0) to +0.2
    assert spikes[0]["t"] == 700 and spikes[0]["jump"] == pytest.approx(0.2)
    assert peak["t"] == 700 and peak["vs_field"] == pytest.approx(0.2)


def test_tie_break_prefers_fewer_flags_then_clarity():
    # tie group = every build within TIE (0.04) of the best mean (Muzzy 2026-12-22); E is out (0.030)
    stats = {"A": {"top_share": 0.85, "mean": 0.075}, "B": {"top_share": 0.80, "mean": 0.074},
             "C": {"top_share": 0.80, "mean": 0.074}, "D": {"top_share": 0.40, "mean": 0.040},
             "E": {"top_share": 0.10, "mean": 0.030}}
    info = {"A": {"flags": [1], "clarity": 0.9}, "B": {"flags": [], "clarity": 0.4},
            "C": {"flags": [], "clarity": 0.6}, "D": {"flags": [], "clarity": 0.50},
            "E": {"flags": [], "clarity": 0.99}}
    pick, group = s2.tie_break(stats, info)
    # C: 0 flags, clearest; D (0.50) is not within 0.05 of C's 0.60, nor is B
    assert pick == "C" and group == ["C", "B", "D", "A"]
    assert "clearer identity" in s2.tie_reason(stats, info, group)
    info["A"]["flags"] = []
    assert s2.tie_break(stats, info)[0] == "A"          # clarity 0.9 now with 0 flags
    assert "fewer" not in s2.tie_reason(stats, info, s2.tie_break(stats, info)[1])
    # a clarity gap under the margin (0.05) does not count: top share decides
    info = {"A": {"flags": [], "clarity": 0.40}, "B": {"flags": [], "clarity": 0.43},
            "C": {"flags": [], "clarity": 0.30}, "D": {"flags": [], "clarity": 0.41},
            "E": {"flags": [], "clarity": 0.99}}
    pick, group = s2.tie_break(stats, info)
    assert pick == "A" and group == ["A", "B", "D", "C"]
    assert "top share" in s2.tie_reason(stats, info, group)


def test_weighted_top_share_and_mean():
    T = {("A",): [1.0, 0.0], ("B",): [0.0, 0.5]}
    st = s2.top_share_table(T, tie=0.04, weights=[3, 1])
    assert st[("A",)]["mean"] == pytest.approx(0.75) and st[("A",)]["top_share"] == pytest.approx(0.75)
    assert st[("B",)]["mean"] == pytest.approx(0.125) and st[("B",)]["top_share"] == pytest.approx(0.25)
    assert st[("B",)]["worst"] == 0.0


def test_damage_mix_file_drives_the_grid():
    path = os.path.join(os.path.dirname(__file__), "damage_mix_placeholder.json")
    mixes = s2.load_damage_mix(path)
    assert [m["magic"] for m in mixes] == pytest.approx([0.3, 0.5, 0.7])
    assert sum(m["weight"] for m in mixes) == pytest.approx(1.0)
    grid = s2.scenarios_grid(path)
    assert len(grid) == 27 and sum(sc["w"] for sc in grid) == pytest.approx(1.0)
    assert s2.centre_mix(path) == pytest.approx(0.5)
    with pytest.raises(FileNotFoundError):
        s2.load_damage_mix(os.path.join(os.path.dirname(__file__), "no_such_mix.json"))


def test_reach_judge_rewards_move_speed():
    """Conquest's 5% move speed (and Haste's move speed) must earn score."""
    setup = s2.shaper_setup("petrus")
    ctx = {"key": "t-reach", "level": 11, "t": 900.0, "kills": 150.0, "enemy_vim": 8000.0}
    base = dict(setup, items=[], consumables=[], kills0=150)
    fast = dict(base, page=s2.add_stats(setup.get("page") or {}, {"MoveSpeed_pct": 5.0}))
    r = s2.eval_job(fast, base, ctx, ("reach",), 0.05, 0.5)
    assert r["reach"] > 0.03


def test_item_curve_and_build_efficiency():
    vv = {"anchors": [{}, {}], "items": {
        "X": {"price": 1000, "stat_price": 800, "passive_price": 200,
              "with": {"0/0": {"duel": 1100}, "1/1": {"duel": 1300}},
              "stats_only": {"0": {"duel": 700}, "1": {"duel": 900}}},
        "Y": {"price": 1000, "stat_price": 1000, "passive_price": 0,
              "with": {"0/0": {"duel": 900}, "1/1": {"duel": 900}},
              "stats_only": {"0": {"duel": 1000}, "1": {"duel": 1000}}}}}
    cx = s2.item_curve(vv, "X", {"duel": 1})
    assert cx["passive_worth"] == pytest.approx(400) and cx["efficiency"] == pytest.approx(1.2) and cx["verdict"] == "over"
    cy = s2.item_curve(vv, "Y", {"duel": 1})
    assert cy["efficiency"] == pytest.approx(0.9) and cy["verdict"] == "on"
    assert s2.build_efficiency(vv, ["X", "Y"], {"duel": 1}) == pytest.approx(1.05)


def test_identity_family_when_no_single_source_leads():
    src = s2.damage_sources({"ability:ability_hit>spin_tick>s": 30.0, "ability:ability_hit>cast_R>x": 28.0,
                             "ability:ability_hit>cast_Q>x": 27.0, "item:ability_hit>cast_R": 9.0, "basic:a": 6.0})
    assert s2.identity(src, 0.8, 1.5, 0.0)[0] == "ability-combo assassin"
