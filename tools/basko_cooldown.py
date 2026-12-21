"""Basko as a cooldown bruiser (Muzzy, 2026-12-21: "get his cooldowns low so
he can cycle his abilities better. that Q is empowered after weaving in other
abilities. bruiser with cooldowns.").

    python tools/basko_cooldown.py   -> results/basko_cooldown.json + .log

Why Haste is the clever lever for Basko:
  * Revolt (Q) is 3 s and never gets shorter by rank; it is only EMPOWERED
    (65-205 +80% Power, applies on-hit) if W or E was used in the 3 s before.
    So the strong Q comes as often as W and E come back: Haste on W (14-10 s)
    and E (10 s, two casts) is what buys more strong Qs.
  * Haste is also his attack speed (0.6 a point), so one stat does both.
  * Underdog: below 50% Health he gets +35% of the stat he spent most vim on.
    A Haste build turns it into +35% Haste exactly when he is fighting.
  * Item passives that ride on casting: Justice (+20% Haste after each
    ability), Conquest (next basic after an ability hits hard), on-hit items
    fire on every empowered Q too (Ruin, Finesse, Betrayal...).

Same steps and judges as tools/item_builds.py (first back, core, full; gaps
under 0.04 are ties), with Basko's guide page / route / order, but the search
may only pick from POOL (Haste + a bruiser stat). Yardsticks scored by the
same judges: the game's suggested build and the current Sim's pick (the
open search: Decay > Vengeance > Prosperity ...). Then: which ability to max
after level 5 with the new build (the guide still uses the untested shortcut).
"""
import itertools
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import basko as bk  # noqa: E402
import gamedata  # noqa: E402
import item_builds as ib  # noqa: E402
import items as itm  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
from compare_haste_armor import STEPS  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

TIE = 0.04
# Haste legendaries that also give a bruiser stat (Health, Armor, MR) or that
# pay off on casting. Left out: Mastery/magic items (Chaos, Resonance,
# Potency), pure-attacker or movement items with nothing modelled for him
# (Insight, Duress, Fluidity, Impulse).
POOL = {
    "Justice": "Health 200, Power 30, Haste 20 + Power Overwhelming (+20% Haste for 3 s after each ability)",
    "Zeal": "Health 200, Haste 40 + Fast Forward (basic attacks cut cooldowns 0.5 s, half vs creatures)",
    "Fate": "Health 200, Haste 50 + shrapnel on basic attacks",
    "Rebirth": "Health 400, Regen 25, Haste 35 + Ashborn (heal when low)",
    "Creation": "Health 300, Regen 30, Haste 30 + 30% more healing",
    "Vibrance": "Health 400, Regen 45, Haste 25 (more Regen when hurt)",
    "Grace": "Health 200, Haste 35",
    "Influence": "Health 335, Haste 35, 5% move",
    "Harmony": "Health 325, Haste 20",
    "Furor": "Health 125, Haste 30 + Windstrike",
    "Equilibrium": "Armor 80, Haste 30 + Subdue",
    "Subjugation": "Armor 55, MR 35, Haste 25 + Power Lock",
    "Ambition": "Power 25, Haste 25, Armor 25, Lifedrain 10% (+ more when hurt)",
    "Stability": "Health 300, MR 30, Haste 20",
    "Momentum": "MR 25, Power 25, Haste 25",
    "Betrayal": "MR 35, Power 30, Haste 20 + Contempt (on-hit)",
    "Conquest": "Power 30, Haste 25 + Aftermath (basic after an ability +70 +120% Power)",
    "Ruin": "Power 25, Haste 35 + Giant Killer (on-hit)",
    "Finesse": "Power 30, Haste 30 + Exploit Weakness (on-hit)",
    "Pursuit": "Power 45, Haste 25",
    "Corruption": "Power 20, Haste 40",
}
CURRENT_SIM = ["Decay", "Vengeance", "Prosperity", "Creation", "Rebirth", "Strife"]   # site Sim's pick today

ITEMS = {i["name"]: i for i in json.load(open(os.path.join(gamedata.ROOT, "data", "items.json"), encoding="utf-8"))}
LOG = []


def log(msg=""):
    print(msg, flush=True)
    LOG.append(msg)


def parts(name):
    out = set()
    for p in ITEMS[name]["builds_from"]:
        out |= {p} | parts(p)
    return out


ALLOWED_PARTS = set().union(*(parts(n) for n in POOL))


def haste_of(build):
    return sum(ITEMS[n]["stats"].get("Haste", 0) for n in build)


def rhythm(setup, build, level=16, max_order=None):
    """Cooldowns at `level` with the build's Haste (no Justice burst), and in
    the level-16 duel: casts and empowered Qs per 10 s."""
    r = bk.ranks_at(setup["order"], level, max_order or setup.get("max_order"))
    h = haste_of(build)
    cut = 100.0 / (100.0 + bk.CD_RATIO * h)
    cds = {"Q": round(bk.Q_CD * cut, 2), "W": round(bk.cd_value(bk.W_CD, r["W"]) * cut, 2),
           "E": round(bk.E_CD * cut, 2)}
    chk = dict(KNOBS["duel_checks"][2], enemy_vim=sum(itm.full_cost(n) for n in build))
    d = lg.run_duel(dict(setup, items=list(build), consumables=[]), chk, "finisher")
    per10 = 10.0 / max(d["ttk"], 0.1)
    return {"haste": h, "cooldowns_16": cds, "duel_s": round(d["ttk"], 1),
            "q_casts": d["casts"]["Q"], "q_empowered": d["q_emp"],
            "empowered_q_per_10s": round(d["q_emp"] * per10, 2),
            "abilities_per_10s": round(sum(d["casts"].values()) * per10, 2)}


