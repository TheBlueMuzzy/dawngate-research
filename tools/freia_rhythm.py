# Muzzy 2026-12-26: "whatever you can do to sim it is best" - Freia in fights with his measured rhythm (knob fight_rhythm), and is Ruin better earlier?
# python tools/freia_rhythm.py on|off [workers, 10]   -> results/freia_rhythm_on.txt / _off.txt
# His six in every order that starts with Ambition, against the old coach build and the six with one other last item.
import os, sys, itertools
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, search2 as s2, basic_builds as bb, gamedata
from knobs import KNOBS

RHYTHM = {"in_s": 1.9, "out_s": 1.5, "out_damage": 0.65}
NOW = ("Ambition", "Voracity", "Creation", "Passion", "Ruin", "Finesse")
OLD = ("Ambition", "Strife", "Ruin", "Hope", "Voracity", "Finesse")

if __name__ == "__main__":
    on = sys.argv[1] == "on"
    sp.quiet(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    KNOBS["fight_rhythm"], KNOBS["enemy_item_armor_mult"] = (RHYTHM if on else None), 1.0      # his Freia matches: enemies at 90-130 Armor late
    setup, curves = s2.shaper_setup("freia"), bb.tree_curves("freia")[0]
    judge, cache, lines = sp.GOALS["onhit"], {}, []
    def say(s): print(s, flush=True); lines.append(s)
    orders = [("Ambition",) + r for r in itertools.permutations(NOW[1:])]
    seen = {o: sp.score(sc[0], judge) for o, sc in sp.play(cache, setup, curves, orders, [sp.CENTRE], sp.COARSE).items()}
    names = {NOW: "coach now", OLD: "old build"}
    for place in (2, 3, 4, 5, 6):
        best = max((o for o in orders if o[place - 1] == "Ruin"), key=seen.get)
        names.setdefault(best, f"Ruin {place}")
        say(f"Ruin bought {place}: {seen[best]:+.3f} {' > '.join(best)}")
    names.setdefault(max(orders, key=seen.get), "best order")
    say(f"coach now {seen[NOW]:+.3f}")
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
    mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
    alive = lambda b: sum(wt * (c["race_x"] >= 1) for c, wt, _ in b) / sum(wt for _, wt, _ in b)
    say(f"\nrhythm {'on' if on else 'off'}, 27 situations: score | kill, first fight, two fights, gank | kill alive | seconds to kill after buys 2-6 | survived after buys 2-6")
    for o in sorted(names, key=lambda o: -mean(o, lambda b: sp.score(b, judge))):
        say(f"  {names[o]:10s} {mean(o, lambda b: sp.score(b, judge)):+.3f} | " + " ".join(f"{mean(o, lambda b: sp.score(b, {q: 1})):+.2f}" for q in ("kill", "fresh", "again", "gank"))
            + f" | {mean(o, alive):4.0%} | " + " ".join(f"{mean(o, lambda b: b[i][0]['ttk']):.1f}" for i in range(1, 6)) + " | " + " ".join(f"{mean(o, lambda b: b[i][0]['race_x']):.2f}" for i in range(1, 6)) + f" | {' > '.join(o)}")
    open(os.path.join(gamedata.ROOT, "results", f"freia_rhythm_{sys.argv[1]}.txt"), "w", encoding="utf8", newline="\n").write("\n".join(lines) + "\n")
    sp.parallel.shutdown()
