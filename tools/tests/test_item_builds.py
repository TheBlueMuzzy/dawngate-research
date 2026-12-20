"""The item search after the first clear (tools/item_builds.py) and the two
small hooks it added: second_loop.run(buys=...) and a fixed duel enemy."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import item_builds as ib  # noqa: E402
import late_game as lg  # noqa: E402
import second_loop as sl  # noqa: E402

SETUP = {"page": {}, "passive": None, "items": ["Resilience"], "consumables": ["Vitality Potion"] * 3,
         "order": "QEWQQ", "shaper": "basko"}


def test_first_back_buys_exactly_what_is_asked():
    none = sl.run(dict(SETUP), None, buys=[])
    life = sl.run(dict(SETUP), None, buys=["Life"])
    shop = [x for x in none["log"] if x["what"] == "recall + shop"][0]
    assert none["items"] == ["Resilience"]
    assert life["items"] == ["Resilience", "Life"]
    # the vim on hand at the first recall does not depend on what he buys
    shop2 = [x for x in life["log"] if x["what"] == "recall + shop"][0]
    assert abs(shop["vim_left"] - shop2["vim_left"] - 380) <= 1  # Life costs 380


def test_target_item_still_shops_as_before():
    r = sl.run(dict(SETUP), "Glory")
    assert "Life" in r["items"] or "Pride" in r["items"] or "Glory" in r["items"]


def test_duel_enemy_vim_fixes_the_enemy():
    chk = {"level": 11, "game_time_s": 900, "creature_kills": 150, "enemy_vim": 5000}
    a = lg.run_duel(dict(SETUP, items=["Glory"]), chk)
    b = lg.run_duel(dict(SETUP, items=["Glory", "Rebirth"]), chk)
    assert a["enemy_hp"] == b["enemy_hp"]
    # without it the enemy grows with his items, as before
    c = lg.run_duel(dict(SETUP, items=["Glory", "Rebirth"]), {k: v for k, v in chk.items() if k != "enemy_vim"})
    assert c["enemy_hp"] != a["enemy_hp"]


def test_verdict_words():
    assert ib.verdict(["A", "B"], ["B", "A"], 1.0, 0.5)["verdict"] == "same"
    assert ib.verdict(["A", "B"], ["B", "A"], 1.0, 0.5, ordered=True)["verdict"] == "different"
    assert ib.verdict(["A"], ["B"], 0.53, 0.50)["verdict"] == "tie"
    assert ib.verdict(["A"], ["B"], 0.55, 0.50)["verdict"] == "different"


def test_total_xp_counts_finished_levels():
    need = ib.KNOBS["xp_to_next_level"]
    assert ib.total_xp(1, 50) == 50
    assert ib.total_xp(3, 10) == need[0] + need[1] + 10
    # a level up never makes the total go down
    assert ib.total_xp(8, 0) > ib.total_xp(7, need[6] - 1)


def test_inventory_diff_and_cost():
    assert ib.inventory_diff(["Resilience", "Life"], ["Resilience"]) == ["Life"]
    assert ib.inventory_diff(["Form"], ["Resilience"]) == ["Form"]
    assert ib.buy_cost(["Resilience"], ["Life"]) == 380