def show(name, r):
    log(f"    {name:12s} {ib.fmt(r['items']):62s} score {r['score']:+.3f} "
        f"(phase {r['phase_score']:.3f}, duel {r['duel']:+.3f})")


def max_orders(setup, core3, full6, sugg):
    """Every max order, judged on core (level 11) and full (level 16)."""
    orders = ["".join(p) for p in itertools.permutations("QWE")]
    per = {o: {} for o in orders}
    for phase_name, items, chk, yard in (("core", core3, KNOBS["duel_checks"][1], sugg["core"][:3]),
                                         ("full", full6, KNOBS["duel_checks"][2], sugg["full"])):
        judge = ib.PhaseJudge(setup, phase_name, ib.make_checks(setup, chk, yard))
        setups = [dict(setup, max_order=o, items=list(items), consumables=[]) for o in orders]
        jobs = [(judge.phase, judge.refs[dt], s, dt) for s in setups for dt in STEPS]
        res = pmap(ib.judge_job, jobs)
        n = len(STEPS)
        for i, o in enumerate(orders):
            ph = float(np.mean([r["score"] for r in res[i * n:(i + 1) * n]]))
            duel = ib.duel_scores(setups[i], [items], judge.checks)[0]
            per[o][phase_name] = {"phase": round(ph, 4), "duel": round(duel, 4), "score": round((ph + duel) / 2, 4)}
    rows = sorted(({"max_order": o, "score": round((per[o]["core"]["score"] + per[o]["full"]["score"]) / 2, 4),
                    **per[o]} for o in orders), key=lambda r: -r["score"])
    return rows


def main():
    t0 = time.time()
    setup = ib.setups()["basko"]
    _, builds = ib.tl.suggested()
    raw = json.load(open(os.path.join(gamedata.ROOT, "data", "suggested_builds.json"), encoding="utf-8"))["shapers"]["basko"]
    sugg = {"core": raw["core"], "full": builds["basko"]["full"]}
    out = {"note": __doc__.strip(), "pool": POOL, "tie_gap": TIE, "setup": {k: setup[k] for k in ("order", "route")},
           "page": ib.PICK["basko"]}
    log(f"=== Basko cooldown bruiser: {ib.PICK['basko']} page, order {setup['order']}, pool {len(POOL)} items")

    log("\n=== 1. first back (only parts of pool items)")
    fb = ib.first_back("basko", setup, raw["core"][0], allowed=ALLOWED_PARTS)
    for name, r in (("best", fb["best"]), ("suggested", fb["suggested"])):
        log(f"    {name:9s} {ib.fmt(r['buys']):28s} score {r['score']:+.3f} (loop {r['loop_part']:+.3f}, "
            f"duel8 {r['duel8']:+.3f}) Farm {r['farm_by_10']}, Health {r['health_10']} at 10:00")
    log(f"    top5 {[(x['buys'], x['score']) for x in fb['top5']]}")

    log("\n=== 2. core")
    co = ib.core("basko", setup, sugg, pool=list(POOL))
    for key in ("first_item", "pair", "triple"):
        for name in ("best", "suggested"):
            show(f"{key[:6]} {name[:4]}", co[key][name])
    log(f"    pair top5 {[(p['items'], p['score']) for p in co['pair']['top5']]}")

    log("\n=== 3. full")
    fu = ib.full("basko", setup, sugg, co["triple"]["best"]["items"], pool=list(POOL))
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], sugg["full"]))
    cur = judge.score([CURRENT_SIM])[0]
    show("cooldown", fu["best"])
    show("game", fu["suggested"])
    show("sim today", cur)
    log(f"    each item adds {fu['each_item_adds']}")

    log("\n=== 4. rhythm at level 16 (level-16 duel)")
    rh = {}
    for name, b in (("cooldown", fu["best"]["items"]), ("game", sugg["full"]), ("sim today", CURRENT_SIM)):
        rh[name] = rhythm(setup, b)
        log(f"    {name:10s} {rh[name]}")

    log("\n=== 5. which ability to max after level 5 (cooldown build)")
    mo = max_orders(setup, co["triple"]["best"]["items"], fu["best"]["items"], sugg)
    for r in mo:
        log(f"    {r['max_order']} {r['score']:+.3f}  core {r['core']['score']:+.3f}  full {r['full']['score']:+.3f}")
    best_mo = mo[0]["max_order"]
    rh["cooldown, best max order"] = rhythm(setup, fu["best"]["items"], max_order=best_mo)
    log(f"    rhythm with {best_mo}: {rh['cooldown, best max order']}")

    out.update(first_back=fb, core=co, full=fu, sim_today_full=cur, rhythm=rh, max_orders=mo,
               pick={"first_back": fb["best"]["buys"], "core": co["triple"]["best"]["items"],
                     "full": fu["best"]["items"], "max_order": best_mo})
    out["runtime_s"] = round(time.time() - t0)
    log(f"\nruntime {out['runtime_s']} s")
    with open(os.path.join(ib.RESULTS, "basko_cooldown.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(ib.RESULTS, "basko_cooldown.log"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(LOG) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
