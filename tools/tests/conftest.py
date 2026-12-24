"""Shared test fixtures."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import knobs  # noqa: E402


@pytest.fixture
def old_haste():
    """The Haste formula from step (b) to step (g) (knobs.OLD_HASTE: flat_pct,
    a 40% cooldown cap, attack speed as a product). For tests that pin
    numbers recorded on it; the default is now the engine's (g review)."""
    old = {k: knobs.KNOBS.get(k) for k in knobs.OLD_HASTE}
    knobs.KNOBS.update(knobs.OLD_HASTE)
    yield knobs.KNOBS
    knobs.KNOBS.update(old)
