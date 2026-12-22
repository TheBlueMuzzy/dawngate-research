"""Sim 2.0 step (b) runner: vim values, then per goal (data/goals.json) the
two-stage search, the robustness grid, and the robust pick vs the live tab.

    python tools/sim2_picks.py                 vim values (4 shapers) + the 3 Petrus goals
    python tools/sim2_picks.py freia_onhit     one or more goals by key (vim values reused)
    python tools/sim2_picks.py --values        only the vim values

Writes results/vim_values.json + .md, results/sim2_picks.json + .md (each
goal is merged into the json, so goals can run one at a time).
Method: tools/search2.py. Never touches guide_data.py or the site.
"""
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
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
VV_PATH = os.path.join(RESULTS, "vim_values.json")
PICKS_PATH = os.path.join(RESULTS, "sim2_picks.json")
SHAPERS = ("basko", "petrus", "salous", "freia")
PETRUS_GOALS = ("petrus_armor", "petrus_scaling", "petrus_burst")
LOG = []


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


def live_build(goal):
    lv = goal.get("live") or {}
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


def fight_value(cell):
    """One number per item for the summary: mean of duel and gank (in vim)."""
    xs = [cell[k] for k in ("duel", "gank") if cell.get(k) is not None]
    return float(np.mean(xs)) if xs else None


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
         "- **Fight value** = the mean of the duel and the gank judge. Moments: "
         + ", ".join(f"{a['t'] // 60}:{a['t'] % 60:02d} (level {a['level']}, {a['other_vim']} vim of other items)"
                     for a in KNOBS["sim2_anchors"]) + ".",
         "- **Passive** = item minus its own stats alone. **Worth / price** = passive vim / what the designers "
         "charge for the passive (item price - its stats at shop prices). Above 1 = a bargain for this shaper.",
         "- Bought-early column: the passive at 25:00 if bought at the first moment (stacking items: Strife, Prosperity).", ""]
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
            f"{a['t'] // 60}:{a['t'] % 60:02d}" for a in vv["anchors"]) + " | Bought early, at 25:00 | Worth / price | Item vim at 25:00 |")
        L.append("|---|---|---|---|---|---|---|")
        for r in rows:
            ratio = f"{r['passive_mean'] / r['passive_price']:.2f}" if r["passive_price"] > 100 else "-"
            pv = " / ".join("-" if r[f"passive_{j}"] is None else f"{r[f'passive_{j}']:.0f}" for j in range(A))
            late = "-" if r["passive_late_early_buy"] is None else f"{r['passive_late_early_buy']:.0f}"
            it = "-" if r[f"item_{A - 1}"] is None else f"{r[f'item_{A - 1}']:.0f}"
            L.append(f"| {r['item']} | {r['price']} | {r['passive_price']} | {pv} | {late} | {ratio} | {it} |")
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


