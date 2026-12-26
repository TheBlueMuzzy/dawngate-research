# Muzzy 2026-12-26, after his Freia match: "a haste hp item would have been better ... i think it's rebirth". Health + Haste items in Hope's place.
# python tools/freia_hp_haste.py [workers, 10]   -> results/freia_hp_haste.txt
# Each one takes Hope's place (4th), and also plays in every order of its six items; the best order goes on.
# Then 27 situations at three enemy Armor levels, and longer fights (enemy Health x1 to x4).
import os, sys, itertools, math
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, specialty_long_fights as lf, search2 as s2, basic_builds as bb, gamedata
from knobs import KNOBS

NOW = sp.BUILDS["freia"]["coach now"]
ITEMS = ("Hope", "Rebirth", "Creation", "Vibrance", "Zeal")

if __name__ == "__main__":
    sp.quiet(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
    setup, curves = s2.shaper_setup("freia"), bb.tree_curves("freia")[0]
    judge, cache, lines, names = sp.GOALS["onhit"], {}, [], {}
    def say(s): print(s, flush=True); lines.append(s)
    KNOBS["enemy_item_armor_mult"] = sp.SEARCH_ARMOR
    swap = lambda n: tuple(n if x == "Hope" else x for x in NOW)
    perms = {n: [o for o in itertools.permutations(swap(n)) if o[0] == "Ambition" or o[1] == "Ambition"] for n in ITEMS}     # her Lifedrain start stays early
    seen = {o: sp.score(sc[0], judge) for o, sc in sp.play(cache, setup, curves, [o for p in perms.values() for o in p], [sp.CENTRE], sp.COARSE).items()}
    for n in ITEMS:
        best = max(perms[n], key=seen.get)
        say(f"{n:8s} 4th {seen[swap(n)]:+.3f} | best order {seen[best]:+.3f} {' > '.join(best)}")
        names[swap(n)] = f"{n} 4th"
        names.setdefault(best, f"{n} best")
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    for a in sp.ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
        mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
        alive = lambda b: sum(wt * (c["race_x"] >= 1) for c, wt, _ in b) / sum(wt for _, wt, _ in b)
        jobs, at = [], []
        for o in names:
            cps, js = s2.build_jobs(setup, list(o), curves, "long", sp.NEED, sp.CENTRE, (.025,))
            jobs += [(setup, j, .025) for j in js]; at.append((o, [c["weight"] for c in cps]))
        R = s2.pmap(lf.one, jobs)
        long = {o: [math.exp(np.average([math.log(x[h][0]) for x in R[q * 6:q * 6 + 6]], weights=wt)) for h in range(4)] for q, (o, wt) in enumerate(at)}
        say(f"\nenemy Armor x{a}: score | kill, first fight, two fights, gank | kill alive | seconds to kill after buys 3-6 | survived after buys 3-6 | long fights: survived at enemy Health x1 x2 x3 x4")
        for o in sorted(names, key=lambda o: -mean(o, lambda b: sp.score(b, judge))):
            say(f"  {names[o]:12s} {mean(o, lambda b: sp.score(b, judge)):+.3f} | " + " ".join(f"{mean(o, lambda b: sp.score(b, {q: 1})):+.2f}" for q in ("kill", "fresh", "again", "gank"))
                + f" | {mean(o, alive):4.0%} | " + " ".join(f"{mean(o, lambda b: b[i][0]['ttk']):.1f}" for i in range(2, 6)) + " | " + " ".join(f"{mean(o, lambda b: b[i][0]['race_x']):.2f}" for i in range(2, 6))
                + " | " + " ".join(f"{v:.2f}" for v in long[o]) + f" | {' > '.join(o)}")
    open(os.path.join(gamedata.ROOT, "results", "freia_hp_haste.txt"), "w", encoding="utf8", newline="\n").write("\n".join(lines) + "\n")
    sp.parallel.shutdown()
