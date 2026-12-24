"""
Sim 2.0 step (g) tests: item type tags, the kit + role item pools, the basic
goals, the slot swaps, the suggested-build comparison and the coach tables.
Run from the repo folder:
    python -m pytest tools/tests -q
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, TOOLS)

import pytest  # noqa: E402

import basic_builds as bb  # noqa: E402
import coach_tables as ct  # noqa: E402
import item_pools as ip  # noqa: E402
import item_types as ity  # noqa: E402
import search2 as s2  # noqa: E402
import sim2_picks as sp  # noqa: E402
from knobs import KNOBS  # noqa: E402

TYPES = ity.build()["items"]


def tags(n):
    return set(TYPES[n]["tags"])


# ------------------------------------------------------------ item type tags
def test_every_tag_rule_has_a_reason_and_words():
    for r in ity.load_rules():
        assert r["why"].strip() and r.get("words", "").strip(), r["tag"]


def test_tags_come_from_the_text_not_the_stats():
    # Supremacy is 90 Power and no passive: no tag at all
    assert tags("Supremacy") == set()
    # a passive that is just stats for him
    assert "stat-boost" in tags("Wisdom")


def test_on_hit_and_its_exceptions():
    assert {"on-hit", "aoe", "dot"} <= tags("Vengeance")
    for n in ("Ruin", "Finesse", "Fate", "Voracity", "Zeal", "Resonance", "Betrayal", "Conquest"):
        assert "on-hit" in tags(n), n
    # 'damage taken from basic attacks' is a defence, not on-hit
    assert "on-hit" not in tags("Order") and "damage-reduction" in tags("Order")
    # 'basic attacks and abilities' (Rage) is both, not on-hit
    assert "on-hit" not in tags("Rage") and "shred" in tags("Rage")


def test_anti_heal_is_not_sustain():
    for n in ("Pain", "Corruption"):
        assert "anti-heal" in tags(n) and "sustain" not in tags(n), n


def test_allies_only_vs_self():
    for n in ("Pestilence", "Empathy"):
        assert "for-allies-only" in tags(n), n
    for n in ("Devotion", "Hostility", "Grace", "Furor"):
        assert "team" in tags(n) and "for-allies-only" not in tags(n), n
    # Influence: one passive for allies (Commanding Presence), one for him (Unstoppable)
    per = TYPES["Influence"]["from"]
    assert "for-allies-only" in per["Commanding Presence"] and "for-allies-only" not in per["Unstoppable"]


def test_small_misreads_fixed():
    assert "basic-range" in tags("Insight") and "basic-range" not in tags("Impulse")   # Impulse's 'melee basic attack range' = its dash trigger
    assert "cooldown" not in tags("Corruption")                                        # Brilliance = spellbook only
    assert {"anti-magic", "shield"} <= tags("Faith")
    assert "after-cast" in tags("Justice") and "after-cast" in tags("Conquest")
    assert "mr-shred" in tags("Oppression") and "mr-shred" not in tags("Judgement")


def test_unless_cancels_a_tag_for_that_passive():
    rules = [{"tag": "x", "patterns": ["basic attack"], "unless": ["taken from"], "why": "-"}]
    assert ity.passive_tags("Your basic attack burns", rules) == {"x": "basic attack"}
    assert ity.passive_tags("damage taken from basic attacks", rules) == {}


def test_stored_item_types_are_current():
    stored = json.load(open(ity.OUT_PATH, encoding="utf-8"))
    assert stored["items"] == ity.build()["items"], "data/item_types.json is stale: run python tools/item_types.py"


# ------------------------------------------------------------ item pools
POOLS = ip.load()


def drops(rule_id, name, trait=None, shares=None, sh="basko"):
    rule = next(r for r in POOLS["rules"] if r["id"] == rule_id)
    trait = dict(POOLS["traits"][sh], **(trait or {}))
    shares = dict(POOLS["measured"][sh], **(shares or {}))
    return ip.rule_drops(rule, name, trait, shares, TYPES)


def test_every_pool_rule_has_a_reason_and_every_shaper_traits():
    for r in POOLS["rules"]:
        assert r["why"].strip(), r["id"]
    assert set(POOLS["traits"]) == set(ip.SHAPERS)
    for sh, t in POOLS["traits"].items():
        assert t["source"] and "magic_share" in t and "haste_to_attack_speed" in t, sh


def test_on_hit_items_need_basics_and_sticking():
    assert drops("on_hit_needs_basics", "Vengeance", shares={"basic": 0.25})
    assert not drops("on_hit_needs_basics", "Vengeance", shares={"basic": 0.5})
    # a shaper with no way to stick to a target gets no on-hit items
    assert drops("on_hit_needs_basics", "Vengeance", trait={"sticks": []}, shares={"basic": 0.9})
    # Conquest: one basic after each cast (a weave item), kept for an ability shaper
    assert not ip.item_test("Conquest", "basic_attack_item", TYPES)
    assert not drops("on_hit_needs_basics", "Conquest", shares={"basic": 0.1})
    # Betrayal's Will Thief works on any damage: not a basic-attack-only item
    assert not drops("on_hit_needs_basics", "Betrayal", shares={"basic": 0.1})


def test_ability_items_need_abilities():
    assert drops("ability_items_need_abilities", "Divinity", shares={"ability": 0.25})
    assert not drops("ability_items_need_abilities", "Divinity", shares={"ability": 0.5})
    # Decay also has Soul Collector (stacks on kills): not ability-only
    assert not drops("ability_items_need_abilities", "Decay", shares={"ability": 0.1})


def test_caster_items_and_the_attack_speed_exception():
    assert drops("caster_stats", "Duress", trait={"haste_to_attack_speed": 0.6})
    assert not drops("caster_stats", "Duress", trait={"haste_to_attack_speed": 1.0})
    assert not drops("caster_stats", "Fate", trait={"haste_to_attack_speed": 0.6})    # 200 Health


def test_magic_only_boosts_need_magic_damage():
    assert drops("magic_only_boost", "Oppression", trait={"magic_share": 0.17})
    assert not drops("magic_only_boost", "Oppression", trait={"magic_share": 0.75})
    assert not drops("magic_only_boost", "Valor", trait={"magic_share": 0.0})         # Last Stand is for him


def test_hunter_alone_and_melee_range():
    for n in ("Pestilence", "Empathy"):
        assert drops("hunter_alone", n), n
    assert not drops("hunter_alone", "Devotion")
    assert drops("hunter_alone_named", "Harmony")
    assert drops("melee_range", "Insight") and not drops("melee_range", "Insight", trait={"melee": False})


def test_stored_pools_are_current_and_follow_the_kits():
    for sh in ip.SHAPERS:
        pool, dropped = ip.pool_for(sh, POOLS, TYPES)
        assert POOLS["pools"][sh] == pool, f"{sh}: data/item_pools.json is stale: run python tools/item_pools.py --no-measure"
        assert set(pool) | set(dropped) == set(s2.LEGENDARY) and not set(pool) & set(dropped)
    p = POOLS["pools"]
    # Petrus's basics are under a third of his damage: no basic-attack-only items
    assert "Vengeance" not in p["petrus"] and "Ruin" not in p["petrus"] and "Conquest" in p["petrus"]
    assert "Vengeance" in p["salous"] and "Vengeance" in p["freia"]
    # Freia's Haste is attack speed: she keeps Duress; her abilities are under a third: no Divinity
    assert "Duress" in p["freia"] and "Divinity" not in p["freia"]
    # only the magic shaper keeps Oppression
    assert [sh for sh in ip.SHAPERS if "Oppression" in p[sh]] == ["desecrator"]


def test_goal_pool_reads_item_pools_and_old_goals_keep_their_lists():
    goals = s2.load_goals()
    for sh in ip.SHAPERS:
        g = goals[f"{sh}_basic"]
        assert g["pool"] == "item_pools" and s2.goal_pool(g) == POOLS["pools"][sh]
        assert g["judge"] == {"duel": 1.0, "gank": 1.0, "reach": 0.25} and "clear_hp" not in g["judge"]
        assert g["live"].get("suggested") is True
    # the old goals: their pools as written in the file (unchanged by step g)
    assert s2.goal_pool(goals["petrus_burst"])[:3] == ["Potency", "Judgement", "Destruction"]
    assert len(s2.goal_pool(goals["freia_onhit"])) == 12


# ------------------------------------------------------------ the suggested build
def test_suggested_build_is_core_offensive_first_defensive():
    assert sp.suggested_build("basko") == ["Glory", "Rebirth", "Subjugation", "Adamance", "Betrayal", "Faith"]
    full, fb, src = sp.live_build({"shaper": "viridian", "live": {"shaper": "viridian", "suggested": True}})
    assert full == ["Conquest", "Passion", "Divinity", "Rage", "Adamance", "Subjugation"] and fb is None and "suggested" in src
    # the old goals still read their live tabs, not the suggested build
    goals = s2.load_goals()
    full, fb, src = sp.live_build(goals["freia_onhit"])
    assert "freia_last_slot" in src


def test_vs_suggested_verdicts():
    res = {"pick": {"order": list("ABCDEF"), "mean": 0.10, "top_share": 0.5, "worst": 0.0},
           "live_stats": {"order": list("GHIJKL"), "mean": 0.05, "top_share": 0.2, "worst": -0.1, "legal_for_goal": False}}
    v = bb.vs_suggested(res, tie=0.04)
    assert v["verdict"] == "beats it" and v["margin"] == pytest.approx(0.05)
    res["live_stats"]["mean"] = 0.08
    assert bb.vs_suggested(res, tie=0.04)["verdict"] == "tie (within the threshold)"
    res["live_stats"]["mean"] = 0.20
    assert bb.vs_suggested(res, tie=0.04)["verdict"] == "loses to it"


# ------------------------------------------------------------ anchors from his curve
def test_tree_anchors_read_his_curve():
    curves = {"level": [(0.0, 1.0), (500.0, 7.0), (600.0, 9.0), (900.0, 11.0), (1500.0, 16.0)],
              "kills": [(0.0, 0.0), (600.0, 80.0), (900.0, 150.0), (1500.0, 250.0)]}
    anc = bb.tree_anchors(curves, [{"t": 540, "level": 8, "kills": 75, "other_vim": 0},
                                   {"t": 900, "level": 11, "kills": 150, "other_vim": 5700}])
    assert anc[0] == {"t": 540, "level": 7, "kills": 72, "other_vim": 0}
    assert anc[1] == {"t": 900, "level": 11, "kills": 150, "other_vim": 5700}


def test_anchors_set_restores_even_on_error():
    before = copy.deepcopy(KNOBS["sim2_anchors"])
    with pytest.raises(RuntimeError):
        with bb.anchors_set([{"t": 1, "level": 1, "kills": 0, "other_vim": 0}]):
            assert KNOBS["sim2_anchors"][0]["t"] == 1
            raise RuntimeError
    assert KNOBS["sim2_anchors"] == before


def test_vim_values_mix_switch(monkeypatch):
    seen = []

    class Stop(Exception):
        pass

    def fake_pmap(func, args, chunksize=1):
        seen.append({a[5] for a in args})
        raise Stop
    monkeypatch.setattr(s2, "pmap", fake_pmap)
    for mix, want in ((None, s2.centre_mix()), (0.55, 0.55)):
        with pytest.raises(Stop):
            s2.vim_values("basko", mix=mix, log=lambda m: None)
        assert seen[-1] == {want}


# ------------------------------------------------------------ slot swaps
GOAL = {"name": "t", "shaper": "basko", "required": [], "forbidden": [], "first": [],
        "pool": ["Glory", "Rebirth", "Subjugation", "Adamance", "Betrayal", "Faith", "Order", "Prosperity", "Defiance"]}


def test_swap_orders_every_slot_every_other_item_legal_only():
    pick = ("Glory", "Rebirth", "Subjugation", "Adamance", "Betrayal", "Faith")
    sw = bb.swap_orders(pick, s2.goal_pool(GOAL), GOAL)
    # 3 other items x 6 slots, minus the clash (Prosperity + Defiance share Consume III: each alone is fine)
    assert len(sw) == 18
    assert all(o[k] == new and o[:k] == pick[:k] and o[k + 1:] == pick[k + 1:] for k, old, new, o in sw)
    assert all(s2.legal(o, GOAL) for *_, o in sw)
    pick2 = ("Glory", "Rebirth", "Subjugation", "Adamance", "Betrayal", "Prosperity")
    sw2 = bb.swap_orders(pick2, s2.goal_pool(GOAL), GOAL)
    assert not any("Defiance" in o and "Prosperity" in o for *_, o in sw2)        # the Consume III clash


def _row(order, score, per):
    return {"order": list(order), "score": score,
            "per_buy": [{"k": i + 1, "t": 600 + 100 * i, "level": 8 + i, "score": s} for i, s in enumerate(per)]}


def test_swap_report_margins_and_tie():
    base = _row("ABCDEF", 0.10, [0.0, 0.1, 0.1, 0.1, 0.1, 0.1])
    swaps = [(0, "A", "X", _row("XBCDEF", 0.16, [0.05, 0.1, 0.1, 0.1, 0.1, 0.1])),     # wins, beats the tie
             (2, "C", "Y", _row("ABYDEF", 0.12, [0.0, 0.1, 0.13, 0.1, 0.1, 0.1])),     # wins, inside the tie
             (2, "C", "Z", _row("ABZDEF", 0.05, [0.0, 0.1, 0.0, 0.1, 0.1, 0.1]))]      # loses
    rep = bb.swap_report(base, swaps, tie=0.04)
    assert [x["new"] for x in rep["swaps"]] == ["X", "Y", "Z"]
    x, y, z = rep["swaps"]
    assert x["wins"] and x["beats_tie"] and x["margin"] == pytest.approx(0.06) and x["at_buy"] == pytest.approx(0.05)
    assert y["wins"] and not y["beats_tie"] and y["slot"] == 3 and y["t"] == 800 and y["at_buy"] == pytest.approx(0.03)
    assert not z["wins"]
    assert [w["new"] for w in rep["wins"]] == ["X", "Y"]
    assert [(b["slot"], b["new"]) for b in rep["best_per_slot"]] == [(1, "X"), (3, "Y")]


def test_scenario_wins_groups():
    scen = [{"label": "phys", "enemy": 0.85, "timing": 1.0, "w": 1.0}, {"label": "phys", "enemy": 1.15, "timing": 1.0, "w": 1.0},
            {"label": "magic", "enemy": 0.85, "timing": 1.0, "w": 1.0}, {"label": "magic", "enemy": 1.15, "timing": 1.0, "w": 1.0}]
    pick = [0.0, 0.0, 0.0, 0.0]
    swap = [0.10, 0.0, 0.10, -0.02]          # wins by > tie when the enemy is behind (0.85)
    r = bb.scenario_wins(pick, swap, scen, tie=0.04)
    assert r["win_share"] == pytest.approx(0.5)
    assert r["by"]["enemy=0.85"]["win_share"] == 1.0 and r["by"]["enemy=1.15"]["win_share"] == 0.0
    assert r["by"]["mix=phys"]["mean_margin"] == pytest.approx(0.05) and r["by"]["mix=magic"]["mean_margin"] == pytest.approx(0.04)


def test_take_swap_only_past_the_tie_on_the_grid():
    on_grid = [{"new": "A", "grid": {"mean_margin": 0.03}}, {"new": "B", "grid": {"mean_margin": 0.06}},
               {"new": "C", "grid": {"mean_margin": 0.05}}, {"new": "D"}]
    assert bb.take_swap(on_grid, tie=0.04)["new"] == "B"
    assert bb.take_swap(on_grid[:1], tie=0.04) is None          # wins, but inside the tie: the build stays
    assert bb.verdict(0.05, 0.04) == "beats it" and bb.verdict(-0.04, 0.04) == "tie (within the threshold)"
    assert bb.verdict(-0.041, 0.04) == "loses to it"


def test_climb_takes_winning_swaps_until_none_beats_the_tie(monkeypatch):
    """The climb on a toy scorer: an item's score is fixed; the build's score
    = the sum. It swaps in the best items one at a time and stops."""
    worth = {"A": 0.0, "B": 0.0, "C": 0.0, "D": 0.0, "E": 0.0, "F": 0.0, "X": 0.10, "Y": 0.05, "Z": 0.01}
    goal = {"name": "t", "shaper": "basko", "required": [], "forbidden": [], "first": [], "pool": list(worth), "judge": {"duel": 1.0}}
    monkeypatch.setattr(s2, "legal", lambda o, g: len(set(o)) == 6)
    monkeypatch.setattr(s2, "goal_pool", lambda g: list(worth))
    monkeypatch.setattr(s2, "scenarios_grid", lambda: [{"label": "m", "enemy": 1.0, "timing": 1.0, "w": 1.0, "mix": 0.4}])

    def score(o):
        return sum(worth[n] for n in o)

    def judge_builds(goal, setup, curves, orders, goal_key=None):
        return [{"order": list(o), "score": score(o),
                 "per_buy": [{"k": i + 1, "t": 600 + 60 * i, "level": 8 + i, "score": score(o)} for i in range(6)]} for o in orders]

    def judge_grid(goal, setup, curves, orders, grid_scen, key):
        return [{"order": list(o), "scores": [score(o)] * len(grid_scen)} for o in orders]
    monkeypatch.setattr(s2, "judge_builds", judge_builds)
    monkeypatch.setattr(sp, "judge_grid", judge_grid)
    out = bb.climb(goal, {}, {}, tuple("ABCDEF"), "k", suggested=list("ABCDEZ"), log=lambda m: None)
    taken = [t["new"] for t in out["final"]["swaps_taken"]]
    assert taken == ["X", "Y"]                                   # Z (+0.01) is inside the tie: not taken
    assert "X" in out["final"]["order"] and "Y" in out["final"]["order"] and "Z" not in out["final"]["order"]
    assert out["final"]["mean"] == pytest.approx(0.15)
    assert out["final_vs_suggested"]["margin"] == pytest.approx(0.14) and out["final_vs_suggested"]["verdict"] == "beats it"
    assert len(out["steps"]) == 3 and "taken" not in out["steps"][-1]


# ------------------------------------------------------------ coach tables
def test_profile_from_book():
    book = [(10.0, "physical", 100.0), (11.0, "magic", 100.0), (12.9, "magic", 100.0), (14.0, "physical", 100.0)]
    cc = [(10.0, "stun", 0.75), (11.0, "slow", 2.0), (12.0, "root", 1.0), (13.0, "knock-up", 0.5)]
    p = ct.profile_from_book(book, cc, 10.0)
    assert p["magic_share"] == 0.5 and p["burst_share"] == 0.75 and p["hard_cc_s"] == 2.25 and p["slow_s"] == 2.0


def test_classify_thresholds():
    cuts = (0.5, 0.65)
    assert ct.classify({"magic_share": 0.8, "burst_share": 0.7, "hard_cc_s": 0.0}, cuts) == ["magic", "burst"]
    assert ct.classify({"magic_share": 0.1, "burst_share": 0.4, "hard_cc_s": 2.0}, cuts) == ["physical", "sustained", "cc_heavy"]
    assert ct.classify({"magic_share": 0.5, "burst_share": 0.6, "hard_cc_s": 1.0}, cuts) == []


def test_burst_cuts_split_in_thirds():
    lo, hi = ct.burst_cuts([0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
    assert lo == pytest.approx(0.5) and hi == pytest.approx(0.7)


def test_group_values_relative_to_all_kits():
    vs = {"A": {"items": {"X": 100.0}}, "B": {"items": {"X": 300.0}}, "C": {"items": {"X": None}}}
    prof = {"A": {"groups": ["magic"]}, "B": {"groups": ["physical", "burst"]}, "C": {"groups": ["magic"]}}
    g = ct.group_values(vs, prof, ["X"])["X"]
    assert g["all"] == 200.0 and g["n_kits"] == 2
    assert g["groups"]["magic"] == {"vs_all": -100.0, "n": 1, "n_extrapolated": 0, "extrapolated": False}
    assert g["groups"]["physical"]["vs_all"] == 100.0
    assert g["groups"]["sustained"] is None


def test_ladder_reader_flat_ladder_says_nothing():
    lad = KNOBS["sim2_bundle_ladder"]
    f = ct.ladder_reader(lad, [0.5] * len(lad))
    assert f(0.6) is None
    g = ct.ladder_reader(lad, [x / 10000.0 for x in lad])
    assert g(0.3) == pytest.approx(3000.0)


def test_worth_rows_per_goal_never_one_number():
    vv = {"anchors": [{"t": 540}], "items": {"X": {"price": 3000, "stat_price": 1500, "passive_price": 1500,
                                                    "with": {"0/0": {"duel": 3000.0, "gank": 1500.0, "kill": None, "clear_hp": 0.0, "reach": 1500.0}},
                                                    "stats_only": {"0": {"duel": 1500.0, "gank": 1500.0, "kill": None, "clear_hp": 0.0, "reach": 1500.0}}}}}
    goals = {"a": {"judge": {"duel": 1.0}}, "b": {"judge": {"gank": 1.0}}}
    r = ct.worth_rows(vv, goals)[0]
    assert r["goals"]["a"]["efficiency"] == pytest.approx(1.0) and r["goals"]["b"]["efficiency"] == pytest.approx(0.5)
    assert r["passive_by_judge"]["duel"] == 1500.0 and r["passive_by_judge"]["kill"] is None
    ga = r["goals"]["a"]                                         # passive ratio = passive worth / passive price
    assert ga["passive_ratio"] == pytest.approx(ga["passive_worth"] / 1500, abs=1e-3) and ga["passive_ratio"] is not None


def test_worth_rows_keep_each_moment():
    """by_anchor = the efficiency at each moment, so a coach can tell 'pays now' from 'pays later'."""
    blank = {"gank": 0.0, "kill": None, "clear_hp": 0.0, "reach": 0.0}
    vv = {"anchors": [{"t": 540}, {"t": 1500}],
          "items": {"X": {"price": 3000, "stat_price": 1500, "passive_price": 1500,
                          "with": {"0/0": dict(blank, duel=1500.0), "1/1": dict(blank, duel=4500.0)},
                          "stats_only": {"0": dict(blank, duel=1500.0), "1": dict(blank, duel=1500.0)}}}}
    g = ct.worth_rows(vv, {"a": {"judge": {"duel": 1.0}}})[0]["goals"]["a"]
    assert g["by_anchor"] == [pytest.approx(0.5), pytest.approx(1.5)]   # passive worth 0 at 9:00, 3000 at 25:00
    assert g["efficiency"] == pytest.approx(1.0)


# ------------------------------------------------------------ g review 5: the breaks the tests missed
def test_mix_reads_physical_is_the_least_magic_mix(monkeypatch):
    """Missed break 1: physical-heavy and magic-heavy swapped would invert the coach's columns."""
    mixes = [{"magic": 0.5, "w": 1}, {"magic": 0.2, "w": 1}, {"magic": 0.8, "w": 1}]
    monkeypatch.setattr(s2, "load_damage_mix", lambda *a, **k: mixes)
    monkeypatch.setattr(s2, "centre_mix", lambda *a, **k: 0.5)
    r = bb.mix_reads()
    assert r == {"physical_heavy": 0.2, "centre": 0.5, "magic_heavy": 0.8}
    monkeypatch.undo()
    real = bb.mix_reads()                                   # the real damage-mix file
    assert real["physical_heavy"] < real["centre"] < real["magic_heavy"]


