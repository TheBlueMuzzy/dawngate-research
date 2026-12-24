"""Sim 2.0 step (b) runner: vim values, then per goal (data/goals.json) the
two-stage search, the robustness grid, and the robust pick vs the live tab.

    python tools/sim2_picks.py                 vim values (4 shapers) + the 3 Petrus goals
    python tools/sim2_picks.py freia_onhit     one or more goals by key (vim values reused)
    python tools/sim2_picks.py --values        only the vim values

Writes results/vim_values.json + .md, results/sim2_picks.json + .md (each
goal is merged into the json, so goals can run one at a time).
Method: tools/search2.py. Never touches guide_data.py or the site.
"""
import collections
import itertools
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamedata  # noqa: E402
import items as itm  # noqa: E402
import items_search as isr  # noqa: E402
import parallel  # noqa: E402
import search2 as s2  # noqa: E402
import sim2_cache  # noqa: E402
from knobs import KNOBS, haste_text, other_haste  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
VV_PATH = os.path.join(RESULTS, "vim_values.json")
PICKS_PATH = os.path.join(RESULTS, "sim2_picks.json")
SHAPERS = ("basko", "petrus", "salous", "freia", "desecrator", "viridian")   # Sim 2.0 (c): +2
PETRUS_GOALS = ("petrus_armor", "petrus_scaling", "petrus_burst")
LOG = []

# Step (f): where the vim / level / kill curves come from.
#   "tree"  (default): the jungler's best first-clear policy from the tree
#           table (results/first_clear_tree.json, cell preset x pool, normal
#           branch): its route order, first back time and the Vim he carries
#           into it (first_clear_tree.policy_curves). reading "solo_parasite"
#           = the risky option (a solo Parasite at 5:00), kept apart in its
#           own files.
#   "fixed" (--fixed-route): the fixed route + fixed first back
#           (search2.make_curves), the old path: byte-identical outputs.
#   python tools/sim2_picks.py petrus_armor                 tree, default reading -> results/sim2_picks_tree.*
#   python tools/sim2_picks.py petrus_armor --risky         tree, solo Parasite   -> results/sim2_picks_risky.*
#   python tools/sim2_picks.py petrus_armor --fixed-route   the old path          -> results/sim2_picks.*
#   --tree-preset P / --tree-pool Q: another tree cell (default human / human2014),
#           its own files: results/sim2_picks_tree_P_Q.* (risky: _risky_P_Q)
#   (the module docstring is left as it was: it is written into the json's "note")
CURVES = {"from": "tree", "preset": "human", "pool": "human2014", "reading": "default"}
CURVE_FLAG_S, CURVE_FLAG_VIM = 15.0, 100.0     # a tied tree policy that moves the first back by this much or the Vim at 10:00 by this much is flagged


def out_paths():
    """(json, md, log) for the current CURVES mode: the old path writes the
    old files; the tree's readings write their own, so results stay apart."""
    if CURVES["from"] == "fixed":
        tag = ""
    else:
        tag = "_tree" if CURVES["reading"] == "default" else "_risky"
        # another tree cell gets its own files: goals merge into one file, and
        # its header names one cell (f review 2)
        if (CURVES["preset"], CURVES["pool"]) != ("human", "human2014"):
            tag += f"_{CURVES['preset']}_{CURVES['pool']}"
    return (os.path.join(RESULTS, f"sim2_picks{tag}.json"), os.path.join(RESULTS, f"sim2_picks{tag}.md"),
            os.path.join(RESULTS, f"sim2_picks{tag}.log"))


class NoCurve(Exception):
    """This goal can't start from the tree policy (e.g. the risky reading's
    solo Parasite isn't safe with the goal's first back)."""


def goal_curves(sh, setup, fb):
    """(curves, info) for one goal. Fixed: search2.make_curves, info None."""
    if CURVES["from"] == "fixed":
        return s2.make_curves(setup, fb), None
    import first_clear_tree as ft
    pol = ft.picks_policy(sh, CURVES["preset"], CURVES["pool"], CURVES["reading"])
    with ft.parasite_allowed(pol["parasite"]):
        c = ft.policy_curves(setup, fb, sh, pol["actions"], CURVES["preset"], CURVES["pool"])
    if c is None:
        raise NoCurve(f"the tree policy {[a for a in pol['actions'] if a != 'next']} is not possible with "
                      f"first back {fb} (a choice on it fails: e.g. the solo Parasite is not safe with these items)")
    fixed = s2.make_curves(setup, fb)
    info = {"policy": c.pop("policy"),
            "tree": {k: pol.get(k) for k in ("value", "gain", "horizons", "reading", "cell", "chosen", "hp_kept")},
            "fixed_curve": {k: fixed[k] for k in ("fb_t", "vim_at_fb", "vim_10", "kills_10", "level_10")},
            "alternatives": [], "flags": []}
    if "ev_gain" in pol:                    # the risky reading: its EV gain too ("gain" = normal branch, f review 3)
        info["tree"]["ev_gain"] = pol["ev_gain"]
    if pol.get("stale"):                    # the tie-break's replay doesn't match the table (f review 4)
        info["flags"].append(pol["stale"])
    for acts, why, gaps in ft.policy_alternatives(sh, pol):
        with ft.parasite_allowed(pol["parasite"]):
            ca = ft.policy_curves(setup, fb, sh, acts, CURVES["preset"], CURVES["pool"])
        row = {"actions": acts, "why": why, "gaps": gaps}
        if ca is not None:
            ca.pop("policy")
            row.update({k: ca[k] for k in ("fb_t", "vim_at_fb", "vim_10", "kills_10", "level_10")})
            if abs(ca["fb_t"] - c["fb_t"]) >= CURVE_FLAG_S or abs(ca["vim_10"] - c["vim_10"]) >= CURVE_FLAG_VIM:
                info["flags"].append(f"a tied policy ({why}) moves the curve: first back {c['fb_t']:.0f} -> "
                                     f"{ca['fb_t']:.0f} s, Vim at 10:00 {c['vim_10']:.0f} -> {ca['vim_10']:.0f}")
        info["alternatives"].append(row)
    return c, info


def log(m=""):
    print(m, flush=True)
    LOG.append(m)


# ------------------------------------------------------------ the live guide tabs (read only)
def live_tabs():
    """The live Petrus tabs, read from tools/guide_data.py's `_tabs` block
    (executed on its own: importing guide_data would rebuild the site data)."""
    src = open(os.path.join(gamedata.ROOT, "tools", "guide_data.py"), encoding="utf-8").read()
    a = src.index("_R = lambda")
    b = src.index("for t in _tabs:")
    ns = {"json": json, "os": os, "ROOT": gamedata.ROOT}
    exec(compile(src[a:b], "guide_data.py (_tabs)", "exec"), ns)
    return {t["id"]: t for t in ns["_tabs"]}


SUGGESTED_PATH = os.path.join(gamedata.ROOT, "data", "suggested_builds.json")


def suggested_build(sh):
    """The game's suggested full build (data/suggested_builds.json): 3 core
    + 2 offensive + the first defensive, in that order (= three_loadouts'
    'full')."""
    b = json.load(open(SUGGESTED_PATH, encoding="utf-8"))["shapers"][sh]
    return list(b["core"]) + list(b["offensive"]) + list(b["defensive"][:1])


def live_build(goal):
    lv = goal.get("live") or {}
    if lv.get("suggested"):
        # step (g): the basic goals compare with the game's suggested build,
        # under the same judge; no first back of its own (the goal's is used)
        return suggested_build(goal["shaper"]), None, "data/suggested_builds.json (3 core + 2 offensive + 1st defensive)"
    if lv.get("shaper") == "petrus" and lv.get("tab"):
        t = live_tabs()[lv["tab"]]
        return list(t["full"]), list(t["first_back"]), f"guide_data.py _tabs['{lv['tab']}']"
    if lv.get("shaper") == "freia":
        # guide_data.py line ~103: sim_builds["freia"]["full"] = freia_last_slot.json "pick"
        full = json.load(open(os.path.join(RESULTS, "freia_last_slot.json"), encoding="utf-8"))["pick"]
        fb = json.load(open(os.path.join(RESULTS, "freia.json"), encoding="utf-8"))["pick"]["first_back"]
        return list(full), list(fb), "guide_data.py sim_builds['freia'] (freia_last_slot.json pick)"
    return None, None, None


