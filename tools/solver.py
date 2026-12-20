"""
The page solver.

Step 1 - what is a point of each stat worth?
  Run the full sim with a little more of one stat (and a little less),
  several step sizes, and fit a straight line: the slope is the stat's
  "marginal value" for the goal. A passive stone's value is the sim's
  score with it minus without it.

Step 2 - best page for those values (exact).
  Integer programme over every legal placement of every stone variant:
    * one 0/1 switch per placement (stone, colour version, turn, spot)
    * each of the 64 quarters is covered at most once
    * each stone is used at most as many times as owned
    * any number of passive stones, each at most once (Muzzy's answer,
      checked in the game, 2026-12-19). A passive is worth its measured
      bonus. Besides the free solve we also solve with no passive allowed
      and with each passive forced in, so every passive gets a page.
    * a placement is worth its stone's stats + the best spark in each socket
  The HiGHS solver (scipy) proves the answer is the true best for the
  values - no guessing.

Step 3 - repeat.
  Values depend on the page (more Power makes Haste worth more, % stones
  depend on totals), so re-measure values on the new page and solve
  again, until the page stops changing.

Step 4 - look around.
  The sim is not a straight line, so we also solve the exact page for
  many nudged sets of values (each value x0.5..x2 at random) and run every
  new page through the full sim. Then step 3 restarts from the best page.
  The best real (full-sim) score over every page met wins.
"""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

import board
import gamedata
import page_stats as ps
from evaluate import evaluate
from knobs import KNOBS
from parallel import pmap

# Step sizes for measuring each stat's value (about one stone's worth).
STEP = {
    "Power": 3, "Penetration": 3, "Mastery": 3, "Lifedrain_pct": 2,
    "Health": 30, "HealthRegen_per5": 2, "Armor": 3, "MagicResist": 3,
    "Haste": 3, "CDR_pct": 2, "MoveSpeed_pct": 2, "Vim_per5": 1,
    "Experience_pct": 3, "Power_pct": 4, "Health_pct": 3, "Armor_pct": 6,
    "MagicResist_pct": 6, "Haste_pct": 8,
}


class PageProblem:
    def __init__(self):
        self.placements = board.build_placements(gamedata.stones_final(), gamedata.passive_stones())
        self.owned = {s["id"]: s["owned_in_screenshot"] for s in gamedata.stones_final()["stones"]}
        n = len(self.placements)
        # one row per quarter: which placements cover it
        self.A_quarter = np.array([[1 if (p.mask >> q) & 1 else 0 for p in self.placements]
                                   for q in range(64)], dtype=float)
        ids = sorted(self.owned)
        self.A_owned = np.array([[1 if p.stone_id == sid and not p.passive else 0
                                  for p in self.placements] for sid in ids], dtype=float)
        self.owned_cap = np.array([self.owned[sid] for sid in ids], dtype=float)
        self.n = n
        # Tables so a placement's worth is one matrix sum:
        #   stats table: placement x stat;  socket table: placement x colour
        self.stat_names = list(gamedata.ALL_STATS)
        self.S = np.array([[p.stats.get(k, 0.0) for k in self.stat_names] for p in self.placements])
        self.colours = ["red", "green", "blue", "any"]
        self.C = np.array([[sum(1 for s in p.sockets if s[2] == c) for c in self.colours]
                           for p in self.placements], dtype=float)
        self.passive_ids = sorted(gamedata.passive_stones())
        self.P = np.array([[1.0 if p.passive == pid else 0.0 for pid in self.passive_ids]
                           for p in self.placements])

    def placement_values(self, stat_values, passive_bonus):
        v_stat = np.array([stat_values.get(k, 0.0) for k in self.stat_names])
        v_sock = np.array([max(0.0, ps.best_spark(c, stat_values)[1]) for c in self.colours])
        v_pass = np.array([passive_bonus.get(pid, 0.0) for pid in self.passive_ids])
        return self.S @ v_stat + self.C @ v_sock + self.P @ v_pass

    def solve_indices(self, stat_values, passive_bonus, mode="free"):
        """Best page for these values, as placement numbers.
        mode "free"  -> any passives that pay for their space (each once)
             "none"  -> no passive stone
             "rogue" -> Rogue forced in, other passives free."""
        vals = self.placement_values(stat_values, passive_bonus)
        ub = np.array([0.0 if (p.passive and mode == "none") or not ps.placement_allowed(p) else 1.0
                       for p in self.placements])
        if mode not in ("free", "none") and not any(
                p.passive == mode and ub[i] for i, p in enumerate(self.placements)):
            return None                    # that passive is not allowed here
        cons = [LinearConstraint(self.A_quarter, 0, 1),
                LinearConstraint(self.A_owned, 0, self.owned_cap),
                # each passive stone at most once
                LinearConstraint(self.P.T, 0, 1)]
        if mode not in ("free", "none"):
            row = np.array([1.0 if p.passive == mode else 0.0 for p in self.placements])
            cons.append(LinearConstraint(row[None, :], 1, 1))
        # KNOBS page_required_passives: these passives must be on the page
        required = KNOBS.get("page_required_passives") or ()
        if required and mode == "none":
            return None
        for pid in required:
            row = np.array([1.0 if p.passive == pid else 0.0 for p in self.placements])
            cons.append(LinearConstraint(row[None, :], 1, 1))
        # KNOBS page_fixed: placement numbers that must stay exactly where they are
        lb = np.zeros(self.n)
        for i in KNOBS.get("page_fixed") or ():
            lb[i] = 1.0
            ub[i] = 1.0
        # tiny cost per stone: when two pages are worth the same, take the
        # one with fewer stones
        c = -(vals - 1e-7)
        res = milp(c=c, constraints=cons, integrality=np.ones(self.n),
                   bounds=Bounds(lb, ub), options={"mip_rel_gap": 0})
        if not res.success:
            return None
        return [i for i in range(self.n) if res.x[i] > 0.5]

    def page_from(self, idx, stat_values):
        chosen = [self.placements[i] for i in idx]
        sparks = ps.fill_sparks(chosen, stat_values)
        return {"placements": chosen, "sparks": sparks,
                "totals": ps.page_totals(chosen, sparks),
                "passive": ps.passive_of(chosen)}