def test_ladder_reader_reads_the_duel_judge_only():
    """Missed break 2: the reader on another judge (gank) must not pass as the duel."""
    lad = [0, 1000, 2000, 4000]
    f = ct.ladder_reader(lad, [0.1, 0.2, 0.3, 0.5])
    assert f(0.25) == pytest.approx(1500.0) and f(0.4) == pytest.approx(3000.0)
    to_vim, _ = s2.converter(lad, {0: {k: ([0.1, 0.2, 0.3, 0.5] if k == "duel" else [0.0] * 4) for k in s2.JUDGES}})
    assert to_vim(0, "gank", 0.25) is None                  # any other judge reads nothing


def test_scenario_wins_uses_the_scenario_weights():
    """Missed break 3: the 'wins where' shares must weigh each scenario by its w."""
    scen = [{"label": "phys", "enemy": 1.0, "timing": 1.0, "w": 3.0}, {"label": "phys", "enemy": 1.0, "timing": 1.0, "w": 1.0}]
    r = bb.scenario_wins([0.0, 0.0], [0.10, 0.0], scen, tie=0.04)
    assert r["win_share"] == pytest.approx(0.75)            # equal weights would say 0.5
    assert r["by"]["mix=phys"]["win_share"] == pytest.approx(0.75)
    assert r["by"]["mix=phys"]["mean_margin"] == pytest.approx(0.075)
    assert r["mean_margin"] == pytest.approx(0.075)