# ------------------------------------------------------------ vim values
def run_values(shapers=SHAPERS):
    out = {"note": "tools/search2.py vim_values: worth in vim of every legendary (and stat) per shaper, "
                   "per anchor (knobs sim2_anchors) and judge. 'with' keys = 'now anchor/bought anchor'.",
           "stat_vim": KNOBS["stat_vim"], "shapers": {}, "runtime_s": {}}
    for sh in shapers:
        t = time.time()
        out["shapers"][sh] = s2.vim_values(sh, log=log)
        out["runtime_s"][sh] = round(time.time() - t)
        log(f"  {sh}: {out['runtime_s'][sh]} s")
        json.dump(out, open(VV_PATH, "w", encoding="utf-8", newline=""), indent=1)
    write_values_md(out)
    return out


FIGHT_W = {"duel": 1.0, "gank": 1.0, "reach": 0.25}   # the summary's weights (= the Armor and Scaling goals)


def fight_value(cell):
    """One number per item for the summary: duel, gank and reach weighted
    as FIGHT_W (in vim)."""
    xs = [(w, cell[k]) for k, w in FIGHT_W.items() if cell.get(k) is not None]
    return float(sum(w * x for w, x in xs) / sum(w for w, _ in xs)) if xs else None


def values_rows(vv):
    """Per item: price, passive price, realised stats + passive (fight value,
    at each anchor bought then, and at 25:00 if bought at the first anchor)."""
    rows = []
    A = len(vv["anchors"])
    for n, d in vv["items"].items():
        r = {"item": n, "price": d["price"], "stat_price": d["stat_price"], "passive_price": d["passive_price"]}
        for j in range(A):
            w = fight_value(d["with"][f"{j}/{j}"])
            so = fight_value(d["stats_only"][str(j)])
            r[f"item_{j}"] = w
            r[f"passive_{j}"] = None if w is None or so is None else w - so
        w0 = fight_value(d["with"][f"{A - 1}/0"])
        so = fight_value(d["stats_only"][str(A - 1)])
        r["passive_late_early_buy"] = None if w0 is None or so is None else w0 - so
        ps = [r[f"passive_{j}"] for j in range(A) if r[f"passive_{j}"] is not None]
        r["passive_mean"] = float(np.mean(ps)) if ps else None
        rows.append(r)
    return rows


def write_values_md(out):
    L = ["# Vim values per shaper (Sim 2.0 step b)", "",
         "Made by `tools/sim2_picks.py --values` (method: `tools/search2.py` vim_values). Raw: `results/vim_values.json`.", "",
         "- **What a number means:** the item (or passive) does in the fight what this much vim of plain stats does.",
         "  Plain stats = the average legendary's stat mix at shop prices (Power 30, Haste 30, Mastery 60, Pen 40, "
         "Health 2, Armor 15, MR 10, Lifedrain 45 per 1%).",
         "- **Fight value** = duel, gank and reach (how much sooner it reaches a fight) weighted 1 / 1 / 0.25 "
         "(the Armor and Scaling goals' weights). Moments: "
         + ", ".join(f"{a['t'] // 60}:{a['t'] % 60:02d} (level {a['level']}, {a['other_vim']} vim of other items)"
                     for a in KNOBS["sim2_anchors"]) + ".",
         "- **Passive** = item minus its own stats alone. **Worth / price** = passive vim / what the designers "
         "charge for the passive (item price - its stats at shop prices). Above 1 = a bargain for this shaper.",
         "- Bought-early column: the passive at 25:00 if bought at the first moment (stacking items: Strife, Prosperity).",
         "- **Vim curve** = (the item's stats at the vim rates + its passive's measured worth, mean over the moments) / "
         f"its price: over above {1 + KNOBS['sim2_curve_band']:.2f}, under below {1 - KNOBS['sim2_curve_band']:.2f}. "
         "Each goal's own curve (its judge weights) is in results/sim2_picks.md.", ""]
    for sh, vv in out["shapers"].items():
        L.append(f"## {sh.capitalize()}")
        L.append("")
        L.append("Stats, vim of fight value per 1000 vim spent on the stat (1000 = worth its price):")
        L.append("")
        L.append("| Stat | " + " | ".join(f"{a['t'] // 60}:{a['t'] % 60:02d}" for a in vv["anchors"]) + " |")
        L.append("|---|" + "---|" * len(vv["anchors"]))
        for st, d in vv["stats"].items():
            cells = []
            for j in range(len(vv["anchors"])):
                f = fight_value(d[str(j)])
                cells.append("-" if f is None else f"{f:.0f}")
            L.append(f"| {st} | " + " | ".join(cells) + " |")
        L.append("")
        rows = [r for r in values_rows(vv) if r["passive_mean"] is not None]
        rows.sort(key=lambda r: -(r["passive_mean"] / r["passive_price"] if r["passive_price"] > 100 else -9))
        L.append("Items, highest passive worth / price first (passives priced under 100 vim at the end):")
        L.append("")
        A = len(vv["anchors"])
        L.append("| Item | Price | Passive price | Passive vim " + " / ".join(
            f"{a['t'] // 60}:{a['t'] % 60:02d}" for a in vv["anchors"]) + " | Bought early, at 25:00 | Worth / price | Item vim at 25:00 | Vim curve |")
        L.append("|---|---|---|---|---|---|---|---|")
        for r in rows:
            ratio = f"{r['passive_mean'] / r['passive_price']:.2f}" if r["passive_price"] > 100 else "-"
            pv = " / ".join("-" if r[f"passive_{j}"] is None else f"{r[f'passive_{j}']:.0f}" for j in range(A))
            late = "-" if r["passive_late_early_buy"] is None else f"{r['passive_late_early_buy']:.0f}"
            it = "-" if r[f"item_{A - 1}"] is None else f"{r[f'item_{A - 1}']:.0f}"
            c = s2.item_curve(vv, r["item"], FIGHT_W)
            L.append(f"| {r['item']} | {r['price']} | {r['passive_price']} | {pv} | {late} | {ratio} | {it} | "
                     f"{c['efficiency']:.2f} {c['verdict']} |")
        L.append("")
    open(os.path.join(RESULTS, "vim_values.md"), "w", encoding="utf-8", newline="").write("\n".join(L) + "\n")


# ------------------------------------------------------------ one goal
def pick_for_stage2(ranked, n, per_set=3):
    out, count = [], {}
    for o, est in ranked:
        key = tuple(sorted(o))
        if count.get(key, 0) >= per_set:
            continue
        count[key] = count.get(key, 0) + 1
        out.append((o, est))
        if len(out) >= n:
            break
    return out


