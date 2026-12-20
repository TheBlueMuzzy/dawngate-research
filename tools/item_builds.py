"""
Best item path AFTER the first clear, per shaper, vs the game's suggested
build (Muzzy, 2026-12-20: "clear and explore the best possible build to see
if it's different from the base suggested builds after the clear").

    python tools/item_builds.py      -> results/item_builds.json + .log

Fixed: the start (Resilience + 3 Vitality Potions), and each shaper's page,
route and ability order exactly as tools/guide_data.py uses them.

Three phases, each searched, and the suggested build put through the very
same judges:

  first back  what to buy at the first recall (after clear + gank), with the
              vim he has then (from second_loop.run). One or two basic or
              advanced items (items_search.first_back_options).
              Judges: the second loop up to 10:00 (Farm vim, XP, Health at
              10:00, each compared with buying nothing; loop part = mean of
              vim gain share, XP gain share, Health-share difference;
              later recalls buy nothing, so all are judged on the same
              footing) and the level-8 duel
              (three_loadouts MID_CHECK) with what he owns after the buy.
  core        the first 2 legendaries (every pair tried), in buy order, then
              the 3rd. Judges: the core phase (items_search: clear + gank at
              level 9, 11:00) and the level-11 duel (knobs duel_checks).
  full        6 legendaries: greedy add + one-at-a-time swaps
              (as items_search.best_full), started from the best core and
              from the suggested core. Judges: the full phase (level 16,
              25:00) and the level-16 duel.

Duels: the enemy is the same for every build tried (enemy_vim = what the
suggested build costs in that phase), and its damage is set so that the
suggested build ends the duel even (margin 0); "even" and "tank" (2x Health)
enemy, averaged. So a duel number is "Health share left above the suggested
build in the same fight".
Score of a phase = (phase judge + duel) / 2; first back: (loop part + duel) / 2.
Every number is the mean over three time steps (0.05 / 0.025 / 0.0125 s).
Gaps under 0.04 are ties (Muzzy's rule).
"""
import collections
import itertools
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gamedata  # noqa: E402
import items as itm  # noqa: E402
import items_search as isr  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
import second_loop as sl  # noqa: E402
import three_loadouts as tl  # noqa: E402
from compare_haste_armor import STEPS  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
TIE = 0.04
# = tools/guide_data.py (and site/src/guide.ts PICK)
PICK = {"basko": "warden", "petrus": "ravager", "salous": "warden"}
ORDERS = {"basko": "QEWQQ", "petrus": "EQWQQ", "salous": "WQWEW"}
TOP_PAIRS_FOR_THIRD = 5

LOG_LINES = []


def log(msg=""):
    print(msg, flush=True)
    LOG_LINES.append(msg)


def setups():
    """Each shaper's setup: suggested start, guide page, guide route + order."""
    ro = json.load(open(os.path.join(RESULTS, "route_order.json"), encoding="utf-8"))
    routes = {"basko": ro["basko"]["current"]["route"], "petrus": ro["petrus"]["current"]["route"],
              "salous": ro["salous"]["best"]["route"]}
    out = {}
    for sh, base in tl.bases().items():
        out[sh] = dict(base, page=tl.HIS[PICK[sh]][1], passive=(PICK[sh],), order=ORDERS[sh], route=routes[sh])
    return out


def verdict(best_items, sugg_items, best_score, sugg_score, ordered=False):
    """"same" (identical items), "tie" (gap < 0.04) or "different"."""
    same = list(best_items) == list(sugg_items) if ordered else \
        collections.Counter(best_items) == collections.Counter(sugg_items)
    gap = best_score - sugg_score
    word = "same" if same else ("tie" if abs(gap) < TIE else "different")
    return {"verdict": word, "gap": round(gap, 4)}


def inventory_diff(after, before):
    """Items in `after` that were not in `before` (a multiset difference)."""
    left = collections.Counter(before)
    out = []
    for n in after:
        if left[n]:
            left[n] -= 1
        else:
            out.append(n)
    return out


def buy_cost(owned, buys):
    """Vim the buys cost in order (components he owns are used)."""
    cost = 0
    for b in buys:
        cost += isr.upgrade_cost(b, owned)
        owned = isr.apply_buy(owned, b)
    return round(cost)


# ------------------------------------------------------------ workers (top level for pmap)
def total_xp(level, xp_in_level):
    """All XP earned: the sim's `xp` starts again from 0 at every level."""
    return sum(KNOBS["xp_to_next_level"][:level - 1]) + xp_in_level


