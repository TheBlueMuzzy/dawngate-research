"""
sim2 disk cache + time budget (burst check 2026-12-22).
Run: python -m pytest tools/tests -q
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import pytest  # noqa: E402

import sim2_cache  # noqa: E402
from knobs import KNOBS  # noqa: E402

CALLS = []


def square(x):
    CALLS.append(x)
    return {"v": x * x}


def test_cache_reuses_results_across_runs(tmp_path):
    p = str(tmp_path / "c.jsonl")
    CALLS.clear()
    a = sim2_cache.Cache("t", path=p).pmap(square, [(2,), (3,)])
    assert a == [{"v": 4}, {"v": 9}] and len(CALLS) == 2
    c2 = sim2_cache.Cache("t", path=p)                 # a new run reads the file
    b = c2.pmap(square, [(3,), (4,), (2,)])
    assert b == [{"v": 9}, {"v": 16}, {"v": 4}]
    assert c2.hits == 2 and c2.misses == 1 and len(CALLS) == 3


def test_a_knob_change_is_a_new_job(tmp_path):
    p = str(tmp_path / "c.jsonl")
    sim2_cache.Cache("t", path=p).pmap(square, [(5,)])
    old = KNOBS["dt"]
    KNOBS["dt"] = old * 2
    try:
        c = sim2_cache.Cache("t", path=p)
        c.pmap(square, [(5,)])
        assert c.misses == 1
    finally:
        KNOBS["dt"] = old


def test_budget_stops_cleanly_and_keeps_what_is_done(tmp_path):
    p = str(tmp_path / "c.jsonl")
    c = sim2_cache.Cache("t", path=p, budget_s=-1.0)   # already spent
    with pytest.raises(sim2_cache.BudgetSpent):
        c.pmap(square, [(7,)])
    c.budget_s = None
    c.pmap(square, [(7,)])
    assert sim2_cache.Cache("t", path=p).pmap(square, [(7,)]) == [{"v": 49}]
