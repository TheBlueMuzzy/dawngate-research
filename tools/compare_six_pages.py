"""
Muzzy's six saved loadout pages (screenshots 2026-12-19), scored for Basko.

    python tools/compare_six_pages.py

Pages are taken from the in-game "Loadout Statistics" totals (the sim only
needs totals + passives). Same yardstick as tools/late_game.py:
  early = balanced score (clear + walk to lane, level 3/6 ganks), 3-step average
  late  = duel Health left above the empty page, levels 11 + 16, even + tank enemy
  combined = equal weight (KNOBS early_late_weights)
Writes results/six_pages.json.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
from compare_haste_armor import STEPS, real, score  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")

PAGES = [
    ("1 BrawlerWardenHaste", {"Haste": 4.3, "Armor": 11.6}, ("brawler", "warden")),
    ("2 AdventurerHoplite Armor", {"Power": 1.2, "Armor": 18.4}, ("adventurer", "hoplite")),
    ("3 Lifesteal AR,Pwr", {"Armor": 4.0, "Lifedrain_pct": 8.0, "Power": 4.8}, ()),
    ("4 Warden AR,Pwr,Drain", {"Armor": 11.3, "Lifedrain_pct": 4.0, "Power": 2.4}, ("warden",)),
    ("5 RavHop Pwr,Drain,AR", {"Lifedrain_pct": 2.0, "Armor": 6.7, "Power": 4.4}, ("ravager", "hoplite")),
    ("6 AdvRav AR,PWR,HP", {"Armor": 11.3, "Power": 4.0, "Health": 10.6}, ("adventurer", "ravager")),
    ("R recommended (Warden + 2 Draining)", {"Armor": 10.6, "Lifedrain_pct": 4.0, "Power": 2.8}, ("warden",)),
]
# extra candidates given as name, totals, passives on the command line file (optional)
EXTRA = os.path.join(RESULTS, "six_pages_extra.json")


def main():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    with open(os.path.join(RESULTS, "muzzy_page_v2_and_late_game.json"), encoding="utf-8") as f:
        LG = json.load(f)
    pages = list(PAGES)
    if os.path.exists(EXTRA):
        with open(EXTRA, encoding="utf-8") as f:
            pages += [(n, t, tuple(p)) for n, t, p in json.load(f)]
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "order": R["order"]["best"], "route": route}
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference({"page": {}, "passive": None, "items": ["Hunger"],
                                 "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": route})
    KNOBS["dt"] = 0.025
    print("early", flush=True)
    early = score([dict(base, page=t, passive=p) for _, t, p in pages], refs)
    B = LG["builds"]
    late = {}
    print("duels", flush=True)
    for var in ("even", "tank"):
        for lv in KNOBS["duel_late_levels"] + [3]:
            c = LG["checks"][var][str(lv)]
            items = B[c["build"]]
            res = lg.duel_all([dict(base, items=items, consumables=[], page=t, passive=p) for _, t, p in pages]
                              + [dict(base, items=items, consumables=[], page={}, passive=())], c)
            em = res[-1]["mean"]["margin"]
            late[f"{var}{lv}"] = [{"d": r["mean"]["margin"] - em, "runs": [x["margin"] for x in r["runs"]],
                                   "empty_runs": [x["margin"] for x in res[-1]["runs"]]} for r in res[:-1]]
    w = KNOBS["early_late_weights"]
    rows = []
    for i, (n, t, p) in enumerate(pages):
        lt = float(np.mean([late[f"{v}{lv}"][i]["d"] for v in ("even", "tank") for lv in KNOBS["duel_late_levels"]]))
        e = early[i]["mean"]
        rows.append({"name": n, "totals": t, "passive": list(p), "early": e["score"], "clear_s": e["clear_s"],
                     "hp_left": e["hp_left"], "dealt": e["dealt"], "lost": e["lost"],
                     "early_runs": [r["score"] for r in early[i]["runs"]],
                     "duel3": late["even3"][i]["d"], "late": lt,
                     "late_parts": {k: v[i]["d"] for k, v in late.items()},
                     "combined": (w["early"] * e["score"] + w["late"] * lt) / (w["early"] + w["late"])})
    with open(os.path.join(RESULTS, "six_pages.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(rows, f, indent=1)
    print(f"{'page':40s} {'early':>6s} {'clear':>6s} {'hpL':>5s} {'dealt':>6s} {'lost':>5s} {'d3':>6s} {'late':>6s} {'comb':>6s}")
    for r in sorted(rows, key=lambda r: -r["combined"]):
        print(f"{r['name']:40s} {r['early']:6.3f} {r['clear_s']:6.0f} {r['hp_left']:5.0f} {r['dealt']:6.1f} "
              f"{r['lost']:5.1f} {r['duel3']:+6.3f} {r['late']:+6.3f} {r['combined']:6.3f}  "
              f"early runs {['%.3f' % x for x in r['early_runs']]}")
    parallel.shutdown()


if __name__ == "__main__":
    main()