def run_goal(key, goal, vv_all, save_vv=None):
    t0 = time.time()
    sh = goal["shaper"]
    setup = s2.shaper_setup(sh)
    live, live_fb, live_src = live_build(goal)
    fb = goal.get("first_back") or live_fb or s2.default_first_back(sh)
    curves, cinfo = goal_curves(sh, setup, fb)
    log(f"\n=== {goal['name']} ({sh}); first back {fb}; vim curve {[(round(t), round(v)) for t, v in curves['vim']]}")
    res = {"name": goal["name"], "shaper": sh, "judge": goal["judge"], "first_back": fb, "curves": curves,
           "live": live, "live_source": live_src, "timings_s": {}}
    if cinfo is not None:
        res["curves_from"] = cinfo
        fc = cinfo["fixed_curve"]
        log(f"  curves from the tree ({cinfo['tree']['reading']}, {'/'.join(cinfo['tree']['cell'])}): "
            f"{[a for a in cinfo['policy']['actions'] if a != 'next']}; first back {curves['fb_t']:.0f} s "
            f"(fixed {fc['fb_t']:.0f}), Vim then {curves['vim_at_fb']:.0f} (fixed {fc['vim_at_fb']:.0f}), "
            f"at 10:00 {curves['vim_10']:.0f} (fixed {fc['vim_10']:.0f}); chosen: {cinfo['tree']['chosen']}")
        for f_ in cinfo["flags"]:
            log(f"  UNSURE: {f_}")

    # pair interactions for this goal's pool (kept in vim_values.json)
    t = time.time()
    vv_all[sh]["pairs"] = s2.pair_values(sh, s2.goal_pool(goal), vv_all[sh], setup=setup, log=log)
    res["timings_s"]["pairs"] = round(time.time() - t, 1)
    if save_vv:
        save_vv()

    # stage 1
    t = time.time()
    ranked = s2.stage1(goal, vv_all[sh], curves, log=log)
    res["timings_s"]["stage1"] = round(time.time() - t, 1)
    res["stage1_count"] = len(ranked)
    log(f"  stage 1: {len(ranked)} legal ordered builds ranked in {res['timings_s']['stage1']} s; "
        f"best {list(ranked[0][0])} est {ranked[0][1]:+.4f}")
    rank_of = {o: i for i, (o, _) in enumerate(ranked)}
    est_of = dict(ranked)

    # stage 2: the best N (at most 3 orders per item set) + a check sample from the rest
    N = KNOBS["sim2_stage2_n"]
    top = pick_for_stage2(ranked, N)
    by_set = goal.get("stage2_by_set")
    if by_set:
        # wide stage 2 (burst check 2026-12-22: stage 1 predicts Burst
        # poorly): every legal item set, judged once in its best stage-1
        # order; then the best sets' other orders (below)
        seen = set()
        top = []
        for o, e in ranked:
            s = frozenset(o)
            if s not in seen:
                seen.add(s)
                top.append((o, e))
        log(f"  stage 2 by set: {len(top)} item sets, each in its best stage-1 order")
    rest_idx = np.unique(np.geomspace(len(top) + 1, len(ranked) - 1, KNOBS["sim2_stage2_check_n"]).astype(int)) \
        if len(ranked) > len(top) + 2 else []
    sample = [ranked[i] for i in rest_idx if ranked[i][0] not in dict(top)]
    judged = [o for o, _ in top] + [o for o, _ in sample]
    live_t = tuple(live) if live else None
    if live_t and live_t not in judged:
        judged.append(live_t)
    t = time.time()
    rows = s2.judge_builds(goal, setup, curves, judged, goal_key=key)
    res["timings_s"]["stage2"] = round(time.time() - t, 1)
    by = {tuple(r["order"]): r for r in rows}
    in_top = {o for o, _ in top}
    if by_set:
        # the best sets: their next-best stage-1 orders too
        best_sets = sorted((r for r in rows if tuple(r["order"]) in in_top), key=lambda r: -r["score"])
        best_sets = {frozenset(r["order"]) for r in best_sets[:by_set["refine_sets"]]}
        count, more = {}, []
        for o, e in ranked:
            s = frozenset(o)
            if s in best_sets and count.get(s, 0) < by_set["refine_orders"]:
                count[s] = count.get(s, 0) + 1
                if o not in by:
                    more.append(o)
        log(f"  stage 2 by set: the best {len(best_sets)} sets, {len(more)} more orders")
        for r in s2.judge_builds(goal, setup, curves, more, goal_key=key):
            by[tuple(r["order"])] = r
        in_top |= set(more)
        rows = list(by.values())
    best2 = max((r for r in rows if tuple(r["order"]) != live_t or s2.legal(live_t, goal)), key=lambda r: r["score"])
    widened = 0
    while tuple(best2["order"]) not in in_top and widened < 2:
        # stage 2's winner came from the check sample: widen the cut
        widened += 1
        more = pick_for_stage2(ranked, N * (2 + 2 * widened))
        new = [o for o, _ in more if o not in by]
        log(f"  stage 2 winner was outside stage 1's top {len(in_top)}: widening by {len(new)}")
        for r in s2.judge_builds(goal, setup, curves, new, goal_key=key):
            by[tuple(r["order"])] = r
        in_top |= {o for o, _ in more}
        rows = list(by.values())
        best2 = max((r for r in rows if s2.legal(tuple(r["order"]), goal)), key=lambda r: r["score"])
    res["timings_s"]["stage2"] = round(time.time() - t, 1)
    legal_rows = [r for r in rows if tuple(r["order"]) in rank_of]
    est = [est_of[tuple(r["order"])] for r in legal_rows]
    full = [r["score"] for r in legal_rows]
    top_rows = [r for r in legal_rows if tuple(r["order"]) in in_top]
    rho_all = s2.spearman(est, full)
    rho_top = s2.spearman([est_of[tuple(r["order"])] for r in top_rows], [r["score"] for r in top_rows])
    winner_rank1 = rank_of[tuple(best2["order"])] + 1
    res["check"] = {"judged": len(rows), "top_n": len(in_top), "sample": len(sample), "widened": widened,
                    "spearman_all_judged": round(rho_all, 3), "spearman_top_n": round(rho_top, 3),
                    "stage2_winner": best2["order"], "stage2_winner_stage1_rank": winner_rank1,
                    "winner_in_stage1_top_n": tuple(best2["order"]) in in_top}
    log(f"  stage 2: {len(rows)} builds judged in {res['timings_s']['stage2']} s; best {best2['order']} "
        f"{best2['score']:+.4f} (stage-1 rank {winner_rank1}); rank correlation all {rho_all:.3f}, top-N {rho_top:.3f}")
    res["stage2_top"] = sorted(({"order": r["order"], "score": round(r["score"], 4),
                                 "stage1_rank": (rank_of[tuple(r["order"])] + 1) if tuple(r["order"]) in rank_of else None,
                                 "stage1_est": round(est_of.get(tuple(r["order"]), float("nan")), 4)}
                                for r in rows), key=lambda r: -r["score"])[:15]
    res["stage2_all"] = [[r["order"], round(r["score"], 5), rank_of.get(tuple(r["order"]))] for r in rows]

    # finalists: stage 2's best 10 + the live build + slot 4-6 alternatives of
    # the winner's core (first 3 items); after the grid, the same for the
    # robust pick's core if that is another core (at most 2 more rounds)
    legal_sorted = sorted([r for r in rows if s2.legal(tuple(r["order"]), goal)], key=lambda r: -r["score"])
    fin = [tuple(r["order"]) for r in legal_sorted[:KNOBS["sim2_finalists"]]]
    if live_t and live_t not in fin:
        fin.append(live_t)
    # goal "compare": builds always put on the grid (e.g. an earlier pick)
    cmp_new = [tuple(o) for o in goal.get("compare", []) if tuple(o) not in by]
    for r in (s2.judge_builds(goal, setup, curves, cmp_new, goal_key=key) if cmp_new else []):
        by[tuple(r["order"])] = r
    fin += [tuple(o) for o in goal.get("compare", []) if tuple(o) not in fin]
    pool = s2.goal_pool(goal)
    n_alts = 0

    def core_alternatives(w):
        """Every order of slots 4-6, and every single swap there, judged at the
        centre; returns the core group's best 10 (orders)."""
        nonlocal n_alts
        alts = set()
        for p in itertools.permutations(w[3:]):
            alts.add(w[:3] + p)
        for s in (3, 4, 5):
            for n in pool:
                if n not in w:
                    o = w[:s] + (n,) + w[s + 1:]
                    if s2.legal(o, goal):
                        alts.add(o)
        alts = [o for o in alts if o not in by]
        n_alts += len(alts)
        if alts:
            for r in s2.judge_builds(goal, setup, curves, alts, goal_key=key):
                by[tuple(r["order"])] = r
        grp = sorted([r for r in by.values() if tuple(r["order"][:3]) == w[:3] and s2.legal(tuple(r["order"]), goal)],
                     key=lambda r: -r["score"])
        return [tuple(r["order"]) for r in grp[:10]]

    # item studies: the goal's "study" items (Burst: Conquest) and Glory when
    # the goal may use it: the best builds with and without the item join
    # the grid, so the sim decides with the whole grid behind it
    studies = list(goal.get("study", []))
    if "Glory" in pool and "Glory" not in goal.get("forbidden", []) and "Glory" not in studies:
        studies.append("Glory")
    n_st = KNOBS["sim2_study_n"]
    for item in studies:
        with_ = sorted((o for o in by if item in o and s2.legal(o, goal)), key=lambda o: -by[o]["score"])
        if len(with_) < n_st:
            # stage 1 ranked the item low: judge its best stage-1 builds now
            cand = [o for o, _ in pick_for_stage2([(o, e) for o, e in ranked if item in o], 3 * n_st) if o not in by]
            log(f"  study {item}: only {len(with_)} judged builds hold it; judging {len(cand)} more from stage 1")
            for r in s2.judge_builds(goal, setup, curves, cand, goal_key=key):
                by[tuple(r["order"])] = r
            with_ = sorted((o for o in by if item in o and s2.legal(o, goal)), key=lambda o: -by[o]["score"])
        without = sorted((o for o in by if item not in o and s2.legal(o, goal)), key=lambda o: -by[o]["score"])
        fin += [o for o in with_[:n_st] + without[:n_st] if o not in fin]

    scen = s2.scenarios_grid()
    grid_scen = [dict(sc, dt=dt) for sc in scen for dt in s2.STEPS]
    wts = s2.scen_weights(grid_scen)
    t = time.time()
    table, comps = {}, {}
    cores_done = set()
    w = tuple(best2["order"])
    for _round in range(3):
        if w[:3] not in cores_done:
            cores_done.add(w[:3])
            fin += [o for o in core_alternatives(w) if o not in fin]
        new = [o for o in fin if o not in table]
        if new:
            log(f"  grid: {len(new)} more finalists x {len(grid_scen)} scenarios")
            for r in judge_grid(goal, setup, curves, new, grid_scen, key):
                table[tuple(r["order"])] = r["scores"]
                comps[tuple(r["order"])] = r["comps"]
        legal_table = {o: v for o, v in table.items() if s2.legal(o, goal)}
        stats = s2.top_share_table(legal_table, weights=wts)
        lead_b = s2.best_mean(stats)
        if lead_b[:3] in cores_done:
            break
        w = lead_b
    res["timings_s"]["grid"] = round(time.time() - t, 1)
    res["alternatives_judged"] = n_alts
    res["grid_mixes"] = s2.load_damage_mix()

    # playstyle layer + gap flags, then the pick: the tie group (every
    # finalist within TIE of the best mean) ordered by the tie-break
    t = time.time()
    info, res["whatif"] = playstyle_layer(goal, key, setup, curves, fin, by, table)
    legal_stats = s2.top_share_table(legal_table, weights=wts)
    pick, tied = s2.tie_break(legal_stats, info)
    res["pick_reason"] = s2.tie_reason(legal_stats, info, tied)
    res["robust_pick_old_rule"] = list(s2.robust_pick(legal_stats))   # highest top share (the rule before)
    res["tie_group"] = [{"order": list(b), "flags": len(info[b]["flags"]), "clarity": info[b]["clarity"],
                         "identity": info[b]["identity"],
                         "top_share": round(legal_stats[b]["top_share"], 4), "mean": round(legal_stats[b]["mean"], 4),
                         "worst": round(legal_stats[b]["worst"], 4)} for b in tied]
    log(f"  tie group: {len(tied)} builds within {s2.TIE} of the best mean; pick {list(pick)}: {res['pick_reason']}")
    res["timings_s"]["playstyle"] = round(time.time() - t, 1)

    # judge-weight sensitivity: the same runs, judges re-weighted
    res["weight_sensitivity"] = []
    for label, wset in weight_variants(goal["judge"]):
        tab = {o: [s2.combine(c, wset) for c in comps[o]] for o in legal_table}
        st_ = s2.top_share_table(tab, weights=wts)
        p_, g_ = s2.tie_break(st_, info)
        res["weight_sensitivity"].append({"label": label, "weights": wset, "pick": list(p_),
                                          "same": p_ == pick, "tie_group_size": len(g_),
                                          "pick_in_tie_group": pick in g_,
                                          "mean": round(st_[p_]["mean"], 4), "top_share": round(st_[p_]["top_share"], 4)})
    ch = [x["label"] for x in res["weight_sensitivity"] if not x["same"]]
    log(f"  judge weights: pick changes under {ch or 'none'} of {len(res['weight_sensitivity'])} variants")

    # item studies on the grid
    res["studies"] = {item: item_study(item, legal_table, legal_stats, info, grid_scen) for item in studies}
    for item, stdy in res["studies"].items():
        log(f"  study {item}: best with {stdy['best_with'] and stdy['best_with']['order']} vs without "
            f"{stdy['best_without'] and stdy['best_without']['order']}; with wins {stdy['with_wins_share']:.0%}")

    # the same finalists on the whole grid under the other Haste model
    # (the best sim2_other_model_n finalists by mean + the pick)
    t = time.time()
    alt_fin = sorted(legal_stats, key=lambda b: -legal_stats[b]["mean"])[:KNOBS["sim2_other_model_n"]]
    alt_fin += [b for b in (pick,) if b not in alt_fin]
    other, alt_stats = other_model_stats(goal, setup, curves, alt_fin, grid_scen, key)
    alt_pick, _ = s2.tie_break(alt_stats, info)
    res["other_haste_model"] = {"model": other, "pick": list(alt_pick),
                                **{k: round(v, 4) for k, v in alt_stats[alt_pick].items()},
                                "same_as_pick": alt_pick == pick,
                                "pick_there": {k: round(v, 4) for k, v in alt_stats[pick].items()}}
    res["timings_s"]["other_haste_model"] = round(time.time() - t, 1)
    log(f"  under '{other}': pick {list(alt_pick)} ({'same' if alt_pick == pick else 'CHANGES'})")

    # the vim curve: every pool item, every finalist's build efficiency, and
    # the pick's under-the-curve items vs over-the-curve ones it passed on
    vv = vv_all[sh]
    res["curve"] = sorted((s2.item_curve(vv, n, goal["judge"]) for n in pool), key=lambda c: -c["efficiency"])
    for b in info:
        info[b]["build_efficiency"] = s2.build_efficiency(vv, b, goal["judge"])
    res["curve_checks"] = curve_checks(goal, key, setup, curves, vv, pick, by)

    res["playstyle"] = [{"order": list(b), **info[b]} for b in sorted(info, key=lambda b: -info[b]["lead"])]
    stats_all = s2.top_share_table(table, weights=wts)    # with the live build too, for the comparison
    slots = s2.slot_confidence(legal_table, [dict(g) for g in grid_scen], pick[:3])
    res["late_items"] = slots.pop("late_items", {})
    for s_, row in slots.items():
        row["group_size"] = sum(1 for o in legal_table if o[:3] == pick[:3])
    res["grid"] = {"scenarios": len(grid_scen), "finalists": [list(o) for o in fin],
                   "stats": [{"order": list(o), **{k: round(v, 4) for k, v in stats_all[o].items()},
                              "legal": o in legal_table} for o in sorted(stats_all, key=lambda o: -stats_all[o]["mean"])]}
    res["pick"] = {"order": list(pick), **{k: round(v, 4) for k, v in stats_all[pick].items()},
                   "centre_score": round(by[pick]["score"], 4) if pick in by else None,
                   "per_buy": by[pick].get("per_buy") if pick in by else None}
    keep = ("identity", "clarity", "spikes", "peak", "flags", "lead", "haste_past_cap", "build_efficiency")
    res["pick"].update({k: info[pick][k] for k in keep})
    if live_t and live_t in info:
        res["live_playstyle"] = {k: info[live_t][k] for k in keep}
    if live_t:
        res["live_stats"] = {"order": live, **{k: round(v, 4) for k, v in stats_all[live_t].items()},
                             "legal_for_goal": s2.legal(live_t, goal),
                             "centre_score": round(by[live_t]["score"], 4), "per_buy": by[live_t].get("per_buy")}
    res["slots"] = {str(k): v for k, v in slots.items()}
    res["timings_s"]["total"] = round(time.time() - t0, 1)
    log(f"  PICK {list(pick)} mean {stats_all[pick]['mean']:+.4f} worst {stats_all[pick]['worst']:+.4f} "
        f"top share {stats_all[pick]['top_share']:.0%}")
    if live_t:
        ls = stats_all[live_t]
        log(f"  LIVE {live} mean {ls['mean']:+.4f} worst {ls['worst']:+.4f} top share {ls['top_share']:.0%}")
    for s, row in slots.items():
        log(f"  slot {s}: {row['item']} tops {row['share']:.0%} of scenarios" + (" (confident)" if row["confident"] else
            f" -> options {[o['item'] for o in row.get('options', [])]}"))
    log(f"  timings {res['timings_s']}")
    return res


