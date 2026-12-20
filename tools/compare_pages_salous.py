"""
Muzzy's saved loadout pages, scored for SALOUS (the same yardstick as
tools/compare_pages_petrus.py uses for Petrus).

    python tools/compare_pages_salous.py      (several minutes, all cores)

The same 7 pages, the same steps (the page list, the level-8 mid-game
check and the order search are imported from compare_pages_petrus.py so
the two tables stay comparable):
  1. Ability order: every legal order for levels 1-5 on the empty page
     (time step 0.05), then the best 5 re-scored at three time steps;
     the best average wins. Salous's own empty-page Reference is built
     with that order.
  2. Early = balanced score (clear + walk to lane, level 3/6 ganks), the
     average of three time steps, against Salous's own empty page.
     Each page's early score at every step is printed with its spread
     (largest - smallest): a spread over 0.03 means a choice in his AI is
     flipping on a hard cut-off and needs a look.
  3. Duels: Salous's own calibration, even + tank enemy, levels 3, 8, 11, 16.
     late / mid / combined / early+mid as in the Petrus table.
  Items and route: Basko's (no Salous item search yet).
Writes results/salous_pages.json and prints the table.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import basko as bk  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
from compare_haste_armor import STEPS, score  # noqa: E402
from compare_pages_petrus import MID_CHECK, MID_LEVEL, PAGES, pick_order  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
SHAPER = "salous"
SPREAD_LIMIT = 0.03      # early-score spread across time steps worth a look


def main():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    with open(os.path.join(RESULTS, "muzzy_page_v2_and_late_game.json"), encoding="utf-8") as f:
        LG = json.load(f)
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "route": route, "shaper": SHAPER}
    out = {"shaper": SHAPER, "items_note": "Basko's builds and route (no Salous item search yet)"}

    print("ability order", flush=True)
    order, out["order_search"] = pick_order(base)
    base["order"] = order
    out["order"] = order
    out["ranks_at"] = {lv: bk.ranks_at(order, lv) for lv in (1, 2, 3, 4, 5, 6, 8, 11, 16)}
    print(f"  order {order}", flush=True)
    print(f"  re-scored at 3 steps: {out['order_search']['rescored_3_steps']}", flush=True)

    # Salous's own empty-page reference, with his order
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference(dict(base, page={}, passive=None))
    out["reference"] = {str(dt): {"time": r.time, "dealt": r.dealt, "trade": r.trade, "max_hp": r.max_hp}
                        for dt, r in refs.items()}
    KNOBS["dt"] = 0.025

    pages = list(PAGES) + [("empty page", {}, ())]
    print("early", flush=True)
    early = score([dict(base, page=t, passive=p) for _, t, p in pages], refs)

    B = dict(LG["builds"])
    B["mid"] = list(B["start"]) + [B["core"][0]]
    out["builds"] = B
    checks = [dict(c) for c in KNOBS["duel_checks"]] + [MID_CHECK]
    checks.sort(key=lambda c: c["level"])
    out["checks"] = {"even": {}, "tank": {}}
    late = {}
    print("duels", flush=True)
    for chk in checks:
        items = B[chk["build"]]
        empty = dict(base, items=items, consumables=[], page={}, passive=())
        for var, hpm in (("even", 1.0), ("tank", 2.0)):
            c = dict(chk, hp_mult=hpm)
            c["dmg_mult"] = lg.calibrate(empty, c)
            out["checks"][var][chk["level"]] = c
            res = lg.duel_all([dict(base, items=items, consumables=[], page=t, passive=p) for _, t, p in pages], c)
            em = res[-1]["mean"]["margin"]
            late[f"{var}{chk['level']}"] = [
                {"d": r["mean"]["margin"] - em, "ttk": r["mean"]["ttk"],
                 "runs": [x["margin"] for x in r["runs"]]} for r in res]
            print(f"  level {chk['level']} {var}: enemy damage x{c['dmg_mult']:.3f}, "
                  f"empty page margin {em:+.3f}", flush=True)
    KNOBS["dt"] = 0.025

    w = KNOBS["early_late_weights"]
    rows = []
    for i, (n, t, p) in enumerate(pages):
        lt = float(np.mean([late[f"{v}{lv}"][i]["d"] for v in ("even", "tank") for lv in KNOBS["duel_late_levels"]]))
        mid = float(np.mean([late[f"{v}{MID_LEVEL}"][i]["d"] for v in ("even", "tank")]))
        e = early[i]["mean"]
        runs = [r["score"] for r in early[i]["runs"]]
        rows.append({"name": n, "totals": t, "passive": list(p), "early": e["score"], "clear_s": e["clear_s"],
                     "hp_left": e["hp_left"], "dealt": e["dealt"], "lost": e["lost"],
                     "early_runs": runs, "early_spread": max(runs) - min(runs),
                     "early_runs_detail": [{m: r[m] for m in ("clear_s", "hp_left", "dealt", "lost")}
                                           for r in early[i]["runs"]],
                     "duel3": late["even3"][i]["d"], "mid8": mid, "late": lt,
                     "duel_parts": {k: v[i]["d"] for k, v in late.items()},
                     "duel_ttk": {k: v[i]["ttk"] for k, v in late.items()},
                     "combined": (w["early"] * e["score"] + w["late"] * lt) / (w["early"] + w["late"]),
                     "early_mid": (e["score"] + mid) / 2.0})
    out["rows"] = rows
    out["max_early_spread"] = max(r["early_spread"] for r in rows)
    with open(os.path.join(RESULTS, "salous_pages.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=list)

    print(f"\nSalous, order {order}. Items: Basko's builds. Sorted by combined (early + late).")
    print(f"{'page':28s} {'early':>6s} {'clear':>6s} {'hpL':>5s} {'dealt':>6s} {'lost':>5s} "
          f"{'d3':>6s} {'mid8':>6s} {'late':>6s} {'comb':>6s} {'e+mid':>6s}")
    for r in sorted(rows, key=lambda r: -r["combined"]):
        print(f"{r['name']:28s} {r['early']:6.3f} {r['clear_s']:6.0f} {r['hp_left']:5.0f} {r['dealt']:6.1f} "
              f"{r['lost']:5.1f} {r['duel3']:+6.3f} {r['mid8']:+6.3f} {r['late']:+6.3f} {r['combined']:6.3f} "
              f"{r['early_mid']:6.3f}")
    print(f"\nEarly score at each time step {STEPS} (spread = largest - smallest; "
          f"over {SPREAD_LIMIT} needs a look):")
    for r in rows:
        flag = "  <-- over" if r["early_spread"] > SPREAD_LIMIT else ""
        print(f"  {r['name']:28s} {' '.join('%.3f' % x for x in r['early_runs'])}   "
              f"spread {r['early_spread']:.3f}{flag}")
    parallel.shutdown()


if __name__ == "__main__":
    main()
