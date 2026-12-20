"""
"Build the 3 Loadouts" (Muzzy, 2026-12-19): three shared bruiser pages,
one built around Warden, one around Ravager, one around Adventurer, each
used by Basko, Petrus and Salous.

    python tools/three_loadouts.py            (long: 9 solver runs + scoring)
    python tools/three_loadouts.py --score    (reuse the saved candidates)

For each passive:
  1. Solver per shaper with that passive required (and the only passive
     allowed); keep its top TOP pages by early score.
  2. Pool them (plus Muzzy's own page for that passive, as a yardstick),
     score every page for every shaper: early (3 time steps) and mid
     (level 8 duel, even + tank enemy, each shaper's own calibration),
     plus late (levels 11 + 16) for show.
  3. Winner = best average over the three shapers of (early + mid) / 2.
Writes results/three_loadouts.json and results/loadout_<passive>.png.
Items: the game's suggested start (Resilience + 3 potions) and each
shaper's suggested build (data/suggested_builds.json); Vanquish on
(knobs vanquish_*); Basko's route for all three.
"""
import json
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import draw  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
import run_all  # noqa: E402
import solver  # noqa: E402
from compare_haste_armor import STEPS, score  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
CACHE = os.path.join(RESULTS, "three_loadouts_candidates.pkl")
ORD = {"basko": "QEWQQ", "petrus": "EQWQQ", "salous": "WQWEW"}
PASSIVES = ("warden", "ravager", "adventurer")
TOP = 8
MID_CHECK = {"level": 8, "build": "mid", "game_time_s": 600, "creature_kills": 75}
# Muzzy's own pages (in-game totals) as yardsticks, no placements.
# (His pages as built 2026-12-19 from the first run of this script.)
HIS = {
    "warden": ("his built Warden page", {"Health": 34.5, "Lifedrain_pct": 4.0, "Power": 4.4}),
    "ravager": ("his built Ravager page", {"Armor": 5.8, "Health": 27.8, "Lifedrain_pct": 4.0, "Power": 4.0}),
    "adventurer": ("his built Adventurer page", {"Armor": 8.0, "Lifedrain_pct": 4.0, "Power": 4.8}),
}


def suggested():
    """The game's suggested start + per-shaper builds (data/suggested_builds.json)."""
    with open(os.path.join(gamedata.ROOT, "data", "suggested_builds.json"), encoding="utf-8") as f:
        S = json.load(f)
    builds = {}
    for sh, b in S["shapers"].items():
        start = list(S["start"]["items"])
        builds[sh] = {"start": start, "mid": start + b["core"][:1], "core": b["core"][:2],
                      "full": b["core"] + b["offensive"] + b["defensive"][:1]}
    return S["start"], builds


def bases():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    st, _ = suggested()
    return {sh: {"page": {}, "passive": None, "items": list(st["items"]), "consumables": list(st["consumables"]),
                 "order": o, "route": R["route"]["camps"], "shaper": sh} for sh, o in ORD.items()}


def make_refs(base):
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference(dict(base))
    KNOBS["dt"] = 0.05
    return refs


def search(B, R):
    """Solver per passive per shaper -> {passive: [page, ...]} (deduplicated)."""
    cands = {}
    for pas in PASSIVES:
        seen, pool = set(), []
        for sh in ORD:
            KNOBS["dt"] = 0.05
            KNOBS["page_allowed_passives"] = {pas}
            KNOBS["page_required_passives"] = [pas]
            _, _, tried, _ = solver.optimise(B[sh], R[sh][0.05], log=lambda m: None, start=None,
                                             start_passive=(pas,))
            KNOBS["page_allowed_passives"] = None
            KNOBS["page_required_passives"] = None
            top = sorted(tried.values(), key=lambda pe: -pe[1]["score"])[:TOP]
            for pg, e in top:
                sig = solver.signature(pg)
                if sig not in seen:
                    seen.add(sig)
                    pg = dict(pg, found_for=sh)
                    pool.append(pg)
            print(f"  {pas} / {sh}: best early {top[0][1]['score']:.3f} "
                  f"{solver.fmt_totals(top[0][0]['totals'])}", flush=True)
        cands[pas] = pool
    return cands