def judge_grid(goal, setup, curves, orders, grid_scen, key):
    """judge_builds, one scenario = one (mix, enemy, timing, dt). Each row
    keeps the score per scenario and each judge's number per scenario
    ("comps", time-weighted like the score), so judge weights can be
    changed afterwards without new runs."""
    need = tuple(k for k, w in goal["judge"].items() if w)
    all_jobs, index = [], []
    for o in orders:
        for si, sc in enumerate(grid_scen):
            cps, jobs = s2.build_jobs(setup, list(o), curves, key, need, sc, (sc["dt"],))
            index.append((tuple(o), si, cps, len(all_jobs), len(jobs)))
            all_jobs += jobs
    res = s2.pmap(s2.eval_job, all_jobs)
    rows = {}
    for o, si, cps, start, cnt in index:
        r = res[start:start + cnt]
        w = np.array([cp["weight"] for cp in cps], dtype=float)
        comp = {k: float(np.dot([x[k] for x in r], w) / w.sum()) for k in need}
        row = rows.setdefault(o, {"order": list(o), "scores": [None] * len(grid_scen), "comps": [None] * len(grid_scen)})
        row["comps"][si] = comp
        row["scores"][si] = s2.combine(comp, goal["judge"])
    return list(rows.values())


def weight_variants(judge):
    """Judge-weight what-ifs: each weighted judge x0.5, x2 and (if there are
    others) off."""
    on = {k: v for k, v in judge.items() if v}
    out = []
    for k in on:
        for f, lab in ((0.5, "x0.5"), (2.0, "x2")):
            out.append((f"{k} {lab}", dict(on, **{k: on[k] * f})))
        if len(on) > 1:
            out.append((f"{k} off", {j: v for j, v in on.items() if j != k}))
    return out


