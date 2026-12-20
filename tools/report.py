"""
Writes results/basko_hunter.md from results/basko_results.json.

    python tools/report.py      (re-writes the report without re-running sims)

The words around the numbers are written for a game designer: short
bullets, one fact each, numbers from the sim.
"""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gamedata  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")

NICE = {
    "Power": "Power", "Penetration": "Penetration", "Mastery": "Mastery",
    "Lifedrain_pct": "Lifedrain %", "Health": "Health", "HealthRegen_per5": "Health regen /5 s",
    "Armor": "Armor", "MagicResist": "Magic Resistance", "Haste": "Haste",
    "CDR_pct": "Cooldown reduction %", "MoveSpeed_pct": "Move speed %", "Vim_per5": "Vim /5 s",
    "Experience_pct": "Experience %", "Power_pct": "Power %", "Health_pct": "Health %",
    "Armor_pct": "Armor %", "MagicResist_pct": "Magic Resistance %", "Haste_pct": "Haste %",
}


def totals_text(t):
    return ", ".join(f"{NICE.get(k, k)} {v:g}" for k, v in sorted(t.items()) if abs(v) > 1e-9)


def one_passive(pid):
    return gamedata.passive_stones()[pid]["name"].replace("Spiritstone of the ", "")


def passive_names(p):
    """None, '', 'none', one id, or a list of ids -> 'Ravager + Duelist' / 'none'."""
    if not p or p in ("None", "none"):
        return "none"
    if isinstance(p, str):
        p = p.split("+")
    return " + ".join(one_passive(x) for x in p)


def mmss(s):
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


def ev_line(e):
    g = e["gank"]
    gl = "; ".join(f"level {lv}: deals {x['dealt_pct']:.0f}%, loses {x['lost_pct']:.0f}%"
                   for lv, x in g.items())
    return (f"clear {e['camps_time_s']:.0f} s + {e['to_lane_s']:.0f} s walk to a lane = "
            f"{e['clear_time_s']:.0f} s · Health left {e['hp_left']:.0f} · gank: deals "
            f"{e['gank_dealt_pct']:.0f}% of the target's Health, loses {e['gank_lost_pct']:.0f}% "
            f"of his own ({gl})")


def page_table(rows):
    out = ["| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |",
           "|---|---|---|---|---|---|---|"]
    for r in rows:
        sp = ", ".join(f"{s['spark'].replace('Spark of ', '')} in {s['socket']}" for s in r["sockets"])
        out.append(f"| {r['n']} | {r['stone']} | {r['version']} | {r['stats']} | "
                   f"{r['rotation_quarter_turns_cw']} | {r['box_top_left_col_row'][0]}, "
                   f"{r['box_top_left_col_row'][1]} | {sp} |")
    return out


def diff(a, b):
    """What page a gains or loses against page b, in plain numbers."""
    return (f"{a['clear_time_s'] - b['clear_time_s']:+.0f} s clear, "
            f"{a['hp_left'] - b['hp_left']:+.0f} Health left, "
            f"gank {a['gank_dealt_pct'] - b['gank_dealt_pct']:+.1f} points dealt / "
            f"{a['gank_lost_pct'] - b['gank_lost_pct']:+.1f} points lost")


def item_line(r):
    return (f"clear {r['clear_s']:.0f} s, Health left {r['hp_left']:.0f}, gank deals "
            f"{r['gank_dealt_pct']:.0f}% / loses {r['gank_lost_pct']:.0f}%, score {r['score']:.3f}")