_PROB = None


def problem():
    global _PROB
    if _PROB is None:
        _PROB = PageProblem()
    return _PROB


# ------------------------------------------------------------ jobs (run in parallel)
def score_page(base_setup, totals, passive, ref, weights):
    e = evaluate(dict(base_setup, page=totals, passive=passive), ref, weights)
    # KNOBS "objective" = "early_late": add the late-game duel (tools/late_game.py)
    if KNOBS.get("objective") == "early_late":
        import late_game
        late = late_game.late_score(base_setup, totals, passive)
        w = KNOBS["early_late_weights"]
        e = dict(e, early_score=e["score"], late_score=late,
                 score=(w["early"] * e["score"] + w["late"] * late) / (w["early"] + w["late"]))
    return e


def _score_only(base_setup, totals, passive, ref, weights):
    return score_page(base_setup, totals, passive, ref, weights)["score"]


def _solve_job(vals, pvals, pid):
    return problem().solve_indices(vals, pvals, pid)


def score_pages(base_setup, pages, ref, weights):
    """Full sim for a list of pages, in parallel."""
    return pmap(score_page, [(base_setup, p["totals"], p["passive"], ref, weights) for p in pages])


# ------------------------------------------------------------ step 1
def marginal_values(base_setup, totals, passive, ref, weights, stats=None):
    """Slope of the score per point of each stat, around `totals`.
    Measured at -2, -1, +1, +2 steps with a straight-line fit: that
    smooths out the sim's small jumps (a creature dying one slice early)."""
    keys = [k for k in (stats or gamedata.ALL_STATS) if k != "Vim_per5"]
    jobs, where = [], []
    for k in keys:
        for m in (-2, -1, 1, 2):
            t = dict(totals)
            t[k] = t.get(k, 0.0) + m * STEP[k]
            jobs.append((base_setup, t, passive, ref, weights))
            where.append((k, m * STEP[k]))
    scores = pmap(_score_only, jobs)
    vals = {"Vim_per5": 0.0}   # vim income does not change clear, hp or burst
    for k in keys:
        xs = [x for (kk, x) in where if kk == k]
        ys = [s for (kk, _), s in zip(where, scores) if kk == k]
        vals[k] = float(np.polyfit(np.array(xs), np.array(ys), 1)[0])
    return vals


def passive_values(base_setup, totals, ref, weights, current=()):
    """What each passive adds on top of the page's current passives (same
    stat totals): with it minus without it. For a passive already on the
    page, that is the loss from taking it off."""
    current = tuple(sorted(current or ()))
    pids = sorted(gamedata.passive_stones())
    sets = [current]
    for p in pids:
        if p in current:
            sets.append(tuple(x for x in current if x != p))
        else:
            sets.append(tuple(sorted(current + (p,))))
    scores = pmap(_score_only, [(base_setup, totals, s, ref, weights) for s in sets])
    out = {}
    for p, s in zip(pids, scores[1:]):
        out[p] = (scores[0] - s) if p in current else (s - scores[0])
    return out


# ------------------------------------------------------------ steps 2-4
def _add_pages(prob, idx_lists, vals, base_setup, ref, weights, tried):
    """Turn solver answers into pages, full-sim the new ones."""
    pages = []
    for idx in idx_lists:
        if idx is None:
            continue
        pg = prob.page_from(idx, vals)
        sig = signature(pg)
        if sig not in tried and sig not in [signature(p) for p in pages]:
            pages.append(pg)
    for pg, e in zip(pages, score_pages(base_setup, pages, ref, weights)):
        tried[signature(pg)] = (pg, e)


