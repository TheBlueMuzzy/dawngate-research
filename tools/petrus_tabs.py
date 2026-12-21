"""Petrus: three build tabs -- Armor Bruiser, Scaling, Burst (Muzzy, 2026-12-21).

Muzzy: "I think we need a few build tabs for Petrus. Armor Bruiser, Scaling,
and Burst ... I've basically just been saying things, not doing math."
His notes, used as each tab's rules:
  Armor Bruiser  Adamance ("really good on petrus, but needs an HP item to help
                 the mitigation actually have time to work ... we might want a
                 good armor value overall") + Defiance ("a good HP item to go
                 with the armor build").
  Scaling        the charge-up items, Prosperity + Strife, bought early.
  Burst          the nuke: Potency ("potency is more for nuke build").
Judge (his rule): "i don't care about 'clears' after the first legendary ...
it's just the FIRST clear that really matters" -> after the first back a
build is judged on the gank + the duel only (clear and Health-after-clear
weights 0). Core = first 3 at 11:00 (level-11 duel), full = 6 at 25:00
(level-16 duel); score = (core + full) / 2. Stacks count from buy time
(petrus_identity.py curves). Lockdown (Adamance) now modelled.

Search per tab: required items + greedy fill from the tab's pool + one-swap
rounds (full judge), then the buy order: every choice of the 3 core items
(stacking items first inside a group). Then the first back from the tab's
own components (first_back_in_build rule), and each pick against an enemy
whose damage is mostly physical / mostly magic.

    python tools/petrus_tabs.py   -> results/petrus_tabs.json + .log
"""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import evaluate as ev  # noqa: E402
import item_builds as ib  # noqa: E402
import items as itm  # noqa: E402
import items_search as isr  # noqa: E402
import parallel  # noqa: E402
import petrus_identity as pid  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

TABS = {
    "armor": {"name": "Armor Bruiser", "required": ["Adamance", "Defiance"],
              "pool": ["Glory", "Vengeance", "Equilibrium", "Subjugation", "Hope", "Order", "Preservation",
                       "Decay", "Strife", "Prosperity", "Justice", "Ambition", "Passion", "Inevitability",
                       "Rampancy", "Faith"]},
    "scaling": {"name": "Scaling", "required": ["Prosperity", "Strife"],
                "pool": ["Decay", "Glory", "Rampancy", "Defiance", "Justice", "Faith", "Subjugation",
                         "Vengeance", "Inevitability", "Rebirth", "Stability", "Judgement"]},
    "burst": {"name": "Burst", "required": ["Potency"],
              "pool": ["Decay", "Judgement", "Destruction", "Rage", "Conquest", "Justice", "Supremacy", "Wisdom",
                       "Divinity", "Preservation", "Pain", "Finesse", "Ruin", "Hostility", "Corruption",
                       "Pursuit", "Strife"]},
}
STACKERS = ["Prosperity", "Strife"]      # bought first inside a group (they charge up)
LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(m)


# ------------------------------------------------------------ judge: gank + duel only
def gank_job(setup, level, dt):
    KNOBS["dt"] = dt
    return ev.gank_summary({level: sim.best_gank(setup, level)})


class Judge:
    def __init__(self, setup, phase_name, duel_check, sugg, curves):
        self.setup, self.curves = setup, curves
        self.phase = isr.phase_from_knob(phase_name)
        self.checks = ib.make_checks(setup, duel_check, sugg)
        self.refs = {}
        for dt in ib.STEPS:
            KNOBS["dt"] = dt
            self.refs[dt] = isr.PhaseRef(self.phase, dict(setup, items=[], consumables=[]))
        KNOBS["dt"] = 0.025

    def setups(self, order, owned):
        vim_pts, kill_pts, fb_t = self.curves
        s, _ = pid.buy_setup(self.setup, order, vim_pts, kill_pts, fb_t)
        return dict(s, items=list(owned), consumables=[], kills0=self.phase.kills0)

    def score(self, rows):
        """rows: [(buy order of all 6, items owned now)]"""
        ss = [self.setups(o, own) for o, own in rows]
        gj = [(s, self.phase.level, dt) for s in ss for dt in ib.STEPS]
        dj = [(s, c, dt) for s in ss for c in self.checks for dt in ib.STEPS]
        g = pmap(gank_job, gj)
        d = pmap(ib.duel_job, dj)
        n, m = len(ib.STEPS), len(self.checks) * len(ib.STEPS)
        out = []
        for i, (o, own) in enumerate(rows):
            gp = float(np.mean([ev.gank_part(g[i * n + k], self.refs[ib.STEPS[k]]) for k in range(n)]))
            du = float(np.mean(d[i * m:(i + 1) * m]))
            out.append({"items": list(own), "gank": round(gp, 4), "duel": round(du, 4),
                        "score": round((gp + du) / 2, 4)})
        return out


def full_rows(builds):
    return [(b, b) for b in builds]


