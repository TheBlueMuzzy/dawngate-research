"""Sim 2.0 step (g): the BASIC build for all six junglers.

Muzzy (2026-12-23): "for the base build, you would choose from the most
efficient items for that shaper, and cross reference that choice with the
state of the game and the fights to determine if it should be a different
item in that slot, at that time."

1. Worth, refreshed (--values): every legendary's worth per shaper on
   today's sim (search2.vim_values), at the three moments (knobs
   sim2_anchors) with his level and creature kills read off HIS curve from
   his best first-clear tree policy (cell human / human2014, as step f's
   picks). Also at the physical-heavy and magic-heavy enemy mixes
   (data/damage_mix.json) for the coach table. -> results/vim_values_g.json
   (results/vim_values.json is left as it was: the old goals read it).
2. The two-stage search per basic goal (data/goals.json "<shaper>_basic";
   pool "item_pools" = data/item_pools.json): stage 1 ranks by the refreshed
   worth (soft, plus the random check sample), stage 2 plays the fights at
   each buy's minute and level (sim2_picks.run_goal, the same method as
   every goal), compared with the game's suggested build under the same
   judge ("live": {"suggested": true}).
3. Slot swaps: in each of the pick's six slots, every other pool item is
   tried at that slot's buy time (the rest of the build kept); every swap
   that wins is reported with its margin vs the tie threshold (TIE). The
   best swaps then play the whole grid (enemy damage mix x enemy behind /
   even / ahead x our buys late / on time / early): the scenarios where a
   swap wins = "a different item in that slot, at that time".

    python tools/basic_builds.py --values            refresh the worth (6 shapers, ~5 min)
    python tools/basic_builds.py basko_basic ...     one or more basic goals -> results/basic_builds/<goal>.json
    python tools/basic_builds.py --report            results/basic_builds.md + .json from the goal files
Use PYTHONHASHSEED=0 for runs whose output is committed (tied slot order).
"""
import contextlib
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamedata  # noqa: E402
import items as itm  # noqa: E402
import parallel  # noqa: E402
import search2 as s2  # noqa: E402
import sim2_cache  # noqa: E402
import sim2_picks as sp  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
VV_G_PATH = os.path.join(RESULTS, "vim_values_g.json")
OUT_DIR = os.path.join(RESULTS, "basic_builds")
SHAPERS = ("basko", "petrus", "salous", "freia", "desecrator", "viridian")
BASIC_GOALS = {sh: f"{sh}_basic" for sh in SHAPERS}
SWAP_GRID_PER_SLOT = 2          # the best swaps per slot (by the whole-build margin) that also play the grid


# ------------------------------------------------------------ 1. worth on his own curve
def tree_curves(sh):
    """His vim / level / kill curves from his best tree policy (sim2_picks.goal_curves, cell human / human2014)."""
    setup = s2.shaper_setup(sh)
    fb = s2.default_first_back(sh)
    old = dict(sp.CURVES)
    sp.CURVES.update({"from": "tree", "preset": "human", "pool": "human2014", "reading": "default"})
    try:
        curves, info = sp.goal_curves(sh, setup, fb)
    finally:
        sp.CURVES.clear()
        sp.CURVES.update(old)
    return curves, info


def tree_anchors(curves, anchors=None):
    """The knobs' moments (time, other vim) with HIS level and creature kills
    read off his curve. Past 10:00 his curves are the knobs' own points, so
    only the first moment can move."""
    anchors = anchors if anchors is not None else KNOBS["sim2_anchors"]
    return [{"t": a["t"], "level": s2.level_at(curves, a["t"]), "kills": int(round(s2.interp(curves["kills"], a["t"]))),
             "other_vim": a["other_vim"]} for a in anchors]


@contextlib.contextmanager
def anchors_set(anchors):
    """KNOBS sim2_anchors = anchors inside the block (vim_values, pair_values
    and stage 1 read them); restored after, also on an error."""
    old = KNOBS["sim2_anchors"]
    KNOBS["sim2_anchors"] = [dict(a) for a in anchors]
    try:
        yield
    finally:
        KNOBS["sim2_anchors"] = old


def mix_reads():
    """{label: magic share} for the coach table: the damage-mix file's most
    physical and most magic mixes, and the centre."""
    mixes = s2.load_damage_mix()
    phys = min(mixes, key=lambda m: m["magic"])
    mag = max(mixes, key=lambda m: m["magic"])
    return {"physical_heavy": phys["magic"], "centre": s2.centre_mix(), "magic_heavy": mag["magic"]}


