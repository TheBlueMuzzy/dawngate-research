"""
The whole pipeline, start to finish:

    python tools/run_all.py          (about 20-30 minutes)

  1. Provisional setup (empty page, Hunger + potion, a sensible order).
  2. Route: which camp to start on (shortest walk through the rest).
  3. Ability order: every legal order for levels 1-5 is simulated.
  4. Best page for the balanced goal (solver.optimise).
  5. Starting items with that page; if the start or the order changes,
     the page is searched again (until nothing changes).
  6. Best page for each single metric (clear only, Health only, gank only).
  7. Items: first back, core, full build.
  8. Checks: Underdog both ways, the realistic clear with recalls, and how
     much the answer depends on the knobs (starting vim, XP curve, weights).
  9. Writes results/basko_hunter.md, results/basko_results.json and the
     page pictures results/basko_page_*.png.
"""
import copy
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import basko as bk  # noqa: E402
import draw  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import items as itm  # noqa: E402
import items_search as isr  # noqa: E402
import parallel  # noqa: E402
import sim  # noqa: E402
import solver  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
T0 = time.time()


def log(msg):
    print(f"[{time.time() - T0:6.0f}s] {msg}", flush=True)


def stone_name(p):
    if p.passive:
        return gamedata.passive_stones()[p.passive]["name"]
    st = next(s for s in gamedata.stones_final()["stones"] if s["id"] == p.stone_id)
    nm = st["name"] or "(unnamed) " + " + ".join(f"{k}" for k in st["variants"][p.variant]["stats"])
    return nm


def colour_of(p):
    c = p.key.split(":")[1]
    return {"fixed": "one version", "passive": "passive"}.get(c, c)


def describe_page(page):
    """List of stones for the report: name, version, spot, turn, sparks."""
    rows = []
    for n, (p, sp) in enumerate(zip(page["placements"], page["sparks"]), start=1):
        stats = ", ".join(f"{k} {v:g}" for k, v in p.stats.items()) or "passive"
        cells = sorted({(int(x), int(y)) for (x, y) in p.outline})
        rows.append({
            "n": n, "stone": stone_name(p), "id": p.stone_id, "version": colour_of(p),
            "stats": stats, "rotation_quarter_turns_cw": p.rotation,
            "box_top_left_col_row": list(p.offset),
            "outline": [list(map(float, q)) for q in p.outline],
            "sockets": [{"socket": c, "spark": s["name"]} for (_, _, c), s in zip(p.sockets, sp)],
        })
    return rows


def page_lines(page, evres, title_extra=""):
    lines = []
    for r in describe_page(page):
        sp = ", ".join(s["spark"].replace(" Spark of ", " ") for s in r["sockets"])
        lines.append(f"{r['n']:>2} {r['stone'][:34]:<34} {r['version']:<10}")
        lines.append(f"    {r['stats'][:40]:<40} turn {r['rotation_quarter_turns_cw']} "
                     f"at col {r['box_top_left_col_row'][0]} row {r['box_top_left_col_row'][1]}")
        sp = f"sparks: {sp}"
        while sp:
            lines.append(f"    {sp[:62]}")
            sp = sp[62:]
    lines.append("")
    lines.append("Page totals: " + solver.fmt_totals(page["totals"])[:70])
    rest = solver.fmt_totals(page["totals"])[70:]
    while rest:
        lines.append("   " + rest[:75])
        rest = rest[75:]
    if evres:
        c = evres["clear"]
        g = evres["gank"]
        lines.append(f"Clear + walk to lane {c['clear_time']:.0f} s, Health left {c['hp_left']:.0f}")
        lines.append(f"Gank: deals {100 * g['pct']:.0f}% of target Health, "
                     f"loses {100 * g['lost_pct']:.0f}% of his own {title_extra}")
    return lines


