"""What-if for Muzzy's Rage note: the enemy stacks Armor against a physical threat.
Enemy item Armor x k (k = 1, 2, 3, 4), everything else as burst_orders.py. Prints the top orders and where Rage-last lands."""
import json, os, sys, itertools
sys.path.insert(0, r"C:/Users/Muzzy/Documents/dev/research/dawngate/tools")
import numpy as np
import parallel, search2 as s2, sim2_picks as sp, late_game as lg
from knobs import KNOBS
SIX = ("Destruction", "Judgement", "Rage", "Potency", "Conquest", "Divinity")
_orig = lg.enemy_items
def main():
    k = float(sys.argv[1])
    goal = s2.load_goals()["petrus_burst"]; KNOBS.update(goal["knobs"])
    KNOBS["enemy_item_armor_mult"] = k
    setup = s2.shaper_setup("petrus")
    grid = [dict(sc, dt=dt) for sc in s2.scenarios_grid() for dt in s2.STEPS]
    wts = s2.scen_weights(grid)
    curves, _ = sp.goal_curves("petrus", setup, ["Power", "Time"])
    orders = [("Destruction", "Judgement") + p for p in itertools.permutations(SIX[2:])]
    rows = sp.judge_grid(goal, setup, curves, orders, grid, "petrus_burst_armorx%g" % k)
    st = s2.top_share_table({tuple(r["order"]): r["scores"] for r in rows}, weights=wts)
    out = sorted(({"order": o, "mean": round(st[o]["mean"], 4)} for o in st), key=lambda x: -x["mean"])
    print("ARMOR x", k, "| enemy Armor at 10k vim:", round(lg.enemy_items(10000)["Armor"], 1))
    for i, x in enumerate(out):
        if i < 5 or x["order"][-1] == "Rage" and i < 30 and x == next(y for y in out if y["order"][-1] == "Rage"):
            print(i + 1, x["mean"], " > ".join(x["order"][2:]))
    rl = {k2: next(i + 1 for i, y in enumerate(out) if y["order"][2:] == k2) for k2 in [
        ("Rage", "Divinity", "Potency", "Conquest"), ("Divinity", "Potency", "Conquest", "Rage"), ("Rage", "Potency", "Conquest", "Divinity")]}
    print("ranks:", {" > ".join(a): b for a, b in rl.items()})
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armor_x%g.json" % k), "w"), indent=1)
    parallel.shutdown()
if __name__ == "__main__":
    main()