def loop_job(setup, buys, dt):
    KNOBS["dt"] = dt
    r = sl.run(dict(setup), None, buys=buys)
    out = {k: r[k] for k in ("level", "kills", "vim_total", "hp", "max_hp", "items", "recalls_loop2")}
    out["xp"] = total_xp(r["level"], r["xp"])
    return out


def judge_job(phase, ref, setup, dt):
    KNOBS["dt"] = dt
    r = isr.judge(phase, ref, setup)
    return isr.summary(r)


def duel_job(setup, check, dt):
    return lg.duel(setup, check, dt)["margin"]


# ------------------------------------------------------------ duels
def make_checks(setup, base_check, sugg_items):
    """Even + tank enemy, same for every build, even vs the suggested build."""
    out = []
    for hpm in (1.0, 2.0):
        c = dict(base_check, hp_mult=hpm, enemy_vim=sum(itm.full_cost(n) for n in sugg_items))
        c["dmg_mult"] = lg.calibrate(dict(setup, items=list(sugg_items), consumables=[]), c)
        out.append(c)
    return out


def duel_scores(setup, invs, checks):
    """Mean duel margin (even + tank, 3 steps) for each inventory."""
    jobs = [(dict(setup, items=list(inv), consumables=[]), c, dt) for inv in invs for c in checks for dt in STEPS]
    res = pmap(duel_job, jobs)
    k = len(checks) * len(STEPS)
    return [float(np.mean(res[i * k:(i + 1) * k])) for i in range(len(invs))]


# ------------------------------------------------------------ phase judge (core / full)
class PhaseJudge:
    def __init__(self, setup, phase_name, checks):
        self.setup, self.checks = setup, checks
        self.phase = isr.phase_from_knob(phase_name)
        self.refs = {}
        for dt in STEPS:
            KNOBS["dt"] = dt
            self.refs[dt] = isr.PhaseRef(self.phase, dict(setup, items=[], consumables=[]))
        KNOBS["dt"] = 0.025

    def score(self, invs):
        invs = [list(i) for i in invs]
        jobs = [(self.phase, self.refs[dt], dict(self.setup, items=inv, consumables=[]), dt)
                for inv in invs for dt in STEPS]
        res = pmap(judge_job, jobs)
        duels = duel_scores(self.setup, invs, self.checks)
        out = []
        n = len(STEPS)
        for i, inv in enumerate(invs):
            runs = res[i * n:(i + 1) * n]
            m = {k: float(np.mean([r[k] for r in runs])) for k in runs[0] if k != "tactic"}
            m["duel"] = duels[i]
            m["phase_score"] = m.pop("score")
            m["score"] = (m["phase_score"] + m["duel"]) / 2.0
            out.append({"items": inv, **{k: round(v, 4) for k, v in m.items()}})
        return out


def best_of(rows):
    return max(rows, key=lambda r: r["score"])


# ------------------------------------------------------------ first back
def first_back(sh, setup, sugg_core0, allowed=None):
    """allowed: only buys made of these items may win (the suggested buy is
    still scored, as the yardstick)."""
    start = list(setup["items"])
    # the vim at the first recall: the same for every buy (the first clear and
    # gank do not depend on it); read from a run that buys nothing
    r = sl.run(dict(setup), None, buys=[])
    vim = next(x for x in r["log"] if x["what"] == "recall + shop")["vim_left"]
    sugg_inv, _ = sl.shop(start, sugg_core0, vim)
    sugg_buys = inventory_diff(sugg_inv, start)
    opts = [b for b, _ in isr.first_back_options(start, vim)
            if allowed is None or all(n in allowed for n in b)]
    if sugg_buys not in opts:
        opts.append(sugg_buys)
    jobs = [(setup, b, dt) for b in opts for dt in STEPS]
    res = pmap(loop_job, jobs)
    n = len(STEPS)
    loops = []
    for i in range(len(opts)):
        runs = res[i * n:(i + 1) * n]
        loops.append({"buys": opts[i], "inventory": runs[0]["items"],
                      **{k: float(np.mean([r[k] for r in runs]))
                         for k in ("level", "xp", "kills", "vim_total", "hp", "max_hp")}})
    ref = loops[opts.index([])]
    checks = make_checks(setup, tl.MID_CHECK, sugg_inv)
    duels = duel_scores(setup, [l["inventory"] for l in loops], checks)
    rows = []
    for l, d in zip(loops, duels):
        part = np.mean([l["vim_total"] / ref["vim_total"] - 1.0, l["xp"] / ref["xp"] - 1.0,
                        l["hp"] / l["max_hp"] - ref["hp"] / ref["max_hp"]])
        rows.append({"buys": l["buys"], "inventory": l["inventory"],
                     "cost": buy_cost(start, l["buys"]),
                     "farm_by_10": round(l["kills"], 1), "level_by_10": round(l["level"], 2),
                     "xp_by_10": round(l["xp"]),
                     "vim_by_10": round(l["vim_total"]), "health_10": round(l["hp"]),
                     "loop_part": round(float(part), 4), "duel8": round(d, 4),
                     "score": round(float((part + d) / 2.0), 4)})
    rows.sort(key=lambda r: -r["score"])
    best = next(r for r in rows if allowed is None or all(n in allowed for n in r["buys"]))
    sugg = next(r for r in rows if r["buys"] == sugg_buys)
    return {"vim_at_first_back": round(vim), "best": best, "suggested": sugg, "top5": rows[:5],
            "rank_of_suggested": rows.index(sugg) + 1, "options": len(rows),
            **verdict(best["buys"], sugg["buys"], best["score"], sugg["score"])}


