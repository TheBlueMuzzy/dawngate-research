"""
Runs the tests on one setup and turns them into one score.

The three metrics
  clear  - seconds from the first camp's first hit to arriving at the
           nearest lane, ready to gank (lower is better). Walking goes
           around walls (tools/terrain.py).
  hp     - Health left after the clear (higher is better)
  gank   - the level 3 and level 6 lane ganks (sim.best_gank): a chase from
           the grass, then a trade while the target's lane partner hits
           back. Gank trade = damage dealt (share of the target's Health)
           minus Health lost (share of Basko's max Health), averaged over
           every target speed in the roster and both levels.

The balanced score (each part is a gain, so they can be added):
  clear part = (reference time - time) / reference time
  hp part    = Health left / Basko's level-5 max Health with no loadout
  gank part  = (trade - reference trade) / reference damage dealt
  score      = weighted average, weights in KNOBS["weights"]
The reference is fixed by the pipeline (empty page, provisional start).
Dying during the clear costs the whole clear part and all of the hp part.
"""
import basko as bk
import sim
from knobs import KNOBS


def gank_summary(ganks):
    """Average the per-level gank results."""
    n = len(ganks)
    return {k: sum(g[k] for g in ganks.values()) / n
            for k in ("pct", "lost_pct", "net", "contact_s", "kill_share")}


def metrics(setup):
    """Run clear (both tactics) + ganks."""
    clears = []
    for tac in ("all_in", "one_by_one"):
        r = sim.run_clear(dict(setup, tactic=tac))
        r["tactic"] = tac
        clears.append(r)
    ganks = {lvl: sim.best_gank(setup, lvl) for lvl in KNOBS["gank_levels"]}
    return {"clears": clears, "ganks": ganks, "gank": gank_summary(ganks)}


class Reference:
    def __init__(self, setup):
        empty = dict(setup, page={}, passive=None)
        m = metrics(empty)
        ok = [c for c in m["clears"] if not c["died"]]
        self.time = min(c["clear_time"] for c in ok) if ok else 360.0
        self.max_hp = bk.base_line("health", 5)
        self.dealt = m["gank"]["pct"]
        self.trade = m["gank"]["net"]


def parts(clear, gank, ref):
    g = (gank["net"] - ref.trade) / ref.dealt
    if clear["died"]:
        left = 10 - clear["camps_done"]
        return {"clear": -1.0 - 0.1 * left, "hp": 0.0, "gank": g}
    return {"clear": (ref.time - clear["clear_time"]) / ref.time,
            "hp": clear["hp_left"] / ref.max_hp,
            "gank": g}


def score_parts(p, weights=None):
    w = weights or KNOBS["weights"]
    tot = sum(w.values())
    return sum(w[k] * p[k] for k in w) / tot


def evaluate(setup, ref, weights=None):
    """Full evaluation. Returns the best clear tactic's numbers and score."""
    m = metrics(setup)
    best = None
    for c in m["clears"]:
        p = parts(c, m["gank"], ref)
        s = score_parts(p, weights)
        if best is None or s > best["score"]:
            best = {"score": s, "parts": p, "clear": c}
    best["gank"] = m["gank"]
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
