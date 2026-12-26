# Behind on Vim: which item should Viridian buy next? Muzzy's idea (2026-12-25): a cheaper legendary can be a big catch-up.
# python tools/viridian_catch_up.py   -> results/viridian_catch_up.json   (about a minute)
# He follows the kill build and owns its first k items. Behind = his Vim is 15% or 30% under the usual curve, the enemy's isn't.
# For every legendary X: buy X now and then carry on with the plan, against simply carrying on. Both are scored over the same
# stretch of time (from now until the plan's next three buys are done), so a cheap item gets full credit for arriving sooner.
import os, sys, json, time
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import search2 as s2, basic_builds as bb, items as itm, gamedata
import viridian_kill_search as k
from knobs import KNOBS

PLAN = ("Destruction", "Conquest", "Judgement", "Decay", "Potency", "Dominance")
BEHIND = (0.85, 0.70)
LIVE = {"duel": 1.0, "gank": 1.0, "reach": 0.25}      # the basic goal: win the fight and live
JUDGES = {"kill": k.JUDGE, "live": LIVE}
TOP = 8                                               # the best of each stretch are played again at the finer time step


def stretch(buys, first, end, judge):
    """Average score from the moment item `first` (1-based) is owned until `end`."""
    tot = 0.0
    for i in range(first - 1, len(buys)):
        a, b = buys[i][2], buys[i + 1][2] if i + 1 < len(buys) else end
        tot += max(0.0, min(b, end) - min(a, end)) * s2.combine(buys[i][0], judge)
    return tot / (end - buys[first - 1][2])


if __name__ == "__main__":
    t0 = time.time()
    KNOBS["enemy_item_armor_mult"] = 0.4              # the enemies of his match (viridian_kill_search.py)
    setup, curves = s2.shaper_setup("viridian"), bb.tree_curves("viridian")[0]
    scen = [{"mix": s2.centre_mix(), "enemy": 1.0, "timing": b} for b in (1.0,) + BEHIND]
    cache, out = {}, []

    def judge(owned, xs, steps):
        """{X: {behind: {judge: score}}}; X None = the plan itself."""
        orders = {x: PLAN[:owned + 3] if x is None else PLAN[:owned] + (x,) + tuple(n for n in PLAN[owned:] if n != x)[:2] for x in xs}
        T = k.play(cache, setup, curves, list(dict.fromkeys(orders.values())), scen, steps)
        ends = [b[-1][2] for b in T[orders[None]]] if None in orders else None
        return {x: [{j: stretch(T[o][i], owned, ends[i], w) for j, w in JUDGES.items()} | {"minute": T[o][i][owned][2] / 60} for i in range(len(scen))] for x, o in orders.items()}

    for owned in range(1, 4):
        xs = [None] + [n for n in s2.LEGENDARY if n not in PLAN[:owned] and n != PLAN[owned] and s2.legal(tuple(dict.fromkeys(PLAN[:owned] + (n,) + PLAN[owned:]))[:6], k.GOAL)]
        rough = judge(owned, xs, k.COARSE)
        gain = lambda r, x, i, j: r[x][i][j] - r[None][i][j]
        keep = {None}
        for i in range(1, len(scen)):
            for f in (lambda x: gain(rough, x, i, "live"), lambda x: gain(rough, x, i, "live") + gain(rough, x, i, "kill")):
                keep |= set(sorted(xs[1:], key=f, reverse=True)[:TOP])
        fine = judge(owned, list(keep), k.FINE)
        print(f"\nowns {' + '.join(PLAN[:owned])}; the plan's next is {PLAN[owned]} ({itm.full_cost(PLAN[owned]):.0f} Vim)")
        print("  gain over the plan:      Vim | on time: live  kill | 15% behind: live  kill | 30% behind: live  kill")
        for x in sorted(keep - {None}, key=lambda x: -(gain(fine, x, 1, "live") + gain(fine, x, 1, "kill")))[:12]:
            g = [{j: round(gain(fine, x, i, j), 3) for j in JUDGES} for i in range(len(scen))]
            out.append({"owned": owned, "next": PLAN[owned], "item": x, "vim": itm.full_cost(x), "on_time": g[0], "behind_15": g[1], "behind_30": g[2]})
            print(f"  {x:22s} {itm.full_cost(x):5.0f} | " + " | ".join(f"{q['live']:+.2f} {q['kill']:+.2f}" for q in g))
        # does cheap help by itself?
        cost = np.array([itm.full_cost(x) for x in xs[1:]])
        for i, name in ((1, "15%"), (2, "30%")):
            both = np.array([gain(rough, x, i, "live") + gain(rough, x, i, "kill") for x in xs[1:]])
            print(f"  {name} behind: price against gain, correlation {np.corrcoef(cost, both)[0, 1]:+.2f} (minus = cheaper is better); {int((both > 0).sum())} of {len(both)} items beat the plan")
    json.dump({"plan": PLAN, "tie": s2.TIE, "rows": out}, open(os.path.join(gamedata.ROOT, "results", "viridian_catch_up.json"), "w", encoding="utf8", newline=chr(10)), indent=1)
    print(f"{time.time() - t0:.0f} s")
