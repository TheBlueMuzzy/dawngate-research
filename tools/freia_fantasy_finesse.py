# Muzzy 2026-12-26: "attacking so fast with tons of on hit effects that the healing keeps me alive" - is it possible?
# Then he said: "maybe finesse is correct with that life drain, attack speed, creation build?" (+25% damage = more healing). Finesse locked in, Ruin is one of the partners.
# python tools/freia_fantasy_finesse.py [workers, 10]   -> results/freia_fantasy_finesse.txt
# Ambition + Voracity + Finesse + Creation + any two of REST. A few orders of every pair, then every order of the best pairs.
import os, sys, itertools, math
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, specialty_long_fights as lf, search2 as s2, basic_builds as bb, gamedata
from freia_sustain import heal_rate
from knobs import KNOBS

NOW = sp.BUILDS["freia"]["coach now"]
REST = ("Ruin", "Strife", "Hope", "Passion", "Zeal", "Fate", "Betrayal", "Resonance", "Vengeance", "Rebirth", "Assimilation")
DRAIN = ("Ambition", "Voracity", "Passion", "Assimilation")
drains_before = lambda o: sum(x in DRAIN for x in o[:o.index("Creation")])

if __name__ == "__main__":
    sp.quiet(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
    setup, curves = s2.shaper_setup("freia"), bb.tree_curves("freia")[0]
    judge, cache, lines = sp.GOALS["onhit"], {}, []
    def say(s): print(s, flush=True); lines.append(s)
    KNOBS["enemy_item_armor_mult"] = sp.SEARCH_ARMOR
    score = lambda os_: {o: sp.score(sc[0], judge) for o, sc in sp.play(cache, setup, curves, os_, [sp.CENTRE], sp.COARSE).items()}
    pairs = list(itertools.combinations(REST, 2))
    few = {p: [("Ambition",) + r for a, b in (p, p[::-1]) for r in (
        ("Voracity", "Creation", "Finesse", a, b), (a, "Voracity", "Creation", "Finesse", b), (a, "Finesse", "Voracity", "Creation", b),
        (a, b, "Voracity", "Creation", "Finesse"), ("Creation", a, "Voracity", "Finesse", b))] for p in pairs}
    seen = score([o for v in few.values() for o in v])
    top = sorted(pairs, key=lambda p: -max(seen[o] for o in few[p]))
    say("best of a few orders, every pair:")
    for p in top: say(f"  {' + '.join(p):26s} {max(seen[o] for o in few[p]):+.3f}")
    full = {p: [("Ambition",) + r for r in itertools.permutations(("Voracity", "Finesse", "Creation") + p)] for p in top[:5]}
    seen.update(score([o for v in full.values() for o in v]))
    names = {NOW: "coach now"}
    say("\nevery order of the best five pairs; best order with Creation after 1, 2 or 3 Lifedrain items:")
    for p in top[:5]:
        for k in (1, 2, 3):
            c = [o for o in full[p] if drains_before(o) == k]
            if c: b = max(c, key=seen.get); say(f"  {' + '.join(p):26s} after {k}: {seen[b]:+.3f} {' > '.join(b)}")
        best = max(full[p], key=seen.get); names[best] = "+".join(x[:6] for x in p)
    onhit = max((o for o, v in seen.items() if set(o[1:]) & {"Fate", "Betrayal", "Resonance", "Vengeance", "Zeal"} and not set(o) & {"Hope", "Strife", "Rebirth"}), key=seen.get)
    names.setdefault(onhit, "pure fantasy")
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    for a in sp.ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
        mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
        alive = lambda b: sum(wt * (c["race_x"] >= 1) for c, wt, _ in b) / sum(wt for _, wt, _ in b)
        jobs, last, at = [], [], []
        for o in names:
            cps, js = s2.build_jobs(setup, list(o), curves, "long", sp.NEED, sp.CENTRE, (.025,))
            jobs += [(setup, j, .025) for j in js]; last.append((setup, js[-1], .025)); at.append([c["weight"] for c in cps])
        R, H = s2.pmap(lf.one, jobs), s2.pmap(heal_rate, last)
        rows = {o: (at[q], R[q * 6:q * 6 + 6], H[q]) for q, o in enumerate(names)}
        say(f"\nenemy Armor x{a}: score | kill, first fight, two fights, gank | kill alive | seconds to kill after buys 2-6 | survived after buys 2-6 | long fights x1 x2 x3 x4 | full build long even fight: healed / taken a second, damage a second, Health")
        for o in sorted(names, key=lambda o: -mean(o, lambda b: sp.score(b, judge))):
            wt, r, h = rows[o]
            say(f"  {names[o]:15s} {mean(o, lambda b: sp.score(b, judge)):+.3f} | " + " ".join(f"{mean(o, lambda b: sp.score(b, {q: 1})):+.2f}" for q in ("kill", "fresh", "again", "gank"))
                + f" | {mean(o, alive):4.0%} | " + " ".join(f"{mean(o, lambda b: b[i][0]['ttk']):.1f}" for i in range(1, 6)) + " | " + " ".join(f"{mean(o, lambda b: b[i][0]['race_x']):.2f}" for i in range(1, 6))
                + " | " + " ".join(f"{math.exp(np.average([math.log(x[k][0]) for x in r], weights=wt)):.2f}" for k in range(4))
                + f" | {h[0]:.0f} / {h[1]:.0f} ({h[0] / h[1]:.0%}), {h[2]:.0f} dmg, {h[3]:.0f} Health | {' > '.join(o)}")
    open(os.path.join(gamedata.ROOT, "results", "freia_fantasy_finesse.txt"), "w", encoding="utf8", newline="\n").write("\n".join(lines) + "\n")
    sp.parallel.shutdown()
