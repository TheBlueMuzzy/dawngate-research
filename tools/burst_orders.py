"""Muzzy's two Burst ideas (2026-12-24): Conquest earlier; Rage after the enemy builds defences.
Same judge/grid as the review's burst_rescore.py (engine formula, live first back)."""
import json, os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import parallel, search2 as s2, sim2_picks as sp, late_game as lg
from knobs import KNOBS
SIX = ("Destruction", "Judgement", "Rage", "Potency", "Conquest", "Divinity")
def main():
    for v in (3000, 6000, 10000, 15000):
        print("enemy bonus defences at", v, "vim:", {k: round(x, 1) for k, x in lg.enemy_items(v).items()}, flush=True)
    goal = s2.load_goals()["petrus_burst"]; KNOBS.update(goal["knobs"])
    setup = s2.shaper_setup("petrus")
    grid = [dict(sc, dt=dt) for sc in s2.scenarios_grid() for dt in s2.STEPS]
    wts = s2.scen_weights(grid)
    curves, _ = sp.goal_curves("petrus", setup, ["Power", "Time"])
    orders = [("Destruction", "Judgement") + p for p in itertools.permutations(SIX[2:])]  # all 24 orders of slots 3-6
    rows = sp.judge_grid(goal, setup, curves, orders, grid, "petrus_burst")
    table = {tuple(r["order"]): r["scores"] for r in rows}
    st = s2.top_share_table(table, weights=wts)
    out = []
    for r in rows:
        o = tuple(r["order"])
        comp = {k: float(np.dot(wts, [c[k] for c in r["comps"]]) / np.sum(wts)) for k in r["comps"][0]}
        out.append({"order": o, "mean": round(st[o]["mean"], 4), "top_share": round(st[o]["top_share"], 3),
                    "comps": {k: round(v, 4) for k, v in comp.items()}})
    out.sort(key=lambda x: -x["mean"])
    for x in out: print(round(x["mean"], 4), x["top_share"], " > ".join(x["order"][2:]), x["comps"], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "engine_rerun", "burst_orders.json"), "w"), indent=1)
    parallel.shutdown()
if __name__ == "__main__":
    main()