# ------------------------------------------------------------ g review 2: items that grow after you buy them
def test_worth_rows_see_items_that_grow_after_you_buy_them():
    """Bought at 9:00 and read at 25:00 ("with" key "2/0") vs bought at 25:00 ("2/2"): a stacking
    passive (Strife) is worth ~0 bought late and a lot bought early. efficiency reads only i = j."""
    blank = {"gank": 0.0, "kill": None, "clear_hp": 0.0, "reach": 0.0}
    w = lambda x: dict(blank, duel=x)  # noqa: E731
    vv = {"anchors": [{"t": 540}, {"t": 900}, {"t": 1500}],
          "items": {"S": {"price": 3000, "stat_price": 1500, "passive_price": 1500,
                          "with": {"0/0": w(1500.0), "1/0": w(2500.0), "1/1": w(1500.0),
                                   "2/0": w(4500.0), "2/1": w(3500.0), "2/2": w(1500.0)},
                          "stats_only": {"0": w(1500.0), "1": w(1500.0), "2": w(1500.0)}}}}
    g = ct.worth_rows(vv, {"a": {"judge": {"duel": 1.0}}})[0]["goals"]["a"]
    assert g["efficiency"] == pytest.approx(0.5)            # every moment read as bought then: passive 0
    assert g["by_bought"][0] == [pytest.approx(0.5), pytest.approx(0.833, abs=1e-3), pytest.approx(1.5)]
    assert g["by_bought"][1][0] is None and g["by_bought"][2][:2] == [None, None]
    assert g["to_end"] == [pytest.approx(1.5), pytest.approx(1.167, abs=1e-3), pytest.approx(0.5)]
    assert g["grown_passive"] == pytest.approx(3000.0)