def item_study(item, table, stats, info, grid_scen):
    """With vs without `item` on the grid: the pick of each side (tie group
    by mean + tie-break), the (weighted) share of games where the best build
    with it beats the best without (and clearly, by more than TIE), and the
    slot it sits in when it wins."""
    wb = [b for b in table if item in b]
    wo = [b for b in table if item not in b]
    if not wb or not wo:
        return {"n_with": len(wb), "n_without": len(wo), "best_with": None, "best_without": None,
                "with_wins_share": 0.0 if not wb else 1.0, "note": "one side has no finalist"}
    wts = s2.scen_weights(grid_scen)
    pw, _ = s2.tie_break({b: stats[b] for b in wb}, info)
    po, _ = s2.tie_break({b: stats[b] for b in wo}, info)
    MW = np.array([table[b] for b in wb])
    MO = np.array([table[b] for b in wo])
    bw, bo = MW.max(axis=0), MO.max(axis=0)
    win = bw > bo
    slots = collections.Counter()
    for c in np.where(win)[0]:
        slots[wb[int(MW[:, c].argmax())].index(item) + 1] += wts[c]
    tot = sum(slots.values()) or 1.0

    def side(b):
        x = info.get(b, {})
        return {"order": list(b), **{k: round(stats[b][k], 4) for k in ("mean", "worst", "top_share")},
                "identity": x.get("identity"), "flags": [f["flag"] for f in x.get("flags", [])],
                "build_efficiency": x.get("build_efficiency")}
    return {"n_with": len(wb), "n_without": len(wo), "best_with": side(pw), "best_without": side(po),
            "mean_gap": round(stats[pw]["mean"] - stats[po]["mean"], 4),
            "with_wins_share": round(float(wts @ win), 4),
            "with_clear_wins_share": round(float(wts @ (bw > bo + s2.TIE)), 4),
            "without_clear_wins_share": round(float(wts @ (bo > bw + s2.TIE)), 4),
            "slot_when_it_wins": {str(k): round(v / tot, 3) for k, v in sorted(slots.items())}}


def curve_checks(goal, key, setup, curves, vv, pick, by):
    """The pick's under-the-curve items vs the over-the-curve pool items it
    passed on: each swap judged by the full sim at the centre, plus the pair
    synergy the vim layer measured with the rest of the build, so the report
    can say why (synergy, timing, or a judge gap)."""
    pool = s2.goal_pool(goal)
    cv = {n: s2.item_curve(vv, n, goal["judge"]) for n in pool}
    under = [n for n in pick if cv[n]["verdict"] == "under"]
    over = sorted((n for n in pool if n not in pick and cv[n]["verdict"] == "over"), key=lambda n: -cv[n]["efficiency"])
    # nothing under the curve: still test the pick's least efficient item
    # against the over-the-curve items it passed on
    tested = under or ([min(pick, key=lambda n: cv[n]["efficiency"])] if over else [])
    _, _, I = s2.value_table(vv, goal["judge"])

    def synergy(n, rest):
        return float(sum(I.get(s2.pair_key(n, m), np.zeros(len(vv["anchors"])))[-1] for m in rest))
    swaps = []
    for u in tested[:3]:
        for o in over[:2]:
            b = tuple(o if n == u else n for n in pick)
            if s2.legal(b, goal):
                swaps.append((u, o, b))
    todo = [b for _, _, b in swaps if b not in by]
    if todo:
        for r in s2.judge_builds(goal, setup, curves, todo, goal_key=key):
            by[tuple(r["order"])] = r
    out = []
    for u, o, b in swaps:
        rest = [n for n in pick if n != u]
        d = by[b]["score"] - by[pick]["score"]
        su, so = synergy(u, rest), synergy(o, rest)
        if d >= -s2.TIE / 2:
            why = "the swap scores about the same or better in the full sim: the pick's item is not needed (a tie or a judge gap)"
        elif su - so > 150:
            why = f"synergy: {u} works with the rest of the build (+{su:.0f} vim of pair value vs {so:+.0f} for {o})"
        elif cv[u]["passive_by_anchor"][0] > cv[u]["passive_worth"] + 150 and pick.index(u) < 3:
            why = f"timing: {u} is worth most early (passive {cv[u]['passive_by_anchor'][0]:.0f} vim at the first moment) and it is bought early"
        else:
            why = ("the full sim values it above the per-item estimate (the build as a whole, order and timing); "
                   "no single cause found")
        out.append({"under": u, "under_eff": cv[u]["efficiency"], "over": o, "over_eff": cv[o]["efficiency"],
                    "swap": list(b), "score_change": round(d, 4), "synergy_under": round(su), "synergy_over": round(so),
                    "why": why})
    return {"under_in_pick": under, "tested": tested, "over_not_in_pick": over, "swaps": out}


# ------------------------------------------------------------ playstyle layer + gap flags
def centre():
    """The centre game: the damage-mix file's weighted mean mix, enemy even, buys on time."""
    return {"mix": s2.centre_mix(), "enemy": 1.0, "timing": 1.0}


def ability_names(sh):
    s = next(x for x in gamedata.shapers() if x["name"].lower() == sh)
    return {a["slot"]: a["name"] for a in s["abilities"] if a["slot"] in ("Q", "W", "E", "R")}


def centre_scores(goal, setup, curves, orders, key, overrides=None):
    """Each build at the grid's centre (mix 0.5, enemy 1, timing 1; the 3
    time steps), with knob overrides for a what-if. Returns {build: score}."""
    old = {k: KNOBS.get(k) for k in (overrides or {})}
    KNOBS.update(overrides or {})
    try:
        scen = [dict(centre(), dt=dt) for dt in s2.STEPS]
        rows = judge_grid(goal, setup, curves, orders, scen, key)
    finally:
        KNOBS.update(old)
    return {tuple(r["order"]): float(np.mean(r["scores"])) for r in rows}


def leads(scores):
    """Each build's lead over the field (the median finalist)."""
    med = float(np.median(list(scores.values())))
    return {b: v - med for b, v in scores.items()}


def comp_leads(goal, by, fin):
    """Per judge: each build's weighted judge number (centre per_buy, the
    time-held weights) minus the field median, scaled by the judge's weight
    share, so the parts add up to the combined lead."""
    w = {k: v for k, v in goal["judge"].items() if v}
    tot = sum(w.values())
    out = {}
    for k in w:
        vals = {}
        for b in fin:
            pb = by[b]["per_buy"]
            vals[b] = sum(p["weight"] * p[k] for p in pb) / sum(p["weight"] for p in pb) * w[k] / tot
        med = float(np.median(list(vals.values())))
        for b in fin:
            out.setdefault(b, {})[k] = vals[b] - med
    return out


