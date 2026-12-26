# Muzzy 2026-12-26: shouldn't Zeal + Lifedrain on attacks (Voracity) + Lifedrain on abilities (Passion) keep Freia healed the whole time?
# And in the last slot: Finesse, Zeal or Passion?
# python tools/freia_sustain.py [workers, 10]   -> results/freia_sustain.txt
# Sustain builds = Ambition + Voracity + Passion + Zeal + any two of REST, in every order that starts with Ambition.
import os, sys, itertools, math
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, specialty_long_fights as lf, search2 as s2, basic_builds as bb, late_game as lg, gamedata
from knobs import KNOBS

NOW = sp.BUILDS["freia"]["coach now"]
REST = ("Hope", "Ruin", "Finesse", "Strife", "Creation")


def heal_rate(setup, j, dt):
    """The full build in a long even fight (enemy Health x4): Health per second healed and taken, Lifedrain, damage per second."""
    KNOBS["dt"], KNOBS["enemy_magic_share"] = dt, j[5]
    ctx = j[2]
    c = {"level": ctx["level"], "game_time_s": ctx["t"], "creature_kills": ctx["kills"], "enemy_vim": ctx["enemy_vim"], "hp_mult": 1.0}
    c["dmg_mult"] = s2._calib(j[1], c)                       # an even fight for plain stats at normal enemy Health
    r = lg.run_duel(j[0], dict(c, hp_mult=4.0), "opener")
    s = r["ttk"]
    return r["healed"] / s, r["taken"] / s, r["dealt"] / s, r["max_hp"], s


if __name__ == "__main__":
    sp.quiet(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
    setup, curves = s2.shaper_setup("freia"), bb.tree_curves("freia")[0]
    judge, cache, lines = sp.GOALS["onhit"], {}, []
    def say(s): print(s, flush=True); lines.append(s)
    KNOBS["enemy_item_armor_mult"] = sp.SEARCH_ARMOR
    last = lambda n: NOW[:5] + (n,)
    names = {NOW: "now (Finesse)", last("Zeal"): "Zeal last", last("Passion"): "Passion last"}
    pool = {}
    for two in itertools.combinations(REST, 2):
        pool[two] = [("Ambition",) + p for p in itertools.permutations(("Voracity", "Passion", "Zeal") + two)]
    seen = {o: sp.score(sc[0], judge) for o, sc in sp.play(cache, setup, curves, [o for p in pool.values() for o in p], [sp.CENTRE], sp.COARSE).items()}
    ranked = sorted(pool, key=lambda t: -max(seen[o] for o in pool[t]))
    for t in ranked:
        best = max(pool[t], key=seen.get)
        say(f"sustain + {' + '.join(t):20s} {seen[best]:+.3f} {' > '.join(best)}")
        if t in ranked[:3] or t == ("Finesse", "Creation"): names[best] = f"sustain + {'/'.join(x[:4] for x in t)}"
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    for a in sp.ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
        mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
        alive = lambda b: sum(wt * (c["race_x"] >= 1) for c, wt, _ in b) / sum(wt for _, wt, _ in b)
        jobs, at, full = [], [], []
        for o in names:
            cps, js = s2.build_jobs(setup, list(o), curves, "long", sp.NEED, sp.CENTRE, (.025,))
            jobs += [(setup, j, .025) for j in js]; full.append((setup, js[-1], .025)); at.append([c["weight"] for c in cps])
        R, H = s2.pmap(lf.one, jobs), s2.pmap(heal_rate, full)
        say(f"\nenemy Armor x{a}: score | kill, first fight, two fights | kill alive | seconds to kill after buys 3-6 | long fights: survived at enemy Health x1 x2 x3 x4 | full build, even enemy: Health a second healed / taken, damage a second")
        rows = {o: (at[q], R[q * 6:q * 6 + 6], H[q]) for q, o in enumerate(names)}
        for o in sorted(names, key=lambda o: -mean(o, lambda b: sp.score(b, judge))):
            wt, r, h = rows[o]
            long = [math.exp(np.average([math.log(x[k][0]) for x in r], weights=wt)) for k in range(4)]
            say(f"  {names[o]:20s} {mean(o, lambda b: sp.score(b, judge)):+.3f} | " + " ".join(f"{mean(o, lambda b: sp.score(b, {q: 1})):+.2f}" for q in ("kill", "fresh", "again"))
                + f" | {mean(o, alive):4.0%} | " + " ".join(f"{mean(o, lambda b: b[i][0]['ttk']):.1f}" for i in range(2, 6)) + " | " + " ".join(f"{v:.2f}" for v in long)
                + f" | {h[0]:.0f} / {h[1]:.0f} ({h[0] / h[1]:.0%}), {h[2]:.0f} dmg, {h[3]:.0f} Health | {' > '.join(o)}")
    open(os.path.join(gamedata.ROOT, "results", "freia_sustain.txt"), "w", encoding="utf8", newline="\n").write("\n".join(lines) + "\n")
    sp.parallel.shutdown()
