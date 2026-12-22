"""The sim's Petrus first clear against Muzzy's real match 4 (2026-12-21, E first,
Ravager page): camp fight times 17.4 11.2 11.5 9.2 10.2 9.2 8.3 10.1 10.7 7.9 s,
105.7 s in all. Keeps the sim within reach of the real clear."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sim  # noqa: E402
import three_loadouts as tl  # noqa: E402

REAL = [17.4, 11.2, 11.5, 9.2, 10.2, 9.2, 8.3, 10.1, 10.7, 7.9]


def test_petrus_clear_close_to_match_4():
    ro = json.load(open(os.path.join(sim.gamedata.ROOT, "results", "route_order.json"), encoding="utf-8"))
    setup = dict(tl.bases()["petrus"], page=tl.HIS["ravager"][1], passive=("ravager",), order="EQWQQ",
                 route=ro["petrus"]["current"]["route"])
    r = sim.run_clear(setup)
    f = [x["end"] - x["start"] for x in r["log"][:10]]   # the 10 route camps (row 11 = his pigs)
    assert abs(sum(f) - sum(REAL)) < 6.0          # whole clear within 6 s
    assert abs(f[0] - REAL[0]) < 2.0              # the first camp within 2 s
