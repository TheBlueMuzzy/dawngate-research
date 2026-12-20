"""
Runs the tests on one setup and turns them into one score.

The three metrics
  clear  - seconds from the first camp's first hit to arriving at the
           nearest lane, ready to gank (lower is better). Walking goes
           around walls (tools/terrain.py).
  hp     - Health left after the clear (higher is better)
  gank   - the level 3 and level 6 lane ganks (sim.best_gank), averaged
           over every target speed in the roster and both levels.
           Approach model (KNOBS gank_model = "approach", the default):
             value of one gank if not seen = damage dealt (share of the
               target's Health, capped at 100%) + kill bonus if it dies
               - Health lost in chase + escape (share of his max Health)
             expected value (ev) = P(not seen) x value + P(seen) x seen value
             tempo = reference gank trip time / this page's trip time
           Classic model (the old one): trade = damage dealt - Health lost
           in a fixed 5 s window, no walk, no tower, no escape.

The balanced score (each part is a gain, so they can be added):
  clear part = (reference time - time) / reference time
  hp part    = Health left / Basko's level-5 max Health with no loadout
  gank part  = approach: (ev x tempo - reference ev) / reference expected damage
               classic:  (trade - reference trade) / reference damage dealt
  score      = weighted average, weights in KNOBS["weights"]
The reference is fixed by the pipeline (empty page, provisional start).
Dying during the clear costs the whole clear part and all of the hp part.
"""
import basko as bk
import sim
from knobs import KNOBS


def gank_summary(ganks):
    """Average the per-level gank results (every number they share)."""
    n = len(ganks)
    first = next(iter(ganks.values()))
    keys = [k for k, v in first.items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return {k: sum(g[k] for g in ganks.values()) / n for k in keys}


def metrics(setup):
    """Run clear (both tactics) + ganks."""
    clears = []
    for tac in ("all_in", "one_by_one"):
        r = sim.run_clear(dict(setup, tactic=tac))
        r["tactic"] = tac
        clears.append(r)
    ganks = {lvl: sim.best_gank(setup, lvl) for lvl in KNOBS["gank_levels"]}
    return {"clears": clears, "ganks": ganks, "gank": gank_summary(ganks)}


def set_gank_ref(ref, gank):
    """The empty page's gank numbers, the yardstick for the gank part.
    Classic: its trade and damage. Approach: its expected value, expected
    damage (P(not seen) x damage) and gank trip time."""
    ref.dealt = gank["pct"]
    ref.trade = gank["net"]
    ref.model = KNOBS["gank_model"]
    if ref.model != "classic":
        ref.ev = gank["ev"]
        ref.ev_dealt = gank["ev_dealt"]
        ref.cycle = gank["cycle_s"]


class Reference:
    def __init__(self, setup):
        empty = dict(setup, page={}, passive=None)
        m = metrics(empty)
        ok = [c for c in m["clears"] if not c["died"]]
        self.time = min(c["clear_time"] for c in ok) if ok else 360.0
        self.max_hp = bk.base_line("health", 5)
        set_gank_ref(self, m["gank"])


def gank_part(gank, ref):
    """The gank part of the score (see the top of this file)."""
    if getattr(ref, "model", "classic") == "classic" or "ev" not in gank:
        return (gank["net"] - ref.trade) / ref.dealt
    # Tempo: a shorter trip (walk + chase + escape + farming between ganks)
    # means more ganks in the same minutes. Why a ratio of trip times: the
    # number of ganks in a stretch of game is that stretch / trip time.
    tempo = ref.cycle / gank["cycle_s"] if KNOBS["gank_tempo"] else 1.0
    return (gank["ev"] * tempo - ref.ev) / ref.ev_dealt


def parts(clear, gank, ref):
    g = gank_part(gank, ref)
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
