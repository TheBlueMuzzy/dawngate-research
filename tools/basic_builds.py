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


# ------------------------------------------------------------ 2. one basic goal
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
    s2.pmap = cache.pmap
    t0 = time.time()
    try:
        with anchors_set(anc):
            res = sp.run_goal(key, goal, vv["shapers"], None)
            setup = s2.shaper_setup(sh)
            res["swaps"] = slot_swaps(goal, setup, res["curves"], res["pick"]["order"], key, log=log)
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
    log(f"  {key}: pick {res['pick']['order']}; vs suggested {res['vs_suggested']['margin']:+.4f} "
        f"({res['vs_suggested']['verdict']}); {len(w)} winning swaps, {sum(x['beats_tie'] for x in w)} beat the tie")
    return res


def vs_suggested(res, tie=None):
    """The pick vs the game's suggested build, same judge, same grid: the
    margin of the grid means and its verdict against the tie threshold."""
    tie = s2.TIE if tie is None else tie
    p, s = res["pick"], res.get("live_stats")
    if not s:
        return {"margin": float("nan"), "verdict": "no suggested build judged"}
    m = p["mean"] - s["mean"]
    verdict = "beats it" if m > tie else "tie (within the threshold)" if m >= -tie else "loses to it"
    return {"pick": p["order"], "suggested": s["order"], "pick_mean": p["mean"], "suggested_mean": s["mean"],
            "margin": round(m, 4), "tie": tie, "verdict": verdict, "suggested_legal_in_pool": s["legal_for_goal"],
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


def write_report(allres=None):
    allres = allres if allres is not None else load_results()
    L = ["# Basic builds for the six junglers (Sim 2.0 step g)", "",
         "Made by `tools/basic_builds.py --report` from results/basic_builds/<goal>.json. Method and reading: notes/sim2/STEP_G.md.",
         f"Judge: duel 1, gank 1, reach 0.25. Tie threshold {s2.TIE}. 'mean' = the robustness grid's weighted mean score "
         "(0 = even with a shaper who spent the same vim on plain stats).", ""]
    L.append("| Jungler | Basic build (buy order, buy time) | grid mean | vs suggested | swaps that win (beat the tie) |")
    L.append("|---|---|---|---|---|")
    summary = {}
    for key, r in allres.items():
        pb = r["pick"].get("per_buy") or []
        order = ", ".join(f"{n} {fmt_t(b['t'])}" for n, b in zip(r["pick"]["order"], pb)) if pb else ", ".join(r["pick"]["order"])
        vs = r["vs_suggested"]
        w = r["swaps"]["wins"]
        L.append(f"| {r['shaper'].capitalize()} | {order} | {r['pick']['mean']:+.3f} | {vs['margin']:+.3f} ({vs['verdict']}) | "
                 f"{len(w)} ({sum(x['beats_tie'] for x in w)}) |")
        summary[key] = {"shaper": r["shaper"], "pick": r["pick"]["order"], "buy_times": [b["t"] for b in pb],
                        "levels": [b["level"] for b in pb], "mean": r["pick"]["mean"], "vs_suggested": vs,
                        "winning_swaps": w, "swaps_on_grid": r["swaps"]["on_grid"]}
    L.append("")
    for key, r in allres.items():
        vs = r["vs_suggested"]
        L.append(f"## {r['shaper'].capitalize()}")
        L.append("")
        L.append(f"- Pool: {len(r['pool'])} items (data/item_pools.json). First back: {r['first_back'] or 'nothing (all into legendaries)'}; "
                 f"curves from the tree: {[a for a in r['curves_from']['policy']['actions'] if a != 'next']}.")
        L.append(f"- Pick: **{', '.join(r['pick']['order'])}** (grid mean {r['pick']['mean']:+.3f}, worst {r['pick']['worst']:+.3f}, "
                 f"top share {r['pick']['top_share']:.0%}). Identity: {r['pick'].get('identity')}.")
        L.append(f"- Suggested: {', '.join(vs['suggested'])} (mean {vs['suggested_mean']:+.3f}, top share {vs['suggested_top_share']:.0%}"
                 f"{'' if vs['suggested_legal_in_pool'] else '; holds items outside his pool'}). "
                 f"Margin {vs['margin']:+.3f} vs tie {vs['tie']}: **{vs['verdict']}**.")
        L.append(f"- Stage 1 -> 2: winner's stage-1 rank {r['check']['stage2_winner_stage1_rank']} of {r['stage1_count']}; "
                 f"rank correlation {r['check']['spearman_all_judged']}.")
        L.append("")
        L.append("| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |")
        L.append("|---|---|---|---|---|---|---|")
        grid = {(x["slot"], x["new"]): x.get("grid") for x in r["swaps"]["on_grid"]}
        shown = r["swaps"]["wins"] or []
        for x in shown:
            g = grid.get((x["slot"], x["new"]))
            where = "-"
            if g:
                ws = [f"{k} {v['win_share']:.0%}" for k, v in g["by"].items() if v["win_share"] >= 0.5]
                where = f"{g['win_share']:.0%} of the grid" + (f"; {', '.join(ws)}" if ws else "")
            L.append(f"| {x['slot']} | {fmt_t(x['t'])} lv{x['level']} | {x['old']} -> {x['new']} | {x['margin']:+.4f} | "
                     f"{x['at_buy']:+.4f} | {'yes' if x['beats_tie'] else 'no'} | {where} |")
        if not shown:
            L.append("| - | - | no swap wins at the centre | - | - | - | - |")
        L.append("")
        L.append("Best swap per slot (wins or not), and where it wins on the grid:")
        L.append("")
        for x in r["swaps"]["best_per_slot"]:
            g = grid.get((x["slot"], x["new"]))
            gt = ""
            if g:
                top = sorted(g["by"].items(), key=lambda kv: -kv[1]["mean_margin"])[:2]
                gt = f"; grid: wins {g['win_share']:.0%} of scenarios, most in " + ", ".join(
                    f"{k} ({v['mean_margin']:+.3f})" for k, v in top)
            L.append(f"- slot {x['slot']} ({fmt_t(x['t'])}): {x['old']} -> {x['new']} {x['margin']:+.4f}{gt}")
        L.append("")
    with open(os.path.join(RESULTS, "basic_builds.md"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(L) + "\n")
    with open(os.path.join(RESULTS, "basic_builds.json"), "w", encoding="utf-8", newline="") as f:
        json.dump({"note": "tools/basic_builds.py --report: one row per basic goal (full results in results/basic_builds/).",
                   "tie": s2.TIE, "goals": summary}, f, indent=1, default=str)
    return summary


def main(argv):
    if "--values" in argv:
        refresh_values(log=sp.log)
        parallel.shutdown()
        return
    if "--report" in argv:
        write_report()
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