def playstyle_layer(goal, key, setup, curves, fin, by, table):
    """Identity, power spikes and gap flags for every finalist; the what-if
    runs behind the flags. Returns (info {build: {...}}, whatif summary).
    "The field" = the finalists + sim2_field_extra stage-2 builds spread
    evenly over stage 2's ranking (the finalists alone are mostly near-copies
    of the pick, so a lead over them says little). Power spikes use every
    stage-2 build (their curves are already there)."""
    sh = goal["shaper"]
    t0 = time.time()
    ranked2 = sorted((b for b in by if s2.legal(b, goal) and b not in fin), key=lambda b: -by[b]["score"])
    n_extra = min(KNOBS["sim2_field_extra"], len(ranked2))
    extra = [ranked2[i] for i in np.unique(np.linspace(0, len(ranked2) - 1, n_extra).astype(int))] if n_extra else []
    allb = list(fin) + extra
    # the what-if centre runs: today's knobs, the other Haste model, Armor/MR
    # vim rates x1.5 and /1.5, and (only if a finalist holds Rage and the
    # goal judges a creature fight) Rage piercing creature defences
    other, other_ov = other_haste()
    rates = dict(KNOBS["stat_vim"])
    what = {"base": None, "haste_" + other: other_ov,
            "armor_mr_x1.5": {"stat_vim": dict(rates, Armor=rates["Armor"] * 1.5, MagicResist=rates["MagicResist"] * 1.5)},
            "armor_mr_/1.5": {"stat_vim": dict(rates, Armor=rates["Armor"] / 1.5, MagicResist=rates["MagicResist"] / 1.5)}}
    if goal["judge"].get("clear_hp") and any("Rage" in b for b in allb):
        what["rage_pierces_creatures"] = {"rage_pierce_creatures": True}
    sc = {name: centre_scores(goal, setup, curves, allb, key, ov) for name, ov in what.items()}
    ld = {name: leads(v) for name, v in sc.items()}
    log(f"  playstyle: what-if centre runs {list(what)} in {time.time() - t0:.0f} s")

    # one detail run per finalist at its last buy (full build), centre
    jobs = []
    for b in allb:
        _, js = s2.build_jobs(setup, list(b), curves, key, ("duel",), centre(), (0.025,))
        cand, ref, ctx = js[-1][:3]
        jobs.append((cand, ref, ctx, 0.025, s2.centre_mix()))
    det = dict(zip(allb, s2.pmap(s2.detail_job, jobs)))
    names = ability_names(sh)
    cl = comp_leads(goal, by, allb)
    dps_med = float(np.median([d["cand"]["dps_long"] for d in det.values()]))
    field = {b: by[b]["per_buy"] for b in by if s2.legal(b, goal) and by[b].get("per_buy")}
    lmin, lost = KNOBS["sim2_lead_min"], KNOBS["sim2_lead_lost"]
    info = {}
    for b in fin:
        d, r = det[b]["cand"], det[b]["ref"]
        src = s2.damage_sources(d["dealt_src"])
        text, clarity, parts = s2.identity(src, d["ehp"] / r["ehp"], r["ttk"] / max(1e-6, d["ttk"]),
                                           d["healed_share"], names)
        spikes, peak = s2.power_spikes(by[b]["per_buy"], field)
        lead = ld["base"][b]
        flags = []
        st = s2.stacked_stat(b)
        if st:
            flags.append({"flag": "stacked_stat", "text": f"stacks {st[0]}: {st[1]:.0%} of its stat vim, {st[2]}x the next stat"})
        h_cap, past = s2.haste_past_cap(d["haste"], d["cdr"], d["cdr_coef"])
        if past >= KNOBS["sim2_haste_waste_flag"]:
            flags.append({"flag": "haste_past_cap",
                          "text": f"{past:.0f} of its {d['haste']:.0f} Haste is past the cooldown cap "
                                  f"({h_cap:.0f}); it still gives attack and move speed"})
        whatif = {}
        for name in what:
            if name == "base":
                continue
            alt = ld[name][b]
            whatif[name] = round(alt, 4)
            if lead >= lmin and alt < (1 - lost) * lead:
                why = {"haste_" + other: f"the Haste formula ({'the old one' if other == 'old' else 'UNSURE'}): lead {lead:+.3f} now, {alt:+.3f} under '{other}'",
                       "armor_mr_x1.5": f"the Armor/MR vim rates (UNSURE): lead {lead:+.3f} now, {alt:+.3f} at x1.5",
                       "armor_mr_/1.5": f"the Armor/MR vim rates (UNSURE): lead {lead:+.3f} now, {alt:+.3f} at /1.5",
                       "rage_pierces_creatures": f"Rage vs creature defences (UNSURE): lead {lead:+.3f} now, "
                                                 f"{alt:+.3f} if Rage pierces creatures"}[name]
                flags.append({"flag": "lead_from_" + name, "text": "lead mostly from " + why})
        exposed = src.get("attacks", 0.0) + src.get("spin", 0.0)
        duel_part = cl[b].get("duel", 0.0)
        if lead >= lmin and goal["judge"].get("duel") and exposed >= KNOBS["sim2_cc_exposed"] and duel_part >= 0.5 * lead:
            flags.append({"flag": "no_cc_enemy",
                          "text": f"lead mostly from the duel ({duel_part:+.3f} of {lead:+.3f}) and {exposed:.0%} of its "
                                  f"damage is attacks/spin that CC would stop; the duel enemy has no CC"})
        if lead >= lmin and d["dps_long"] < KNOBS["sim2_parasite_dps"] * dps_med:
            flags.append({"flag": "no_parasite",
                          "text": f"wins the sim's fights but deals {d['dps_long'] / dps_med:.0%} of the field's damage "
                                  f"per second on a long single-target fight (the Parasite is not in the sim)"})
        info[b] = {"identity": text, "clarity": clarity, "identity_parts": parts,
                   "damage_sources": {k: round(v, 3) for k, v in src.items()},
                   "spikes": spikes, "peak": peak, "flags": flags, "lead": round(lead, 4), "lead_by_judge":
                   {k: round(v, 4) for k, v in cl[b].items()}, "whatif_leads": whatif,
                   "stats_full": d["stats"], "haste_cap": round(h_cap, 1) if h_cap is not None else None,
                   "haste_past_cap": round(past, 1), "dps_long_vs_field": round(d["dps_long"] / dps_med, 3)}
    summary = {"field_median": {n: round(float(np.median(list(v.values()))), 4) for n, v in sc.items()},
               "runs": list(what), "field": len(allb), "field_extra": [list(b) for b in extra],
               "spike_field": len(field), "seconds": round(time.time() - t0, 1)}
    return info, summary


def other_model_stats(goal, setup, curves, fin, grid_scen, key):
    """The finalists re-judged on the whole grid under the other Haste model
    (no new search). Returns (model, weighted stats)."""
    other, ov = other_haste()
    old = {k: KNOBS.get(k) for k in ov}
    KNOBS.update(ov)
    try:
        rows = judge_grid(goal, setup, curves, fin, grid_scen, key)
    finally:
        KNOBS.update(old)
    table = {tuple(r["order"]): r["scores"] for r in rows if s2.legal(tuple(r["order"]), goal)}
    return other, s2.top_share_table(table, weights=s2.scen_weights(grid_scen))


# ------------------------------------------------------------ report
def fmt(o):
    return " > ".join(o)


SCEN_WORDS = {("mix", "0.3"): "enemy 70/30 physical/magic", ("mix", "0.5"): "enemy 50/50",
              ("mix", "0.7"): "enemy 30/70 (magic-heavy)", ("enemy", "0.85"): "enemy behind",
              ("enemy", "1.0"): "enemy even", ("enemy", "1.15"): "enemy ahead",
              ("timing", "0.85"): "our buys late", ("timing", "1.0"): "buys on time", ("timing", "1.15"): "our buys early"}


def when_text(opt, overall):
    """The scenario values where this option wins clearly more often than
    overall (time steps left out: they are noise, not game situations)."""
    rows = []
    for k, v in opt["wins_by"].items():
        dim, val = k.split("=")
        if dim in ("dt", "w", "label"):
            continue
        a, b = map(int, v.split("/"))
        if b and a / b >= overall + 0.1:
            word = (f"enemy {1 - float(val):.0%} physical" if dim == "mix" else SCEN_WORDS.get((dim, val), k))
            rows.append((a / b, word, v))
    rows.sort(reverse=True)
    return ", ".join(f"{w} ({v})" for _, w, v in rows[:3]) or "no clear pattern (spread over the games)"


def spikes_text(x):
    """'9:10 (#2) +0.12, 15:40 (#4) +0.08; best vs the field at 15:40'."""
    sp = x.get("spikes") or []
    t = ", ".join(f"{s['t'] // 60}:{s['t'] % 60:02d} (#{s['k']}) {s['jump']:+.2f}" for s in sp) or "none"
    pk = x.get("peak")
    if pk:
        t += f"; best vs the field at {pk['t'] // 60}:{pk['t'] % 60:02d} ({pk['vs_field']:+.2f})"
    return t


