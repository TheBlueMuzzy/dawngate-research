# Salous Speedy On Hit: how early can the on-hit items come before he gets too weak? (playstyle_search.py's strict rules made him too fragile)
# python tools/salous_on_hit_orders.py [workers, 18]   -> results/salous_on_hit_orders.txt
import os, sys
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, search2 as s2, basic_builds as bb, gamedata, playstyle_search as ps
from knobs import KNOBS
D, J, C, V, A, Z = "Destruction", "Judgement", "Conquest", "Vengeance", "Ambition", "Zeal"
ORDERS = [(D, J, C, V, A, Z), (D, C, J, V, A, Z), (D, C, V, J, A, Z), (D, C, V, A, J, Z), (D, C, A, J, V, Z), (C, D, J, V, A, Z), (D, C, V, Z, A, J), (D, C, V, Z, A, "Justice")]
if __name__ == "__main__":
    sp.quiet(int(sys.argv[1]) if len(sys.argv) > 1 else 18)
    KNOBS["fight_rhythm"] = ps.RHYTHM
    setup, curves = s2.shaper_setup("salous"), bb.tree_curves("salous")[0]
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen)); lines, cache = [], {}
    for a in sp.ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = sp.play(cache, setup, curves, ORDERS, scen, sp.FINE); mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
        lines.append(f"enemy Armor x{a}: score | gets the kill alive | seconds to kill per buy")
        for o in ORDERS:
            alive = mean(o, lambda b: sum(wt * (c["race_x"] >= 1) for c, wt, _ in b) / sum(wt for _, wt, _ in b))
            lines.append(f"  {mean(o, lambda b: sp.score(b, ps.TOUGH)):+.3f} | {alive:4.0%} | " + " ".join(f"{mean(o, lambda b: b[i][0]['ttk']):.1f}" for i in range(len(T[o][0]))) + f" | {' > '.join(o)}")
    open(os.path.join(gamedata.ROOT, "results", "salous_on_hit_orders.txt"), "w", encoding="utf8", newline="\n").write("\n".join(lines) + "\n")
    print("\n".join(lines)); sp.parallel.shutdown()