def test_stored_coach_worth_has_the_grown_reads():
    T = json.load(open(os.path.join(ct.RESULTS, "coach_worth.json"), encoding="utf-8"))
    for sh, d in T["shapers"].items():
        g = d["items"]["Strife"]["goals"][f"{sh}_basic"]
        assert len(g["to_end"]) == len(d["anchors"]) and g["to_end"][-1] == pytest.approx(g["by_anchor"][-1])
        assert g["to_end"][0] > g["by_anchor"][0]           # Strife grows: bought at 9:00 it pays more by 25:00


# ------------------------------------------------------------ g review 3: threat cells outside the ladder are flagged
def test_cell_flag_marks_what_isnt_measured():
    lad = [0.2, 0.4, 0.6, 0.9]
    assert ct.cell_flag(0.5, lad) is None
    assert ct.cell_flag(0.95, lad) == "above_ladder" and ct.cell_flag(0.1, lad) == "below_ladder"
    assert ct.cell_flag(1.0, lad) == "saturated"


def test_group_values_carry_the_extrapolated_flags():
    vs = {"A": {"items": {"X": 100.0}, "extrapolated": {"X": "above_ladder"}}, "B": {"items": {"X": 300.0}, "extrapolated": {}}}
    prof = {"A": {"groups": ["magic"]}, "B": {"groups": ["physical"]}}
    g = ct.group_values(vs, prof, ["X"])["X"]
    assert g["extrapolated"] and g["extrapolated_kits"] == ["A"]
    assert g["groups"]["magic"]["extrapolated"] and g["groups"]["magic"]["n_extrapolated"] == 1
    assert not g["groups"]["physical"]["extrapolated"]


