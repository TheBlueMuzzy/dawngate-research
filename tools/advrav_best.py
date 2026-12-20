"""Best Adventurer + Ravager page per shaper (and Warden worth check). Scratch only."""
import json, os, sys
T = os.path.expanduser("~/Documents/dev/research/dawngate/tools"); sys.path.insert(0, T)
import evaluate as ev, parallel, solver, draw, run_all
import late_game as lg
from compare_haste_armor import STEPS, score
from knobs import KNOBS
RES = os.path.expanduser("~/Documents/dev/research/dawngate/results")
HERE = os.path.dirname(os.path.abspath(__file__))
ORDERS = {"basko": None, "petrus": "EQWQQ", "salous": "WQWEW"}
P4 = {"Armor": 11.3, "Lifedrain_pct": 4.0, "Power": 2.4}
P6 = {"Armor": 11.3, "Power": 4.0, "Health": 10.6}
def main():
    R = json.load(open(os.path.join(RES, "basko_results.json"), encoding="utf-8"))
    st = R["start_chosen"]; out = {}
    for sh, order in ORDERS.items():
        base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
                "order": order or R["order"]["best"], "route": R["route"]["camps"], "shaper": sh}
        refs = {}
        for dt in STEPS:
            KNOBS["dt"] = dt
            refs[dt] = ev.Reference(dict(base) if sh != "basko" else {"page": {}, "passive": None, "items": ["Hunger"], "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": R["route"]["camps"]})
        KNOBS["dt"] = 0.05
        pair = ("adventurer", "ravager")
        KNOBS["page_allowed_passives"] = set(pair); KNOBS["page_required_passives"] = list(pair)
        _, _, tried, _ = solver.optimise(base, refs[0.05], log=lambda m: None, start=None, start_passive=pair)
        KNOBS["page_allowed_passives"] = None; KNOBS["page_required_passives"] = None
        top = sorted(tried.values(), key=lambda pe: -pe[1]["score"])[:8]
        res = score([dict(base, page=pg["totals"], passive=pg["passive"]) for pg, _ in top], refs)
        i = max(range(len(top)), key=lambda i: res[i]["mean"]["score"]); best = top[i][0]
        # his page 6, page 4, page 4 without Warden
        cmp = [("his 6 AdvRav", P6, pair), ("best AdvRav", best["totals"], tuple(best["passive"])),
               ("page 4 Warden", P4, ("warden",)), ("page 4 no Warden", P4, ())]
        r2 = score([dict(base, page=t, passive=p) for _, t, p in cmp], refs)
        out[sh] = {"best_totals": {k: round(v, 2) for k, v in best["totals"].items() if abs(v) > 1e-9},
                   "rows": run_all.describe_page(best),
                   "early": {n: {k: round(r["mean"][k], 3) for k in ("score", "clear_s", "hp_left", "dealt", "lost")} for (n, _, _), r in zip(cmp, r2)}}
        draw.draw_page(best, f"{sh.capitalize()} - best Adventurer + Ravager page", os.path.join(HERE, f"advrav_{sh}.png"), run_all.page_lines(best, None))
        print(sh, json.dumps(out[sh], indent=1), flush=True)
    json.dump(out, open(os.path.join(HERE, "advrav.json"), "w"), indent=1)
    parallel.shutdown()
if __name__ == "__main__":
    main()
