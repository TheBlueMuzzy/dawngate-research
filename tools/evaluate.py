"""
Runs the three tests on one setup and turns them into one score.

The three metrics
  clear  - seconds from the first camp's first hit to the last kill of the
           side, recall trips included (lower is better)
  hp     - Health left after the clear (higher is better)
  burst  - damage in the gank combo as a share of the target's Health,
           average of the level 3 and level 6 checks (higher is better)

The balanced score (each part is a % gain, so they can be added):
  clear part = (reference time - time) / reference time
  hp part    = Health left / Basko's level-5 max Health with no loadout
  burst part = (burst - reference burst) / reference burst
  score      = weighted average, weights in KNOBS["weights"]
The reference is the empty page with the same items and ability order.
Dying during the clear costs the whole clear part and all of the hp part.
"""
import basko as bk
import sim
from knobs import KNOBS


def metrics(setup):
    """Run clear + ganks; the clear tactic is picked per setup (both are
    tried and the one with the better score is kept by `score`)."""
    clears = []
    for tac in ("all_in", "one_by_one"):
        r = sim.run_clear(dict(setup, tactic=tac))
        r["tactic"] = tac
        clears.append(r)
    ganks = {lvl: sim.best_gank(setup, lvl) for lvl in KNOBS["gank_levels"]}
    burst = sum(g["pct"] for g in ganks.values()) / len(ganks)
    return {"clears": clears, "ganks": ganks, "burst": burst}


class Reference:
    def __init__(self, setup):
        empty = dict(setup, page={}, passive=None)
        m = metrics(empty)
        ok = [c for c in m["clears"] if not c["died"]]
        self.time = min(c["clear_time"] for c in ok) if ok else 360.0
        self.max_hp = bk.base_line("health", 5)
        self.burst = m["burst"]


def parts(clear, burst, ref):
    if clear["died"]:
        left = 10 - clear["camps_done"]
        return {"clear": -1.0 - 0.1 * left, "hp": 0.0,
                "burst": (burst - ref.burst) / ref.burst}
    return {"clear": (ref.time - clear["clear_time"]) / ref.time,
            "hp": clear["hp_left"] / ref.max_hp,
            "burst": (burst - ref.burst) / ref.burst}


def score_parts(p, weights=None):
    w = weights or KNOBS["weights"]
    tot = sum(w.values())
    return sum(w[k] * p[k] for k in w) / tot


def evaluate(setup, ref, weights=None):
    """Full evaluation. Returns the best clear tactic's numbers and score."""
    m = metrics(setup)
    best = None
    for c in m["clears"]:
        p = parts(c, m["burst"], ref)
        s = score_parts(p, weights)
        if best is None or s > best["score"]:
            best = {"score": s, "parts": p, "clear": c}
    best["burst"] = m["burst"]
    best["ganks"] = m["ganks"]
    return best


def best_order(setup, ref, weights=None, orders=None):
    """Try every legal rank-up order; return (best order, its result, all)."""
    from parallel import pmap
    orders = orders or bk.legal_orders()
    evs = pmap(evaluate, [(dict(setup, order=o), ref, weights) for o in orders])
    results = [(r["score"], o, r) for o, r in zip(orders, evs)]
    results.sort(key=lambda x: -x[0])
    return results[0][1], results[0][2], results
