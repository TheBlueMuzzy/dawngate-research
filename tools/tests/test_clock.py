"""The clock switch (knobs.human_clock, env DG_CLOCK=human): off = the old numbers, on = real matches."""
import json
import os

import numpy as np
import pytest

import fluidity_check as fc
import items as itm
import knobs
import search2 as s2
from knobs import KNOBS

BUILD = ["Strife", "Decay", "Faith", "Hope", "Vengeance", "Equilibrium"]
CURVES = {"vim": [(0.0, 0.0), (300.0, 1550.0), (600.0, 3600.0), (1500.0, 17100.0)],
          "level": [(0.0, 1.0), (1500.0, 16.0)], "kills": [(0.0, 0.0), (1500.0, 250.0)], "fb_t": 300.0}


@pytest.fixture
def human():
    new = knobs.human_clock()
    old = {k: KNOBS[k] for k in new}
    KNOBS.update(new)
    yield KNOBS
    KNOBS.update(old)


def test_off_by_default_and_the_old_weights():
    assert KNOBS["sim2_match_minutes"] is None and KNOBS["sim2_vim_after_10"] == [[1500, 17100]]
    t = [500.0, 700.0, 700.5, 1200.0, 1500.0, 1790.0]
    assert list(s2.hold_weights(t)) == [200.0, 1.0, 499.5, 300.0, 290.0, 60.0]     # at least 1 s, the last one at least 60 s


def test_weights_are_the_seconds_really_played(human):
    KNOBS["sim2_match_minutes"] = [10, 20, 40]
    t = [300.0, 900.0, 1800.0, 3000.0]
    by_hand = [np.mean([max(0.0, min(m * 60.0, b) - min(m * 60.0, a)) for m in (10, 20, 40)]) for a, b in zip(t, t[1:] + [1e9])]
    assert list(s2.hold_weights(t)) == pytest.approx(by_hand)
    assert by_hand[-1] == 0                                                        # after the longest match: worth nothing
    assert s2.hold_weights([t, t]).tolist() == [list(s2.hold_weights(t))] * 2      # stage 1 asks for many builds at once


def test_checkpoints_and_a_sell_use_the_same_weights(human):
    cps = s2.checkpoints(BUILD, CURVES)
    assert [c["weight"] for c in cps] == list(s2.hold_weights([c["t"] for c in cps]))
    ends = np.array(KNOBS["sim2_match_minutes"]) * 60
    assert sum(c["weight"] for c in cps) == pytest.approx(np.mean(np.maximum(0, ends - cps[0]["t"])))
    tl = fc.timeline(BUILD, CURVES, 1.0, {"t": 1300.0, "out": "Faith", "in": "Rebirth"})
    assert [c["weight"] for c in tl] == list(s2.hold_weights([c["t"] for c in tl]))


def test_the_human_knobs_match_the_data(human):
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    data = json.load(open(os.path.join(root, knobs.HUMAN_CLOCK_FILE), encoding="utf-8"))
    at = {c["min"]: c for c in data["clock"]}
    assert dict(map(tuple, KNOBS["sim2_vim_after_10"]))[1500] == at[25]["vim"] - 500
    assert dict(map(tuple, KNOBS["sim2_kills_after_10"]))[1500] == at[25]["last_hits"]
    for key in ("sim2_vim_after_10", "sim2_level_after_10", "sim2_kills_after_10"):
        ys = [y for _, y in KNOBS[key]]
        assert ys == sorted(ys)
    assert [a["t"] for a in KNOBS["sim2_anchors"]] == [540, 900, 1500]
    assert all(a["other_vim"] >= 0 for a in KNOBS["sim2_anchors"]) and KNOBS["sim2_anchors"][2]["other_vim"] < 8000
    assert 0.44 <= s2.centre_mix() <= 0.50


def test_real_players_get_there_later(human):
    """Third legendary about 20:00 on the measured income (people finish theirs at a median 22:00: they also buy wards and potions)."""
    curve = [(0.0, 0.0), (600.0, 3610.0)] + [tuple(p) for p in KNOBS["sim2_vim_after_10"]]
    third = s2.inv_interp(curve, sum(itm.full_cost(n) for n in BUILD[:3]))
    assert 1080 <= third <= 1380