def write_picks_md(allres, path=None):
    mixes = next((r.get("grid_mixes") for r in allres.values() if r.get("grid_mixes")), None) or []
    mix_txt = ", ".join(f"{1 - m['magic']:.0%} physical ({m['label']}, weight {m['weight']:.0%})" for m in mixes) or "?"
    L = ["# Sim 2.0 picks (step b): the pick per goal vs the live tab", "",
         "Made by `tools/sim2_picks.py` (method `tools/search2.py`, goals `data/goals.json`). Raw: `results/sim2_picks.json`.",
         "Nothing here is live: the site and `tools/guide_data.py` are unchanged. The same inputs always give the "
         "same pick (nothing in the sim is random).", "",
         "- **Score** = power over time: the build is judged after every legendary buy, at the minute the vim curve "
         "says it is bought, against a shaper who spent the same vim on plain stats (0 = even). Each moment counts as "
         "long as it lasts (the last one until 30:00).",
         "- **Judges** (whole item: every stat and passive can earn): duel (Health left in a 1v1), gank (walk in "
         "unseen, catch, trade, escape; move speed counts), kill (kill time), clear_hp (lowest Health in a clear), "
         "reach (how much sooner it reaches a fight). Each goal's weights and their why: data/goals.json.",
         f"- **Grid** = enemy damage mixes from data/damage_mix.json ({mix_txt}) x enemy behind / even / ahead "
         "(its vim x0.85 / 1 / 1.15) x our buys late / on time / early (our vim x0.85 / 1 / 1.15) x 3 time steps. "
         "Means and shares are weighted by the mix weights.",
         f"- **Top share** = (weighted) share of the games where the build is within {s2.TIE} (Muzzy's tie) of that "
         "game's best.",
         f"- **Tie group** = every finalist whose mean is within {s2.TIE} of the best mean: equally good. **The pick** "
         "comes from it: fewest gap flags, then the clearer identity (more of its damage from one source; only a gap "
         f"over {KNOBS['sim2_clarity_margin']:.0%} counts), then top share, then mean.",
         f"- A slot is **confident** when one item is in that slot of a top build (within {s2.TIE} of the best) in at least "
         f"{KNOBS['sim2_confident_share']:.0%} of the games and no other item is (among builds with the pick's first "
         "3 items). Shares can add up past 100%: two builds can tie in the same game.",
         f"- **Vim curve:** an item's worth = its stats at the vim rates + its passive's measured worth for this "
         f"shaper and goal; / its price: over the curve above {1 + KNOBS['sim2_curve_band']:.2f}, under below "
         f"{1 - KNOBS['sim2_curve_band']:.2f}. A build's efficiency = the same for all six items together.",
         (f"- **Haste model:** '{KNOBS['haste_model']}' (cooldown cut capped at {KNOBS['haste_cut_cap']:.0%}). Each goal's "
          if KNOBS.get("haste_cut_cap") is not None else f"- **Haste model:** {haste_text()}, the engine's. Each goal's ")
         + "best finalists are also re-judged on the grid under the other model; the line says if the pick changes.",
         "- **Plays as** = where its damage comes from in the even level-16 duel (one source >= "
         f"{KNOBS['sim2_identity_min_share']:.0%}, else the family: ability-combo / item-proc / all-round), "
         f"plus its body and tempo vs a shaper with the same vim in plain stats: tank = effective Health >= "
         f"{KNOBS['sim2_tank_ehp']}x, glass <= {KNOBS['sim2_glass_ehp']}x; fast (assassin / skirmisher / juggernaut) = "
         f"kills >= {KNOBS['sim2_fast_kill']}x faster; 'with sustain' = heals >= {KNOBS['sim2_sustain_share']:.0%} "
         "of its Health in that duel. The % after it = share of damage from its single biggest source (clarity).",
         "- **Power spikes** = the buys where its score jumps most against the field (the median of every build "
         "stage 2 judged, at that minute); 'best vs the field' = the minute it is furthest ahead.",
         "- **Gap flags:** stacked_stat (one stat >= "
         f"{KNOBS['sim2_stack_share']:.0%} of its stat vim and >= {KNOBS['sim2_stack_ratio']}x the next); "
         f"haste_past_cap (>= {KNOBS['sim2_haste_waste_flag']} Haste past the cooldown cap); lead_from_<x> (its lead "
         f"over the field loses more than {KNOBS['sim2_lead_lost']:.0%} when an UNSURE part is read the other way: "
         "the Haste model, Armor/MR vim rates x1.5 or /1.5, Rage piercing creatures); no_cc_enemy (lead mostly from "
         f"the duel and >= {KNOBS['sim2_cc_exposed']:.0%} of its damage is attacks/spin, which CC would stop; the duel "
         f"enemy has no CC); no_parasite (deals < {KNOBS['sim2_parasite_dps']:.0%} of the field's damage per second "
         "on a long single-target fight; the Parasite is not in the sim). Lead = centre score minus the field "
         f"median (finalists + {KNOBS['sim2_field_extra']} stage-2 builds); leads under {KNOBS['sim2_lead_min']} "
         "count as none.", ""]
    for key, r in allres.items():
        L.append(f"## {r['name']} ({r['shaper'].capitalize()})")
        L.append("")
        L.append(f"- Judge: {r['judge']}. First back for the vim curve: {', '.join(r['first_back'])}.")
        p = r["pick"]
        tg = r.get("tie_group") or []
        if tg:
            L.append(f"- **These {len(tg)} builds are equally good** (mean within {s2.TIE} of the best):")
            for g in tg:
                L.append(f"  - {fmt(g['order'])}: mean {g['mean']:+.3f}, worst {g.get('worst', float('nan')):+.3f}, top share "
                         f"{g['top_share']:.0%}; {g.get('identity', '?')} ({g['clarity']:.0%}); {g['flags']} flags")
        L.append(f"- **Pick:** {fmt(p['order'])}" + (f", because {r['pick_reason']}" if r.get("pick_reason") else ""))
        L.append(f"  - mean {p['mean']:+.3f}, worst {p['worst']:+.3f}, top share {p['top_share']:.0%}"
                 + (f"; build efficiency {p['build_efficiency']:.2f} (vim curve)" if p.get("build_efficiency") else ""))
        if p.get("identity"):
            L.append(f"  - plays as: **{p['identity']}** ({p['clarity']:.0%} of its damage from one source)")
            L.append(f"  - power spikes: {spikes_text(p)}")
            L.append("  - gap flags: " + ("; ".join(f["text"] for f in p["flags"]) if p["flags"] else "none"))
        ro = r.get("robust_pick_old_rule")
        if ro and list(ro) != list(p["order"]):
            L.append(f"  - the old rule (highest top share) would pick {fmt(ro)}")
        om = r.get("other_haste_model")
        if om:
            L.append(f"  - under the other Haste model ('{om['model']}'): pick "
                     + ("the same" if om["same_as_pick"] else
                        f"**changes** to {fmt(om['pick'])} (mean {om['mean']:+.3f}, top share {om['top_share']:.0%})"))
        ws = r.get("weight_sensitivity") or []
        if ws:
            ch = [x for x in ws if not x["same"]]
            L.append(f"  - judge weights: the pick stays under {len(ws) - len(ch)} of {len(ws)} what-ifs (each judge x0.5, x2, off)"
                     + ("; it changes under: " + "; ".join(f"{x['label']} -> {fmt(x['pick'])}"
                                                           + ("" if x["pick_in_tie_group"] else " (our pick leaves the tie group)")
                                                           for x in ch) if ch else ""))
        for item, st in (r.get("studies") or {}).items():
            if not st.get("best_with"):
                L.append(f"- **{item} study:** {st.get('note', 'no data')}")
                continue
            bw, bo = st["best_with"], st["best_without"]
            L.append(f"- **{item}: with vs without** (whole grid; {st['n_with']} finalists with it, {st['n_without']} without)")
            L.append(f"  - best with {item}: {fmt(bw['order'])}: mean {bw['mean']:+.3f}, worst {bw['worst']:+.3f}, "
                     f"top share {bw['top_share']:.0%}; {bw.get('identity')}; flags {bw.get('flags') or 'none'}")
            L.append(f"  - best without: {fmt(bo['order'])}: mean {bo['mean']:+.3f}, worst {bo['worst']:+.3f}, "
                     f"top share {bo['top_share']:.0%}; {bo.get('identity')}; flags {bo.get('flags') or 'none'}")
            sl = ", ".join(f"slot {k} {v:.0%}" for k, v in st["slot_when_it_wins"].items()) or "-"
            L.append(f"  - mean gap {st['mean_gap']:+.3f} ({'a tie' if abs(st['mean_gap']) < s2.TIE else 'not a tie'}); "
                     f"the best with {item} beats the best without in {st['with_wins_share']:.0%} of games "
                     f"(clearly, by more than {s2.TIE}: {st['with_clear_wins_share']:.0%}; clearly loses: "
                     f"{st['without_clear_wins_share']:.0%}); where it sits when it wins: {sl}")
        cc = r.get("curve_checks")
        if cc:
            L.append(f"- **Vim curve check:** under the curve in the pick: {', '.join(cc['under_in_pick']) or 'none'}"
                     + ("" if cc["under_in_pick"] else f" (tested its least efficient item instead: {', '.join(cc.get('tested', [])) or '-'})")
                     + "; "
                     f"over the curve, not in the pick: {', '.join(cc['over_not_in_pick'][:5]) or 'none'}")
            for sw in cc["swaps"]:
                L.append(f"  - {sw['under']} ({sw['under_eff']:.2f}) kept over {sw['over']} ({sw['over_eff']:.2f}): "
                         f"swapping changes the centre score by {sw['score_change']:+.3f}; {sw['why']}")
        if r.get("live_stats"):
            ls = r["live_stats"]
            L.append(f"- **Live tab:** {fmt(ls['order'])}" + ("" if ls["legal_for_goal"] else " (breaks this goal's rules)"))
            L.append(f"  - mean {ls['mean']:+.3f}, worst {ls['worst']:+.3f}, top share {ls['top_share']:.0%}")
            same = list(p["order"]) == list(ls["order"])
            same_items = sorted(p["order"]) == sorted(ls["order"])
            gap = p["mean"] - ls["mean"]
            word = "same build" if same else ("same items, other order" if same_items else "different items")
            L.append(f"  - vs pick: {word}; mean gap {gap:+.3f} ({'a tie' if abs(gap) < s2.TIE else 'not a tie'})")
        late = r.get("late_items", {})
        if late:
            mine = [n for n in p["order"][3:]]
            others = [(n, v) for n, v in late.items() if n not in mine]
            L.append("- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): "
                     + ", ".join(f"**{n}** {late.get(n, 0):.0%}" for n in mine)
                     + ("; best other: " + ", ".join(f"{n} {v:.0%}" for n, v in others[:2]) if others else ""))
        L.append("- Slots 4-6 (exact position):")
        for s, row in r["slots"].items():
            tie_order = row.get("equal") and set([row["item"]] + row["equal"]) <= set(p["order"][3:])
            if tie_order:
                L.append(f"  - {s}th: {' or '.join([row['item']] + row['equal'])}: the order between them is a tie "
                         f"(each tops {row['share']:.0%})")
            elif row["confident"]:
                L.append(f"  - {s}th: **{row['item']}**, confident (tops {row['share']:.0%} of games; "
                         f"{row.get('group_size', '?')} builds with this core in the grid)")
            else:
                opts = row.get("options", [])
                L.append(f"  - {s}th: not confident" + (" (equal: " + ", ".join([row["item"]] + row["equal"]) + ")"
                                                         if row.get("equal") else "") + ": " + "; ".join(
                    f"{o['item']} tops {row['wins'].get(o['item'], 0):.0%}" for o in opts)
                    + f" ({row.get('group_size', '?')} builds with this core)")
                for o in opts:
                    L.append(f"    - {o['item']} wins most: {when_text(o, row['wins'].get(o['item'], 0))}")
        if p.get("per_buy"):
            L.append("- Pick after each buy (on-time game): " + ", ".join(
                f"#{b['k']} {b['t'] // 60}:{b['t'] % 60:02d} lv{b['level']} {b['score']:+.2f}" for b in p["per_buy"]))
        if r.get("live_stats") and r["live_stats"].get("per_buy"):
            L.append("- Live after each buy: " + ", ".join(
                f"#{b['k']} {b['t'] // 60}:{b['t'] % 60:02d} lv{b['level']} {b['score']:+.2f}" for b in r["live_stats"]["per_buy"]))
        c = r["check"]
        L.append(f"- Stage 1 vs stage 2: {r['stage1_count']} builds ranked; {c['judged']} judged by the full sim; "
                 f"rank correlation {c['spearman_all_judged']:+.2f} over all judged, {c['spearman_top_n']:+.2f} inside the top "
                 f"{c['top_n']}; stage-2 winner was stage-1 rank {c['stage2_winner_stage1_rank']}"
                 + (" (inside the cut)" if c["winner_in_stage1_top_n"] else " (OUTSIDE the cut)")
                 + (f"; cut widened {c['widened']}x" if c["widened"] else "") + ".")
        L.append(f"- Run time: {r['timings_s']}")
        L.append("")
        ps = {tuple(x["order"]): x for x in r.get("playstyle", [])}
        L.append("| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |")
        L.append("|---|---|---|---|---|---|---|---|")
        for row in r["grid"]["stats"]:
            tag = " (live)" if r.get("live") and row["order"] == r["live"] else ""
            x = ps.get(tuple(row["order"]), {})
            fl = ", ".join(f["flag"] for f in x.get("flags", [])) or "-"
            eff = f"{x['build_efficiency']:.2f}" if x.get("build_efficiency") else "-"
            L.append(f"| {fmt(row['order'])}{tag} | {row['mean']:+.3f} | {row['worst']:+.3f} | {row['top_share']:.0%} | {eff} | "
                     f"{x.get('identity', '?')} ({x.get('clarity', 0):.0%}) | {spikes_text(x) if x else '?'} | {fl} |")
        L.append("")
        if r.get("curve"):
            L.append("Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):")
            L.append("")
            L.append("| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |")
            L.append("|---|---|---|---|---|---|")
            for c in r["curve"]:
                L.append(f"| {c['item']} | {c['price']} | {c['stat_price']} | {c['passive_worth']:+.0f} | "
                         f"{c['efficiency']:.2f} | {c['verdict']} |")
            L.append("")
    if CURVES["from"] != "fixed":
        L[1:1] = ["", f"**Step (f): the curves start from the first-clear tree** (reading '{CURVES['reading']}', cell "
                      f"{CURVES['preset']} / {CURVES['pool']}): each goal's 'curves_from' in the json has the policy, "
                      "its first back and Vim vs the fixed route's, and any tied policy that would move them. "
                      "The fixed-route picks: results/sim2_picks.md."]
    open(path or os.path.join(RESULTS, "sim2_picks.md"), "w", encoding="utf-8", newline="").write("\n".join(L) + "\n")