def refresh_values(shapers=SHAPERS, log=print):
    out = {"note": "Step (g): search2.vim_values per shaper on today's sim, moments from his tree curve "
                   "(tools/basic_builds.py tree_anchors). 'by_mix' = the same at the physical-heavy and "
                   "magic-heavy enemy mixes (items + stats only).",
           "stat_vim": KNOBS["stat_vim"], "mixes": mix_reads(), "shapers": {}, "by_mix": {}, "curves_from": {},
           "runtime_s": {}}
    for sh in shapers:
        t = time.time()
        curves, info = tree_curves(sh)
        anc = tree_anchors(curves)
        out["curves_from"][sh] = {"actions": [a for a in info["policy"]["actions"] if a != "next"],
                                  "fb_t": curves["fb_t"], "vim_10": curves["vim_10"], "anchors": anc}
        with anchors_set(anc):
            vv = s2.vim_values(sh, log=log)
            vv.pop("raw", None)
            out["shapers"][sh] = vv
            out["by_mix"][sh] = {}
            for label in ("physical_heavy", "magic_heavy"):
                v = s2.vim_values(sh, log=log, mix=out["mixes"][label])
                out["by_mix"][sh][label] = {"items": v["items"], "stats": v["stats"]}
        out["runtime_s"][sh] = round(time.time() - t)
        log(f"  {sh}: anchors {anc}, {out['runtime_s'][sh]} s")
    with open(VV_G_PATH, "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1)
    return out


def load_values(path=VV_G_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------ 3. slot swaps
def swap_orders(pick, pool, goal):
    """[(slot index, old, new, order)]: every pool item not in the pick, in
    each slot, the rest of the build kept (legal orders only)."""
    out = []
    for k in range(len(pick)):
        for n in pool:
            if n in pick:
                continue
            o = tuple(pick[:k]) + (n,) + tuple(pick[k + 1:])
            if s2.legal(o, goal):
                out.append((k, pick[k], n, o))
    return out


def swap_report(base, swaps, tie=None):
    """base: the pick's stage-2 row {score, per_buy}; swaps: [(k, old, new,
    row)]. Returns every swap with its margins, best first:
      margin      = swapped build's score - the pick's (the whole game)
      at_buy      = the same at that slot's buy (per-buy score at checkpoint k)
      wins        = margin > 0; beats_tie = margin > tie (a real win, not a coin flip)
    and per slot the best swap."""
    tie = s2.TIE if tie is None else tie
    rows = []
    for k, old, new, r in swaps:
        pb, bb = r["per_buy"][k], base["per_buy"][k]
        m = r["score"] - base["score"]
        rows.append({"slot": k + 1, "old": old, "new": new, "t": bb["t"], "t_swapped": pb["t"], "level": bb["level"],
                     "margin": round(m, 4), "at_buy": round(pb["score"] - bb["score"], 4),
                     "wins": m > 0, "beats_tie": m > tie, "tie": tie, "order": list(r["order"])})
    rows.sort(key=lambda x: -x["margin"])
    best = {}
    for x in rows:
        best.setdefault(x["slot"], x)
    return {"swaps": rows, "wins": [x for x in rows if x["wins"]], "best_per_slot": [best[s] for s in sorted(best)]}


def scenario_wins(pick_scores, swap_scores, grid_scen, tie=None):
    """Where a swap wins on the grid: per scenario the margin (swap - pick);
    grouped by each scenario dimension (mix label, enemy, timing): the share
    of that group's scenarios (by weight) where the swap is ahead by more
    than tie, and the mean margin."""
    tie = s2.TIE if tie is None else tie
    m = np.array(swap_scores, dtype=float) - np.array(pick_scores, dtype=float)
    w = s2.scen_weights(grid_scen)
    groups = {}
    for dim, name in (("label", "mix"), ("enemy", "enemy"), ("timing", "timing")):
        for val in sorted({sc[dim] for sc in grid_scen}, key=str):
            sel = np.array([sc[dim] == val for sc in grid_scen])
            ww = w[sel] / w[sel].sum()
            groups[f"{name}={val}"] = {"win_share": round(float((m[sel] > tie) @ ww), 3),
                                       "mean_margin": round(float(m[sel] @ ww), 4)}
    return {"mean_margin": round(float(m @ w), 4), "win_share": round(float((m > tie) @ w), 3), "by": groups}


def slot_swaps(goal, setup, curves, pick, key, log=print):
    pool = s2.goal_pool(goal)
    cands = swap_orders(tuple(pick), pool, goal)
    log(f"  swaps: {len(cands)} single-slot swaps judged at the centre")
    rows = s2.judge_builds(goal, setup, curves, [tuple(pick)] + [c[3] for c in cands], goal_key=key)
    by = {tuple(r["order"]): r for r in rows}
    rep = swap_report(by[tuple(pick)], [(k, old, new, by[o]) for k, old, new, o in cands])
    # the grid for the best swaps per slot (+ every swap that beats the tie at the centre)
    on_grid = []
    for s in range(1, len(pick) + 1):
        on_grid += [x for x in rep["swaps"] if x["slot"] == s][:SWAP_GRID_PER_SLOT]
    on_grid += [x for x in rep["swaps"] if x["beats_tie"] and x not in on_grid]
    scen = s2.scenarios_grid()
    grid_scen = [dict(sc, dt=dt) for sc in scen for dt in s2.STEPS]
    log(f"  swaps: {len(on_grid)} on the grid x {len(grid_scen)} scenarios")
    g = sp.judge_grid(goal, setup, curves, [tuple(pick)] + [tuple(x["order"]) for x in on_grid], grid_scen, key)
    gb = {tuple(r["order"]): r["scores"] for r in g}
    for x in on_grid:
        x["grid"] = scenario_wins(gb[tuple(pick)], gb[tuple(x["order"])], grid_scen)
    rep["on_grid"] = on_grid
    rep["judged"] = len(cands)
    return rep


CLIMB_ROUNDS = 4        # at most this many swaps taken in a row


def the_grid():
    scen = s2.scenarios_grid()
    return [dict(sc, dt=dt) for sc in scen for dt in s2.STEPS]


def grid_summary(scores, grid_scen):
    w = s2.scen_weights(grid_scen)
    return {"mean": round(float(np.dot(scores, w)), 4), "worst": round(float(np.min(scores)), 4)}


def take_swap(on_grid, tie=None):
    """The swap to take: the one with the biggest grid mean margin, if that
    margin is more than the tie threshold; else None (the build stays)."""
    tie = s2.TIE if tie is None else tie
    ok = [x for x in on_grid if x.get("grid") and x["grid"]["mean_margin"] > tie]
    return max(ok, key=lambda x: x["grid"]["mean_margin"]) if ok else None


def climb(goal, setup, curves, pick, key, suggested=None, log=print, rounds=CLIMB_ROUNDS):
    """Muzzy's cross-check, done until it settles: swap rounds from the
    search's pick; a swap is TAKEN when it wins on the whole grid by more
    than the tie threshold (mean margin), then the swaps are tried again
    from the new build. Stops when no swap wins by more than the tie (or
    after `rounds` swaps). The final build and the suggested build then
    play the same grid."""
    cur, steps, first = tuple(pick), [], None
    for r in range(rounds + 1):
        rep = slot_swaps(goal, setup, curves, cur, key, log=log)
        first = first or rep
        best = max(rep["on_grid"], key=lambda x: x["grid"]["mean_margin"], default=None)
        step = {"round": r + 1, "from": list(cur), "judged": rep["judged"], "wins_at_centre": len(rep["wins"]),
                "beat_tie_at_centre": sum(x["beats_tie"] for x in rep["wins"]),
                "best_on_grid": None if best is None else {k: best[k] for k in ("slot", "old", "new", "t", "margin")}
                | {"grid_mean_margin": best["grid"]["mean_margin"], "grid_win_share": best["grid"]["win_share"]},
                "report": rep if r else None}
        steps.append(step)
        took = take_swap(rep["on_grid"])
        if took is None or r == rounds:
            break
        step["taken"] = {k: took[k] for k in ("slot", "old", "new", "t", "margin")} | {"grid": took["grid"]}
        log(f"  climb round {r + 1}: slot {took['slot']} {took['old']} -> {took['new']} wins the grid by "
            f"{took['grid']['mean_margin']:+.4f} (> tie {s2.TIE}): taken")
        cur = tuple(took["order"])
    grid_scen = the_grid()
    orders = [cur] + ([tuple(suggested)] if suggested and tuple(suggested) != cur else [])
    g = {tuple(r["order"]): r["scores"] for r in sp.judge_grid(goal, setup, curves, orders, grid_scen, key)}
    centre = {tuple(r["order"]): r for r in s2.judge_builds(goal, setup, curves, orders, goal_key=key)}
    final = {"order": list(cur), **grid_summary(g[cur], grid_scen), "centre_score": round(centre[cur]["score"], 4),
             "per_buy": centre[cur]["per_buy"], "swaps_taken": [s["taken"] for s in steps if s.get("taken")]}
    out = {"first_round": first, "steps": steps, "final": final}
    if suggested:
        sg = tuple(suggested)
        sug = {"order": list(sg), **grid_summary(g[sg], grid_scen), "centre_score": round(centre[sg]["score"], 4),
               "per_buy": centre[sg]["per_buy"]}
        m = final["mean"] - sug["mean"]
        out["final_vs_suggested"] = {"final": final["order"], "suggested": sug, "margin": round(m, 4), "tie": s2.TIE,
                                     "verdict": verdict(m),
                                     "by": scenario_wins(g[sg], g[cur], grid_scen)["by"]}
    return out


def verdict(m, tie=None):
    tie = s2.TIE if tie is None else tie
    return "beats it" if m > tie else "tie (within the threshold)" if m >= -tie else "loses to it"


# ------------------------------------------------------------ 2. one basic goal
NOT_SIM_CODE = ("basic_builds.py", "coach_tables.py", "item_types.py", "item_pools.py", "items_page.py", "coach_lookup.py",
                "fluidity_check.py",   # Fluidity checks: its sell runs only list jobs; its split runs add its own hash
                "matchup_builds.py", "matchup_report.py", "matchup.json",   # step (h): they only build the knob "matchup" (in every cache key) and the report
                "item_types.json", "item_type_rules.json")   # tags feed the pools (hashed in item_pools.json), never a fight


def sim_code_hash():
    """sim2_cache.code_hash without this step's report / table / data-making
    scripts (they never change a judged number: the pools they write are in
    data/*.json, which IS hashed), so fixing a report line keeps the cache."""
    import hashlib
    h = hashlib.sha1()
    for sub, ext in (("tools", ".py"), ("data", ".json")):
        d = os.path.join(gamedata.ROOT, sub)
        for n in sorted(os.listdir(d)):
            if n.endswith(ext) and n not in NOT_SIM_CODE:
                with open(os.path.join(d, n), "rb") as f:
                    h.update(n.encode("utf-8") + b"\0" + f.read())
    return h.hexdigest()


SEEDS_PATH = os.path.join(OUT_DIR, "seeds.json")


def load_seeds(path=SEEDS_PATH):
    """{goal: [build order, ...]}: known builds to check the climb's result against (g review)."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {k: [{"order": s["order"], "from": s["from"]} for s in v] for k, v in json.load(f)["goals"].items()}


def make_legal(order, goal, worth):
    """A known build made legal for the goal (g review seeds): left to right,
    an item is kept unless it's outside the goal's pool, forbidden, a repeat,
    or shares a passive with one already kept. Each hole is then filled, left
    to right, with the item of best worth (worth: {item: number}) that's in
    the pool and clashes with nothing kept. Returns (order, [(slot, old, new)])."""
    pool = s2.goal_pool(goal)
    bad = set(goal.get("forbidden", []))
    kept = []
    for n in order:
        ok = n in pool and n not in bad and n not in kept and not s2.isr.same_passive_clash([k for k in kept if k] + [n])
        kept.append(n if ok else None)
    changes = []
    for i, n in enumerate(kept):
        if n is not None:
            continue
        have = [k for k in kept if k]
        fill = max((c for c in pool if c not in have and c not in bad and not s2.isr.same_passive_clash(have + [c])),
                   key=lambda c: (worth.get(c, -1e9), c))
        kept[i] = fill
        changes.append((i + 1, order[i], fill))
    return kept, changes


def known_builds(sh):
    """Every known build for a shaper, (label, order): step (g)'s two runs
    (run.log pass 1 picks; pass 2's search pick and final, at 6c14933), the
    game's suggested build, and the live guide builds (Basko, Petrus, Freia)."""
    out = []
    for lab, o in STEP_G_BUILDS.get(sh, []):
        out.append((lab, list(o)))
    out.append(("the game's suggested build (data/suggested_builds.json)", sp.suggested_build(sh)))
    if sh == "basko":     # guide_data.py: sim_builds["basko"]["full"] = basko_his_build.json pick full
        hb = json.load(open(os.path.join(RESULTS, "basko_his_build.json"), encoding="utf-8"))["pick"]["full"]
        out.append(("live guide (guide_data.py sim_builds['basko'], basko_his_build.json)", list(hb)))
    if sh == "petrus":
        for tab, t in sp.live_tabs().items():
            out.append((f"live guide tab '{tab}' (guide_data.py _tabs)", list(t["full"])))
    if sh == "freia":     # guide_data.py: sim_builds["freia"]["full"] = freia_last_slot.json pick
        fl = json.load(open(os.path.join(RESULTS, "freia_last_slot.json"), encoding="utf-8"))["pick"]
        out.append(("live guide (guide_data.py sim_builds['freia'], freia_last_slot.json)", list(fl)))
    return out


# step (g)'s builds, from results/basic_builds/run.log (pass 1, pass 2) and the
# JSONs at 6c14933; all made on the OLD Haste formula
STEP_G_BUILDS = {
    "basko": [("step g pass 1 pick", ["Conquest", "Fluidity", "Ambition", "Judgement", "Finesse", "Justice"]),
              ("step g final (pass 2)", ["Conquest", "Strife", "Ambition", "Judgement", "Finesse", "Justice"])],
    "petrus": [("step g pass 2 pick = final", ["Decay", "Conquest", "Fluidity", "Faith", "Order", "Rampancy"])],
    "salous": [("step g pass 1 / 2 pick = final", ["Judgement", "Conquest", "Fluidity", "Strife", "Ambition", "Justice"])],
    "freia": [("step g pass 1 / 2 pick", ["Fluidity", "Ambition", "Faith", "Strife", "Equilibrium", "Judgement"]),
              ("step g final (pass 2)", ["Decay", "Ambition", "Faith", "Strife", "Equilibrium", "Judgement"])],
    "desecrator": [("step g pass 2 pick", ["Destruction", "Fluidity", "Faith", "Order", "Oppression", "Conquest"]),
                   ("step g final (pass 2)", ["Destruction", "Decay", "Faith", "Order", "Oppression", "Conquest"])],
    "viridian": [("step g pass 2 pick", ["Conquest", "Fluidity", "Ambition", "Equilibrium", "Faith", "Judgement"]),
                 ("step g final (pass 2)", ["Conquest", "Decay", "Ambition", "Equilibrium", "Faith", "Judgement"])],
}


def write_seeds(path=SEEDS_PATH):
    """results/basic_builds/seeds.json: every known build per basic goal,
    made legal (worth = coach_worth's basic-goal efficiency)."""
    goals = s2.load_goals()
    cw = json.load(open(os.path.join(RESULTS, "coach_worth.json"), encoding="utf-8"))["shapers"]
    out = {"note": "g review: known builds the basic-build climb is checked against (tools/basic_builds.py seed_check). "
                   "After the climb from the search pick, every seed plays the same 81-state grid; the best seed, if it "
                   "beats the climbed build by more than the tie, gets its own climb and the better final is the basic "
                   "build. Why: stage 1 is a soft ranking and can rank a good build out. A build that broke the goal's "
                   "rules was made legal (make_legal: the breaking item out, the best-worth legal item in; 'made_legal'). "
                   "Written by `python tools/basic_builds.py --seeds`.",
           "goals": {}}
    for sh in SHAPERS:
        key = f"{sh}_basic"
        worth = {n: v["goals"][key]["efficiency"] for n, v in cw[sh]["items"].items() if key in v["goals"]}
        rows, seen = [], set()
        for lab, o in known_builds(sh):
            lo, ch = make_legal(o, goals[key], worth)
            row = {"order": lo, "from": lab}
            if ch:
                row["made_legal"] = [{"slot": a, "old": b, "new": c} for a, b, c in ch]
                row["as_written"] = o
            if tuple(lo) in seen:
                continue
            seen.add(tuple(lo))
            rows.append(row)
        out["goals"][key] = rows
    with open(path, "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1)
    return out


def seed_check(goal, setup, res, key, seeds, log=print, tie=None):
    """g review: the re-run on the engine Haste formula landed below step (g)'s
    build for one shaper (the search's stage 1 is a soft ranking: it can rank
    the best build out). So after the climb, each known-good seed plays the
    same grid as the climbed build. A seed that beats it by more than the
    tie gets its own climb, and the better final replaces res["climb"]
    (the search pick's swaps, res["swaps"], stay as they were). Returns the
    record: every seed's grid mean and margin, and which was taken."""
    tie = s2.TIE if tie is None else tie
    rows = [s if isinstance(s, dict) else {"order": list(s), "from": "seed"} for s in seeds]
    pick = res.get("pick", {}).get("order")
    if pick:
        rows = [{"order": list(pick), "from": "this run's search pick"}] + rows
    cur = tuple(res["climb"]["final"]["order"])
    label, seeds = {}, []
    for r in rows:
        o = tuple(r["order"])
        if o == cur:
            label.setdefault(cur, r["from"])
        if o != cur and s2.legal(o, goal) and o not in label:
            label[o] = r["from"]
            seeds.append(o)
    rec = {"tried": [], "taken": None, "climbed_build_is_also": label.get(cur)}
    if not seeds:
        return rec
    grid_scen = the_grid()
    g = {tuple(r["order"]): r["scores"] for r in sp.judge_grid(goal, setup, res["curves"], [cur] + seeds, grid_scen, key)}
    w = s2.scen_weights(grid_scen)
    base = float(np.dot(g[cur], w))
    for s in seeds:
        m = float(np.dot(g[s], w)) - base
        rec["tried"].append({"order": list(s), "from": label[s], "mean": round(base + m, 4), "margin_vs_climbed": round(m, 4),
                             "beats_tie": m > tie})
        log(f"  seed {list(s)} ({label[s]}): grid {base + m:+.4f} vs the climbed build {base:+.4f} ({m:+.4f})")
    best = max(rec["tried"], key=lambda x: x["margin_vs_climbed"])
    if not best["beats_tie"]:
        return rec
    cl2 = climb(goal, setup, res["curves"], tuple(best["order"]), key, suggested=res.get("live"), log=log)
    first = cl2.pop("first_round")
    if cl2["steps"][0].get("report") is None:      # the seed's own first round (res["swaps"] is the search pick's)
        cl2["steps"][0]["report"] = first
    if cl2["final"]["mean"] > res["climb"]["final"]["mean"]:
        rec["taken"] = {"seed": best["order"], "seed_from": best["from"], "final": cl2["final"]["order"], "mean": cl2["final"]["mean"],
                        "replaced": {"order": res["climb"]["final"]["order"], "mean": res["climb"]["final"]["mean"]}}
        cl2["from_seed"] = best["order"]
        res["climb"] = cl2
        log(f"  seed taken: climb from {best['order']} -> {cl2['final']['order']} ({cl2['final']['mean']:+.4f})")
    return rec


def run_basic(key, goals=None, vv=None, log=sp.log):
    goals = goals or s2.load_goals()
    goal = goals[key]
    sh = goal["shaper"]
    vv = vv or load_values()
    anc = vv["shapers"][sh]["anchors"]
    gk = goal.get("knobs") or {}
    old = {n: KNOBS.get(n) for n in gk}
    KNOBS.update(gk)
    cache = sim2_cache.Cache(f"g_{key}")
    cache.code = sim_code_hash()
    s2.pmap = cache.pmap
    t0 = time.time()
    try:
        with anchors_set(anc):
            res = sp.run_goal(key, goal, vv["shapers"], None)
            setup = s2.shaper_setup(sh)
            cl = climb(goal, setup, res["curves"], res["pick"]["order"], key, suggested=res.get("live"), log=log)
            res["swaps"] = cl.pop("first_round")       # every swap tried from the search's pick
            res["climb"] = cl                           # the swaps taken, the final build, final vs suggested
            res["seeds"] = seed_check(goal, setup, res, key, load_seeds().get(key, []), log=log)
    finally:
        KNOBS.update(old)
        s2.pmap = parallel.pmap
    res["anchors"] = anc
    res["pool"] = s2.goal_pool(goal)
    res["knobs"] = gk
    res["cache"] = {"hits": cache.hits, "misses": cache.misses}
    res["timings_s"]["with_swaps"] = round(time.time() - t0, 1)
    res["vs_suggested"] = vs_suggested(res)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, f"{key}.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(res, f, indent=1, default=str)
    w = res["swaps"]["wins"]
    fin, fvs = res["climb"]["final"], res["climb"].get("final_vs_suggested") or {}
    log(f"  {key}: search pick {res['pick']['order']}; {len(w)} winning swaps from it, {sum(x['beats_tie'] for x in w)} beat the tie; "
        f"basic build {fin['order']} (grid mean {fin['mean']:+.4f}); vs suggested {fvs.get('margin', float('nan')):+.4f} "
        f"({fvs.get('verdict', '-')})")
    return res


def vs_suggested(res, tie=None):
    """The pick vs the game's suggested build, same judge, same grid: the
    margin of the grid means and its verdict against the tie threshold."""
    tie = s2.TIE if tie is None else tie
    p, s = res["pick"], res.get("live_stats")
    if not s:
        return {"margin": float("nan"), "verdict": "no suggested build judged"}
    m = p["mean"] - s["mean"]
    return {"pick": p["order"], "suggested": s["order"], "pick_mean": p["mean"], "suggested_mean": s["mean"],
            "margin": round(m, 4), "tie": tie, "verdict": verdict(m, tie), "suggested_legal_in_pool": s["legal_for_goal"],
            "pick_top_share": p["top_share"], "suggested_top_share": s["top_share"],
            "pick_worst": p["worst"], "suggested_worst": s["worst"]}


# ------------------------------------------------------------ report
def fmt_t(t):
    t = int(round(t))
    return f"{t // 60}:{t % 60:02d}"


def load_results():
    out = {}
    for sh in SHAPERS:
        p = os.path.join(OUT_DIR, f"{BASIC_GOALS[sh]}.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                out[BASIC_GOALS[sh]] = json.load(f)
    return out


def build_text(order, per_buy):
    return ", ".join(f"{n} {fmt_t(b['t'])}" for n, b in zip(order, per_buy)) if per_buy else ", ".join(order)


def where_text(g):
    if not g:
        return "-"
    ws = [f"{k} {v['win_share']:.0%}" for k, v in g["by"].items() if v["win_share"] >= 0.5]
    return f"{g['win_share']:.0%} of the grid (mean {g['mean_margin']:+.3f})" + (f"; {', '.join(ws)}" if ws else "")


BASIC_SCHEMA = [
    "goals.<goal> = {shaper, basic_build [6 items in buy order], buy_times [s, on his tree curve], levels [his level at each buy],",
    "  grid_mean / grid_worst (score over the 81-state grid; 0 = even with plain stats), swaps_taken [{slot, old, new, ...}],",
    "  vs_suggested {margin, verdict, tie, by.<grid group>}, search_pick, search_pick_vs_suggested,",
    "  winning_swaps_from_search_pick [{slot, t, level, old, new, margin (whole game), at_buy (at that buy), beats_tie}],",
    "  winning_swaps_from_basic_build [the same, from the FINAL build: the climb's last round, g review 7],",
    "  seed_check {tried [{order, mean, margin_vs_climbed, beats_tie}], taken} (g review: step g's builds checked on the same grid)}.",
    "Read it with tools/coach_lookup.py (basic_build, next_buy, swaps_at)."]


def last_round(res):
    """The climb's last swap round: the swaps tried from the FINAL build
    (the first round's report when no swap was taken). g review 7: the coach
    reads these, so its swaps are for items that are in the basic build."""
    cl = res["climb"]
    st = cl["steps"][-1]
    if st["from"] != cl["final"]["order"]:
        raise ValueError(f"the climb's last round is from {st['from']}, not the final build {cl['final']['order']}")
    if st.get("report") is not None:
        return st["report"]
    if list(res["pick"]["order"]) != list(st["from"]):
        raise ValueError(f"no swap report from the final build {st['from']} (res['swaps'] is from the search pick)")
    return res["swaps"]


def write_report(allres=None):
    allres = allres if allres is not None else load_results()
    L = ["# Basic builds for the six junglers (Sim 2.0 step g)", "",
         "Made by `tools/basic_builds.py --report` from results/basic_builds/<goal>.json. Method and reading: notes/sim2/STEP_G.md.",
         f"Judge: duel 1, gank 1, reach 0.25. Tie threshold {s2.TIE}. 'mean' = the robustness grid's weighted mean score "
         "(0 = even with a shaper who spent the same vim on plain stats).",
         "- **Search pick** = the two-stage search's robust pick. **Basic build** = the search pick after the swaps that win "
         "the whole grid by more than the tie (taken one at a time, re-tried after each).", ""]
    L.append("| Jungler | Basic build (buy order, buy time) | grid mean | swaps taken | vs suggested | search pick |")
    L.append("|---|---|---|---|---|---|")
    summary = {}
    for key, r in allres.items():
        cl = r["climb"]
        fin, fvs = cl["final"], cl.get("final_vs_suggested") or {}
        taken = "; ".join(f"{t['slot']}: {t['old']} -> {t['new']}" for t in fin["swaps_taken"]) or "none"
        if cl.get("from_seed"):
            taken = "climbed from step (g)'s build (seed): " + taken
        L.append(f"| {r['shaper'].capitalize()} | {build_text(fin['order'], fin['per_buy'])} | {fin['mean']:+.3f} | {taken} | "
                 f"{fvs.get('margin', float('nan')):+.3f} ({fvs.get('verdict', '-')}) | {', '.join(r['pick']['order'])} |")
        summary[key] = {"shaper": r["shaper"], "basic_build": fin["order"], "buy_times": [b["t"] for b in fin["per_buy"]],
                        "levels": [b["level"] for b in fin["per_buy"]], "grid_mean": fin["mean"], "grid_worst": fin["worst"],
                        "swaps_taken": fin["swaps_taken"], "vs_suggested": fvs, "search_pick": r["pick"]["order"],
                        "search_pick_vs_suggested": r["vs_suggested"], "winning_swaps_from_search_pick": r["swaps"]["wins"],
                        "winning_swaps_from_basic_build": last_round(r)["wins"], "seed_check": r.get("seeds")}
    L.append("")
    for key, r in allres.items():
        vs, cl = r["vs_suggested"], r["climb"]
        fin, fvs = cl["final"], cl.get("final_vs_suggested") or {}
        L.append(f"## {r['shaper'].capitalize()}")
        L.append("")
        L.append(f"- Pool: {len(r['pool'])} items (data/item_pools.json). First back: {r['first_back'] or 'nothing (all into legendaries)'}; "
                 f"curves from the tree: {[a for a in r['curves_from']['policy']['actions'] if a != 'next']}.")
        L.append(f"- **Basic build: {build_text(fin['order'], fin['per_buy'])}** (grid mean {fin['mean']:+.3f}, worst {fin['worst']:+.3f}).")
        if fvs:
            sg = fvs["suggested"]
            L.append(f"- Suggested: {', '.join(sg['order'])} (grid mean {sg['mean']:+.3f}, worst {sg['worst']:+.3f}"
                     f"{'' if vs.get('suggested_legal_in_pool', True) else '; holds items outside his pool'}). "
                     f"Basic build - suggested = {fvs['margin']:+.3f} vs tie {fvs['tie']}: **{fvs['verdict']}**.")
            lose = [f"{k} ({v['mean_margin']:+.3f})" for k, v in fvs["by"].items() if v["mean_margin"] < 0]
            if lose:
                L.append(f"  - where the suggested build is ahead: {', '.join(lose)}")
        L.append(f"- Search pick: {', '.join(r['pick']['order'])} (grid mean {r['pick']['mean']:+.3f}, top share {r['pick']['top_share']:.0%}; "
                 f"vs suggested {vs['margin']:+.3f}, {vs['verdict']}). Identity: {r['pick'].get('identity')}.")
        for sd in (r.get("seeds") or {}).get("tried", []):
            L.append(f"- Seed check (g review), {sd.get('from', 'seed')}: {', '.join(sd['order'])} plays the grid at {sd['mean']:+.3f}, "
                     f"{sd['margin_vs_climbed']:+.3f} vs the build climbed from the search pick"
                     + (" -> **beats the tie: the climb ran from it**" if sd["beats_tie"] else " (inside the tie or behind: not used)"))
        if cl.get("from_seed"):
            tk = r["seeds"]["taken"]
            L.append(f"  - taken: the climb from it ends at {', '.join(tk['final'])} ({tk['mean']:+.3f}); it replaces "
                     f"{', '.join(tk['replaced']['order'])} ({tk['replaced']['mean']:+.3f})")
        L.append(f"- Stage 1 -> 2: the stage-2 winner's stage-1 rank {r['check']['stage2_winner_stage1_rank']} of {r['stage1_count']:,}; "
                 f"rank correlation {r['check']['spearman_all_judged']} (all judged), {r['check']['spearman_top_n']} (top N).")
        for st in cl["steps"]:
            b = st["best_on_grid"]
            t = st.get("taken")
            L.append(f"- Swap round {st['round']} from {', '.join(st['from'])}: {st['judged']} swaps, {st['wins_at_centre']} win at the centre "
                     f"({st['beat_tie_at_centre']} beat the tie); best on the grid: slot {b['slot']} {b['old']} -> {b['new']} "
                     f"{b['grid_mean_margin']:+.4f}" + (" -> **taken**" if t else " -> not taken (inside the tie)"))
        L.append("")
        L.append("Every swap that wins at the centre, from the search pick:")
        L.append("")
        L.append("| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |")
        L.append("|---|---|---|---|---|---|---|")
        grid = {(x["slot"], x["new"]): x.get("grid") for x in r["swaps"]["on_grid"]}
        for x in r["swaps"]["wins"]:
            L.append(f"| {x['slot']} | {fmt_t(x['t'])} lv{x['level']} | {x['old']} -> {x['new']} | {x['margin']:+.4f} | "
                     f"{x['at_buy']:+.4f} | {'yes' if x['beats_tie'] else 'no'} | {where_text(grid.get((x['slot'], x['new'])))} |")
        if not r["swaps"]["wins"]:
            L.append("| - | - | no swap wins at the centre | - | - | - | - |")
        L.append("")
        L.append("Best swap per slot from the search pick (wins or not), and where it wins on the grid:")
        L.append("")
        for x in r["swaps"]["best_per_slot"]:
            L.append(f"- slot {x['slot']} ({fmt_t(x['t'])}): {x['old']} -> {x['new']} {x['margin']:+.4f}; "
                     f"grid: {where_text(grid.get((x['slot'], x['new'])))}")
        L.append("")
    with open(os.path.join(RESULTS, "basic_builds.md"), "w", encoding="utf-8", newline="") as f:
        f.write(chr(10).join(L) + chr(10))
    with open(os.path.join(RESULTS, "basic_builds.json"), "w", encoding="utf-8", newline="") as f:
        json.dump({"note": "tools/basic_builds.py --report: one row per basic goal (full results in results/basic_builds/).",
                   "schema": BASIC_SCHEMA, "tie": s2.TIE, "goals": summary}, f, indent=1, default=str)
    return summary


def main(argv):
    if "--values" in argv:
        refresh_values(log=sp.log)
        parallel.shutdown()
        return
    if "--report" in argv:
        write_report()
        return
    if "--seeds" in argv:
        for k, v in write_seeds()["goals"].items():
            print(k, [(r["from"], r["order"], r.get("made_legal")) for r in v])
        return
    keys = [a for a in argv if not a.startswith("--")]
    goals = s2.load_goals()
    vv = load_values()
    for k in keys:
        run_basic(k, goals, vv)
    with open(os.path.join(OUT_DIR, "run.log"), "a", encoding="utf-8", newline="") as f:
        f.write("\n".join(sp.LOG) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main(sys.argv[1:])
