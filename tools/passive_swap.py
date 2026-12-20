"""
Page 4's stats (Armor 11.3, Lifedrain 4, Power 2.4) with each passive
stone swapped in, for all three shapers. Early score only, 3-step average.

    python tools/passive_swap.py

Prints the OLD score (classic gank: fixed 5 s window, no walk, no tower)
next to the NEW one (approach gank: walk to the brush, chance of being
seen, chase to the tower, escape, tempo), plus what the new gank is made
of. Writes results/passive_swap.json.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import parallel  # noqa: E402
from compare_haste_armor import STEPS, score  # noqa: E402
from knobs import KNOBS  # noqa: E402

P4 = {"Armor": 11.3, "Lifedrain_pct": 4.0, "Power": 2.4}
PAS = [(), ("warden",), ("outrider",), ("adventurer",), ("ravager",), ("hoplite",), ("brawler",),
       ("rogue",), ("scavenger",), ("berserker",), ("reaper",), ("duelist",)]


def run_model(model, sh, base, R):
    """Score every passive with one gank model. The reference (empty page)
    is re-made with the same model, so both scores share a yardstick."""
    KNOBS["gank_model"] = model
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        # Basko's reference is the pipeline's fixed one; the others use their own start.
        refs[dt] = ev.Reference(dict(base) if sh != "basko" else
                                {"page": {}, "passive": None, "items": ["Hunger"],
                                 "consumables": ["Vitality Potion"], "order": "QEWQQ",
                                 "route": R["route"]["camps"]})
    return score([dict(base, page=P4, passive=p) for p in PAS], refs)


def g_mean(r, key):
    """A gank number averaged over the 3 time steps."""
    return float(np.mean([x["gank"].get(key, float("nan")) for x in r["runs"]]))


def main():
    with open(os.path.join(gamedata.ROOT, "results", "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    st = R["start_chosen"]
    out = {}
    for sh, order in (("basko", R["order"]["best"]), ("petrus", "EQWQQ"), ("salous", "WQWEW")):
        base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
                "order": order, "route": R["route"]["camps"], "shaper": sh}
        old = run_model("classic", sh, base, R)
        new = run_model("approach", sh, base, R)
        KNOBS["gank_model"] = "approach"
        rows = []
        for p, o, n in zip(PAS, old, new):
            rows.append({
                "passive": "+".join(p) or "none",
                "old": o["mean"]["score"], "new": n["mean"]["score"],
                "new_runs": [x["score"] for x in n["runs"]],
                "clear_s": n["mean"]["clear_s"], "hp_left": n["mean"]["hp_left"],
                "old_gank_part": float(np.mean([x["gank_part"] for x in o["runs"]])),
                "new_gank_part": float(np.mean([x["gank_part"] for x in n["runs"]])),
                "dealt": n["mean"]["dealt"], "lost": n["mean"]["lost"],
                "approach_s": g_mean(n, "approach_s"), "p_seen": g_mean(n, "p_seen"),
                "chase_lost": 100 * g_mean(n, "chase_lost_pct"),
                "escape_lost": 100 * g_mean(n, "escape_lost_pct"),
                "escape_s": g_mean(n, "escape_s"), "cycle_s": g_mean(n, "cycle_s"),
                "ev": g_mean(n, "ev")})
        rows.sort(key=lambda r: -r["new"])
        old_rank = {r["passive"]: i + 1 for i, r in enumerate(sorted(rows, key=lambda r: -r["old"]))}
        out[sh] = rows
        print(sh)
        print(f"  {'passive':11s} {'old':>6s} {'new':>6s} {'oldrk':>5s} {'gankO':>6s} {'gankN':>6s} {'clear':>5s} "
              f"{'hpL':>4s} {'walk':>5s} {'seen':>5s} {'dealt':>5s} {'lostC':>5s} {'lostE':>5s} {'esc_s':>5s} {'trip':>5s}  new runs")
        for r in rows:
            spread = max(r["new_runs"]) - min(r["new_runs"])
            print(f"  {r['passive']:11s} {r['old']:6.3f} {r['new']:6.3f} {old_rank[r['passive']]:5d} "
                  f"{r['old_gank_part']:+6.3f} {r['new_gank_part']:+6.3f} {r['clear_s']:5.0f} {r['hp_left']:4.0f} "
                  f"{r['approach_s']:5.2f} {r['p_seen']:5.3f} {r['dealt']:5.1f} {r['chase_lost']:5.1f} "
                  f"{r['escape_lost']:5.1f} {r['escape_s']:5.2f} {r['cycle_s']:5.1f}  "
                  f"{['%.3f' % x for x in r['new_runs']]} spread {spread:.3f}", flush=True)
    with open(os.path.join(gamedata.ROOT, "results", "passive_swap.json"), "w", encoding="utf-8",
              newline="") as f:
        json.dump(out, f, indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