def ev_summary(e):
    c = e["clear"]
    g = e["ganks"]
    return {
        "score": round(e["score"], 4),
        "parts": {k: round(v, 4) for k, v in e["parts"].items()},
        "clear_time_s": round(c["clear_time"], 1),
        "hp_left": round(c["hp_left"], 0),
        "max_hp_end": round(c["max_hp"], 0),
        "level_end": c["level"],
        "tactic": c["tactic"],
        "vim_from_clear": round(c["vim"], 0),
        "end_time_s": round(c["end_time"], 1),
        "camps_time_s": round(c.get("camps_time", c["clear_time"]), 1),
        "to_lane_s": round(c.get("to_lane_s", 0.0), 1),
        "gank_dealt_pct": round(100 * e["gank"]["pct"], 1),
        "gank_lost_pct": round(100 * e["gank"]["lost_pct"], 1),
        "gank_trade": round(100 * e["gank"]["net"], 1),
        "gank_contact_s": round(e["gank"]["contact_s"], 2),
        "gank_kill_share": round(e["gank"]["kill_share"], 2),
        "gank": {lv: {"dealt_pct": round(100 * x["pct"], 1), "lost_pct": round(100 * x["lost_pct"], 1),
                      "contact_s": round(x["contact_s"], 2),
                      "by_speed": [{"speed": b["speed"], "contact_s": round(b["contact_s"], 2),
                                    "dealt_pct": round(100 * b["pct"], 1)} for b in x["by_speed"]]}
                 for lv, x in g.items()},
    }


def passive_context(base, page, page_ev, ref):
    """The numbers behind each passive's value, from the sim's own timings:
    walking, chasing, fight lengths, armor, kills. Plus each passive
    switched on/off on the recommended page (same stats, space ignored)."""
    import terrain
    pc = {}
    cur = tuple(page["passive"] or ())
    pids = sorted(gamedata.passive_stones())
    sets = [cur] + [tuple(x for x in cur if x != p) if p in cur else tuple(sorted(cur + (p,)))
                    for p in pids]
    evs = solver.score_pages(base, [dict(page, passive=s) for s in sets], ref, None)
    e0 = evs[0]
    toggles = {}
    for p, e in zip(pids, evs[1:]):
        on, off = (e0, e) if p in cur else (e, e0)
        toggles[p] = {
            "on_page": p in cur,
            "score": round(on["score"] - off["score"], 4),
            "clear_s": round(on["clear"]["clear_time"] - off["clear"]["clear_time"], 1),
            "hp_left": round(on["clear"]["hp_left"] - off["clear"]["hp_left"]),
            "gank_dealt_pts": round(100 * (on["gank"]["pct"] - off["gank"]["pct"]), 1),
            "gank_lost_pts": round(100 * (on["gank"]["lost_pct"] - off["gank"]["lost_pct"]), 1),
            "contact_s": round(on["gank"]["contact_s"] - off["gank"]["contact_s"], 2),
            "tactic_on": on["clear"]["tactic"], "tactic_off": off["clear"]["tactic"],
        }
    pc["toggle_on_recommended_page"] = toggles

    # Movement: Basko against the roster, and the walks
    speeds = sim.target_speeds()
    me = bk.MOVE_SPEED
    pc["speed"] = {
        "basko": me,
        "roster": [{"speed": v, "shapers": round(s * 34)} for v, s in speeds],
        "slower": round(34 * sum(s for v, s in speeds if v < me)),
        "same": round(34 * sum(s for v, s in speeds if v == me)),
        "faster": round(34 * sum(s for v, s in speeds if v > me)),
    }
    lanes = []
    for c in sim.side_camps():
        ln, m = sim.nearest_lane(c["place"])
        lanes.append({"camp": c["place"], "lane": ln, "terrain_m": m,
                      "straight_m": terrain.table()["straight"][c["place"]][ln]})
    avg_m = sum(x["terrain_m"] for x in lanes) / len(lanes)
    t_walk = avg_m * 34 / me
    g = KNOBS["grass_fraction_of_travel"]
    pc["gank_paths"] = {
        "camp_to_nearest_lane": lanes, "average_m": round(avg_m, 1),
        "seconds_at_base_speed": round(t_walk, 1),
        "outrider_saves_s": round(t_walk - t_walk / 1.10, 2),
        "adventurer_saves_s": round(t_walk - t_walk / (1 + 0.08 * g), 2),
        "grass_share_used": g,
    }
    clog = page_ev["clear"]["log"]
    walk_s = sum(r.get("walk_s", 0.0) for r in clog[1:]) + page_ev["clear"].get("to_lane_s", 0.0)
    pc["clear_walking"] = {
        "walk_s_between_camps_and_to_lane": round(walk_s, 1),
        "outrider_saves_s_if_always_on": round(walk_s - walk_s / 1.10, 1),
        "adventurer_saves_s": round(walk_s - walk_s / (1 + 0.08 * g), 1),
    }
    # Warden: camps he reaches after 10+ s without being hit
    quiet = [r for r in clog if r.get("quiet_s", 0) >= 10]
    pc["warden"] = {"camps": len(clog), "camps_with_shield_up": len(quiet),
                    "gank": "shield always up (walked in)"}
    # Ravager: how long fights last (ramp is 10 s)
    fights = [r["end"] - r["start"] for r in clog]
    gk = page_ev["ganks"]
    pc["ravager"] = {
        "fight_s": [round(x, 1) for x in fights],
        "average_fight_s": round(sum(fights) / len(fights), 1),
        "fights_10s_or_longer": sum(1 for x in fights if x >= 10),
        "gank_fighting_s": {lv: round(KNOBS["gank_window_s"] - x["contact_s"], 2) for lv, x in gk.items()},
    }
    pc["reaper"] = {"kill_share": {lv: round(x["kill_share"], 2) for lv, x in gk.items()},
                    "note": "kills credited only to Basko inside the 5 s window; assists not counted"}
    prof = itm.profile(base["items"], 0.0)
    pc["hoplite"] = {}
    for lv in (1, 3, 6):
        arm = bk.compute_stats(lv, page["totals"], prof, {}).armor
        pc["hoplite"][lv] = {"armor": round(arm, 1), "power_from_hoplite": round(0.10 * arm, 1)}
    near = KNOBS["gank_enemies_near"]
    pc["brawler"] = {"enemies_near": near,
                     "armor_and_mr_bonus": {lv: round(sim.scaled(3, 6, lv) * near, 1) for lv in (3, 6)}}
    return pc