def search(tab, full_j):
    req, pool = list(tab["required"]), [p for p in tab["pool"] if p not in tab["required"]]
    build = list(req)
    while len(build) < 6:
        cands = [c for c in pool if c not in build and not isr.same_passive_clash(build + [c])]
        res = full_j.score(full_rows([build + [c] for c in cands]))
        best = max(range(len(cands)), key=lambda i: res[i]["score"])
        build.append(cands[best])
        log(f"  add {cands[best]:13s} {res[best]['score']:+.3f}")
    cur = full_j.score(full_rows([build]))[0]
    for _ in range(3):
        tries = []
        for i, old in enumerate(build):
            if old in req:
                continue
            for c in pool:
                if c in build:
                    continue
                nb = build[:i] + [c] + build[i + 1:]
                if not isr.same_passive_clash(nb):
                    tries.append(nb)
        res = full_j.score(full_rows(tries))
        j = max(range(len(res)), key=lambda k: res[k]["score"])
        if res[j]["score"] <= cur["score"] + 1e-4:
            break
        log(f"  swap -> {tries[j]} {res[j]['score']:+.3f} (was {cur['score']:+.3f})")
        build, cur = tries[j], res[j]
    return build, cur


def stack_first(group):
    return sorted(group, key=lambda n: (n not in STACKERS, group.index(n)))


def order(build, core_j, full_j):
    orders = []
    for core3 in itertools.combinations(build, 3):
        rest = [n for n in build if n not in core3]
        orders.append(stack_first(list(core3)) + stack_first(rest))
    c = core_j.score([(o, o[:3]) for o in orders])
    f = full_j.score([(o, o) for o in orders])
    rows = [{"order": o, "core": ci, "full": fi, "score": round((ci["score"] + fi["score"]) / 2, 4)}
            for o, ci, fi in zip(orders, c, f)]
    rows.sort(key=lambda r: -r["score"])
    return rows


def damage_mix(setup, order_, sugg, curves, ratio):
    """Full-phase duel only, enemy ability (magic) damage = ratio x its basic attack damage."""
    old = KNOBS["enemy_ability_dps_ratio"]
    KNOBS["enemy_ability_dps_ratio"] = ratio
    try:
        j = Judge(setup, "full", KNOBS["duel_checks"][2], sugg, curves)
        return j.score([(order_, order_)])[0]
    finally:
        KNOBS["enemy_ability_dps_ratio"] = old


def main():
    KNOBS["weights"] = {"clear": 0.0, "hp": 0.0, "gank": 1.0}
    setup = dict(ib.setups()["petrus"])
    _, builds = ib.tl.suggested()
    sugg = builds["petrus"]
    P = json.load(open(os.path.join(ib.RESULTS, "petrus_identity.json"), encoding="utf-8"))
    fb_t = 300
    curves = ([tuple(p) for p in P["vim_curve"]], [tuple(p) for p in P["kill_curve"]], fb_t)
    core_j = Judge(setup, "core", KNOBS["duel_checks"][1], sugg["core"], curves)
    full_j = Judge(setup, "full", KNOBS["duel_checks"][2], sugg["full"], curves)
    out = {"note": __doc__.strip(), "tabs": {}}
    yard = P["builds"]["T2 Decay > Glory > Prosperity > Strife"]["items"]
    y = order(yard, core_j, full_j)
    yrow = next(r for r in y if r["order"][:3] == yard[:3]) if any(r["order"][:3] == yard[:3] for r in y) else y[0]
    log(f"yardstick (last card's pick) {yard}: best order {y[0]['order']} {y[0]['score']:+.3f}")
    out["yardstick"] = {"items": yard, "orders": y[:5], "as_sent": yrow}
    for key, tab in TABS.items():
        log(f"== {tab['name']} (required {tab['required']})")
        build, cur = search(tab, full_j)
        rows = order(build, core_j, full_j)
        best = rows[0]
        log(f"  PICK {best['order']} score {best['score']:+.3f}  core {best['core']['score']:+.3f} "
            f"(duel11 {best['core']['duel']:+.3f})  full {best['full']['score']:+.3f} (duel16 {best['full']['duel']:+.3f})")
        for r in rows[1:4]:
            log(f"    also {r['order']} {r['score']:+.3f}")
        phys = damage_mix(setup, best["order"], sugg["full"], curves, 0.33)
        mag = damage_mix(setup, best["order"], sugg["full"], curves, 3.0)
        log(f"  vs mostly-physical enemy duel16 {phys['duel']:+.3f} / mostly-magic {mag['duel']:+.3f}")
        allowed = set()
        for n in best["order"][:3]:
            allowed |= set(itm.components(n))
        fb = ib.first_back("petrus", setup, sugg["core"][0], allowed=allowed)
        log(f"  first back {fb['best']['buys']} ({fb['best']['score']:+.3f}); allowed {sorted(allowed)}")
        out["tabs"][key] = {"name": tab["name"], "required": tab["required"], "build": build,
                            "pick": best, "orders": rows[:5], "vs_physical": phys, "vs_magic": mag,
                            "first_back": fb["best"]}
    json.dump(out, open(os.path.join(ib.RESULTS, "petrus_tabs.json"), "w", encoding="utf-8"), indent=1, default=str)
    open(os.path.join(ib.RESULTS, "petrus_tabs.log"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