# ------------------------------------------------------------ core
def core(sh, setup, sugg, pool=None):
    """pool: the legendaries the search may pick (default: all of them)."""
    S = sugg["core"]
    first = PhaseJudge(setup, "core", make_checks(setup, KNOBS["duel_checks"][1], S[:1]))
    pair = PhaseJudge(setup, "core", make_checks(setup, KNOBS["duel_checks"][1], S[:2]))
    triple = PhaseJudge(setup, "core", make_checks(setup, KNOBS["duel_checks"][1], S[:3]))
    leg = list(pool) if pool else isr.LEGENDARY
    # the suggested items are scored too (the yardstick), even outside the pool
    singles = {r["items"][0]: r for r in first.score([[n] for n in dict.fromkeys(leg + S[:3])])}
    combos = [list(ab) for ab in itertools.combinations(leg, 2) if not isr.same_passive_clash(list(ab))]
    pairs = pair.score(combos)
    pairs.sort(key=lambda r: -r["score"])
    log(f"   core: {len(leg)} singles, {len(pairs)} pairs scored")
    # buy order: the one that is better on its own goes first
    def ordered(ab):
        return sorted(ab, key=lambda n: -singles[n]["score"])
    thirds = []
    for p in pairs[:TOP_PAIRS_FOR_THIRD]:
        ab = ordered(p["items"])
        cands = [ab + [n] for n in leg if n not in ab and not isr.same_passive_clash(ab + [n])]
        thirds += triple.score(cands)
    best_pair = dict(pairs[0], items=ordered(pairs[0]["items"]))
    best_triple = best_of(thirds)
    s_first = singles[S[0]]
    s_pair = pair.score([S[:2]])[0]
    s_triple = triple.score([S[:3]])[0]
    best_first = best_of([singles[n] for n in leg])
    return {
        "first_item": {"best": best_first, "suggested": s_first,
                       **verdict(best_first["items"], s_first["items"], best_first["score"], s_first["score"])},
        "pair": {"best": best_pair, "suggested": s_pair, "top5": [dict(p, items=ordered(p["items"])) for p in pairs[:5]],
                 "rank_of_suggested": 1 + sum(1 for p in pairs if p["score"] > s_pair["score"]),
                 **verdict(best_pair["items"], S[:2], best_pair["score"], s_pair["score"], ordered=True)},
        "triple": {"best": best_triple, "suggested": s_triple,
                   **verdict(best_triple["items"], S[:3], best_triple["score"], s_triple["score"], ordered=True)},
    }


# ------------------------------------------------------------ full
def grow(judge, build, pool=None):
    """Greedy add to 6, then the best single swap while any helps."""
    build = list(build)
    leg = list(pool) if pool else isr.LEGENDARY
    while len(build) < 6:
        cands = [build + [n] for n in leg if n not in build and not isr.same_passive_clash(build + [n])]
        build = best_of(judge.score(cands))["items"]
    current = judge.score([build])[0]
    while True:
        trials = [build[:i] + [n] + build[i + 1:] for i in range(6) for n in leg
                  if n not in build and not isr.same_passive_clash(build[:i] + [n] + build[i + 1:])]
        best = best_of(judge.score(trials))
        if best["score"] <= current["score"] + 1e-6:
            return current
        log(f"   full: swap -> {best['items']} {best['score']:.4f}")
        build, current = best["items"], best


