import json, os, sys
sys.path.insert(0, os.path.expanduser("~/Documents/dev/research/dawngate/tools"))
import numpy as np, evaluate as ev, parallel
from compare_haste_armor import STEPS, score, add
from knobs import KNOBS
P4 = {"Armor": 11.3, "Lifedrain_pct": 4.0, "Power": 2.4}
STEP = {"HealthRegen_per5": 3, "Armor": 5, "Power": 2, "Lifedrain_pct": 2, "Health": 25}
def main():
    R = json.load(open(os.path.expanduser("~/Documents/dev/research/dawngate/results/basko_results.json")))
    st = R["start_chosen"]
    for sh, order in (("basko", R["order"]["best"]), ("petrus", "EQWQQ"), ("salous", "WQWEW")):
        base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"], "order": order, "route": R["route"]["camps"], "shaper": sh}
        refs = {}
        for dt in STEPS:
            KNOBS["dt"] = dt
            refs[dt] = ev.make_reference(base) if hasattr(ev, "make_reference") else ev.Reference(dict(base))
        sets, where = [], []
        for k, s in STEP.items():
            for m in range(4):
                sets.append(dict(base, page=add(P4, {k: m * s}), passive=("warden",))); where.append((k, m * s))
        res = score(sets, refs)
        print(sh)
        for k in STEP:
            xs = [x for (kk, x) in where if kk == k]
            sc = [r["mean"]["score"] for (kk, _), r in zip(where, res) if kk == k]
            hp = [r["mean"]["hp_left"] for (kk, _), r in zip(where, res) if kk == k]
            cl = [r["mean"]["clear_s"] for (kk, _), r in zip(where, res) if kk == k]
            print(f"  {k:17s} per point: score x1000 {1000*np.polyfit(xs, sc, 1)[0]:+.2f}  hpLeft {np.polyfit(xs, hp, 1)[0]:+.1f}  clear {np.polyfit(xs, cl, 1)[0]:+.2f}s   scores {['%.3f' % v for v in sc]}", flush=True)
    parallel.shutdown()
if __name__ == "__main__":
    main()