def test_stored_threat_table_is_measured_on_the_stronger_enemy():
    T = json.load(open(os.path.join(ct.RESULTS, "coach_threat.json"), encoding="utf-8"))
    assert T["enemy_extra_vim"] == ct.THREAT_ENEMY_EXTRA_VIM and T["ladder_vim"] == ct.THREAT_LADDER
    for d in T["shapers"].values():
        for k in d["vs_kits"].values():
            assert len(k["ladder"]) == len(ct.THREAT_LADDER)
            assert set(k["extrapolated"]) <= set(k["items"])
            for n, f in k["extrapolated"].items():
                assert f == ct.cell_flag(k["margins"][n], k["ladder"])


# ------------------------------------------------------------ g review 7: the coach's swaps come from the final build
def test_last_round_is_from_the_final_build():
    first = {"wins": [{"slot": 2, "old": "F", "new": "S"}]}
    later = {"wins": [{"slot": 6, "old": "J", "new": "O"}]}
    taken = {"swaps": first, "pick": {"order": ["A", "F"]}, "climb": {"final": {"order": ["A", "S"]},
                                       "steps": [{"from": ["A", "F"], "report": None}, {"from": ["A", "S"], "report": later}]}}
    assert bb.last_round(taken) is later
    none = {"swaps": first, "pick": {"order": ["A", "F"]}, "climb": {"final": {"order": ["A", "F"]},
                                                                       "steps": [{"from": ["A", "F"], "report": None}]}}
    assert bb.last_round(none) is first                     # no swap taken: the first round IS from the final build
    bad = {"swaps": first, "pick": {"order": ["A", "F"]}, "climb": {"final": {"order": ["A", "X"]},
                                                                      "steps": [{"from": ["A", "F"], "report": None}]}}
    with pytest.raises(ValueError):
        bb.last_round(bad)
    seeded = {"swaps": first, "pick": {"order": ["A", "F"]}, "climb": {"final": {"order": ["P", "Q"]},
                                                                         "steps": [{"from": ["P", "Q"], "report": None}]}}
    with pytest.raises(ValueError):                          # a seed's climb must carry its own first round
        bb.last_round(seeded)


