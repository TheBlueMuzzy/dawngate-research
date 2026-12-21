"""Petrus Burst tab, re-searched on Muzzy's definition (2026-12-21):
"the burst build should be high dmg output on hit with my Q and items that
reduce their resistances so the hit is stronger." No Glory ("glory is
literally a slow burn"). Judgement stays ("yes. fits my 2").

Judge = kill speed: time to kill the duel enemy (R as opener: the combo + the
autos in between), at level 11 with the first 3 items and at level 16 with
all 6; score = mean of 3 s / kill time (1.0 = a kill in 3 s). First tried:
Health taken in the first 3 s, but every candidate killed inside 3 s (the
measure maxed out at 1.0), so kill time it is; burst3 still reported. The even
enemy of the item search (same for every build). Duel survival and kill time
are reported, not scored. Rage's Furious Assault now modelled (pierces 50% of
the duel enemy's item Armor/MR).

    python tools/petrus_burst.py -> results/petrus_burst.json + .log
"""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import item_builds as ib  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
import petrus_round3 as r3  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402
import items_search as isr  # noqa: E402

REQUIRED = ["Potency", "Judgement"]
POOL = ["Destruction", "Rage", "Decay", "Supremacy", "Wisdom", "Divinity", "Assimilation", "Conquest", "Justice",
        "Preservation", "Adamance", "Pain", "Hostility", "Corruption", "Dominance", "Finesse", "Ruin", "Pursuit"]
LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(m)


def burst_job(setup, check, dt):
    KNOBS["dt"] = dt
    r = lg.run_duel(setup, check, "opener")
    return r["burst3"], r["ttk"], r["margin"]


class Burst:
    def __init__(self, ctx):
        self.ctx = ctx

    def score(self, orders):
        jobs = []
        for o in orders:
            for j, own, idx in ((self.ctx.core_j, o[:3], 1), (self.ctx.full_j, o, 2)):
                s = dict(j.setups(o, own), kills0=KNOBS["duel_checks"][idx]["creature_kills"])
                jobs += [(s, j.checks[0], dt) for dt in ib.STEPS]
        res = pmap(burst_job, jobs)
        n = len(ib.STEPS)
        out = []
        for i, o in enumerate(orders):
            c = res[(2 * i) * n:(2 * i + 1) * n]
            f = res[(2 * i + 1) * n:(2 * i + 2) * n]
            b11, b16 = float(np.mean([x[0] for x in c])), float(np.mean([x[0] for x in f]))
            t11, t16 = float(np.mean([x[1] for x in c])), float(np.mean([x[1] for x in f]))
            out.append({"order": o, "burst11": round(b11, 4), "burst16": round(b16, 4),
                        "ttk11": round(t11, 2), "ttk16": round(t16, 2),
                        "margin16": round(float(np.mean([x[2] for x in f])), 4),
                        "score": round((3.0 / t11 + 3.0 / t16) / 2, 4)})
        return out


def main():
    ctx = r3.Ctx()
    B = Burst(ctx)
    old = ["Potency", "Destruction", "Decay", "Strife", "Judgement", "Justice"]
    base = B.score([old])[0]
    log(f"last card's Burst {old}: {base}")
    build = list(REQUIRED)
    while len(build) < 6:
        cands = [c for c in POOL if c not in build and not isr.same_passive_clash(build + [c])]
        res = B.score([build + [c] for c in cands])
        k = max(range(len(cands)), key=lambda i: res[i]["score"])
        build.append(cands[k])
        log(f"  add {cands[k]:13s} {res[k]['score']:.3f}")
    cur = B.score([build])[0]
    for _ in range(3):
        tries = [build[:i] + [c] + build[i + 1:] for i, n in enumerate(build) if n not in REQUIRED
                 for c in POOL if c not in build and not isr.same_passive_clash(build[:i] + [c] + build[i + 1:])]
        res = B.score(tries)
        j = max(range(len(res)), key=lambda k: res[k]["score"])
        if res[j]["score"] <= cur["score"] + 1e-4:
            break
        log(f"  swap -> {tries[j]} {res[j]['score']:.3f}")
        build, cur = tries[j], res[j]
    orders = []
    for core3 in itertools.combinations(build, 3):
        orders.append(list(core3) + [n for n in build if n not in core3])
    rows = sorted(B.score(orders), key=lambda r: -r["score"])
    best = rows[0]
    st = ctx.stats25(best["order"])
    log(f"PICK {best}  stats25 {st}")
    for r in rows[1:4]:
        log(f"  also {r}")
    # first back from the core's parts
    allowed = set()
    for n in best["order"][:3]:
        allowed |= set(ib.itm.components(n))
    fb = ib.first_back("petrus", ctx.setup, ctx.sugg["core"][0], allowed=allowed)
    log(f"first back {fb['best']['inventory']} ({fb['best']['score']:+.3f})")
    # alt final: Faith (MR) / Stability (CC): which sell keeps the most burst
    alt = {}
    for a in ("Faith", "Stability"):
        tries = [best["order"][:i] + [a] + best["order"][i + 1:] for i, n in enumerate(best["order"]) if n not in REQUIRED]
        res = sorted(B.score(tries), key=lambda r: -r["score"])
        sold = [n for n in best["order"] if n not in res[0]["order"]][0]
        alt[a] = {"sell": sold, **res[0]}
        log(f"alt {a}: sell {sold} burst {res[0]['score']:.3f} margin16 {res[0]['margin16']:+.3f}")
    json.dump({"note": __doc__.strip(), "old": base, "pick": best, "orders": rows[:6], "stats25": st,
               "first_back": fb["best"], "alt": alt},
              open(os.path.join(ib.RESULTS, "petrus_burst.json"), "w", encoding="utf-8"), indent=1, default=str)
    open(os.path.join(ib.RESULTS, "petrus_burst.log"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