def main():
    os.makedirs(RESULTS, exist_ok=True)
    out = {"knobs": copy.deepcopy(KNOBS)}

    # ---------------------------------------------------------- 1. provisional
    base = {"page": {}, "passive": None, "items": ["Hunger"],
            "consumables": ["Vitality Potion"], "order": "QEWQQ"}
    ref = ev.Reference(base)

    # ---------------------------------------------------------- 2. route
    log("route: trying every first camp")
    routes = []
    for c in sim.side_camps():
        r = sim.route_starting_at(c["place"])
        places = [x["place"] for x in r[0]]
        e = ev.evaluate(dict(base, route=places), ref)
        routes.append((e["score"], c["place"], r, places))
    routes.sort(key=lambda x: -x[0])
    base["route"] = routes[0][3]
    out["route"] = {"camps": routes[0][3], "walk_m": round(routes[0][2][1]),
                    "first_camp_scores": [(p, round(s, 4)) for s, p, _, _ in routes]}
    log(f"route: start at {routes[0][1]}: {out['route']['camps']}")
    ref = ev.Reference(base)

    # ONE fixed yardstick for every early-game score from here on: the empty
    # page with the provisional start and order. Fixed, so a page found with
    # one start can be compared with a page found with another.
    ref = ev.Reference(base)
    out["reference"] = {"what": "empty page, Hunger + 1 Vitality Potion, order QEWQQ",
                        "clear_time_s": round(ref.time, 1), "max_hp_lvl5": ref.max_hp,
                        "gank_dealt_pct": round(100 * ref.dealt, 1),
                        "gank_trade": round(100 * ref.trade, 1)}

    # ---------------------------------------------------------- 3-5. order, page, start
    page = None
    all_tried = {}
    combos = []           # (items, consumables, order) met on the way
    for loop in range(4):
        log(f"loop {loop + 1}: ability order")
        cur = dict(base, page=page["totals"] if page else {},
                   passive=page["passive"] if page else None)
        base["order"], _, _ = ev.best_order(cur, ref)
        log(f"  best order {base['order']}")
        log(f"loop {loop + 1}: page search")
        page, _, tried, _ = solver.optimise(base, ref, log=log)
        all_tried.update(tried)
        combos.append((list(base["items"]), list(base["consumables"]), base["order"]))
        log(f"loop {loop + 1}: starting items")
        cur = dict(base, page=page["totals"], passive=page["passive"])
        start_rows, _ = isr.best_start(cur, KNOBS["starting_vim"], ref=ref)
        best = start_rows[0]
        log(f"  best start {best['items']} + {best['consumables']}")
        changed = (best["items"] != base["items"] or best["consumables"] != base["consumables"])
        base["items"], base["consumables"] = best["items"], best["consumables"]
        # and the order again, now with the page and the start
        cur = dict(base, page=page["totals"], passive=page["passive"])
        order2, _, _ = ev.best_order(cur, ref)
        if order2 != base["order"]:
            log(f"  order on this page: {order2}")
            changed = True
            base["order"] = order2
        combos.append((list(base["items"]), list(base["consumables"]), base["order"]))
        if not changed:
            break
    # If the loop swapped back and forth, settle it: every start/order met
    # x the 40 best pages met, all scored with the same yardstick.
    top_pages = [pg for pg, _ in sorted(all_tried.values(), key=lambda pe: -pe[1]["score"])[:40]]
    uniq = []
    for c in combos:
        if c not in uniq:
            uniq.append(c)
    best_combo, best_sc = None, -1e9
    combo_scores = []
    for items_, cons, order in uniq:
        trial = dict(base, items=items_, consumables=cons, order=order)
        evs = solver.score_pages(trial, top_pages, ref, None)
        sc = max(e["score"] for e in evs)
        combo_scores.append({"items": items_, "consumables": cons, "order": order, "best_score": round(sc, 4)})
        if sc > best_sc:
            best_combo, best_sc = (items_, cons, order), sc
    base["items"], base["consumables"], base["order"] = best_combo
    out["start_order_settle"] = combo_scores
    log(f"settled: start {base['items']} + {base['consumables']}, order {base['order']}")
    order, _, order_rows = ev.best_order(dict(base, page=page["totals"], passive=page["passive"]), ref)
    start_rows, _ = isr.best_start(dict(base, page=page["totals"], passive=page["passive"]),
                                   KNOBS["starting_vim"], ref=ref)
    out["order"] = {"best": base["order"],
                    "ranks_at": {lv: bk.ranks_at(base["order"], lv) for lv in range(1, 7)},
                    "top": [(o, round(s, 4)) for s, o, _ in order_rows[:10]],
                    "worst": [(o, round(s, 4)) for s, o, _ in order_rows[-3:]]}
    out["start"] = [{"items": r["items"], "consumables": r["consumables"], "cost": r["cost"],
                     **isr.summary(r["res"])} for r in start_rows[:12]]
    out["empty_page"] = ev_summary(ev.evaluate(dict(base, page={}, passive=None), ref))

    # every page met, rescored with the settled start and order, best first
    pages_all = [pg for pg, _ in all_tried.values()]
    evs = solver.score_pages(base, pages_all, ref, None)
    rescored = sorted([(e["score"], pg, e) for pg, e in zip(pages_all, evs)], key=lambda x: -x[0])
    # The top pages are often closer than the sim's own rounding, so the
    # final pick among the 10 best uses a time step half as long (more
    # exact). The gap between the two runs is reported as the noise floor.
    old_dt = KNOBS["dt"]
    KNOBS["dt"] = 0.025
    fine = solver.score_pages(base, [pg for _, pg, _ in rescored[:10]], ref, None)
    KNOBS["dt"] = old_dt
    out["noise"] = {"dt_0.05": [round(s, 4) for s, _, _ in rescored[:10]],
                    "dt_0.025": [round(e["score"], 4) for e in fine],
                    "max_abs_diff": round(max(abs(a[0] - b["score"]) for a, b in zip(rescored[:10], fine)), 4)}
    pick = max(range(len(fine)), key=lambda i: fine[i]["score"])
    out["noise"]["picked_index_of_top10"] = pick
    out["noise"]["fine_top10"] = [{"passive": list(pg["passive"]), "totals": pg["totals"],
                                   "score_dt_0.025": round(e["score"], 4)}
                                  for (_, pg, _), e in zip(rescored[:10], fine)]
    rescored.insert(0, rescored.pop(pick))
    page, page_ev = rescored[0][1], rescored[0][2]
    final_setup = dict(base, page=page["totals"], passive=page["passive"])
    # the order table is re-scored on the final page, so it shows what was chosen
    _, _, order_rows = ev.best_order(final_setup, ref)
    out["order"]["top"] = [(o, round(s, 4)) for s, o, _ in order_rows[:10]]
    out["order"]["worst"] = [(o, round(s, 4)) for s, o, _ in order_rows[-3:]]
    out["order"]["best_on_final_page"] = order_rows[0][1]
    if order_rows[0][1] != base["order"]:
        # the finer pick landed on a page that prefers another order: take it
        log(f"  final page prefers order {order_rows[0][1]} (was {base['order']})")
        base["order"] = order_rows[0][1]
        out["order"]["best"] = base["order"]
        out["order"]["ranks_at"] = {lv: bk.ranks_at(base["order"], lv) for lv in range(1, 7)}
        final_setup = dict(base, page=page["totals"], passive=page["passive"])
        page_ev = ev.evaluate(final_setup, ref)
        out["empty_page"] = ev_summary(ev.evaluate(dict(base, page={}, passive=None), ref))
    out["balanced"] = {"page": describe_page(page), "totals": page["totals"],
                       "passive": page["passive"], "eval": ev_summary(page_ev),
                       "pages_checked": len(all_tried)}
    out["melee_burst"] = {lv: round(100 * sim.best_melee_burst(final_setup, lv)["pct"], 1)
                          for lv in KNOBS["gank_levels"]}
    # values at the final page (what each stat is worth)
    vals = solver.marginal_values(base, page["totals"], page["passive"], ref, None)
    pvals = solver.passive_values(base, page["totals"], ref, None, page["passive"])
    out["balanced"]["stat_values_per_point"] = {k: round(v, 6) for k, v in vals.items()}
    out["balanced"]["passive_values"] = {k: round(v, 4) for k, v in pvals.items()}
    # runner-ups: best page with each passive (and none), and different stat mixes
    # best page for each set of passives met, and best page holding each passive
    by_set, by_passive = {}, {}
    for sc, pg, e in rescored:
        by_set.setdefault(solver.fmt_passives(pg["passive"]), (sc, pg, e))
        for p in pg["passive"] or ():
            by_passive.setdefault(p, (sc, pg, e))
    out["by_passive_set"] = {k: {"score": round(v[0], 4), "totals": v[1]["totals"],
                                 "passive": list(v[1]["passive"]), "eval": ev_summary(v[2])}
                             for k, v in by_set.items()}
    out["by_passive"] = {k: {"score": round(v[0], 4), "totals": v[1]["totals"],
                             "passive": list(v[1]["passive"]), "eval": ev_summary(v[2])}
                         for k, v in by_passive.items()}
    out["top_pages"] = [{"score": round(sc, 4), "passive": list(pg["passive"]), "totals": pg["totals"],
                         "eval": ev_summary(e)} for sc, pg, e in rescored[:8]]
    draw.draw_page(page, "Basko Hunter - recommended page (balanced)",
                   os.path.join(RESULTS, "basko_page_balanced.png"), page_lines(page, page_ev))

    # ---------------------------------------------------------- 6. single metrics
    singles = {}
    for metric in ("clear", "hp", "gank"):
        w = {"clear": 0.0, "hp": 0.0, "gank": 0.0}
        w[metric] = 1.0
        log(f"single metric page: {metric}")
        pg, e, tr, _ = solver.optimise(base, ref, weights=w, log=log)
        # its balanced score, to show the cost of the trade-off
        eb = ev.evaluate(dict(base, page=pg["totals"], passive=pg["passive"]), ref)
        singles[metric] = {"page": describe_page(pg), "totals": pg["totals"],
                           "passive": pg["passive"], "eval_single": ev_summary(e),
                           "eval_balanced": ev_summary(eb)}
        draw.draw_page(pg, f"Basko Hunter - best page for {metric} only",
                       os.path.join(RESULTS, f"basko_page_{metric}.png"), page_lines(pg, eb))
    out["single_metric"] = singles

    # ---------------------------------------------------------- realistic clear
    real = sim.realistic_clear(final_setup)
    out["realistic_clear"] = {"recalls": real["recalls"], "died": real["died"],
                              "clear_time_s": round(real["clear_time"], 1),
                              "hp_left": round(real["hp_left"]), "tactic": real["tactic"]}
    real_empty = sim.realistic_clear(dict(final_setup, page={}, passive=None))
    out["realistic_clear_empty_page"] = {"recalls": real_empty["recalls"], "died": real_empty["died"],
                                         "clear_time_s": round(real_empty["clear_time"], 1),
                                         "hp_left": round(real_empty["hp_left"])}
    out["camp_log"] = [{k: (round(v, 1) if isinstance(v, float) else v) for k, v in row.items()}
                       for row in page_ev["clear"]["log"]]

    # ---------------------------------------------------------- 7. items
    log("items: first back")
    first = page_ev["clear"]
    end_t = first["end_time"]
    start_cost = sum(itm.full_cost(n) for n in base["items"] + base["consumables"])
    out["start_chosen"] = {"items": base["items"], "consumables": base["consumables"],
                           "cost": start_cost}
    leftover = KNOBS["starting_vim"] - start_cost
    passive_income = KNOBS["passive_vim_per_min"] * end_t / 60.0
    loadout_vim = page["totals"].get("Vim_per5", 0) * end_t / 5.0
    vim_back = leftover + first["vim"] + passive_income + loadout_vim
    fb_rows, _, fb_phase = isr.best_first_back(final_setup, first, vim_back)
    out["first_back"] = {"vim": round(vim_back), "vim_parts": {
        "start_leftover": leftover, "creatures_and_hunter": round(first["vim"]),
        "passive_income": round(passive_income), "loadout": round(loadout_vim)},
        "at_time_s": round(fb_phase.t), "level": fb_phase.level,
        "options": [{"buys": r["buys"], "cost": r["cost"], "inventory": r["inventory"],
                     **isr.summary(r["res"])} for r in fb_rows[:10]]}
    log(f"  first back {fb_rows[0]['buys']}")
    log("items: core")
    singles_c, pairs, _, _ = isr.best_core(final_setup, base["items"])
    out["core"] = {"singles": [{"item": n, **isr.summary(r)} for _, n, r in singles_c[:15]],
                   "pairs": [{"items": list(p), "cost": cost, **isr.summary(r)}
                             for _, p, r, cost in pairs[:10]]}
    core = list(pairs[0][1])
    log(f"  core {core}")
    log("items: full build")
    build, cur, without, _, _, steps = isr.best_full(final_setup, core, log=log)
    out["full"] = {"build": build, "eval": isr.summary(cur), "steps": steps,
                   "cost": sum(itm.full_cost(n) for n in build),
                   "drop_one": {n: isr.summary(r) for n, r in without.items()}}

    # ---------------------------------------------------------- 8. checks
    log("checks: underdog, knobs")
    checks = {}
    old = KNOBS["underdog_mode"]
    for mode in ("items_only", "with_loadout"):
        KNOBS["underdog_mode"] = mode
        e = ev.evaluate(final_setup, ref)
        full_e = isr.judge(isr.phase_from_knob("full"), isr.PhaseRef(
            isr.phase_from_knob("full"), dict(final_setup, items=[], consumables=[])),
            dict(final_setup, items=build, consumables=[]))
        checks[f"underdog_{mode}"] = {
            "stat_now": itm.underdog_stat(final_setup["items"], page["totals"]),
            "stat_full_build": itm.underdog_stat(build, page["totals"]),
            "early": ev_summary(e), "full_build": isr.summary(full_e)}
    KNOBS["underdog_mode"] = old
    # starting vim
    sv = {}
    for v in (300, 400, 500, 650, 800, 1000):
        rows, _ = isr.best_start(final_setup, v)
        sv[v] = {"items": rows[0]["items"], "consumables": rows[0]["consumables"],
                 **isr.summary(rows[0]["res"])}
    checks["starting_vim"] = sv
    # XP curve and weights: does the top page stay on top among the best 8?
    top8 = [(pg, sc) for sc, pg, _ in rescored[:8]]
    checks["baseline_ranking_of_top8"] = None   # filled once rank_pages exists

    def rank_pages(weights=None):
        # same fine time step as the final pick, so "nothing moved" can show
        dt_was = KNOBS["dt"]
        KNOBS["dt"] = 0.025
        evs = solver.score_pages(base, [pg for pg, _ in top8], ref, weights)
        KNOBS["dt"] = dt_was
        sc = [(e["score"], i) for i, e in enumerate(evs)]
        sc.sort(key=lambda x: -x[0])
        return [i for _, i in sc]

    checks["baseline_ranking_of_top8"] = rank_pages()

    old_xp = list(KNOBS["xp_to_next_level"])
    for f in (0.75, 1.25):
        KNOBS["xp_to_next_level"] = [x * f for x in old_xp]
        checks[f"xp_curve_x{f}"] = {"ranking_of_top8": rank_pages()}
    KNOBS["xp_to_next_level"] = old_xp
    for name, w in (("clear_x2", {"clear": 2, "hp": 1, "gank": 1}),
                    ("hp_x2", {"clear": 1, "hp": 2, "gank": 1}),
                    ("gank_x2", {"clear": 1, "hp": 1, "gank": 2})):
        checks[f"weights_{name}"] = {"ranking_of_top8": rank_pages(w)}
    # the gank and map guesses
    for kname, values in (("gank_reveal_gap_units", (300, 800)), ("gank_reaction_s", (0.25, 1.0)),
                          ("enemy_ability_dps_ratio", (0.5, 2.0)), ("gank_enemies_near", (1, 3)),
                          ("grass_fraction_of_travel", (0.0, 0.5))):
        old_v = KNOBS[kname]
        for v in values:
            KNOBS[kname] = v
            checks[f"{kname}={v}"] = {"ranking_of_top8": rank_pages()}
        KNOBS[kname] = old_v
    out["passive_context"] = passive_context(base, page, page_ev, ref)
    out["checks"] = checks

    with open(os.path.join(RESULTS, "basko_results.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=str)
    log("done; writing report")
    import report
    report.write(out, RESULTS)
    parallel.shutdown()
    log("all done")


if __name__ == "__main__":
    if "--quick" in sys.argv:
        # Smoke test of the whole pipeline: tiny searches, same code paths.
        import functools
        solver.optimise = functools.partial(solver.optimise, rounds=1)
        solver.explore.__defaults__ = (4, 1)
        isr.LEGENDARY = isr.LEGENDARY[:10]
        bk_orders = bk.legal_orders()[:6]
        bk.legal_orders = lambda: bk_orders
        RESULTS = os.path.join(gamedata.ROOT, "results", "_quick")
    main()
