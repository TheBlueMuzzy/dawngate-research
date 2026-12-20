"""
Each shaper's own camp route and ability order (levels 1-5).

    python tools/route_order.py

Setup: Muzzy's three built pages (Warden, Ravager, Adventurer, 2026-12-19),
the game's suggested start (Resilience + 3 potions), Vanquish on big camps.
Scores are the early score (clear + walk to lane + level 3/6 ganks) against
the shaper's own empty page on the CURRENT route and order, so every
route/order is measured with the same yardstick.

1. Order: every legal order on the current route, time step 0.05, averaged
   over the three pages; keep the top TOP_ORDERS (+ the current one).
2. Route: every first camp (then the shortest walk through the rest), the
   same 10 routes the Basko pipeline tried, crossed with those orders.
   Each pair is scored at the three time steps (STEPS) on all three pages.
3. Winner = best average. Gaps under 0.04 are ties (known step noise); when
   the current pair is within 0.04 of the best, it is kept (no change for a
   tie).
Writes results/route_order.json.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import evaluate as ev  # noqa: E402
import parallel  # noqa: E402
import sim  # noqa: E402
import three_loadouts as tl  # noqa: E402
from compare_haste_armor import STEPS, score  # noqa: E402
from knobs import KNOBS  # noqa: E402
import basko as bk  # noqa: E402

TOP_ORDERS = 5
TIE = 0.04
PAGES = [(n, t, (p,)) for p, (n, t) in tl.HIS.items()]
PAGES[2] = ("his built Adventurer page (Power sparks)", {"Armor": 2.0, "Lifedrain_pct": 4.0, "Power": 7.2},
            ("adventurer",))


def routes():
    out = []
    for c in sim.side_camps():
        r = sim.route_starting_at(c["place"])
        out.append([x["place"] for x in r[0]])
    return out


def main():
    B = tl.bases()
    out = {"pages": PAGES}
    for sh, base in B.items():
        print(f"{sh}: references", flush=True)
        R = tl.make_refs(base)
        cur = (base["order"], tuple(base["route"]))

        # 1. orders on the current route, one step
        KNOBS["dt"] = 0.05
        orders = bk.legal_orders()
        jobs = [(dict(base, page=t, passive=p, order=o), R[0.05], None) for o in orders for _, t, p in PAGES]
        from parallel import pmap
        evs = pmap(ev.evaluate, jobs)
        n = len(PAGES)
        o_score = {o: float(np.mean([evs[i * n + k]["score"] for k in range(n)])) for i, o in enumerate(orders)}
        top = sorted(o_score, key=lambda o: -o_score[o])[:TOP_ORDERS]
        if base["order"] not in top:
            top.append(base["order"])
        print(f"  orders tried {len(orders)}; top {[(o, round(o_score[o], 3)) for o in top]}", flush=True)

        # 2. routes x top orders, three steps, three pages
        pairs = [(o, tuple(r)) for o in top for r in routes()]
        if cur not in pairs:
            pairs.append(cur)
        setups = [dict(base, page=t, passive=p, order=o, route=list(r)) for o, r in pairs for _, t, p in PAGES]
        res = score(setups, R)
        rows = []
        for i, (o, r) in enumerate(pairs):
            rs = res[i * n:(i + 1) * n]
            rows.append({"order": o, "route": list(r), "first_camp": r[0],
                         "score": float(np.mean([x["mean"]["score"] for x in rs])),
                         "clear_s": float(np.mean([x["mean"]["clear_s"] for x in rs])),
                         "hp_left": float(np.mean([x["mean"]["hp_left"] for x in rs])),
                         "per_page": [round(x["mean"]["score"], 4) for x in rs]})
        rows.sort(key=lambda x: -x["score"])
        cur_row = next(x for x in rows if x["order"] == cur[0] and tuple(x["route"]) == cur[1])
        best = rows[0]
        keep = best["score"] - cur_row["score"] < TIE
        out[sh] = {"current": cur_row, "best": best, "keep_current": keep, "rows": rows,
                   "order_first_pass": {o: round(s, 4) for o, s in sorted(o_score.items(), key=lambda x: -x[1])[:15]}}
        print(f"  current {cur[0]} from {cur[1][0]}: {cur_row['score']:.3f} (clear {cur_row['clear_s']:.0f}s, "
              f"hp {cur_row['hp_left']:.0f})", flush=True)
        for x in rows[:8]:
            print(f"   {x['order']} from {x['first_camp']:15s} {x['score']:.3f} clear {x['clear_s']:.0f}s "
                  f"hp {x['hp_left']:.0f} pages {x['per_page']}", flush=True)
        print(f"  -> {'keep current (tie)' if keep else 'CHANGE to ' + best['order'] + ' from ' + best['first_camp']}",
              flush=True)
        with open(os.path.join(tl.RESULTS, "route_order.json"), "w", encoding="utf-8", newline="") as f:
            json.dump(out, f, indent=1, default=list)
    parallel.shutdown()


if __name__ == "__main__":
    main()