def main(argv):
    goals = s2.load_goals()
    only_values = "--values" in argv
    if "--fixed-route" in argv:
        CURVES["from"] = "fixed"
    if "--risky" in argv:
        CURVES["reading"] = "solo_parasite"
    for flag in ("--tree-preset", "--tree-pool"):
        if flag in argv:
            i = argv.index(flag)
            CURVES[flag[7:]] = argv[i + 1]
            argv = argv[:i] + argv[i + 2:]
    picks_path, md_path, log_path = out_paths()
    keys = [a for a in argv if not a.startswith("--")]
    if only_values or not keys:
        vv = run_values()
    else:
        vv = json.load(open(VV_PATH, encoding="utf-8"))
    if only_values:
        parallel.shutdown()
        return
    keys = keys or list(PETRUS_GOALS)
    allres = json.load(open(picks_path, encoding="utf-8"))["goals"] if os.path.exists(picks_path) else {}
    def save_vv():
        json.dump(vv, open(VV_PATH, "w", encoding="utf-8", newline=""), indent=1)

    budget = os.environ.get("SIM2_BUDGET_S")
    for k in keys:
        # a goal may set knobs for its own run (e.g. Burst: weave_modes)
        gk = goals[k].get("knobs") or {}
        old = {n: KNOBS.get(n) for n in gk}
        KNOBS.update(gk)
        # every full-sim job is cached on disk; with SIM2_BUDGET_S the run
        # stops cleanly when the budget is spent and a re-run continues
        cache = sim2_cache.Cache(k, budget_s=float(budget) if budget else None)
        s2.pmap = cache.pmap
        try:
            allres[k] = run_goal(k, goals[k], vv["shapers"], save_vv)
        except NoCurve as e:
            log(f"\n=== {k}: SKIPPED: {e}")
            allres[k] = {"name": goals[k]["name"], "shaper": goals[k]["shaper"], "skipped": str(e)}
            json.dump({"note": __doc__.strip(), "goals": allres}, open(picks_path, "w", encoding="utf-8", newline=""),
                      indent=1, default=str)
            continue
        except sim2_cache.BudgetSpent as e:
            log(f"  PARTIAL: time budget spent ({e}); {cache.misses} jobs judged and cached. Re-run to continue.")
            with open(log_path, "a", encoding="utf-8", newline="") as f:
                f.write("\n".join(LOG) + "\n")
            parallel.shutdown()
            sys.exit(3)
        finally:
            KNOBS.update(old)
            s2.pmap = parallel.pmap
        log(f"  cache: {cache.hits} jobs reused, {cache.misses} judged")
        allres[k]["knobs"] = gk
        json.dump({"note": __doc__.strip(), "goals": allres}, open(picks_path, "w", encoding="utf-8", newline=""),
                  indent=1, default=str)
        write_picks_md({g: r for g, r in allres.items() if not r.get("skipped")}, md_path)
    with open(log_path, "a", encoding="utf-8", newline="") as f:
        f.write("\n".join(LOG) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main(sys.argv[1:])
