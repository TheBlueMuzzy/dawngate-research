"""
Freia in the jungle, Muzzy's way (2026-12-20): "she has to have an attack
speed and on-hit focused build. so not the traditional freia build.
sustain, not burst."

    python tools/freia_pipeline.py      -> results/freia.json + results/freia.log

Same steps the other three shapers went through, for Freia only:

1. Ability order + route. Every legal level 1-5 order on Basko's route
   (one time step), top TOP_ORDERS kept; then those orders x every route
   that starts at the green (fish) or blue (fungus) buff (Muzzy: nobody
   starts orange), three time steps, on Muzzy's three built pages + his Duelist page
   (Warden, Ravager, Adventurer with Power sparks). Best average early
   score wins.
2. Page: the three built pages on that order + route; early score and the
   level-8 duel (mid), equal weight, like the 3 Loadouts.
3. Items: the item search of tools/item_builds.py (first back, core, full)
   but the search may only pick from POOL (below) and the first back only
   from the parts of POOL items. The game's suggested Freia build (the
   traditional one) is put through the same judges as the yardstick, so
   the log says what the sustain build gives up or gains.
4. Page check again with the sim's sustain build in the duels.

Gaps under 0.04 are ties (Muzzy's rule).
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import basko as bk  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
import route_order as ro  # noqa: E402
import three_loadouts as tl  # noqa: E402
from compare_haste_armor import score  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

TIE = 0.04
TOP_ORDERS = 5
# Run 1 (2026-12-20): EWWEW (no Q before level 6) scored best, 0.433 vs
# QEWQQ 0.414 over all pages: a tie. Its lead is a cliff in the gank
# score: the level-6 gank deals 79% vs 76% of the target's Health, which
# crosses the kill line in 28% of runs (+0.5 bonus). QEWQQ clears ~11 s
# faster with more Health left and wins the level-3 gank, so on a tie it
# is the steadier pick (and Basko's order). None = take the best.
CHOSEN_ORDER = "QEWQQ"
START_CAMPS = ("buff-fish-s", "buff-fungus-sw")   # green or blue buff first (Muzzy 2026-12-20)

# The legendaries Freia may buy. Run 2 (Muzzy, 2026-12-20: "go fulllll
# onhit/haste/sustain, so that she attack crazy fast and heal through
# damage"): every item must give at least TWO of
#   Haste (= attack speed), an on-hit effect, healing from her hits (Lifedrain).
# Run 1's looser pool (any one of them, or Haste + Regen) is kept below as
# OLD_POOL; it picked Vengeance, Rebirth, Creation (tanky / regen).
# Creation stays: Haste + "+30% Lifedrain" (Vital Blessing).
POOL = {
    "Ruin": "Haste 35 + on-hit Giant Killer (+% max Health)",
    "Finesse": "Haste 30 + on-hit Exploit Weakness (+20, up to +25% damage)",
    "Fate": "Haste 50 + on-hit Collateral Damage (shrapnel to 3 nearby)",
    "Zeal": "Haste 40 + on-hit Fast Forward (cooldowns -0.5 s a hit)",
    "Furor": "Haste 30 + on-hit Windstrike (25% extra half hit)",
    "Insight": "Haste 35 + on-hit Puncture (+10% true)",
    "Resonance": "Haste 45 + on-hit Static Discharge (arcs)",
    "Betrayal": "Haste 20 + on-hit Contempt (+40 magic)",
    "Duress": "Haste 35 + on-hit Netherbind (shapers only, not simulated)",
    "Ambition": "Haste 25 + Lifedrain 10% (+ more when hurt)",
    "Voracity": "on-hit Rising Hunger (Power + Lifedrain) + Lifedrain 10%",
    "Creation": "Haste 30 + Vital Blessing (+30% Lifedrain and healing)",
}
OLD_POOL = {
    # on-hit
    "Ruin": "on-hit: Giant Killer (+% max Health), Haste 35",
    "Finesse": "on-hit: Exploit Weakness (+20, up to +25% damage), Haste 30",
    "Fate": "on-hit: Collateral Damage (shrapnel to 3 nearby), Haste 50",
    "Zeal": "on-hit: Fast Forward (cooldowns -0.5 s a hit), Haste 40",
    "Furor": "on-hit: Windstrike (25% extra half hit), Haste 30",
    "Insight": "on-hit: Puncture (+10% true), Haste 35",
    "Resonance": "on-hit: Static Discharge (arcs), Haste 45",
    "Betrayal": "on-hit: Contempt (+40 magic), Haste 20",
    "Duress": "on-hit: Netherbind (shapers only, not simulated), Haste 35",
    "Vengeance": "on-hit: Hellfire (burn + eruption), Health 400, Armor 30",
    # sustain: Lifedrain
    "Voracity": "Lifedrain 10% + Rising Hunger (on-hit Power + Lifedrain)",
    "Ambition": "Lifedrain 10%, Haste 25 (+ more when hurt)",
    "Passion": "Lifedrain 10% (+15% on abilities), Armor 50",
    "Assimilation": "Lifedrain 10%",
    # sustain: Haste + Health regen
    "Rebirth": "Haste 35, Regen 25, Ashborn (heal when low)",
    "Vibrance": "Haste 25, Regen 45 (more when hurt)",
    "Creation": "Haste 30, Regen 30, +30% healing and Lifedrain",
}

# Muzzy's three built pages + his Duelist page (screenshot 2026-12-20:
# Duelist + 3 stones, every socket a Power spark, totals Power 10.3).
PAGES = list(ro.PAGES) + [("his Duelist page (all Power)", {"Power": 10.3}, ("duelist",))]

ITEMS = {i["name"]: i for i in json.load(open(os.path.join(gamedata.ROOT, "data", "items.json"), encoding="utf-8"))}
LOG_LINES = []


def log(msg=""):
    print(msg, flush=True)
    LOG_LINES.append(msg)


def parts(name):
    """Every item a legendary is built from, all the way down."""
    out = set()
    for p in ITEMS[name]["builds_from"]:
        out |= {p} | parts(p)
    return out


ALLOWED_PARTS = set().union(*(parts(n) for n in POOL))


def base_setup():
    b = dict(tl.bases()["basko"])
    b.update(shaper="freia", order="QWEQQ")
    return b


# ------------------------------------------------------------ 1. order + route
def order_and_route(base):
    R = tl.make_refs(base)
    KNOBS["dt"] = 0.05
    orders = bk.legal_orders()
    jobs = [(dict(base, page=t, passive=p, order=o), R[0.05], None) for o in orders for _, t, p in PAGES]
    evs = pmap(ev.evaluate, jobs)
    n = len(PAGES)
    o_score = {o: float(np.mean([evs[i * n + k]["score"] for k in range(n)])) for i, o in enumerate(orders)}
    top = sorted(o_score, key=lambda o: -o_score[o])[:TOP_ORDERS]
    log(f"  orders tried {len(orders)}; top {[(o, round(o_score[o], 3)) for o in top]}")
    pairs = [(o, tuple(r)) for o in top for r in ro.routes() if r[0] in START_CAMPS]
    setups = [dict(base, page=t, passive=p, order=o, route=list(r)) for o, r in pairs for _, t, p in PAGES]
    res = score(setups, R)
    rows = []
    for i, (o, r) in enumerate(pairs):
        rs = res[i * n:(i + 1) * n]
        rows.append({"order": o, "route": list(r), "first_camp": r[0],
                     "score": float(np.mean([x["mean"]["score"] for x in rs])),
                     "clear_s": float(np.mean([x["mean"]["clear_s"] for x in rs])),
                     "hp_left": float(np.mean([x["mean"]["hp_left"] for x in rs])),
                     "per_page": [round(x["mean"]["score"], 4) for x in rs],
                     "per_page_clear_s": [round(x["mean"]["clear_s"], 1) for x in rs],
                     "per_page_hp_left": [round(x["mean"]["hp_left"]) for x in rs]})
    rows.sort(key=lambda x: -x["score"])
    for x in rows[:8]:
        log(f"   {x['order']} from {x['first_camp']:15s} {x['score']:.3f} clear {x['clear_s']:.0f}s "
            f"hp {x['hp_left']:.0f} pages {x['per_page']}")
    return {"orders_first_pass": {o: round(s, 4) for o, s in sorted(o_score.items(), key=lambda x: -x[1])[:15]},
            "rows": rows, "best": rows[0]}


# ------------------------------------------------------------ 2. page
def page_pick(base, best_row, builds):
    entries = [(t, p) for _, t, p in PAGES]
    ml = tl.mid_late({"freia": base}, entries, {"freia": builds})["freia"]
    rows = []
    for k, (name, t, p) in enumerate(PAGES):
        early = best_row["per_page"][k]
        rows.append({"name": name, "passive": p[0], "totals": t, "early": early,
                     "mid8": round(ml["mid"][k], 4), "late": round(ml["late"][k], 4),
                     "early_mid": round((early + ml["mid"][k]) / 2.0, 4),
                     "clear_s": best_row["per_page_clear_s"][k], "hp_left": best_row["per_page_hp_left"][k]})
    rows.sort(key=lambda r: -r["early_mid"])
    for r in rows:
        log(f"   {r['passive']:10s} e+mid {r['early_mid']:.3f}  early {r['early']:.3f}  mid8 {r['mid8']:+.3f}  "
            f"late {r['late']:+.3f}  clear {r['clear_s']:.0f}s  Health left {r['hp_left']}")
    return rows


def main():
    t0 = time.time()
    out = {"note": __doc__.strip(), "pool": POOL, "allowed_parts": sorted(ALLOWED_PARTS), "tie_gap": TIE}
    base = base_setup()
    _, builds = tl.suggested()
    sugg_raw = json.load(open(os.path.join(gamedata.ROOT, "data", "suggested_builds.json"),
                              encoding="utf-8"))["shapers"]["freia"]

    log("=== 1. ability order + route (3 built pages)")
    orr = order_and_route(base)
    best = orr["best"]
    if CHOSEN_ORDER:
        tied = orr["best"]["score"] - next(r for r in orr["rows"] if r["order"] == CHOSEN_ORDER)["score"] < TIE
        assert tied, "CHOSEN_ORDER is no longer a tie with the best: re-check"
        best = next(r for r in orr["rows"] if r["order"] == CHOSEN_ORDER)
        orr["chosen"] = best
        log(f"  best {orr['best']['order']} ties {CHOSEN_ORDER}; using {CHOSEN_ORDER} (see CHOSEN_ORDER)")
    base = dict(base, order=best["order"], route=best["route"])
    out["order_route"] = orr
    log(f"  -> {best['order']} from {best['first_camp']}")

    log("\n=== 2. page (game's suggested items in the duels)")
    pages = page_pick(base, best, builds["freia"])
    out["pages_suggested_items"] = pages
    pick = pages[0]
    log(f"  -> {pick['passive']}" + ("  (tie with " + ", ".join(r["passive"] for r in pages[1:]
                                       if pick["early_mid"] - r["early_mid"] < TIE) + ")"
                                       if any(pick["early_mid"] - r["early_mid"] < TIE for r in pages[1:]) else ""))
    page = next((t, p) for n, t, p in PAGES if p[0] == pick["passive"])
    setup = dict(base, page=page[0], passive=page[1])

    log("\n=== 3. items (pool only; suggested = the traditional build, as yardstick)")
    sugg = {"core": sugg_raw["core"], "full": builds["freia"]["full"]}
    fb = ib.first_back("freia", setup, sugg_raw["core"][0], allowed=ALLOWED_PARTS)
    for name, r in (("best", fb["best"]), ("suggested", fb["suggested"])):
        log(f"    first back {name:9s} {ib.fmt(r['buys']):28s} score {r['score']:+.3f} (loop {r['loop_part']:+.3f}, "
            f"duel8 {r['duel8']:+.3f}) Farm {r['farm_by_10']:.1f}, level {r['level_by_10']:.2f}, "
            f"Health {r['health_10']} at 10:00")
    co = ib.core("freia", setup, sugg, pool=list(POOL))
    for key, label in (("first_item", "1st legendary"), ("pair", "core (2)"), ("triple", "core (3)")):
        c = co[key]
        for name in ("best", "suggested"):
            r = c[name]
            log(f"    {label:13s} {name:9s} {ib.fmt(r['items']):40s} score {r['score']:+.3f} "
                f"(phase {r['phase_score']:.3f}, duel11 {r['duel']:+.3f}) clear {r['clear_s']:.1f} s, "
                f"Health {r['hp_left']:.0f}")
        log(f"    -> {c['verdict']} (gap {c['gap']:+.3f})")
    fu = ib.full("freia", setup, sugg, co["triple"]["best"]["items"], pool=list(POOL))
    for name in ("best", "suggested"):
        r = fu[name]
        log(f"    full {name:9s} {ib.fmt(r['items']):60s} score {r['score']:+.3f} "
            f"(phase {r['phase_score']:.3f}, duel16 {r['duel']:+.3f})")
    log(f"    -> {fu['verdict']} (gap {fu['gap']:+.3f}); each item adds {fu['each_item_adds']}")
    out["items"] = {"first_back": fb, "core": co, "full": fu}

    log("\n=== 4. page again, with the sim's sustain build in the duels")
    start = builds["freia"]["start"]
    own = {"start": start, "mid": start + co["triple"]["best"]["items"][:1],
           "core": co["triple"]["best"]["items"][:2], "full": fu["best"]["items"]}
    pages2 = page_pick(base, best, own)
    out["pages_sustain_items"] = pages2
    # Muzzy (2026-12-20): "I think Duelist loadout is likely the best option."
    # His page is kept unless another one beats it by more than a tie.
    page_win = pages2[0]["passive"]
    duel = next(r for r in pages2 if r["passive"] == "duelist")
    if pages2[0]["early_mid"] - duel["early_mid"] < TIE:
        page_win = "duelist"
    out["pick"] = {"page": page_win, "order": base["order"], "route": base["route"],
                   "first_back": fb["best"]["buys"], "core": co["triple"]["best"]["items"],
                   "full": fu["best"]["items"]}
    log(f"  -> best {pages2[0]['passive']} (step 2 said {pick['passive']}); pick {page_win}"
        + (" (Muzzy's Duelist page, tied)" if page_win == "duelist" != pages2[0]["passive"] else ""))

    out["runtime_s"] = round(time.time() - t0)
    log(f"\nruntime {out['runtime_s']} s")
    with open(os.path.join(ib.RESULTS, "freia.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(ib.RESULTS, "freia.log"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(LOG_LINES) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
