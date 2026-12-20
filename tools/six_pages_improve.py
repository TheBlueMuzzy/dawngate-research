"""Best page keeping each of his pages' two passives (early objective, top 8
re-scored by the 3-step average). Writes results/six_pages_extra.json so
tools/compare_six_pages.py scores them next to his pages."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import parallel  # noqa: E402
import solver  # noqa: E402
from compare_haste_armor import STEPS, score  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
PAIRS = [("brawler", "warden"), ("adventurer", "hoplite"), ("adventurer", "ravager"), ("ravager", "hoplite")]


def main():
    R = json.load(open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8"))
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "order": R["order"]["best"], "route": route}
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference({"page": {}, "passive": None, "items": ["Hunger"],
                                 "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": route})
    out = []
    for pair in PAIRS:
        KNOBS["dt"] = 0.05
        KNOBS["page_allowed_passives"] = set(pair)
        KNOBS["page_required_passives"] = list(pair)
        _, _, tried, _ = solver.optimise(base, refs[0.05], log=lambda m: None, start=None, start_passive=pair)
        KNOBS["page_allowed_passives"] = None
        KNOBS["page_required_passives"] = None
        top = sorted(tried.values(), key=lambda pe: -pe[1]["score"])[:8]
        res = score([dict(base, page=pg["totals"], passive=pg["passive"]) for pg, _ in top], refs)
        i = max(range(len(top)), key=lambda i: res[i]["mean"]["score"])
        pg = top[i][0]
        tot = {k: v for k, v in pg["totals"].items() if abs(v) > 1e-9}
        print(pair, {k: round(v, 2) for k, v in tot.items()}, round(res[i]["mean"]["score"], 3), flush=True)
        out.append([f"improved {'+'.join(pair)}", tot, list(pg["passive"])])
    with open(os.path.join(RESULTS, "six_pages_extra.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
