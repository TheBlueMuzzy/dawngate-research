"""
Best page for EARLY + LATE (equal weights, KNOBS early_late_weights).

    python tools/early_late_opt.py        (about 15 minutes)

1. The page solver runs as usual, but every page it scores gets
   early (balanced score) + late (duel Health left above the empty page,
   levels 11 and 16, even and tank enemy; see tools/late_game.py).
   So the marginal values the ILP uses include the late duel too.
2. The solver's best pages, plus "main top 4", the recommended page and
   4x Draining, are re-scored at three time steps (0.05 / 0.025 / 0.0125 s).
3. Draws the winner and main top 4; saves results/basko_early_late.json.
   The section "Best page for early + late" in
   results/muzzy_page_v2_and_late_game.md is written from that file
   (python tools/late_game.py --report).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import board  # noqa: E402
import draw  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
import run_all  # noqa: E402
import solver  # noqa: E402
from compare_haste_armor import STEPS, score  # noqa: E402
from knobs import KNOBS  # noqa: E402
from page_stats import page_totals, passive_of  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")


def page_from_rows(rows):
    """Rebuild a page (placements + sparks) from report rows (describe_page)."""
    prob = solver.problem()
    sparks_by_name = {s["name"]: s for s in gamedata.sparks()}
    placements, sparks = [], []
    for r in rows:
        label = {"one version": "fixed"}.get(r["version"], r["version"])
        mask = board.cover_mask([tuple(q) for q in r["outline"]])
        hits = [p for p in prob.placements if p.stone_id == r["id"] and p.key.split(":")[1] == label
                and p.mask == mask]
        assert len(hits) == 1, r
        placements.append(hits[0])
        sparks.append([sparks_by_name[s["spark"]] for s in r["sockets"]])
    return {"placements": placements, "sparks": sparks,
            "totals": page_totals(placements, sparks), "passive": passive_of(placements)}


def main_top4_page(R):
    """The recommended page with its 1-cell Power square + CDR spark swapped
    for an Armor square (green) + Power spark, same cell."""
    rows = [dict(r) for r in R["balanced"]["page"]]
    for r in rows:
        if r["id"] == "power_square":
            r["id"], r["version"] = "armor_square", "green"
            r["sockets"] = [{"socket": "green", "spark": "Green Spark of Power"}]
    return page_from_rows(rows)


def late_all(setups, checks):
    """Late part at three steps: per check, duel margin minus the empty page's."""
    parts = []
    for c in checks:
        items = c["items"]
        res = lg.duel_all([dict(s, items=items, consumables=[]) for s in setups]
                          + [dict(setups[0], items=items, consumables=[], page={}, passive=())], c)
        parts.append([[r["margin"] - e["margin"] for r, e in zip(x["runs"], res[-1]["runs"])] for x in res[:-1]])
    # per setup: list over steps of the mean over checks
    out = []
    for i in range(len(setups)):
        per_step = [float(np.mean([p[i][k] for p in parts])) for k in range(len(STEPS))]
        out.append({"mean": float(np.mean(per_step)), "runs": per_step})
    return out


