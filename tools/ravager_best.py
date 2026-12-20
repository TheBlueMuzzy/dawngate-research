import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/Documents/dev/research/dawngate/tools"))
import evaluate as ev, parallel, solver, draw, run_all
from compare_haste_armor import STEPS, score
from knobs import KNOBS
ORD = {"basko": "QEWQQ", "petrus": "EQWQQ", "salous": "WQWEW"}
def main():
    R = json.load(open(os.path.expanduser("~/Documents/dev/research/dawngate/results/basko_results.json")))
    st = R["start_chosen"]; out = {}
    for sh, order in ORD.items():
        base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"], "order": order, "route": R["route"]["camps"], "shaper": sh}
        refs = {}
        for dt in STEPS:
            KNOBS["dt"] = dt; refs[dt] = ev.Reference(dict(base))
        KNOBS["dt"] = 0.05
        KNOBS["page_allowed_passives"] = {"ravager"}; KNOBS["page_required_passives"] = ["ravager"]
        _, _, tried, _ = solver.optimise(base, refs[0.05], log=lambda m: None, start=None, start_passive=("ravager",))
        KNOBS["page_allowed_passives"] = None; KNOBS["page_required_passives"] = None
        top = sorted(tried.values(), key=lambda pe: -pe[1]["score"])[:8]
        res = score([dict(base, page=pg["totals"], passive=pg["passive"]) for pg, _ in top], refs)
        i = max(range(len(top)), key=lambda i: res[i]["mean"]["score"]); b = top[i][0]
        tot = {k: round(v, 2) for k, v in b["totals"].items() if abs(v) > 1e-9}
        out[sh] = [f"best Rav ({sh})", tot, ["ravager"]]
        draw.draw_page(b, f"{sh.capitalize()} - best Ravager page (early)", os.path.join(HERE, f"ravbest_{sh}.png"), run_all.page_lines(b, None))
        print(sh, tot, round(res[i]["mean"]["score"], 3), [s["stone"] for s in run_all.describe_page(b)], flush=True)
    json.dump(out, open(os.path.join(HERE, "ravbest.json"), "w"), indent=1)
    parallel.shutdown()
if __name__ == "__main__":
    main()