def _toy_seed_world(monkeypatch, combo_score):
    """A toy world where the set PQRSTU scores combo_score together (no single swap reaches it)."""
    worth = {n: 0.0 for n in "ABCDEFPQRSTU"}
    goal = {"name": "t", "shaper": "basko", "required": [], "forbidden": [], "first": [], "pool": list(worth), "judge": {"duel": 1.0}}
    monkeypatch.setattr(s2, "legal", lambda o, g: len(set(o)) == 6)
    monkeypatch.setattr(s2, "goal_pool", lambda g: list(worth))
    monkeypatch.setattr(s2, "scenarios_grid", lambda: [{"label": "m", "enemy": 1.0, "timing": 1.0, "w": 1.0, "mix": 0.4}])

    def score(o):
        return combo_score if set(o) == set("PQRSTU") else 0.0

    def judge_builds(goal, setup, curves, orders, goal_key=None):
        return [{"order": list(o), "score": score(o),
                 "per_buy": [{"k": i + 1, "t": 600 + 60 * i, "level": 8 + i, "score": score(o)} for i in range(6)]} for o in orders]

    def judge_grid(goal, setup, curves, orders, grid_scen, key):
        return [{"order": list(o), "scores": [score(o)] * len(grid_scen)} for o in orders]
    monkeypatch.setattr(s2, "judge_builds", judge_builds)
    monkeypatch.setattr(sp, "judge_grid", judge_grid)
    cl = bb.climb(goal, {}, {}, tuple("ABCDEF"), "k", suggested=list("ABCDEU"), log=lambda m: None)
    cl.pop("first_round")
    return goal, {"climb": cl, "curves": {}, "live": list("ABCDEU")}


