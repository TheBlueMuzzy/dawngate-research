# When should Viridian buy Passion? Buys 4-6 in every order, without Decay. python tools/viridian_passion.py <armor 0|0.4|1>
# Muzzy 2026-12-26: Decay burns over 3 s, "I'd rather have some of the up front burst, like potency or dominance"; "passion is pretty valuable here"
import os, sys, itertools
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, search2 as s2, basic_builds as bb
from knobs import KNOBS

CORE = ("Destruction", "Conquest", "Judgement")
if __name__ == "__main__":
    sp.quiet(5)
    a = float(sys.argv[1]); KNOBS["enemy_item_armor_mult"] = a
    setup, curves = s2.shaper_setup("viridian"), bb.tree_curves("viridian")[0]
    orders = [CORE + x for x in itertools.permutations(("Potency", "Dominance", "Passion", "Rage", "Divinity"), 3)] + [CORE + ("Decay", "Potency", "Dominance")]
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    T = sp.play({}, setup, curves, orders, scen, sp.FINE)
    mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
    rows = [(mean(o, lambda b: sp.score(b, sp.GOALS["kill"])), mean(o, lambda b: sp.score(b, {"kill": 1})), mean(o, lambda b: sp.score(b, {"race": 1})),
             [round(mean(o, lambda b: b[i][0]["ttk"]), 1) for i in (3, 4, 5)], [round(mean(o, lambda b: b[i][0]["race_x"]), 1) for i in (3, 4, 5)], o[3:]) for o in orders]
    print(f"Armor x{a}: score | kill | race | seconds after buy 4, 5, 6 | damage multiple survived after buy 4, 5, 6")
    for s, k, r, t, x, o in sorted(rows, reverse=True):
        print(f"  {s:+.3f} {k:+.2f} {r:+.2f} {t} {x} {' > '.join(o)}")
    sp.parallel.shutdown()