def full(sh, setup, sugg, best_core3, pool=None):
    full_s = sugg["full"]
    judge = PhaseJudge(setup, "full", make_checks(setup, KNOBS["duel_checks"][2], full_s))
    a = grow(judge, best_core3, pool)
    # with a pool the suggested core may hold items outside it: grow only the best core
    b = a if pool else grow(judge, sugg["core"][:3])
    best = max((a, b), key=lambda r: r["score"])
    s = judge.score([full_s])[0]
    # what each item of the best build adds: take it out and see what is lost
    without = judge.score([[x for x in best["items"] if x != n] for n in best["items"]])
    return {"best": best, "suggested": s, "from_best_core": a, "from_suggested_core": b,
            "each_item_adds": {n: round(best["score"] - w["score"], 4) for n, w in zip(best["items"], without)},
            **verdict(best["items"], full_s, best["score"], s["score"])}


# ------------------------------------------------------------ main
def fmt(items):
    return " > ".join(items) if items else "(nothing)"


def main():
    t0 = time.time()
    S = setups()
    _, builds = tl.suggested()
    sugg_raw = json.load(open(os.path.join(gamedata.ROOT, "data", "suggested_builds.json"), encoding="utf-8"))
    out = {"note": __doc__.strip(), "tie_gap": TIE, "steps": STEPS, "shapers": {}}
    for sh, setup in S.items():
        b = sugg_raw["shapers"][sh]
        sugg = {"core": b["core"], "full": builds[sh]["full"]}
        log(f"\n=== {sh} ({PICK[sh]} page, order {ORDERS[sh]}, route from {setup['route'][0]})")
        t = time.time()
        fb = first_back(sh, setup, b["core"][0])
        log(f"  first back ({fb['vim_at_first_back']} vim, {fb['options']} options):")
        for name, r in (("best", fb["best"]), ("suggested", fb["suggested"])):
            log(f"    {name:9s} {fmt(r['buys']):28s} score {r['score']:+.3f} (loop {r['loop_part']:+.3f}, "
                f"duel8 {r['duel8']:+.3f})  Farm {r['farm_by_10']:.1f}, level {r['level_by_10']:.2f}, "
                f"vim {r['vim_by_10']}, Health {r['health_10']} at 10:00")
        log(f"    -> {fb['verdict']} (gap {fb['gap']:+.3f}); suggested ranks {fb['rank_of_suggested']}/{fb['options']}"
            f"  [{time.time() - t:.0f} s]")
        t = time.time()
        co = core(sh, setup, sugg)
        for key, label in (("first_item", "1st legendary"), ("pair", "core (2)"), ("triple", "core (3)")):
            c = co[key]
            for name in ("best", "suggested"):
                r = c[name]
                log(f"    {label:13s} {name:9s} {fmt(r['items']):40s} score {r['score']:+.3f} "
                    f"(phase {r['phase_score']:.3f}, duel11 {r['duel']:+.3f}) clear {r['clear_s']:.1f} s, "
                    f"Health {r['hp_left']:.0f}")
            log(f"    -> {c['verdict']} (gap {c['gap']:+.3f})")
        log(f"  [{time.time() - t:.0f} s]")
        t = time.time()
        fu = full(sh, setup, sugg, co["triple"]["best"]["items"])
        for name in ("best", "suggested"):
            r = fu[name]
            log(f"    full {name:9s} {fmt(r['items']):60s} score {r['score']:+.3f} "
                f"(phase {r['phase_score']:.3f}, duel16 {r['duel']:+.3f})")
        log(f"    -> {fu['verdict']} (gap {fu['gap']:+.3f}); each item adds {fu['each_item_adds']}  [{time.time() - t:.0f} s]")
        out["shapers"][sh] = {"page": PICK[sh], "order": ORDERS[sh], "route": setup["route"],
                              "first_back": fb, "core": co, "full": fu}
        with open(os.path.join(RESULTS, "item_builds.json"), "w", encoding="utf-8", newline="") as f:
            json.dump(out, f, indent=1, default=str)
    log(f"\nruntime {time.time() - t0:.0f} s")
    out["runtime_s"] = round(time.time() - t0)
    with open(os.path.join(RESULTS, "item_builds.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(RESULTS, "item_builds.log"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(LOG_LINES) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