def run_goal(key, goal, vv_all):
    t0 = time.time()
    sh = goal["shaper"]
    setup = s2.shaper_setup(sh)
    live, live_fb, live_src = live_build(goal)
    fb = goal.get("first_back") or live_fb or s2.default_first_back(sh)
    curves = s2.make_curves(setup, fb)
    log(f"\n=== {goal['name']} ({sh}); first back {fb}; vim curve {[(round(t), round(v)) for t, v in curves['vim']]}")
    res = {"name": goal["name"], "shaper": sh, "judge": goal["judge"], "first_back": fb, "curves": curves,
           "live": live, "live_source": live_src, "timings_s": {}}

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

    # finalists: stage 2's best 10 + the live build + slot 4-6 alternatives of the winner
    legal_sorted = sorted([r for r in rows if s2.legal(tuple(r["order"]), goal)], key=lambda r: -r["score"])
    fin = [tuple(r["order"]) for r in legal_sorted[:KNOBS["sim2_finalists"]]]
    w = tuple(best2["order"])
    pool = s2.goal_pool(goal)
    alts = set()
    for p in itertools.permutations(w[3:]):
        alts.add(w[:3] + p)
    for s in (3, 4, 5):
        for n in pool:
            if n in w:
                continue
            o = w[:s] + (n,) + w[s + 1:]
            if s2.legal(o, goal):
                alts.add(o)
    alts = [o for o in alts if o not in by]
    if alts:
        for r in s2.judge_builds(goal, setup, curves, alts, goal_key=key):
            by[tuple(r["order"])] = r
    core_group = sorted([r for r in by.values() if tuple(r["order"][:3]) == w[:3] and s2.legal(tuple(r["order"]), goal)],
                        key=lambda r: -r["score"])
    for r in core_group[:10]:
        if tuple(r["order"]) not in fin:
            fin.append(tuple(r["order"]))
    if live_t and live_t not in fin:
        fin.append(live_t)
    res["alternatives_judged"] = len(alts)

    # robustness grid
    scen = s2.scenarios_grid()
    grid_scen = [dict(sc, dt=dt) for sc in scen for dt in s2.STEPS]
    t = time.time()
    log(f"  grid: {len(fin)} finalists x {len(grid_scen)} scenarios")
    grows = judge_grid(goal, setup, curves, fin, grid_scen, key)
    res["timings_s"]["grid"] = round(time.time() - t, 1)
    table = {tuple(r["order"]): r["scores"] for r in grows}
    legal_table = {o: v for o, v in table.items() if s2.legal(o, goal)}
    stats = s2.top_share_table(legal_table)
    pick = s2.robust_pick(stats)
    stats_all = s2.top_share_table(table)    # with the live build too, for the comparison
    slots = s2.slot_confidence(legal_table, [{k: v for k, v in g.items()} for g in grid_scen], pick[:3])
    res["grid"] = {"scenarios": len(grid_scen), "finalists": [list(o) for o in fin],
                   "stats": [{"order": list(o), **{k: round(v, 4) for k, v in stats_all[o].items()},
                              "legal": o in legal_table} for o in sorted(stats_all, key=lambda o: -stats_all[o]["mean"])]}
    res["pick"] = {"order": list(pick), **{k: round(v, 4) for k, v in stats_all[pick].items()},
                   "centre_score": round(by[pick]["score"], 4) if pick in by else None,
                   "per_buy": by[pick].get("per_buy") if pick in by else None}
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
        log(f"  slot {s}: {row['item']} wins {row['share']:.0%} of scenarios" + (" (confident)" if row["confident"] else
            f" -> options {[o['item'] for o in row.get('options', [])]}"))
    log(f"  timings {res['timings_s']}")
    return res


def judge_grid(goal, setup, curves, orders, grid_scen, key):
    """judge_builds, one scenario = one (mix, enemy, timing, dt)."""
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
        sc = [s2.combine(x, goal["judge"]) for x in r]
        w = [cp["weight"] for cp in cps]
        score = float(np.dot(sc, w) / sum(w))
        rows.setdefault(o, {"order": list(o), "scores": [None] * len(grid_scen)})["scores"][si] = score
    return list(rows.values())


# ------------------------------------------------------------ report
def fmt(o):
    return " > ".join(o)


