"""Step (g): the read-only coach lookups (tools/coach_lookup.py), on small
hand-made tables (so each rule is checked exactly) and once on the real
files (so the lookups and the tables' keys stay in step)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402

import coach_lookup as cl  # noqa: E402


def toy():
    item = lambda effs, pool=True: {"in_basic_pool": pool, "goals": {"x_basic": {"efficiency": sum(effs) / len(effs), "by_anchor": effs}}}
    return {
        "worth": {"shapers": {"x": {"anchors": [{"t": 540, "level": 8}, {"t": 900, "level": 11}, {"t": 1500, "level": 16}],
                                    "items": {"A": item([1.0, 0.8, 0.6]), "B": item([0.5, 1.1, 1.3]),
                                              "C": item([2.0, 2.0, 2.0], pool=False)}}}},
        "threat": {"profiles": {"K1": {"groups": ["magic", "burst"]}, "K2": {"groups": ["physical"]}},
                   "shapers": {"x": {"vs_kits": {"K1": {"items": {"A": 100.0, "B": 300.0}}, "K2": {"items": {"A": 500.0, "B": 100.0}}},
                                     "groups": {"A": {"all": 300.0}, "B": {"all": 200.0}}}}},
        "types": {"items": {"A": {"tags": ["on-hit", "aoe"]}, "B": {"tags": ["shield"]}}},
        "builds": {"goals": {"x_basic": {"basic_build": ["A", "B"], "buy_times": [500, 800], "levels": [7, 9],
                                         "winning_swaps_from_search_pick": [{"slot": 1, "new": "C", "beats_tie": True},
                                                                            {"slot": 2, "new": "A", "beats_tie": False}]}}},
    }


def test_worth_reads_his_basic_goal_by_default():
    T = toy()
    assert cl.worth("x", "A", tables=T)["efficiency"] == pytest.approx(0.8)
    T["worth"]["shapers"]["x"]["items"]["A"]["goals"]["x_burst"] = {"efficiency": 1.4, "by_anchor": [1.4, 1.4, 1.4]}
    assert cl.worth("x", "A", goal="x_burst", tables=T)["efficiency"] == 1.4      # another goal, another number
    assert cl.worth_at("x", "A", minute=12, goal="x_burst", tables=T) == pytest.approx(1.4)
    assert cl.worth("x", "Nope", tables=T) is None


def test_worth_at_a_minute_or_level_is_a_straight_line_between_anchors():
    T = toy()
    assert cl.worth_at("x", "A", minute=9, tables=T) == pytest.approx(1.0)
    assert cl.worth_at("x", "A", minute=12, tables=T) == pytest.approx(0.9)       # halfway 9:00 -> 15:00
    assert cl.worth_at("x", "A", minute=5, tables=T) == pytest.approx(1.0)        # held flat before
    assert cl.worth_at("x", "A", minute=40, tables=T) == pytest.approx(0.6)       # and after
    assert cl.worth_at("x", "B", level=11, tables=T) == pytest.approx(1.1)
    assert cl.worth_at("x", "B", level=13.5, tables=T) == pytest.approx(1.2)
    with pytest.raises(ValueError):
        cl.worth_at("x", "A", tables=T)


def test_best_value_changes_with_the_minute_and_skips_owned_and_out_of_pool():
    T = toy()
    assert [r[0] for r in cl.best_value("x", minute=9, tables=T)] == ["A", "B"]   # C is out of his pool
    assert [r[0] for r in cl.best_value("x", minute=25, tables=T)] == ["B", "A"]  # B pays later
    assert [r[0] for r in cl.best_value("x", minute=25, owned=("B",), tables=T)] == ["A"]
    assert cl.best_value("x", minute=9, pool_only=False, n=1, tables=T)[0][0] == "C"


def test_answers_depend_on_the_enemy_picks():
    T = toy()
    assert cl.answers_to("x", ["K1"], tables=T)["answers"][0]["item"] == "B"
    r = cl.answers_to("x", ["K2", "Basko"], tables=T)
    assert r["answers"][0]["item"] == "A" and r["answers"][0]["vs_average"] == pytest.approx(200.0)
    assert r["unmodelled"] == ["Basko"]
    assert [a["item"] for a in cl.answers_to("x", ["K1", "K2"], owned=("B",), tables=T)["answers"]] == ["A"]
    assert cl.enemy_groups("K1", tables=T) == ["magic", "burst"] and cl.enemy_groups("Basko", tables=T) is None


def test_tags_build_and_swaps():
    T = toy()
    assert cl.item_tags("A", tables=T) == ["on-hit", "aoe"] and cl.items_with_tag("shield", tables=T) == ["B"]
    assert cl.basic_build("x", tables=T) == [("A", 500, 7), ("B", 800, 9)]
    assert cl.next_buy("x", owned=("A",), tables=T) == ("B", 800, 9)
    assert cl.next_buy("x", owned=("A", "B"), tables=T) is None
    assert [w["new"] for w in cl.swaps_at("x", tables=T)] == ["C", "A"]
    assert [w["new"] for w in cl.swaps_at("x", beats_tie_only=True, tables=T)] == ["C"]
    assert [w["new"] for w in cl.swaps_at("x", slot=2, tables=T)] == ["A"]


SHAPERS = ("basko", "petrus", "salous", "freia", "desecrator", "viridian")


def test_the_real_tables_answer_for_all_six():
    T = cl.load_all()
    for k in ("worth", "threat", "types", "builds"):
        assert T[k].get("schema"), f"{k} table has no schema note"
    for sh in SHAPERS:
        b = cl.basic_build(sh, tables=T)
        assert len(b) == 6 and all(t > 0 for _, t, _ in b)
        assert cl.worth(sh, b[0][0], tables=T) is not None
        assert cl.worth_at(sh, b[0][0], minute=12, tables=T) is not None
        assert len(cl.best_value(sh, minute=15, tables=T)) == 5
        assert cl.answers_to(sh, ["Faris", "Renzo"], tables=T)["answers"]
    assert "on-hit" in cl.item_tags("Vengeance", tables=T)
    # Faith: worth more vs magic kits than vs the average one, less vs physical (coach_threat.md)
    assert cl.threat_value("basko", "Faith", "magic", tables=T) > 0 > cl.threat_value("basko", "Faith", "physical", tables=T)
    assert cl.threat_value("basko", "Nope", "magic", tables=T) is None
    # the worth at an anchor is that anchor's stored efficiency
    w = cl.worth("basko", "Conquest", tables=T)
    assert cl.worth_at("basko", "Conquest", minute=15, tables=T) == pytest.approx(w["by_anchor"][1])
    assert sum(w["by_anchor"]) / 3 == pytest.approx(w["efficiency"], abs=2e-3)