def write(out=None, results_dir=None):
    folder = results_dir or RESULTS
    if out is None:
        with open(os.path.join(folder, "basko_results.json"), encoding="utf-8") as f:
            out = json.load(f)
    K = out["knobs"]
    bal = out["balanced"]
    be = bal["eval"]
    emp = out["empty_page"]
    order = out["order"]["best"]
    pc = out.get("passive_context", {})
    L = []
    a = L.append

    a("# Basko, Hunter (jungle): best loadout page and item build")
    a("")
    a(f"Made by `tools/run_all.py` on {datetime.date.today().isoformat()}. Sources: the repo data, "
      "plus the raw map data file `data/opendawngate_map-data.json` (fetched with Muzzy's OK; raw "
      "game data, no guides). Every number is from the sim. Check **Assumptions** before you trust one.")
    a("")

    # ------------------------------------------------------------ at a glance
    a("## At a glance")
    a(f"- **Page:** {totals_text(bal['totals'])}; passive stones: {passive_names(bal['passive'])}. "
      "Picture: `results/basko_page_balanced.png`.")
    st = out["start_chosen"]
    cons = {}
    for c in st["consumables"]:
        cons[c] = cons.get(c, 0) + 1
    a(f"- **Start:** {', '.join(st['items']) or 'no item'} + "
      f"{', '.join(f'{n}× {c}' for c, n in cons.items()) or 'nothing else'} ({st['cost']} vim).")
    fb = out["first_back"]["options"][0]
    a(f"- **First back** ({out['first_back']['vim']} vim): {', '.join(fb['buys']) or 'nothing'}.")
    a(f"- **Core:** {' + '.join(out['core']['pairs'][0]['items'])}.")
    a(f"- **Full build:** {', '.join(out['full']['build'])}.")
    a(f"- **Ability order, levels 1-5:** {' > '.join(order)}; Uprising (R) at 6.")
    a(f"- **Clear route** (one side, {out['route']['walk_m']} m of walking around walls, then on to "
      f"the nearest lane): {' > '.join(out['route']['camps'])}.")
    a(f"- **With this page vs an empty page:** {diff(be, emp)}.")
    a("")

    # ------------------------------------------------------------ the page
    a("## Recommended page (balanced goal)")
    a("![balanced page](basko_page_balanced.png)")
    a("")
    a("How to read the placement:")
    a("- The board is 4 × 4 cells; column 0 is the left edge, row 0 the top.")
    a("- Turn = quarter turns clockwise from the stone's shape as listed in the game.")
    a("- Box top-left = where the top-left corner of the turned stone's bounding box sits.")
    a("- Socket colour first, then the spark in it. \"any\" = tri-colour socket.")
    a("")
    L.extend(page_table(bal["page"]))
    a("")
    a(f"- **Page totals:** {totals_text(bal['totals'])}.")
    a(f"- **Passive stones:** {passive_names(bal['passive'])}.")
    a(f"- **In the sim:** {ev_line(be)}.")
    a(f"- **Empty page, same items and order:** {ev_line(emp)}.")
    a(f"- **Score:** {be['score']:.3f} (empty page {emp['score']:.3f}); "
      f"{bal['pages_checked']} different pages were run through the full sim.")
    a("")
    a("### Why it wins")
    vals = bal["stat_values_per_point"]
    ranked = sorted(((v, k) for k, v in vals.items() if v > 0), reverse=True)
    a("- What one point of each stat adds to the balanced score, measured on this page "
      "(slope of the sim, ×1000):")
    for v, k in ranked[:8]:
        a(f"  - {NICE.get(k, k)}: {1000 * v:.2f}")
    zero = [NICE.get(k, k) for k, v in vals.items() if abs(v) < 1e-5]
    if zero:
        a(f"  - Worth nothing here: {', '.join(zero)}.")
    pv = sorted(bal["passive_values"].items(), key=lambda kv: -kv[1])
    a("- What each passive stone adds to this page (score ×1000; for one already on the page, what "
      "taking it off would lose), before paying for the space it takes: " +
      ", ".join(f"{one_passive(p)} {1000 * v:.0f}" for p, v in pv) + ".")
    if be["hp_left"] >= be["max_hp_end"] - 1:
        a(f"- Basko ends the clear at full Health ({be['hp_left']:.0f}): more sustain would be "
          "wasted, so the rest of the page goes elsewhere.")
    a(f"- The empty page ends the clear at {emp['hp_left']:.0f} Health (below 0 = he would have "
      "had to recall).")
    nz = out.get("noise")
    if nz:
        a(f"- Noise floor: re-running the top 10 pages with a time step half as long moves scores by "
          f"up to {nz['max_abs_diff']:.3f}. Pages closer than that are a tie, so the final pick among "
          "the top 10 uses the finer time step. Those 10, finer scores: " +
          "; ".join(f"{passive_names(r['passive'])}, {totals_text(r['totals'])}: {r['score_dt_0.025']:.3f}"
                    for r in sorted(nz.get("fine_top10", []), key=lambda r: -r["score_dt_0.025"])) + ".")
    chk = out.get("checks", {})
    flips = {}
    for k, v in chk.items():
        if isinstance(v, dict) and v.get("ranking_of_top8") and v["ranking_of_top8"][0] != 0:
            flips.setdefault(v["ranking_of_top8"][0], []).append(k)
    if flips:
        tops = out["top_pages"]
        a("- **Close call.** Under some knob changes another of the top 8 comes out on top:")
        for i, ks in sorted(flips.items(), key=lambda kv: -len(kv[1])):
            p = tops[i]
            a(f"  - {passive_names(p['passive'])}, {totals_text(p['totals'])}: wins with "
              + ", ".join(k.replace("weights_", "weight ").replace("_x", " ×").replace("=", " = ")
                          for k in ks) + ".")
    bs = out["by_passive_set"]
    best_sets = sorted(((v["score"], k) for k, v in bs.items()), reverse=True)
    a("- Best page found for each set of passive stones (score at the standard time step; best first):")
    for sc, k in best_sets[:10]:
        v = bs[k]
        a(f"  - {passive_names(v['passive'])}: {sc:.3f}: {totals_text(v['totals'])}; "
          f"{diff(v['eval'], be)} vs recommended")
    multi = sorted(((v["score"], k) for k, v in bs.items() if len(bs[k]["passive"]) >= 2), reverse=True)
    if multi:
        sc, k = multi[0]
        a(f"- Several passives on one page are allowed (if they fit), and the solver was free to use "
          f"them. The best such page found: {passive_names(bs[k]['passive'])}, {sc:.3f} "
          f"({totals_text(bs[k]['totals'])}). A second passive costs board space that stat stones "
          "use better, so no top page carries two.")
    bp = out["by_passive"]
    missing = [one_passive(p) for p in gamedata.passive_stones() if p not in bp]
    a("- Best page holding each passive stone (scores at the standard time step, like the list "
      "above; the final pick between near-ties used the finer one): " + "; ".join(
        f"{one_passive(k)} {v['score']:.3f} (with {passive_names(v['passive'])})"
        for k, v in sorted(bp.items(), key=lambda kv: -kv[1]["score"])) +
      (f"; never on a page the search met: {', '.join(missing)}" if missing else "") + ".")
    a("")

    # ------------------------------------------------------------ passives in context
    if pc:
        a("## Passive stones in real play")
        a("Each passive switched on or off on the recommended page, everything else the same "
          "(the space it takes is not charged here; the page search does that):")
        a("")
        a("| Passive | Score ×1000 | Clear s | Health left | Gank dealt (points) | Gank lost (points) | Reaches target (s) |")
        a("|---|---|---|---|---|---|---|")
        switched = []
        for p, t in sorted(pc["toggle_on_recommended_page"].items(), key=lambda kv: -kv[1]["score"]):
            mark = ""
            if t.get("tactic_on") and t["tactic_on"] != t["tactic_off"]:
                mark = " *"
                switched.append(f"{one_passive(p)} ({t['tactic_off'].replace('_', ' ')} → "
                                f"{t['tactic_on'].replace('_', ' ')})")
            a(f"| {one_passive(p)}{' (on page)' if t['on_page'] else ''}{mark} | {1000 * t['score']:.0f} | "
              f"{t['clear_s']:+.1f} | {t['hp_left']:+.0f} | {t['gank_dealt_pts']:+.1f} | "
              f"{t['gank_lost_pts']:+.1f} | {t['contact_s']:+.2f} |")
        a("")
        if switched:
            a("- \\* The extra safety lets the sim switch clear tactic, which changes the clear time "
              "much more than the passive itself: " + ", ".join(switched) + ".")
        nz = out.get("noise")
        if nz:
            a(f"- Changes smaller than about {1000 * nz['max_abs_diff']:.0f} (score ×1000), a few "
              "seconds or a few dozen Health are within the sim's rounding (a creature dying one "
              "slice earlier shifts everything after it).")
        a("")
        sp = pc["speed"]
        a("### Movement: Outrider, Adventurer, Scavenger")
        a(f"- Basko's speed is {sp['basko']}. Of the other 34 shapers, {sp['slower']} are slower, "
          f"{sp['same']} the same and {sp['faster']} faster (" +
          ", ".join(f"{r['speed']}: {r['shapers']}" for r in sp["roster"]) + ").")
        a("- So in a straight chase he can't catch anyone with a speed of 390 or more. He needs W's slow "
          "(25%, range 500), a dash (Q 300, E 250, R 1000), or a speed bonus. Outrider's +10% "
          "lasts until his first hit, which is exactly the chase.")
        gp = pc["gank_paths"]
        a(f"- Walk from a camp to the nearest lane middle, around walls: {gp['average_m']:.0f} m on "
          f"average, {gp['seconds_at_base_speed']:.1f} s at his speed. Outrider saves "
          f"{gp['outrider_saves_s']:.1f} s per trip; Adventurer {gp['adventurer_saves_s']:.1f} s "
          f"(with {100 * gp['grass_share_used']:.0f}% of the walk in grass).")
        cw = pc["clear_walking"]
        a(f"- Walking during the clear (between camps, then to the lane): "
          f"{cw['walk_s_between_camps_and_to_lane']:.0f} s. Outrider would save at most "
          f"{cw['outrider_saves_s_if_always_on']:.1f} s (it needs 5 s out of combat to come back); "
          f"Adventurer {cw['adventurer_saves_s']:.1f} s.")
        a("- Scavenger needs the target under 40% Health; the ganks in the table show how often that "
          "happens in the window.")
        a("- Tall grass: no repo file, map picture or the map data file marks where the grass is "
          "(the map data only says brush exists), so the share of walking in grass is a knob "
          f"(now {100 * K['grass_fraction_of_travel']:.0f}%). See the sensitivity check below.")
        a("")
        a("### Fights: Ravager, Warden, Reaper, Hoplite, Brawler, Berserker")
        rv = pc["ravager"]
        a(f"- Ravager (Power ramps over 10 s of dealing damage): the camp fights last "
          f"{rv['average_fight_s']:.0f} s on average ({rv['fights_10s_or_longer']} of "
          f"{len(rv['fight_s'])} last 10 s or more: " + ", ".join(f"{x:g}" for x in rv["fight_s"]) +
          " s). In a gank he fights for " + ", ".join(f"{v:.1f} s at level {lv}" for lv, v in
                                                      rv["gank_fighting_s"].items()) + ".")
        wd = pc["warden"]
        a(f"- Warden (shield of 7% max Health after 10 s without being hit): the shield is up at "
          f"{wd['camps_with_shield_up']} of {wd['camps']} camps, and at every gank (he walks in).")
        rp = pc["reaper"]
        a("- Reaper (+30 Power for 10 s on a kill or assist): Basko scores the kill inside the window in " +
          ", ".join(f"{100 * v:.0f}% of level-{lv} ganks" for lv, v in rp["kill_share"].items()) +
          ". Assists and the next fight after a kill are not counted, so this is a lower bound.")
        hp = pc["hoplite"]
        a("- Hoplite (Power = 10% of Armor): Armor on this page with the start items is " +
          ", ".join(f"{v['armor']:.0f} at level {lv} (+{v['power_from_hoplite']:.1f} Power)"
                    for lv, v in hp.items()) + ".")
        br = pc["brawler"]
        a(f"- Brawler (3-6 Armor and MR per nearby enemy shaper): {br['enemies_near']} enemies near in a "
          "lane gank (the target and its lane partner) gives " +
          ", ".join(f"+{v:g} at level {lv}" for lv, v in br["armor_and_mr_bonus"].items()) +
          ". There are no enemy shapers in the clear.")
        a("- Berserker (5% less damage for 2 s after he damages a shaper): only in ganks, while "
          "the lane partner hits back.")
        a("")

    # ------------------------------------------------------------ the gank
    a("## The gank, as simulated")
    a(f"- Basko steps out of the grass {K['gank_reveal_gap_units']} units "
      f"({K['gank_reveal_gap_units'] / 34:.0f} m) from the target. After {K['gank_reaction_s']} s the "
      "target runs straight away at its own speed. Every target speed in the roster is run and "
      "averaged by how many shapers have it.")
    a("- He uses each ability once the target is in its range: W first (slows, and empowers Q), "
      "then whatever closes the gap (E, Q, R). E's second cast stuns for 0.75 s.")
    a(f"- The target's lane partner hits him for the whole {K['gank_window_s']:.0f} s window: the "
      "roster's average basic attack, plus ability damage (magic) at "
      f"{K['enemy_ability_dps_ratio']:g}× that.")
    a(f"- Gank score = damage dealt (share of target Health) − {K['gank_hp_weight']:g} × Health lost "
      "(share of his own max Health).")
    for lv, x in be["gank"].items():
        a(f"- Level {lv}, recommended page: reaches the target after {x['contact_s']:.2f} s on average; by "
          "target speed: " + ", ".join(f"{b['speed']}: {b['contact_s']:.2f} s / {b['dealt_pct']:.0f}%"
                                       for b in x["by_speed"]) + ".")
    mb = out.get("melee_burst")
    if mb:
        a("- For comparison, the plain combo with Basko already in melee and the target standing "
          "still: " + ", ".join(f"level {lv}: {v:.0f}%" for lv, v in mb.items()) + " of target Health.")
    a("")

    # ------------------------------------------------------------ trade-offs
    a("## Runner-up pages, one per metric")
    for metric, title in (("clear", "fastest clear (and walk to a lane)"), ("hp", "most Health left"),
                          ("gank", "best gank trade")):
        s = out["single_metric"][metric]
        eb = s["eval_balanced"]
        a(f"### Best for {title}")
        a(f"![{metric} page](basko_page_{metric}.png)")
        a("")
        a(f"- Page: {totals_text(s['totals'])}; passives: {passive_names(s['passive'])}.")
        a(f"- In the sim: {ev_line(eb)}.")
        a(f"- Against the recommended page: {diff(eb, be)}.")
        a(f"- Balanced score {eb['score']:.3f} vs {be['score']:.3f} recommended: "
          f"the cost of the trade-off is {be['score'] - eb['score']:.3f}.")
        a("")
        L.extend(page_table(s["page"]))
        a("")

    # ------------------------------------------------------------ items
    a("## Items")
    a("### Start")
    if out.get("start_order_settle"):
        a("- The page, the start and the ability order depend on each other, so the search went "
          "round until they agreed, then compared every start/order it met on the 40 best pages: " +
          "; ".join(f"{', '.join(c['items']) or 'no item'} + {len(c['consumables'])} consumables, "
                    f"order {c['order']}: {c['best_score']:.3f}" for c in out["start_order_settle"]) + ".")
    for i, r in enumerate(out["start"][:6]):
        cons = {}
        for c in r["consumables"]:
            cons[c] = cons.get(c, 0) + 1
        ctext = ", ".join(f"{n}× {c}" for c, n in cons.items()) or "nothing else"
        b = "**" if i == 0 else ""
        a(f"- {b}{', '.join(r['items']) or 'no item'} + {ctext}{b} ({r['cost']} vim): {item_line(r)}")
    a("")
    a("### First back")
    fbv = out["first_back"]
    vp = fbv["vim_parts"]
    a(f"- Vim at the first back: {fbv['vim']} = {vp['start_leftover']} left from the start + "
      f"{vp['creatures_and_hunter']} from creatures and the Hunter bonus + "
      f"{vp['passive_income']} passive income + {vp['loadout']} from the loadout.")
    a(f"- Judged on a second clear from level {fbv['level']} at {mmss(fbv['at_time_s'])}, and a "
      f"level-{fbv['level']} gank.")
    for i, r in enumerate(fbv["options"][:6]):
        b = "**" if i == 0 else ""
        a(f"- {b}{', '.join(r['buys']) or 'nothing'}{b} ({r['cost']} vim): {item_line(r)}")
    a("")
    a("### Core (first two finished items)")
    ck = K["core_phase"]
    a(f"- Judged at level {ck['level']}, {ck['game_time_s'] // 60}:00, {ck['creature_kills']} kills "
      "so far (for kill-stacking items).")
    a("- Best single items: " + ", ".join(f"{r['item']} {r['score']:.3f}"
                                          for r in out["core"]["singles"][:8]) + ".")
    for i, r in enumerate(out["core"]["pairs"][:5]):
        b = "**" if i == 0 else ""
        a(f"- {b}{' + '.join(r['items'])}{b} ({r['cost']} vim): {item_line(r)}")
    a("")
    a("### Full build (six items)")
    fk = K["full_phase"]
    f = out["full"]
    a(f"- Judged at level {fk['level']}, {fk['game_time_s'] // 60}:00. Cost {f['cost']} vim. The "
      "enemy in the gank has base stats only, so late-game numbers are generous.")
    a(f"- **{', '.join(f['build'])}**: {item_line(f['eval'])}.")
    a("- How it was built: " + "; ".join(f"{s[0]} {s[1]} ({s[2]})" for s in f["steps"]) + ".")
    a("- What each item is worth: take it out and see what is lost:")
    for n, r in f["drop_one"].items():
        a(f"  - without {n}: score {r['score']:.3f} (full {f['eval']['score']:.3f}), clear "
          f"{r['clear_s'] - f['eval']['clear_s']:+.0f} s, Health left "
          f"{r['hp_left'] - f['eval']['hp_left']:+.0f}, gank dealt "
          f"{r['gank_dealt_pct'] - f['eval']['gank_dealt_pct']:+.0f} points")
    a("")

    # ------------------------------------------------------------ order
    a("## Ability order")
    a(f"- Best: **{' > '.join(order)}** for levels 1-5, Uprising (R) at 6, 11 and 16; after 5 the "
      "ability with most points keeps getting them.")
    ra = out["order"]["ranks_at"]
    a("- Ranks: " + "; ".join(f"level {lv}: " + ", ".join(f"{s} {r}" for s, r in ranks.items() if r)
                             for lv, ranks in ra.items()) + ".")
    a("- Next best orders (score): " + ", ".join(f"{o} {s:.3f}" for o, s in out["order"]["top"][1:6]) + ".")
    a("- Worst orders: " + ", ".join(f"{o} {s:.3f}" for o, s in out["order"]["worst"]) + ".")
    a("")

    # ------------------------------------------------------------ clear detail
    a("## The clear, camp by camp (recommended page and start)")
    for row in out["camp_log"]:
        a(f"- {row['camp']}: walk {row.get('walk_s', 0):.0f} s, fight {mmss(row['start'])} to "
          f"{mmss(row['end'])}, Health after {row['hp']:.0f}, level {row['level']}")
    a(f"- Then {be['to_lane_s']:.0f} s on to the nearest lane.")
    rc = out["realistic_clear"]
    re_ = out["realistic_clear_empty_page"]
    a(f"- With recalls allowed (he recalls when the next camp would kill him): {rc['recalls']} recall(s), "
      f"{rc['clear_time_s']:.0f} s, died: {rc['died']}. Empty page: {re_['recalls']} recall(s), "
      f"{re_['clear_time_s']:.0f} s, died: {re_['died']}.")
    a(f"- Clear tactic picked by the sim: {be['tactic'].replace('_', ' ')} "
      "(\"all in\" = use the area abilities at once; \"one by one\" = only single-target until the "
      "other creatures are already fighting, so fewer creatures hit him at once).")
    a("")

    # ------------------------------------------------------------ assumptions
    ch = out["checks"]
    a("## Assumptions, knobs, and what would change the answer")
    a("All knobs are in `tools/knobs.py`. Change one and run `python tools/run_all.py`.")
    a("")
    a("### Rules taken as given")
    a("- Several passive stones per page are allowed if they fit, each at most once (Muzzy, checked "
      "in the game, 2026-12-19). Every socket needs a spark; sparks are unlimited; stone copies capped "
      "at `owned_in_screenshot`.")
    a("- % stones and % sparks multiply Basko's whole stat: base + level growth + flat loadout + "
      "flat items. Temporary buffs (jungle buffs, flasks, passives) are added after and are not multiplied.")
    a("- Loadout cooldown reduction multiplies the Haste cooldown: cooldown × 100/(100 + 0.6 × Haste) × (1 − CDR).")
    a("- Mastery is used as its average: +1% crit (200% damage) per point on basic attacks, "
      "+0.5% damage per point on abilities (not on Revolt's on-hit effects, patch 33).")
    a("- Hunter role on: +10% damage to creatures, heal 2.5% of the creature's max Health per kill, "
      "+7.5 vim per kill on average.")
    a("- Creatures fight back only once hit (patch 29). Creature damage = attack + its Power. "
      "Creatures are level 1 until 6:00.")
    a("- Walking goes around walls: shortest path on the terrain map "
      "(`images/map_dawngate_terrain_lanepushinggames.png`, lined up with the map data's coordinates; "
      "table in `results/terrain_paths.json`). The clear ends at the nearest lane middle.")
    a("- Unbreakable's shield: per chained enemy per second, 33% vs creatures, lasts 2 s, capped.")
    a("- Onslaught: second cast ready 0.5 s after the first, for 4 s; cooldown from the first cast.")
    a("- Uprising works on shapers only; its damage grows from full to 25% target Health.")
    a("- Gank target: the 35-shaper average base Health/Armor/MR at that level, no items. "
      "Damage keeps counting past 0 Health so strong pages still differ.")
    a("- Scoring run: Basko never recalls and can't die, so 'Health left' can go below 0, which says "
      "how short he was. The realistic run with recalls is shown above.")
    a("")
    a("### Knobs (not in the data; our picks)")
    a(f"- Starting vim: {K['starting_vim']}. Passive income: {K['passive_vim_per_min']} vim/min.")
    a(f"- Experience to level up: {', '.join(str(x) for x in K['xp_to_next_level'][:6])}... "
      "(one side's clear = 1,875 XP).")
    a(f"- Rank cap (rank ≤ (level+1)/2): {K['rank_cap_rule']}. Ultimate at level {K['ultimate_level']}.")
    a(f"- Cast time {K['cast_time_s']} s; creature first swing {K['creature_first_swing_s']} s; "
      f"recall channel {K['recall_channel_s']} s.")
    a(f"- Gank: reveal gap {K['gank_reveal_gap_units']} units, target reacts after {K['gank_reaction_s']} s, "
      f"window {K['gank_window_s']} s, {K['gank_enemies_near']} enemies near, partner ability damage "
      f"{K['enemy_ability_dps_ratio']:g}× basic attacks, Health lost weighted {K['gank_hp_weight']:g}; "
      f"levels {K['gank_levels']}.")
    a(f"- Share of walking in tall grass: {100 * K['grass_fraction_of_travel']:.0f}% (only Adventurer cares).")
    a(f"- Level-scaled passive text (\"5-14 by level\") is stretched over levels 1-{K['scaling_max_level']}.")
    a(f"- Weights: {K['weights']}. Underdog mode: {K['underdog_mode']}.")
    a("")
    a("### How much the answer depends on them")
    sv = ch["starting_vim"]
    a("- **Starting vim** (best start at each amount): " + "; ".join(
        f"{v}: {', '.join(r['items']) or 'no item'} + {len(r['consumables'])} consumables"
        for v, r in sv.items()) + ".")
    a("- **Underdog** (\"whichever stat he has invested the most vim into\"): the data does not say "
      "whether loadout stats count as vim. Both were run:")
    for mode in ("items_only", "with_loadout"):
        c = ch[f"underdog_{mode}"]
        a(f"  - {mode.replace('_', ' ')}: boosts {c['stat_now']} early and {c['stat_full_build']} "
          f"with the full build; early score {c['early']['score']:.3f}, full-build score "
          f"{c['full_build']['score']:.3f}.")

    base_rank = ch.get("baseline_ranking_of_top8") or list(range(8))

    def same(x):
        top = "recommended page still on top" if x[0] == 0 else f"page {x[0]} on top"
        return f"{top}; order {x}" + (" (unchanged)" if x == base_rank else "")
    a(f"- **Top 8 pages re-ranked under other knobs** (finer time step; 0 = the recommended page; "
      f"with today's knobs the order is {base_rank}). The top 8 are: " +
      "; ".join(f"{i}: {passive_names(p['passive'])}, {totals_text(p['totals'])}"
                for i, p in enumerate(out["top_pages"])) + ".")
    labels = [("xp_curve_x0.75", "XP needed × 0.75"), ("xp_curve_x1.25", "XP needed × 1.25"),
              ("weights_clear_x2", "clear weight × 2"), ("weights_hp_x2", "Health weight × 2"),
              ("weights_gank_x2", "gank weight × 2")]
    for k in ch:
        if "=" in k:
            labels.append((k, k.replace("=", " = ")))
    for key, label in labels:
        if key in ch:
            a(f"  - {label}: {same(ch[key]['ranking_of_top8'])}")
    a("")
    a("### Not modelled")
    a("- Where the tall grass is (no source marks it): a knob instead.")
    a("- Ally and vision effects of items (auras for allies, Brilliance, Tenacity, slows, Zealous Charge, "
      "Life Link, Lockdown, etc.) score 0. Rage's Furious Assault scores 0 because neither creatures "
      "nor the item-less target have bonus defences.")
    a("- In the gank: the target only runs (never fights back or uses a dash/slow of its own); "
      "the partner is never chained by W (so W's shield counts one enemy); no allies help, so "
      "Reaper only gets Basko's own kills; Basko moves and attacks at once.")
    a("- Money Pigs (spawn 3:30) are left out of the clear; Parasite not modelled.")
    a("- The XP curve, starting vim, recall channel and Onslaught recast timing are not in the data.")
    a("- Creature stats for the three buff monsters are flagged 'approximate' by the source.")
    a("")
    path = os.path.join(folder, "basko_hunter.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    return path


if __name__ == "__main__":
    print(write())
