import json, os, sys
sys.path.insert(0, os.path.expanduser("~/Documents/dev/research/dawngate/tools"))
import evaluate as ev, parallel
from compare_haste_armor import STEPS, score
from knobs import KNOBS
P4 = {"Armor": 11.3, "Lifedrain_pct": 4.0, "Power": 2.4}
PAS = [(), ("warden",), ("outrider",), ("adventurer",), ("ravager",), ("hoplite",), ("brawler",), ("rogue",), ("scavenger",), ("berserker",), ("reaper",), ("duelist",)]
def main():
    R = json.load(open(os.path.expanduser("~/Documents/dev/research/dawngate/results/basko_results.json")))
    st = R["start_chosen"]
    for sh, order in (("basko", R["order"]["best"]), ("petrus", "EQWQQ"), ("salous", "WQWEW")):
        base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"], "order": order, "route": R["route"]["camps"], "shaper": sh}
        refs = {}
        for dt in STEPS:
            KNOBS["dt"] = dt
            refs[dt] = ev.Reference(dict(base) if sh != "basko" else {"page": {}, "passive": None, "items": ["Hunger"], "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": R["route"]["camps"]})
        res = score([dict(base, page=P4, passive=p) for p in PAS], refs)
        print(sh)
        for p, r in sorted(zip(PAS, res), key=lambda x: -x[1]["mean"]["score"]):
            m = r["mean"]; runs = [round(x["score"], 3) for x in r["runs"]]
            print(f"  {('+'.join(p) or 'none'):11s} score {m['score']:.3f} clear {m['clear_s']:.0f}s hp {m['hp_left']:.0f} dealt {m['dealt']:.1f} lost {m['lost']:.1f} first-contact {m.get('reach', float('nan'))} runs {runs}", flush=True)
    parallel.shutdown()
if __name__ == "__main__":
    main()