def write_picks_md(allres):
    L = ["# Sim 2.0 picks (step b): robust build per goal vs the live tab", "",
         "Made by `tools/sim2_picks.py` (method `tools/search2.py`, goals `data/goals.json`). Raw: `results/sim2_picks.json`.",
         "Nothing here is live: the site and `tools/guide_data.py` are unchanged.", "",
         "- **Score** = power over time: the build is judged after every legendary buy, at the minute the vim curve "
         "says it is bought, against a shaper who spent the same vim on plain stats (0 = even). Each moment counts as "
         "long as it lasts (the last one until 30:00).",
         "- **Grid** = 81 games: enemy damage 70/30, 50/50, 30/70 physical/magic x enemy behind / even / ahead "
         "(its vim x0.85 / 1 / 1.15) x our buys late / on time / early (our vim x0.85 / 1 / 1.15) x 3 time steps.",
         f"- **Top share** = % of the 81 where the build is within {s2.TIE} (Muzzy's tie) of that game's best. "
         "Pick = highest top share, then highest mean.",
         f"- A slot is **confident** when one item is best in at least {KNOBS['sim2_confident_share']:.0%} of the games "
         "(among builds with the pick's first 3 items).", ""]
    for key, r in allres.items():
        L.append(f"## {r['name']} ({r['shaper'].capitalize()})")
        L.append("")
        L.append(f"- Judge: {r['judge']}. First back for the vim curve: {', '.join(r['first_back'])}.")
        p = r["pick"]
        L.append(f"- **Robust pick:** {fmt(p['order'])}")
        L.append(f"  - mean {p['mean']:+.3f}, worst {p['worst']:+.3f}, top share {p['top_share']:.0%}")
        if r.get("live_stats"):
            ls = r["live_stats"]
            L.append(f"- **Live tab:** {fmt(ls['order'])}" + ("" if ls["legal_for_goal"] else " (breaks this goal's rules)"))
            L.append(f"  - mean {ls['mean']:+.3f}, worst {ls['worst']:+.3f}, top share {ls['top_share']:.0%}")
            same = list(p["order"]) == list(ls["order"])
            same_items = sorted(p["order"]) == sorted(ls["order"])
            gap = p["mean"] - ls["mean"]
            word = "same build" if same else ("same items, other order" if same_items else "different items")
            L.append(f"  - vs pick: {word}; mean gap {gap:+.3f} ({'a tie' if abs(gap) < s2.TIE else 'not a tie'})")
        L.append("- Slots 4-6:")
        for s, row in r["slots"].items():
            if row["confident"]:
                L.append(f"  - {s}th: **{row['item']}**, confident (best in {row['share']:.0%})")
            else:
                opts = row.get("options", [])
                L.append(f"  - {s}th: not confident: " + "; ".join(
                    f"{o['item']} ({row['wins'].get(o['item'], 0):.0%})" for o in opts))
                for o in opts:
                    good = [k for k, v in o["wins_by"].items() if int(v.split('/')[0]) * 2 > int(v.split('/')[1])]
                    L.append(f"    - {o['item']} wins most when: {', '.join(good) or '(no single condition)'}")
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
        L.append("| Finalist | Mean | Worst | Top share |")
        L.append("|---|---|---|---|")
        for row in r["grid"]["stats"][:14]:
            tag = " (live)" if r.get("live") and row["order"] == r["live"] else ""
            L.append(f"| {fmt(row['order'])}{tag} | {row['mean']:+.3f} | {row['worst']:+.3f} | {row['top_share']:.0%} |")
        L.append("")
    open(os.path.join(RESULTS, "sim2_picks.md"), "w", encoding="utf-8", newline="").write("\n".join(L) + "\n")


def main(argv):
    goals = s2.load_goals()
    only_values = "--values" in argv
    keys = [a for a in argv if not a.startswith("--")]
    if only_values or not keys:
        vv = run_values()
    else:
        vv = json.load(open(VV_PATH, encoding="utf-8"))
    if only_values:
        parallel.shutdown()
        return
    keys = keys or list(PETRUS_GOALS)
    allres = json.load(open(PICKS_PATH, encoding="utf-8"))["goals"] if os.path.exists(PICKS_PATH) else {}
    for k in keys:
        allres[k] = run_goal(k, goals[k], vv["shapers"])
        json.dump({"note": __doc__.strip(), "goals": allres}, open(PICKS_PATH, "w", encoding="utf-8", newline=""),
                  indent=1, default=str)
        write_picks_md(allres)
    with open(os.path.join(RESULTS, "sim2_picks.log"), "a", encoding="utf-8", newline="") as f:
        f.write("\n".join(LOG) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main(sys.argv[1:])
