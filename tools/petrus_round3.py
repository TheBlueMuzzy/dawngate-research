"""Petrus tabs, round 3 (Muzzy, 2026-12-21):
 1 Glory: "good if I'm tanky with high haste because I can spam my abilities to
   stay near them (the jump stun), and keep burning them ... good in team fights
   because it hits everyone around me ... good for split pushing ... figure out
   how much DPS it adds based on the build". -> Glory swapped into each tab's
   build (best slot), its damage per second in the level-16 duel and per enemy
   standing in the aura at 25:00, and a "Glory tank" tab searched (Glory +
   Strife + Prosperity required, pool = tank / Haste items).
 2 Judgement: "if i have things that do magic damage AND that triggers
   Judgement, then okay. If not ... it only shreds armor. you figure it out" ->
   Judgement swapped for each pool item in Scaling and Burst.
 3 Adamance: "better once I have more armor, so it can come later" -> Adamance
   at every buy position in Armor Bruiser, and with one more Armor item.
Same judges as petrus_tabs (gank + duel after the first back, buy-time stacks).

    python tools/petrus_round3.py -> results/petrus_round3.json + .log
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import item_builds as ib  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
import petrus_identity as pid  # noqa: E402
import petrus_tabs as pt  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(m)


def duel_detail_job(setup, check, dt):
    KNOBS["dt"] = dt
    r = lg.run_duel(setup, check, "opener")
    return {k: r[k] for k in ("ttk", "dealt", "glory", "won")}


class Ctx:
    def __init__(self):
        KNOBS["weights"] = {"clear": 0.0, "hp": 0.0, "gank": 1.0}
        P = json.load(open(os.path.join(ib.RESULTS, "petrus_identity.json"), encoding="utf-8"))
        self.curves = ([tuple(p) for p in P["vim_curve"]], [tuple(p) for p in P["kill_curve"]], 300)
        self.setup = dict(ib.setups()["petrus"])
        _, b = ib.tl.suggested()
        self.sugg = b["petrus"]
        self.core_j = pt.Judge(self.setup, "core", KNOBS["duel_checks"][1], self.sugg["core"], self.curves)
        self.full_j = pt.Judge(self.setup, "full", KNOBS["duel_checks"][2], self.sugg["full"], self.curves)

    def score(self, orders):
        c = self.core_j.score([(o, o[:3]) for o in orders])
        f = self.full_j.score([(o, o) for o in orders])
        return [{"order": o, "core": ci["score"], "full": fi["score"], "duel16": fi["duel"],
                 "score": round((ci["score"] + fi["score"]) / 2, 4)} for o, ci, fi in zip(orders, c, f)]

    def stats25(self, order):
        s, _ = pid.buy_setup(self.setup, order, *self.curves)
        eng = sim.make_engine(dict(s, items=order, consumables=[], kills0=250), level=16, t=1500)
        st = eng.stats()
        return {k: round(getattr(st, k)) for k in ("max_hp", "armor", "mr", "power", "haste")}

    def duel_detail(self, order):
        chk = self.full_j.checks[0]
        s = dict(self.full_j.setups(order, order), kills0=KNOBS["duel_checks"][2]["creature_kills"])
        r = pmap(duel_detail_job, [(s, chk, dt) for dt in ib.STEPS])
        ttk = float(np.mean([x["ttk"] for x in r]))
        dealt = float(np.mean([x["dealt"] for x in r]))
        glory = float(np.mean([x["glory"] for x in r]))
        return {"ttk": round(ttk, 2), "dps": round(dealt / ttk), "glory_dps": round(glory / ttk),
                "glory_share": round(glory / dealt, 3) if dealt else 0}


def best_swap(ctx, order, new, keep):
    tries = [order[:i] + [new] + order[i + 1:] for i, n in enumerate(order) if n not in keep and new not in order]
    res = ctx.score(tries)
    return sorted(res, key=lambda r: -r["score"])


def main():
    ctx = Ctx()
    D = json.load(open(os.path.join(ib.RESULTS, "petrus_tabs_detail.json"), encoding="utf-8"))
    T = json.load(open(os.path.join(ib.RESULTS, "petrus_tabs.json"), encoding="utf-8"))
    picks = {k: v["order"] for k, v in D.items()}
    out = {"note": __doc__.strip(), "picks": picks}
    base = {k: ctx.score([o])[0] for k, o in picks.items()}
    for k, r in base.items():
        log(f"{k:8s} {r['order']} {r['score']:+.3f} (duel16 {r['duel16']:+.3f}) {ctx.duel_detail(r['order'])}")
    out["base"] = base

    # ---- 1 Glory
    log("== 1 Glory")
    enemy = lg.make_enemy(16, sum(ib.itm.full_cost(n) for n in ctx.sugg["full"]))
    out["glory"] = {}
    for k in ("armor", "scaling", "burst"):
        rows = best_swap(ctx, picks[k], "Glory", T["tabs"][k]["required"])
        b = rows[0]
        sold = [n for n in picks[k] if n not in b["order"]][0]
        st = ctx.stats25(b["order"])
        aura = (20 + 0.015 * st["max_hp"]) * 100 / (100 + enemy.mr)
        dd = ctx.duel_detail(b["order"])
        log(f"  {k:8s} Glory for {sold:12s} {b['score']:+.3f} vs {base[k]['score']:+.3f} ({b['score'] - base[k]['score']:+.3f})"
            f"  duel {dd}  aura per enemy {aura:.0f}/s (HP {st['max_hp']}, enemy MR {enemy.mr:.0f})")
        out["glory"][k] = {"sell": sold, "row": b, "duel": dd, "aura_per_enemy_dps": round(aura), "stats25": st}
    gt = {"name": "Glory tank", "required": ["Glory", "Strife", "Prosperity"],
          "pool": ["Justice", "Subjugation", "Rebirth", "Decay", "Defiance", "Stability", "Faith", "Equilibrium",
                   "Zeal", "Influence", "Grace", "Rampancy", "Adamance", "Judgement"]}
    log("  search Glory tank (Glory + Strife + Prosperity, tank / Haste pool)")
    build, _ = pt.search(gt, ctx.full_j)
    rows = pt.order(build, ctx.core_j, ctx.full_j)
    g = rows[0]
    dd = ctx.duel_detail(g["order"])
    st = ctx.stats25(g["order"])
    log(f"  GLORY TANK {g['order']} {g['score']:+.3f} (duel16 {g['full']['duel']:+.3f}) {dd} stats25 {st}")
    out["glory_tank"] = {"pick": g, "duel": dd, "stats25": st, "orders": rows[:5]}

    # ---- 2 Judgement
    log("== 2 Judgement")
    out["judgement"] = {}
    for k in ("scaling", "burst"):
        o = picks[k]
        pool = [p for p in T["tabs"][k]["build"] + pt.TABS[k]["pool"] if p not in o and p != "Glory"]
        pool = list(dict.fromkeys(pool))
        i = o.index("Judgement")
        res = ctx.score([o[:i] + [p] + o[i + 1:] for p in pool])
        res.sort(key=lambda r: -r["score"])
        log(f"  {k:8s} with Judgement {base[k]['score']:+.3f}; best without: "
            + ", ".join(f"{[n for n in r['order'] if n not in o][0]} {r['score']:+.3f}" for r in res[:4]))
        out["judgement"][k] = res[:6]

    # ---- 3 Adamance
    log("== 3 Adamance timing")
    o = [n for n in picks["armor"] if n != "Adamance"]
    variants = {"as is": o}
    for extra in ("Glory", "Equilibrium", "Vengeance", "Hope"):
        variants[f"{extra} for Ambition"] = [extra if n == "Ambition" else n for n in o]
    out["adamance"] = {}
    for name, rest in variants.items():
        orders = [rest[:p] + ["Adamance"] + rest[p:] for p in range(6)]
        res = ctx.score(orders)
        for r in res:
            r["armor_when_bought"] = None
        line = "  ".join(f"#{p + 1} {r['score']:+.3f}" for p, r in enumerate(res))
        best = max(res, key=lambda r: r["score"])
        st = ctx.stats25(best["order"])
        log(f"  {name:22s} Adamance {line}  | best {best['order']} armor25 {st['armor']}")
        out["adamance"][name] = {"by_position": res, "best": best, "stats25": st}
    json.dump(out, open(os.path.join(ib.RESULTS, "petrus_round3.json"), "w", encoding="utf-8"), indent=1, default=str)
    open(os.path.join(ib.RESULTS, "petrus_round3.log"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