def iterate(prob, base_setup, ref, weights, start_totals, start_passive, tried,
            max_iter=8, log=print):
    """Step 3: values -> exact pages (no passive + each passive) -> best
    page -> new values, until the page stops changing."""
    totals, passive = dict(start_totals or {}), tuple(start_passive or ())
    history, last_sig, best_so_far, stale = [], None, -1e9, 0
    seen_vals, seen_pvals = [], []
    pids = ["free", "none"] + sorted(gamedata.passive_stones())
    for it in range(max_iter):
        seen_vals.append(marginal_values(base_setup, totals, passive, ref, weights))
        seen_pvals.append(passive_values(base_setup, totals, ref, weights, passive))
        # Solve with the AVERAGE of every round's measured values: values
        # measured on one page alone can overshoot and make the solver swap
        # between two pages; the running average settles.
        vals = {k: float(np.mean([v[k] for v in seen_vals])) for k in seen_vals[0]}
        pvals = {k: float(np.mean([v[k] for v in seen_pvals])) for k in seen_pvals[0]}
        idx_lists = pmap(_solve_job, [(vals, pvals, pid) for pid in pids])
        _add_pages(prob, idx_lists, vals, base_setup, ref, weights, tried)
        cands = [tried[signature(prob.page_from(i, vals))] for i in idx_lists if i is not None]
        best_page, best_ev = max(cands, key=lambda pe: pe[1]["score"])
        sig = signature(best_page)
        history.append({"iter": it, "values": vals, "passive_values": pvals,
                        "score": best_ev["score"], "passive": best_page["passive"],
                        "totals": best_page["totals"]})
        log(f"   iteration {it + 1}: score {best_ev['score']:.4f} "
            f"passive={fmt_passives(best_page['passive'])} {fmt_totals(best_page['totals'])}")
        if sig == last_sig:
            break                       # the page stopped changing
        if best_ev["score"] > best_so_far + 1e-6:
            best_so_far, stale = best_ev["score"], 0
        else:
            stale += 1
            if stale >= 2:              # two rounds with nothing better
                break
        last_sig = sig
        totals, passive = best_page["totals"], best_page["passive"]
    return history, vals, pvals


def explore(prob, base_setup, ref, weights, vals, pvals, tried, n=40, seed=1):
    """Step 4: nudge every value by a random factor and solve the exact page
    for each nudge, with no passive and with the passives worth most."""
    rng = np.random.default_rng(seed)
    useful = ["free", "none"] + [p for p, v in sorted(pvals.items(), key=lambda kv: -kv[1]) if v > 0][:4]
    jobs = []
    for _ in range(n):
        nudged = {k: v * float(np.exp(rng.normal(0, 0.7))) for k, v in vals.items()}
        pn = {k: v * float(np.exp(rng.normal(0, 0.7))) for k, v in pvals.items()}
        for pid in useful:
            jobs.append((nudged, pn, pid))
    idx_lists = pmap(_solve_job, jobs)
    # sparks are chosen with the real (un-nudged) values
    _add_pages(prob, idx_lists, vals, base_setup, ref, weights, tried)


def optimise(base_setup, ref, weights=None, rounds=5, log=print, seed=1, start=None, start_passive=()):
    """Rounds of (iterate, explore), each restarting from the best page,
    until a round finds nothing better. Returns
    (best page, its evaluation, every page tried, history)."""
    prob = problem()
    tried, history = {}, []
    start, passive = dict(start or {}), tuple(start_passive or ())
    best_score = -1e9
    for r in range(rounds):
        log(f"  round {r + 1}: value iteration")
        h, vals, pvals = iterate(prob, base_setup, ref, weights, start, passive, tried, log=log)
        history += h
        log(f"  round {r + 1}: exploration")
        explore(prob, base_setup, ref, weights, vals, pvals, tried, seed=seed + r)
        page, ev = max(tried.values(), key=lambda pe: pe[1]["score"])
        log(f"  best so far {ev['score']:.4f} passive={fmt_passives(page['passive'])} "
            f"{fmt_totals(page['totals'])} ({len(tried)} pages checked)")
        if ev["score"] <= best_score + 1e-6:
            break
        best_score = ev["score"]
        start, passive = page["totals"], page["passive"]
    page, ev = max(tried.values(), key=lambda pe: pe[1]["score"])
    return page, ev, tried, history


def signature(page):
    t = page["totals"]
    return (tuple(page["passive"] or ()),) + tuple(sorted((k, round(v, 3)) for k, v in t.items() if abs(v) > 1e-9))


def fmt_passives(p):
    return "+".join(p) if p else "none"


def fmt_totals(t):
    return ", ".join(f"{k} {v:g}" for k, v in sorted(t.items()) if abs(v) > 1e-9)
