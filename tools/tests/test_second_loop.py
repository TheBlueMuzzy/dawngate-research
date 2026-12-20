"""The second loop after the first clear and gank."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import second_loop as sl  # noqa: E402


def test_shop_buys_components_first():
    owned, left = sl.shop(["Resilience"], "Glory", 1000)
    assert owned == ["Resilience", "Life"] and abs(left - 620) < 1e-9
    owned, left = sl.shop(["Resilience", "Life"], "Glory", 1120)
    assert owned == ["Resilience", "Pride"] and abs(left) < 1e-9


def test_shop_uses_resilience_for_form():
    owned, left = sl.shop(["Resilience"], "Adamance", 1200)
    assert owned == ["Form"] and abs(left - 80) < 1e-9