def test_seed_check_takes_a_seed_that_beats_the_climb(monkeypatch):
    """g review: a known-good build the search ranked out (no single swap reaches it) replaces the climbed build."""
    goal, res = _toy_seed_world(monkeypatch, 0.5)
    rec = bb.seed_check(goal, {}, res, "k", [list("PQRSTU")], log=lambda m: None)
    assert rec["tried"][0]["margin_vs_climbed"] == pytest.approx(0.5) and rec["tried"][0]["beats_tie"]
    assert rec["taken"]["final"] == list("PQRSTU") and res["climb"]["from_seed"] == list("PQRSTU")
    assert res["climb"]["steps"][0]["report"]["swaps"][0]["old"] in "PQRSTU"   # the seed's own swaps, for last_round
    assert res["climb"]["final"]["mean"] == pytest.approx(0.5)
    assert res["climb"]["final_vs_suggested"]["margin"] == pytest.approx(0.5)


def test_seed_check_keeps_the_climb_inside_the_tie(monkeypatch):
    goal, res = _toy_seed_world(monkeypatch, 0.03)               # better, but inside the 0.04 tie
    before = res["climb"]["final"]["order"]
    rec = bb.seed_check(goal, {}, res, "k", [list("PQRSTU")], log=lambda m: None)
    assert rec["taken"] is None and not rec["tried"][0]["beats_tie"]
    assert res["climb"]["final"]["order"] == before and "from_seed" not in res["climb"]
    assert bb.seed_check(goal, {}, res, "k", [], log=lambda m: None) == {"tried": [], "taken": None, "climbed_build_is_also": None}


