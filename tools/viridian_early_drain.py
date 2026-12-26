# Does an early Lifedrain item let Viridian heal up by farming, for more ganks at high Health? Muzzy's question, 2026-12-26.
# python tools/viridian_early_drain.py farm        he starts a farm run at 35% Health: how much he has after each camp
# python tools/viridian_early_drain.py fight 0.4   what buying it early does to his fights (27 situations; number = enemy item Armor)
import os, sys
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, search2 as s2, basic_builds as bb, sim
from knobs import KNOBS

START = 0.35
D, C, J, PO, DO, P, A = "Destruction", "Conquest", "Judgement", "Potency", "Dominance", "Passion", "Ambition"
ORDERS = {"now (Passion 6th)": (D, C, J, PO, DO, P), "Passion 4th": (D, C, J, P, PO, DO), "Passion 3rd": (D, C, P, J, PO, DO), "Passion 2nd": (D, P, C, J, PO, DO),
          "Ambition 2nd": (D, A, C, J, PO, DO), "Ambition 3rd": (D, C, A, J, PO, DO), "Conquest, Passion": (C, P, D, J, PO, DO)}


def farm(cand, level, t, dt):
    """[(seconds since he started, Health share)] after each camp of a full clear begun at START Health; the better of two ways to fight."""
    KNOBS["dt"] = dt
    real, runs = sim.make_engine, []
    def hurt(*a, **k):
        e = real(*a, **k); e.hp = START * e.stats().max_hp
        return e
    for tactic in ("all_in", "one_by_one"):
        sim.make_engine = hurt
        try:
            r = sim.run_clear(dict(cand, tactic=tactic), start_level=level, start_time=t)
        finally:
            sim.make_engine = real
        runs.append(([(x["end"] - t, x["hp"] / r["max_hp"]) for x in r["log"]], r["lowest_hp"] / r["max_hp"], r["clear_time"]))
    return max(runs, key=lambda r: sum(h for _, h in r[0][:4]))


if __name__ == "__main__":
    sp.quiet(6)
    setup, curves = s2.shaper_setup("viridian"), bb.tree_curves("viridian")[0]
    if sys.argv[1] == "farm":
        jobs, names = [], []
        for n, o in ORDERS.items():
            for i, cp in enumerate(s2.checkpoints(list(o), curves)[1:4], 2):
                for dt in (0.025, 0.0125):
                    jobs.append((dict(setup, items=cp["items"], consumables=[], kills0=cp["kills"], **cp["extra"]), cp["level"], cp["t"], dt))
                names.append((i, n, cp))
        R = s2.pmap(farm, jobs)
        for i, n, cp in sorted(names, key=lambda x: x[0]):
            q = 2 * names.index((i, n, cp)); a, b = R[q], R[q + 1]
            hp = [round(100 * (x[1] + y[1]) / 2) for x, y in zip(a[0], b[0])]
            print(f"{i} items, {cp['t'] / 60:4.1f} min, {n:18s} Health after each camp from {START:.0%}: {hp[:8]} | seconds {[round(x[0]) for x in a[0]][:8]} | lowest {min(a[1], b[1]):.0%} | {' + '.join(cp['items'])}")
    else:
        KNOBS["enemy_item_armor_mult"] = float(sys.argv[2])
        scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
        T = sp.play({}, setup, curves, list(ORDERS.values()), scen, sp.FINE)
        mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
        print(f"enemy Armor x{sys.argv[2]}: score, kill, race | seconds to kill after buys 2-6 | damage multiple survived after buys 2-6")
        for n, o in ORDERS.items():
            print(f"  {n:18s} {mean(o, lambda b: sp.score(b, sp.GOALS['kill'])):+.3f} {mean(o, lambda b: sp.score(b, {'kill': 1})):+.2f} {mean(o, lambda b: sp.score(b, {'race': 1})):+.2f} | "
                  + " ".join(f"{mean(o, lambda b: b[i][0]['ttk']):.1f}" for i in range(1, 6)) + " | " + " ".join(f"{mean(o, lambda b: b[i][0]['race_x']):.2f}" for i in range(1, 6)))
    sp.parallel.shutdown()
