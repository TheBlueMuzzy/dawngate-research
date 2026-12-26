# Viridian under Muzzy's own rules (Passion in, no Decay), judged with the fight -> farm -> fight loop.
# python tools/viridian_his_rules.py [workers, 6]   -> results/viridian_his_rules.txt
# 1. his six items in all 720 orders   2. any items that fit his rules, climbing from the best of those
# The best of both then play 27 situations at three enemy Armor levels, beside the build without his rules.
import os, sys, itertools
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, search2 as s2, basic_builds as bb, gamedata
from knobs import KNOBS

NOW = sp.BUILDS["viridian"]["coach now"]
D, C, J, P, PO, DO = NOW


def his(o, goal):
    return s2.legal(o, {"pool": None}) and "Passion" in o and "Decay" not in o


if __name__ == "__main__":
    sp.quiet(int(sys.argv[1]) if len(sys.argv) > 1 else 6)
    setup, curves = s2.shaper_setup("viridian"), bb.tree_curves("viridian")[0]
    judge, cache, seen = sp.GOALS["kill"], {}, {}
    KNOBS["enemy_item_armor_mult"] = sp.SEARCH_ARMOR
    lines = []
    def say(s): print(s, flush=True); lines.append(s)
    def rate(orders):
        for o, sc in sp.play(cache, setup, curves, [o for o in orders if o not in seen], [sp.CENTRE], sp.COARSE).items():
            seen[o] = sp.score(sc[0], judge)
    orders = list(itertools.permutations(NOW))
    rate(orders)
    ranked = sorted(orders, key=lambda o: -seen[o])
    say(f"his six in 720 orders: today's order {seen[NOW]:+.3f} is number {ranked.index(NOW) + 1}")
    for k in range(6):
        b = next(o for o in ranked if o[k] == P)
        say(f"  best with Passion as buy {k + 1}: {seen[b]:+.3f} {' > '.join(b)}")
    sp.fits = his
    cur = ranked[0]
    for r in range(sp.ROUNDS):
        near = [cur] + sp.neighbours(cur, "kill"); rate(near)
        best = max(near, key=seen.get)
        if best == cur: break
        cur = best
    say(f"any items under his rules, settled {best == cur}: {seen[cur]:+.3f} {' > '.join(cur)}")
    names = {NOW: "coach now", (D, C, J, "Decay", PO, DO): "no rules", (D, C, J, PO, DO, P): "Passion 6th"}
    for k in (1, 2, 3, 4): names.setdefault(next(o for o in ranked if o[k] == P), f"his six, P {k + 1}")
    sets = set()
    for o in sorted((o for o in seen if his(o, "")), key=lambda o: -seen[o]):
        if frozenset(o) not in sets:
            sets.add(frozenset(o)); names.setdefault(o, f"free {len(sets)}")
        if len(sets) == 4: break
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    mean = lambda T, o, f: float(np.array([f(b) for b in T[o]]) @ w)
    for a in sp.ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
        say(f"\nenemy Armor x{a}: score | kill, first fight, two fights | seconds to kill after buys 2-6 | damage multiple survived after buys 2-6")
        for o in sorted(names, key=lambda o: -mean(T, o, lambda b: sp.score(b, judge))):
            say(f"  {names[o]:14s} {mean(T, o, lambda b: sp.score(b, judge)):+.3f} | " + " ".join(f"{mean(T, o, lambda b: sp.score(b, {q: 1})):+.2f}" for q in ("kill", "fresh", "again"))
                + " | " + " ".join(f"{mean(T, o, lambda b: b[i][0]['ttk']):.1f}" for i in range(1, 6)) + " | " + " ".join(f"{mean(T, o, lambda b: b[i][0]['race_x']):.2f}" for i in range(1, 6)) + f" | {' > '.join(o)}")
    open(os.path.join(gamedata.ROOT, "results", "viridian_his_rules.txt"), "w", encoding="utf8", newline="\n").write("\n".join(lines) + "\n")
    sp.parallel.shutdown()