def mid_late(B, pages, builds):
    """Per shaper: {"mid": [...], "late": [...]} (Health left above the empty page)."""
    checks = [MID_CHECK] + [c for c in KNOBS["duel_checks"] if c["level"] in KNOBS["duel_late_levels"]]
    out = {}
    for sh, base in B.items():
        d = {}
        for chk in checks:
            items = builds[sh][chk["build"]]
            empty = dict(base, items=items, consumables=[], page={}, passive=())
            for var, hpm in (("even", 1.0), ("tank", 2.0)):
                c = dict(chk, hp_mult=hpm)
                c["dmg_mult"] = lg.calibrate(empty, c)
                setups = [dict(base, items=items, consumables=[], page=t, passive=p) for t, p in pages]
                res = lg.duel_all(setups + [empty], c)
                em = res[-1]["mean"]["margin"]
                d[f"{var}{chk['level']}"] = [r["mean"]["margin"] - em for r in res[:-1]]
        out[sh] = {"mid": [float(np.mean([d["even8"][i], d["tank8"][i]])) for i in range(len(pages))],
                   "late": [float(np.mean([d[f"{v}{lv}"][i] for v in ("even", "tank")
                                           for lv in KNOBS["duel_late_levels"]])) for i in range(len(pages))]}
        print(f"  duels {sh} done", flush=True)
    return out


def main():
    B = bases()
    print("references", flush=True)
    R = {sh: make_refs(b) for sh, b in B.items()}
    if "--score" in sys.argv and os.path.exists(CACHE):
        with open(CACHE, "rb") as f:
            cands = pickle.load(f)
    else:
        print("solver", flush=True)
        cands = search(B, R)
        with open(CACHE, "wb") as f:
            pickle.dump(cands, f)
    _, builds = suggested()

    out = {"items_note": "Game's suggested start (Resilience + 3 potions) and each shaper's suggested build; "
                         "Basko's route; Vanquish on", "orders": ORD, "builds": builds}
    for pas in PASSIVES:
        pool = cands[pas]
        entries = [(pg["totals"], tuple(pg["passive"])) for pg in pool]
        entries.append((HIS[pas][1], (pas,)))
        names = [f"cand {i + 1} ({pg['found_for']})" for i, pg in enumerate(pool)] + [HIS[pas][0]]
        print(f"{pas}: scoring {len(entries)} pages", flush=True)
        early = {sh: score([dict(B[sh], page=t, passive=p) for t, p in entries], R[sh]) for sh in ORD}
        ml = mid_late(B, entries, builds)
        rows = []
        for i, (t, p) in enumerate(entries):
            per = {}
            for sh in ORD:
                e = early[sh][i]["mean"]
                per[sh] = {"early": e["score"], "clear_s": e["clear_s"], "hp_left": e["hp_left"],
                           "mid8": ml[sh]["mid"][i], "late": ml[sh]["late"][i],
                           "early_mid": (e["score"] + ml[sh]["mid"][i]) / 2.0}
            rows.append({"name": names[i], "passive": list(p),
                         "totals": {k: round(v, 2) for k, v in t.items() if abs(v) > 1e-9},
                         "per_shaper": per,
                         "avg_early_mid": float(np.mean([per[s]["early_mid"] for s in ORD])),
                         "avg_early": float(np.mean([per[s]["early"] for s in ORD])),
                         "avg_mid8": float(np.mean([per[s]["mid8"] for s in ORD])),
                         "avg_late": float(np.mean([per[s]["late"] for s in ORD]))})
        order = sorted(range(len(rows)), key=lambda i: -rows[i]["avg_early_mid"])
        win = next(i for i in order if i < len(pool))
        best = pool[win]
        path = os.path.join(RESULTS, f"loadout_{pas}.png")
        draw.draw_page(best, f"Bruiser page - {pas.capitalize()} (Basko, Petrus, Salous)", path,
                       run_all.page_lines(best, None))
        out[pas] = {"winner": rows[win]["name"], "picture": path, "stones": run_all.describe_page(best),
                    "rows": [rows[i] for i in order]}
        print(f"\n{pas}: sorted by average early+mid over 3 shapers")
        print(f"{'page':34s} {'e+mid':>6s} {'early':>6s} {'mid8':>6s} {'late':>6s}  "
              f"{'B e+m':>6s} {'P e+m':>6s} {'S e+m':>6s}  totals / passive")
        for i in order:
            r = rows[i]
            ps = r["per_shaper"]
            print(f"{r['name']:34s} {r['avg_early_mid']:6.3f} {r['avg_early']:6.3f} {r['avg_mid8']:+6.3f} "
                  f"{r['avg_late']:+6.3f}  {ps['basko']['early_mid']:6.3f} {ps['petrus']['early_mid']:6.3f} "
                  f"{ps['salous']['early_mid']:6.3f}  {r['totals']} {r['passive']}", flush=True)
        with open(os.path.join(RESULTS, "three_loadouts.json"), "w", encoding="utf-8", newline="") as f:
            json.dump(out, f, indent=1, default=str)
    parallel.shutdown()


if __name__ == "__main__":
    main()
