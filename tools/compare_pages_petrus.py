"""
Muzzy's saved loadout pages, scored for PETRUS (same yardstick as
tools/compare_six_pages.py does for Basko).

    python tools/compare_pages_petrus.py      (several minutes, all cores)

What it does:
  1. Ability order: every legal order for levels 1-5 on the empty page
     (time step 0.05), then the best 5 re-scored at three time steps;
     the best average wins. Petrus's own empty-page Reference is built
     with that order (NOT Basko's reference).
  2. Early = balanced score (clear + walk to lane, level 3/6 ganks), the
     average of three time steps, against Petrus's own empty page.
  3. Duels: Petrus's own calibration (late_game.calibrate with his empty
     page), even + tank enemy, at levels 3, 8 (mid game), 11 and 16.
       late     = Health left above the empty page, levels 11 + 16, even + tank
       mid      = the same at level 8 (even + tank); its own column
       combined = early + late, equal weight (KNOBS early_late_weights),
                  the same as Basko's table
       early+mid = early + mid, equal weight (Muzzy: judge bruisers mostly
                  on the mid game, levels ~6-11)
  Items: Basko's builds for now (results/muzzy_page_v2_and_late_game.json
  "builds"; start Hunger + potion from results/basko_results.json) and
  Basko's route. Level 8 uses "mid" = start + the first core item
  (Hunger + Destruction): Basko's knob core_phase puts level 9 at 11:00
  with the core items, so level 8 is about 10:00 (600 s) with one core
  item done (~3500 vim); 75 creature kills (between 30 at level 3 and 90
  at level 9).
Writes results/petrus_pages.json and prints the table.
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
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
SHAPER = "petrus"

# Muzzy's pages: in-game "Loadout Statistics" totals + passive stones.
PAGES = [
    ("1 BrawlerWardenHaste", {"Haste": 4.3, "Armor": 11.6}, ("brawler", "warden")),
    ("2 AdventurerHoplite", {"Power": 1.2, "Armor": 18.4}, ("adventurer", "hoplite")),
    ("3 Lifesteal", {"Armor": 4.0, "Lifedrain_pct": 8.0, "Power": 4.8}, ()),
    ("4 Warden AR/Pwr/Drain", {"Armor": 11.3, "Lifedrain_pct": 4.0, "Power": 2.4}, ("warden",)),
    ("5 RavHop", {"Lifedrain_pct": 2.0, "Armor": 6.7, "Power": 4.4}, ("ravager", "hoplite")),
    ("6 AdvRav", {"Armor": 11.3, "Power": 4.0, "Health": 10.6}, ("adventurer", "ravager")),
    ("7 Warden HP,PWR", {"Power": 5.8, "Health": 110.3}, ("warden",)),
]

# The duel checks for Petrus: Basko's (KNOBS duel_checks) plus a mid-game one.
MID_CHECK = {"level": 8, "build": "mid", "game_time_s": 600, "creature_kills": 75}
MID_LEVEL = 8
TOP_ORDERS = 5


def pick_order(base):
    """Best ability order for Petrus on the empty page (see the top note)."""
    KNOBS["dt"] = 0.05
    ref0 = ev.Reference(dict(base, order="WQEQQ"))
    best, _, rows = ev.best_order(dict(base, page={}, passive=None), ref0)
    top = [o for _, o, _ in rows[:TOP_ORDERS]]
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference(dict(base, order="WQEQQ"))
    res = score([dict(base, page={}, passive=None, order=o) for o in top], refs)
    avg = sorted(((r["mean"]["score"], o) for r, o in zip(res, top)), reverse=True)
    return avg[0][1], {"first_pass_top10": [(o, round(s, 4)) for s, o, _ in rows[:10]],
                       "first_pass_worst3": [(o, round(s, 4)) for s, o, _ in rows[-3:]],
                       "rescored_3_steps": [(o, round(s, 4)) for s, o in avg]}


def main():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    with open(os.path.join(RESULTS, "muzzy_page_v2_and_late_game.json"), encoding="utf-8") as f:
        LG = json.load(f)
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "route": route, "shaper": SHAPER}
    out = {"shaper": SHAPER, "items_note": "Basko's builds and route (no Petrus item search yet)"}

    print("ability order", flush=True)
    order, out["order_search"] = pick_order(base)
    base["order"] = order
    out["order"] = order
    out["ranks_at"] = {lv: bk.ranks_at(order, lv) for lv in (1, 2, 3, 4, 5, 6, 8, 11, 16)}
    print(f"  order {order}", flush=True)

    # Petrus's own empty-page reference, with his order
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
        rows.append({"name": n, "totals": t, "passive": list(p), "early": e["score"], "clear_s": e["clear_s"],
                     "hp_left": e["hp_left"], "dealt": e["dealt"], "lost": e["lost"],
                     "early_runs": [r["score"] for r in early[i]["runs"]],
                     "duel3": late["even3"][i]["d"], "mid8": mid, "late": lt,
                     "duel_parts": {k: v[i]["d"] for k, v in late.items()},
                     "duel_ttk": {k: v[i]["ttk"] for k, v in late.items()},
                     "combined": (w["early"] * e["score"] + w["late"] * lt) / (w["early"] + w["late"]),
                     "early_mid": (e["score"] + mid) / 2.0})
    out["rows"] = rows
    with open(os.path.join(RESULTS, "petrus_pages.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=list)

    print(f"\nPetrus, order {order}. Items: Basko's builds. Sorted by combined (early + late).")
    print(f"{'page':28s} {'early':>6s} {'clear':>6s} {'hpL':>5s} {'dealt':>6s} {'lost':>5s} "
          f"{'d3':>6s} {'mid8':>6s} {'late':>6s} {'comb':>6s} {'e+mid':>6s}")
    for r in sorted(rows, key=lambda r: -r["combined"]):
        print(f"{r['name']:28s} {r['early']:6.3f} {r['clear_s']:6.0f} {r['hp_left']:5.0f} {r['dealt']:6.1f} "
              f"{r['lost']:5.1f} {r['duel3']:+6.3f} {r['mid8']:+6.3f} {r['late']:+6.3f} {r['combined']:6.3f} "
              f"{r['early_mid']:6.3f}  early runs {['%.3f' % x for x in r['early_runs']]}")
    parallel.shutdown()


if __name__ == "__main__":
    main()