def main():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    with open(os.path.join(RESULTS, "muzzy_page_v2_and_late_game.json"), encoding="utf-8") as f:
        LG = json.load(f)
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "order": R["order"]["best"], "route": route}
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference({"page": {}, "passive": None, "items": ["Hunger"],
                                 "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": route})
    # the four late duels, with the enemy damage calibrated in late_game.py
    checks = []
    for var in ("even", "tank"):
        for lv in KNOBS["duel_late_levels"]:
            c = dict(LG["checks"][var][str(lv)])
            c["items"] = LG["builds"][c["build"]]
            c["variant"] = var
            checks.append(c)

    # ---------------------------------------------------------- 1. solve on early + late
    KNOBS["dt"] = 0.05
    for c in checks:   # the empty page's duel at the solver's step
        c["empty_margin"] = lg.duel(dict(base, items=c["items"], consumables=[], page={}, passive=()), c, 0.05)["margin"]
    KNOBS["late_checks"] = checks
    KNOBS["objective"] = "early_late"
    rec_t, rec_p = R["balanced"]["totals"], tuple(R["balanced"]["passive"])
    try:
        _, _, tried, hist = solver.optimise(base, refs[0.05], log=lambda m: print(m, flush=True),
                                            start=rec_t, start_passive=rec_p)
    finally:
        KNOBS["objective"] = "early"
        KNOBS["late_checks"] = None
    top = sorted(tried.values(), key=lambda pe: -pe[1]["score"])[:10]

    # ---------------------------------------------------------- 2. confirm at three steps
    print("confirming", flush=True)
    top4 = main_top4_page(R)
    assert all(abs(top4["totals"].get(k, 0) - v) < 1e-6 for k, v in R["top_pages"][3]["totals"].items())
    cands = [(f"solver early+late #{i + 1}", pg) for i, (pg, _) in enumerate(top)]
    cands += [("main top 4", top4),
              ("recommended", {"totals": rec_t, "passive": rec_p}),
              ("4x Draining (Power)", {"totals": R["by_passive_set"]["none"]["totals"], "passive": ()})]
    setups = [dict(base, page=p["totals"], passive=tuple(p["passive"] or ())) for _, p in cands]
    early = score(setups, refs)
    late = late_all(setups, checks)
    w = KNOBS["early_late_weights"]
    rows = []
    for (n, p), e, l_ in zip(cands, early, late):
        comb_runs = [(w["early"] * er["score"] + w["late"] * lr) / (w["early"] + w["late"])
                     for er, lr in zip(e["runs"], l_["runs"])]
        rows.append({"name": n, "totals": p["totals"], "passive": list(p["passive"] or ()),
                     "early": e["mean"]["score"], "late": l_["mean"], "combined": float(np.mean(comb_runs)),
                     "combined_runs": comb_runs, "early_runs": [r["score"] for r in e["runs"]],
                     "late_runs": l_["runs"],
                     "clear_s": e["mean"]["clear_s"], "hp_left": e["mean"]["hp_left"],
                     "dealt": e["mean"]["dealt"], "lost": e["mean"]["lost"],
                     "rows": run_all.describe_page(p) if "placements" in p else None})
    order = sorted(range(len(rows)), key=lambda i: -rows[i]["combined"])
    rows = [rows[i] for i in order]
    pages = {n: p for n, p in cands}
    win = next(r for r in rows if r["rows"] is not None)    # best page we can draw
    out = {"weights": w, "rows": rows, "winner": win["name"],
           "solver_history": [{"score": h["score"], "passive": list(h["passive"]), "totals": h["totals"]}
                              for h in hist],
           "pages_checked": len(tried)}

    # ---------------------------------------------------------- 3. pictures
    for name, fn in ((win["name"], "basko_page_early_late.png"), ("main top 4", "basko_page_main_top4.png")):
        pg = pages[name]
        r = next(x for x in rows if x["name"] == name)
        lines = run_all.page_lines(pg, None)
        lines.append(f"Clear + walk to lane {r['clear_s']:.0f} s, Health left {r['hp_left']:.0f}")
        lines.append(f"Gank: deals {r['dealt']:.0f}%, loses {r['lost']:.0f}% of his own")
        lines.append(f"Early {r['early']:.3f}, late {r['late']:+.3f}, early + late {r['combined']:.3f}")
        lines.append("(averages of 3 time steps)")
        title = "Basko Hunter - best page for early + late" if fn.endswith("early_late.png") \
            else "Basko Hunter - main top 4 (recommended, one cell changed)"
        draw.draw_page(pg, title, os.path.join(RESULTS, fn), lines)
    with open(os.path.join(RESULTS, "basko_early_late.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=list)
    parallel.shutdown()
    print("done", flush=True)


if __name__ == "__main__":
    main()