def test_the_stored_seeds_are_legal_builds():
    goals = s2.load_goals()
    seeds = bb.load_seeds()
    assert set(seeds) == {f"{sh}_basic" for sh in bb.SHAPERS}
    for k, ss in seeds.items():
        froms = [s["from"] for s in ss]
        assert any("suggested" in f for f in froms) and any("step g" in f for f in froms), k
        for s in ss:
            assert len(s["order"]) == 6 and s2.legal(tuple(s["order"]), goals[k]), (k, s)
    for sh, n in (("basko", 1), ("petrus", 3), ("freia", 1)):      # the live guide builds
        assert sum("live guide" in s["from"] for s in seeds[f"{sh}_basic"]) == n, sh


def test_make_legal_swaps_only_what_breaks_the_rules(monkeypatch):
    goal = {"name": "t", "shaper": "basko", "required": [], "forbidden": ["F"], "first": [], "pool": list("ABCDEFGHX")}
    monkeypatch.setattr(s2, "goal_pool", lambda g: list(g["pool"]))
    monkeypatch.setattr(s2.isr, "same_passive_clash", lambda o: "A" in o and "B" in o)   # A and B share a passive
    worth = {"G": 0.9, "H": 0.8, "X": 0.1, "C": 1.0}
    o, ch = bb.make_legal(["A", "B", "C", "Z", "F", "D"], goal, worth)
    # B clashes with A (kept, it came first), Z is out of the pool, F is forbidden; filled best-worth first
    assert o == ["A", "G", "C", "H", "X", "D"]
    assert ch == [(2, "B", "G"), (4, "Z", "H"), (5, "F", "X")]
    assert bb.make_legal(["A", "C", "D", "E", "G", "H"], goal, worth) == (["A", "C", "D", "E", "G", "H"], [])


def test_seed_check_adds_the_search_pick_and_names_each_seed(monkeypatch):
    goal, res = _toy_seed_world(monkeypatch, 0.5)
    res["pick"] = {"order": list("PQRSTU")}
    rec = bb.seed_check(goal, {}, res, "k", [{"order": list("ABCDEU"), "from": "suggested"}], log=lambda m: None)
    froms = {sd["from"] for sd in rec["tried"]}
    assert froms == {"this run's search pick", "suggested"}
    assert rec["taken"]["seed_from"] == "this run's search pick"
