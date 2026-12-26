# The best KILL build for Viridian, with Muzzy's build of 2026-12-25 as the one to beat. About a minute.
# python tools/viridian_kill_search.py [armor]   -> results/viridian_kill_armor_<armor>.json
# armor = how much of the sim enemy's bought Armor counts (default 0.4). In his match the five enemies had 80-90 Armor on
# average from 15:00 on; the sim's enemy has 132 at 25:00 with 1.0 and about 90 with 0.4. 0 = a carry with no Armor items.
# 1. Climb: from several starting builds, try every legendary in every slot and every two buys the other way round,
#    keep the best, repeat until nothing helps (coarse time step, average enemy).
# 2. The best few, his and the guide's then play all 27 situations (enemy damage x enemy strength x our buys late / on time / early)
#    at a finer time step.
import os, sys, json, time
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import search2 as s2, basic_builds as bb, gamedata
from knobs import KNOBS

HIS = ("Conquest", "Ambition", "Divinity", "Passion", "Dominance", "Potency")
GUIDE = ("Conquest", "Ambition", "Creation", "Subjugation", "Betrayal", "Equilibrium")
PIERCE = ("Destruction", "Judgement", "Conquest", "Rage", "Potency", "Dominance")     # the best with armor 1.0
STARTS = [HIS, PIERCE, ("Judgement", "Dominance", "Finesse", "Divinity", "Conquest", "Rage")]
# The kill judge leads, as in Petrus's Burst goal (data/goals.json, "petrus_burst"): getting the kill counts half, living through it a quarter
JUDGE = {"kill": 1.0, "gank": 0.5, "duel": 0.25, "reach": 0.25}
NEED = tuple(JUDGE)
COARSE, FINE = (0.05,), (0.025,)
CENTRE = {"mix": s2.centre_mix(), "enemy": 1.0, "timing": 1.0}
GOAL = {"shaper": "viridian", "judge": JUDGE, "pool": None}
ROUNDS, FINAL = 9, 6


def play(cache, setup, curves, orders, scen, steps):
    """{order: [per scenario: [(judges, weight, minute) per buy]]}. A state two builds share is played once."""
    plan, todo = [], {}
    for o in orders:
        for sc in scen:
            cps, jobs = s2.build_jobs(setup, list(o), curves, f"viridian_kill_{KNOBS['enemy_item_armor_mult']}", NEED, sc, steps)
            keys = [json.dumps([j[0]["items"], j[0].get("bought_at"), j[2], j[4], j[5]], sort_keys=True) for j in jobs]
            for k, j in zip(keys, jobs):
                if k not in cache:
                    todo[k] = j
            plan.append((o, cps, keys))
    if todo:
        for k, r in zip(todo, s2.pmap(s2.eval_job, list(todo.values()))):
            cache[k] = r
    out, n = {}, len(steps)
    for o, cps, keys in plan:
        out.setdefault(o, []).append([({q: float(np.mean([cache[k][q] for k in keys[i * n:(i + 1) * n]])) for q in NEED}, cp["weight"], cp["t"])
                                      for i, cp in enumerate(cps)])
    return out


def score(buys, judge=JUDGE):
    return sum(w * s2.combine(c, judge) for c, w, _ in buys) / sum(w for _, w, _ in buys)


def neighbours(o):
    out = [o[:i] + (n,) + o[i + 1:] for i in range(6) for n in s2.LEGENDARY if n not in o]
    for i in range(6):
        for j in range(i + 1, 6):
            x = list(o); x[i], x[j] = x[j], x[i]; out.append(tuple(x))
    return [x for x in out if s2.legal(x, GOAL)]


if __name__ == "__main__":
    t0 = time.time()
    armor = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
    KNOBS["enemy_item_armor_mult"] = armor                    # one value per run: the workers keep the yardstick
    setup, curves = s2.shaper_setup("viridian"), bb.tree_curves("viridian")[0]
    cache, seen = {}, {}
    ends = set(); fronts = {s: s for s in STARTS}
    for r in range(ROUNDS):                                   # all climbs step together, so every core stays busy
        cand = {s: [cur] + neighbours(cur) for s, cur in fronts.items() if cur not in ends}
        if not cand:
            break
        new = list(dict.fromkeys(o for c in cand.values() for o in c if o not in seen))
        for o, sc in play(cache, setup, curves, new, [CENTRE], COARSE).items():
            seen[o] = score(sc[0])
        for s, c in cand.items():
            best = max(c, key=seen.get)
            if best == fronts[s]:
                ends.add(best)
            fronts[s] = best
        print(f"round {r + 1}: {len(seen)} builds tried, best {max(seen.values()):+.3f}, {time.time() - t0:.0f} s", flush=True)
    settled = all(f in ends for f in fronts.values())
    for s, f in fronts.items():
        print(f"  from {s[0]} > {s[1]} > {s[2]}..: {' > '.join(f)} {seen[f]:+.3f}")
    # finalists: the best order of each different set of items
    final, sets = [], set()
    for o in sorted(seen, key=lambda o: -seen[o]):
        if frozenset(o) not in sets:
            sets.add(frozenset(o)); final.append(o)
        if len(final) == FINAL:
            break
    final = list(dict.fromkeys(final + [PIERCE, HIS, GUIDE]))
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    T = play(cache, setup, curves, final, scen, FINE)
    his = np.array([score(x) for x in T[HIS]])
    rows = []
    for o in final:
        v = np.array([score(x) for x in T[o]])
        row = {"order": list(o), "mean": float(v @ w), "worst": float(v.min()), "vs_his": float((v - his) @ w), "beats_his_in": int((v > his).sum()),
               **{q: float(np.array([score(x, {q: 1}) for x in T[o]]) @ w) for q in NEED},
               "minutes": [round(b[2] / 60, 1) for b in T[o][next(i for i, s in enumerate(scen) if s["timing"] == 1.0)]]}
        rows.append(row)
    rows.sort(key=lambda r: -r["mean"])
    print(f"\n{len(scen)} situations; tie = {s2.TIE}; climbs settled: {settled}\n  score  vs his  ahead   kill   gank   duel  reach")
    for r in rows:
        tag = " <- HIS" if tuple(r["order"]) == HIS else " <- GUIDE" if tuple(r["order"]) == GUIDE else ""
        print(f"  {r['mean']:+.3f} {r['vs_his']:+.3f}  {r['beats_his_in']:2d}/27 {r['kill']:+.3f} {r['gank']:+.3f} {r['duel']:+.3f} {r['reach']:+.3f}  {' > '.join(r['order'])}{tag}")
    json.dump({"armor": armor, "judge": JUDGE, "tie": s2.TIE, "tried": len(seen), "settled": settled, "finalists": rows},
              open(os.path.join(gamedata.ROOT, "results", f"viridian_kill_armor_{armor:g}.json"), "w", encoding="utf8", newline=chr(10)), indent=1)
    print(f"{time.time() - t0:.0f} s")
