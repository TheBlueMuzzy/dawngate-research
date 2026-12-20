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
SLOT = {"Q": "Revolt (Q)", "W": "Unbreakable (W)", "E": "Onslaught (E)", "R": "Uprising (R)"}


def totals_text(t):
    return ", ".join(f"{NICE.get(k, k)} {v:g}" for k, v in sorted(t.items()) if abs(v) > 1e-9)


def passive_name(pid):
    if not pid or pid == "None":
        return "none"
    return gamedata.passive_stones()[pid]["name"].replace("Spiritstone of the ", "")


def ev_line(e):
    g = e["gank"]
    gl = ", ".join(f"level {lv}: {x['pct']:.0f}%" for lv, x in g.items())
    return (f"clear {e['clear_time_s']:.0f} s · Health left {e['hp_left']:.0f} · "
            f"burst {e['burst_avg_pct']:.0f}% of target Health ({gl})")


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
            f"{a['burst_avg_pct'] - b['burst_avg_pct']:+.1f} points of burst")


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
    L = []
    a = L.append

    a("# Basko, Hunter (jungle): best loadout page and item build")
    a("")
    a(f"Made by `tools/run_all.py` on {datetime.date.today().isoformat()}, from the repo data only "
      "(no web). Every number is from the sim. Check **Assumptions** before you trust one.")
    a("")

    # ------------------------------------------------------------ at a glance
    a("## At a glance")
    a(f"- **Page:** {totals_text(bal['totals'])}; passive stone: {passive_name(bal['passive'])}. "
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
    a(f"- **Clear route** (one side, {out['route']['walk_m']} m of walking): "
      f"{' > '.join(out['route']['camps'])}.")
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
    a(f"- **Passive stone:** {passive_name(bal['passive'])}.")
    a(f"- **In the sim:** {ev_line(be)}.")
    a(f"- **Empty page, same items and order:** {ev_line(emp)}.")
    a(f"- **Score:** {be['score']:.3f} (empty page {emp['score']:.3f}); "
      f"{bal['pages_checked']} different pages were run through the full sim in the last search.")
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
    a("- What each passive stone adds on its own (score, ×1000), before paying for the space "
      "it takes: " + ", ".join(f"{passive_name(p)} {1000 * v:.0f}" for p, v in pv) + ".")
    if be["hp_left"] >= be["max_hp_end"] - 1:
        a(f"- Basko ends the clear at full Health ({be['hp_left']:.0f}) with this page: more sustain "
          "would be wasted, which is why the page stops at this much Lifedrain/regen and spends "
          "the rest on damage.")
    a(f"- The empty page ends the clear at {emp['hp_left']:.0f} Health (below 0 = he would have "
      "had to recall or be leashed). Sustain is the first thing the page has to fix.")
    nz = out.get("noise")
    if nz:
        a(f"- Noise floor: re-running the top 10 pages with a time step half as long moves scores by "
          f"up to {nz['max_abs_diff']:.3f}. Pages closer than that are a tie.")
    bp = out["by_passive"]
    best_with = sorted(((v["score"], k) for k, v in bp.items()), reverse=True)
    a("- Best page found with each passive stone (score; the recommended page is first):")
    for sc, k in best_with:
        v = bp[k]
        a(f"  - {passive_name(k)}: {sc:.3f}: {totals_text(v['totals'])}; "
          f"{diff(v['eval'], be)} vs recommended")
    a("")

    # ------------------------------------------------------------ trade-offs
    a("## Runner-up pages, one per metric")
    for metric, title in (("clear", "fastest clear"), ("hp", "most Health left"),
                          ("burst", "biggest gank burst")):
        s = out["single_metric"][metric]
        eb = s["eval_balanced"]
        a(f"### Best for {title}")
        a(f"![{metric} page](basko_page_{metric}.png)")
        a("")
        a(f"- Page: {totals_text(s['totals'])}; passive: {passive_name(s['passive'])}.")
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
        a(f"- {'**' if i == 0 else ''}{', '.join(r['items']) or 'no item'} + {ctext}"
          f"{'**' if i == 0 else ''} ({r['cost']} vim): clear {r['clear_s']:.0f} s, "
          f"Health left {r['hp_left']:.0f}, burst {r['burst_pct']:.0f}%, score {r['score']:.3f}")
    a("")
    a("### First back")
    fbv = out["first_back"]
    vp = fbv["vim_parts"]
    a(f"- Vim at the first back: {fbv['vim']} = {vp['start_leftover']} left from the start + "
      f"{vp['creatures_and_hunter']} from creatures and the Hunter bonus + "
      f"{vp['passive_income']} passive income + {vp['loadout']} from the loadout.")
    a(f"- Judged on a second clear from level {fbv['level']} at "
      f"{fbv['at_time_s'] // 60}:{fbv['at_time_s'] % 60:02d}, and a level-{fbv['level']} gank.")
    for i, r in enumerate(fbv["options"][:6]):
        a(f"- {'**' if i == 0 else ''}{', '.join(r['buys']) or 'nothing'}{'**' if i == 0 else ''} "
          f"({r['cost']} vim): clear {r['clear_s']:.0f} s, Health left {r['hp_left']:.0f}, "
          f"burst {r['burst_pct']:.0f}%, score {r['score']:.3f}")
    a("")
    a("### Core (first two finished items)")
    ck = K["core_phase"]
    a(f"- Judged at level {ck['level']}, {ck['game_time_s'] // 60}:00, {ck['creature_kills']} kills "
      "so far (for kill-stacking items).")
    a("- Best single items: " + ", ".join(f"{r['item']} {r['score']:.3f}"
                                          for r in out["core"]["singles"][:8]) + ".")
    for i, r in enumerate(out["core"]["pairs"][:5]):
        a(f"- {'**' if i == 0 else ''}{' + '.join(r['items'])}{'**' if i == 0 else ''} "
          f"({r['cost']} vim): clear {r['clear_s']:.0f} s, Health left {r['hp_left']:.0f}, "
          f"burst {r['burst_pct']:.0f}%, score {r['score']:.3f}")
    a("")
    a("### Full build (six items)")
    fk = K["full_phase"]
    f = out["full"]
    a(f"- Judged at level {fk['level']}, {fk['game_time_s'] // 60}:00. Cost {f['cost']} vim.")
    a(f"- **{', '.join(f['build'])}**: clear {f['eval']['clear_s']:.0f} s, Health left "
      f"{f['eval']['hp_left']:.0f}, burst {f['eval']['burst_pct']:.0f}%.")
    a("- How it was built: " + "; ".join(f"{s[0]} {s[1]} ({s[2]})" for s in f["steps"]) + ".")
    a("- What each item is worth: take it out and see what is lost:")
    for n, r in f["drop_one"].items():
        a(f"  - without {n}: score {r['score']:.3f} (full {f['eval']['score']:.3f}), clear "
          f"{r['clear_s'] - f['eval']['clear_s']:+.0f} s, Health left "
          f"{r['hp_left'] - f['eval']['hp_left']:+.0f}, burst {r['burst_pct'] - f['eval']['burst_pct']:+.0f} points")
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
        a(f"- {row['camp']}: {int(row['start']) // 60}:{int(row['start']) % 60:02d} to "
          f"{int(row['end']) // 60}:{int(row['end']) % 60:02d}, Health after {row['hp']:.0f}, level {row['level']}")
    rc = out["realistic_clear"]
    re_ = out["realistic_clear_empty_page"]
    a(f"- With recalls allowed (he recalls when the next camp would kill him): {rc['recalls']} recall(s), "
      f"clear {rc['clear_time_s']:.0f} s, died: {rc['died']}. Empty page: {re_['recalls']} recall(s), "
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
    a("- One passive stone at most per page; unlimited sparks; stone copies capped at "
      "`owned_in_screenshot` (per stone, all colour versions together).")
    a("- % stones and % sparks multiply Basko's whole stat: base + level growth + flat loadout + "
      "flat items. Temporary buffs (jungle buffs, flasks, passives) are added after and are not multiplied.")
    a("- Loadout cooldown reduction multiplies the Haste cooldown: cooldown × 100/(100 + 0.6 × Haste) × (1 − CDR).")
    a("- Mastery is used as its average: +1% crit (200% damage) per point on basic attacks, "
      "+0.5% damage per point on abilities (not on Revolt's on-hit effects, patch 33).")
    a("- Hunter role on: +10% damage to creatures, heal 2.5% of the creature's max Health per kill, "
      "+7.5 vim per kill on average.")
    a("- Creatures fight back only once hit (patch 29). Creature damage = attack + its Power. "
      "Creatures are level 1 until 6:00.")
    a("- Unbreakable's shield: per chained enemy per second, 33% vs creatures, lasts 2 s, capped.")
    a("- Onslaught: second cast ready 0.5 s after the first, for 4 s; cooldown from the first cast.")
    a("- Uprising works on shapers only; its damage grows from full to 25% target Health.")
    a("- The gank target is the 35-shaper average base Health/Armor/MR at that level, "
      "no items, standing still. Damage keeps counting past 0 Health so strong pages still differ.")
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
    a(f"- Gank window {K['gank_window_s']} s at levels {K['gank_levels']}.")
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

    def same(x):
        return "same order" if x == list(range(len(x))) else f"new order {x}"
    a("- **Top 8 pages re-ranked under other knobs** (0 = the recommended page; "
      "`[0, 1, 2 ...]` means nothing moved):")
    for key, label in (("xp_curve_x0.75", "XP needed × 0.75"), ("xp_curve_x1.25", "XP needed × 1.25"),
                       ("weights_clear_x2", "clear weight × 2"), ("weights_hp_x2", "Health weight × 2"),
                       ("weights_burst_x2", "burst weight × 2")):
        a(f"  - {label}: {same(ch[key]['ranking_of_top8'])}")
    a("")
    a("### Not modelled")
    a("- Terrain: walking is in straight lines between camp centres.")
    a("- Ally and vision effects of items (auras for allies, Brilliance, Tenacity, slows, Zealous Charge, "
      "Life Link, Lockdown, etc.) score 0. Rage's Furious Assault scores 0 because neither creatures "
      "nor the item-less target have bonus defences.")
    a("- The gank target never fights back or moves; Brawler, Berserker, Scavenger and Reaper "
      "passives therefore score 0 (they need enemy shapers hitting you, or a kill).")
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
