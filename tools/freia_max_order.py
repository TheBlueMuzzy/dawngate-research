"""Which ability Freia maxes after level 5 (Muzzy, 2026-12-21: "i don't
understand why you have freia maxing E second. her dash is so much more
important to reduce CD").

Until now the guide's levels 6-18 came from a shortcut in basko.ranks_at
(most points at level 5 first, ties by which was taken first), never tested:
QEWQQ gave Q > E > W only because E was taken before W.

Here: levels 1-5 stay QEWQQ; every max order of Q/W/E is scored with the
same judges and the same yardstick (the current Q > E > W):
  core  level 9-11 (clear + gank at 11:00, level-11 duel), site core items
  full  level 16 (clear + gank at 25:00, level-16 duel), site full build
Score = mean of the two (each = (phase + duel) / 2, as in item_builds).
Gaps under 0.04 are ties.

    python tools/freia_max_order.py   -> results/freia_max_order.json
"""
import itertools
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from compare_haste_armor import STEPS  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

CURRENT = "QEW"
TRAD = {"core": ["Adamance", "Ambition"], "full": ["Adamance", "Ambition", "Ruin", "Betrayal", "Finesse", "Rebirth"]}


def main():
    R = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))["pick"]
    G = json.load(open(os.path.join(ib.gamedata.ROOT, "site", "src", "data", "guide.json"), encoding="utf-8"))
    sim_b = G["builds_sim"]["freia"]
    base = dict(ib.tl.bases()["basko"], shaper="freia", order=R["order"], route=R["route"],
                page={"Power": 10.3}, passive=("duelist",), max_order=CURRENT)
    orders = ["".join(p) for p in itertools.permutations("QWE")]
    out = {"note": __doc__.strip(), "rows": []}
    per = {o: {} for o in orders}
    for phase_name, items, chk in (("core", sim_b["core"], KNOBS["duel_checks"][1]),
                                   ("full", sim_b["full"], KNOBS["duel_checks"][2])):
        # one yardstick for every order: refs made with the current order; the duel enemy is set so the
        # game's traditional build ends it even (as in freia_item_test). Setting it against her own
        # sustain build fails: with this much Lifedrain she ends near full Health at both test strengths,
        # so late_game.calibrate's straight-line fit breaks (first run: duel16 -0.85 for every order).
        trad = TRAD[phase_name]
        judge = ib.PhaseJudge(base, phase_name, ib.make_checks(base, chk, trad))
        setups = [dict(base, max_order=o, items=list(items), consumables=[]) for o in orders]
        jobs = [(judge.phase, judge.refs[dt], s, dt) for s in setups for dt in STEPS]
        res = pmap(ib.judge_job, jobs)
        n = len(STEPS)
        for i, o in enumerate(orders):
            ph = float(np.mean([r["score"] for r in res[i * n:(i + 1) * n]]))
            duel = ib.duel_scores(setups[i], [items], judge.checks)[0]
            per[o][phase_name] = {"phase": ph, "duel": duel, "score": (ph + duel) / 2}
    for o in orders:
        s = float(np.mean([per[o][p]["score"] for p in ("core", "full")]))
        out["rows"].append({"max_order": o, "score": s, **{p: per[o][p] for p in ("core", "full")}})
    out["rows"].sort(key=lambda r: -r["score"])
    for r in out["rows"]:
        print(f"max {' > '.join(r['max_order'])}{' (current)' if r['max_order'] == CURRENT else '':10s} "
              f"{r['score']:+.3f}  core {r['core']['score']:+.3f} (duel11 {r['core']['duel']:+.3f})  "
              f"full {r['full']['score']:+.3f} (duel16 {r['full']['duel']:+.3f})", flush=True)
    json.dump(out, open(os.path.join(ib.RESULTS, "freia_max_order.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
