"""Sim 2.0 step (h): the matchup-builds table and its readable view, from
the cell files (results/matchup_builds/cells/<shaper>_<archetype>_<weights>.json,
written by tools/matchup_builds.py).

    python tools/matchup_builds.py --report
-> results/matchup_builds.json   keyed [shaper][archetype][weights] (read by coach_lookup.matchup)
-> results/matchup_builds.md     per shaper: which slots change against which team, and why
"""
import json
import os

import coach_lookup as cl
import gamedata
import matchup_builds as mb
import search2 as s2

RESULTS = os.path.join(gamedata.ROOT, "results")
# the threat-table group (results/coach_threat.json) that speaks for each archetype's threat
THREAT_GROUP = {"physical_heavy": "physical", "magic_heavy": "magic", "burst_heavy": "burst", "cc_heavy": "cc_heavy",
                "tanky": "sustained", "balanced": None}
KEEP = ("build", "buy_times", "levels", "basic_build", "basic_buy_times", "diff", "verdict", "gain", "tie",
        "best_found", "best_found_gain", "grid_mean", "basic_grid_mean", "search_pick", "suggested")
SCHEMA = [
    "shapers.<shaper>.<archetype>.<weights> = one cell. weights: default (duel 1 / gank 1 / reach 0.25) or duel_heavy (1.5 / 1 / 0.25).",
    "  build [6 items, buy order] = what to buy vs that team: the matchup build when it beats his basic build by more than the tie,",
    "    else his basic build (verdict TIE); buy_times [s on his curve], levels;",
    "  basic_build, basic_buy_times; diff [{slot, basic, matchup}] (only the slots that change);",
    "  gain = best found - basic build, grid mean, same judge, same 27-state grid vs that archetype; tie; verdict CHANGE / TIE;",
    "  best_found (the climb's final even when it is a TIE) + best_found_gain; grid_mean / basic_grid_mean;",
    "  where {win_share, mean_margin, by.<enemy=|timing=>} (best found vs basic, share of the grid it wins by more than the tie);",
    "  pierce {item: {at, best_slot, best_slot_vs_average_enemy}} for the pierce items in the build;",
    "  search_pick, suggested, swaps_from_final [{slot, t, old, new, margin, beats_tie}] (the climb's last round).",
    "archetypes.<name> = {plain rule, comps [indexes in the 40-comp sample], teams, phys, kits [[kit, weight]], kit_cover, unmodelled}.",
    "cross.<shaper>.<weights> = {loss[build][team] (team's own answer - that build, on the team's grid), best_foreign, team_effect, kit_effect}.",
    "Read it with tools/coach_lookup.py: matchup(shaper, archetype_or_comp, weights), classify_comp(5 names)."]


def load_cells():
    out = {}
    if not os.path.isdir(mb.CELL_DIR):
        return out
    for sh in mb.SHAPERS:
        for a in mb.ARCHETYPES:
            for w in mb.WEIGHTS:
                p = mb.cell_path(sh, a, w)
                if os.path.exists(p):
                    out.setdefault(sh, {}).setdefault(a, {})[w] = json.load(open(p, encoding="utf-8"))
    return out


def baseline_pierce(sh):
    p = os.path.join(mb.OUT_DIR, "baseline", f"{sh}.json")
    return json.load(open(p, encoding="utf-8"))["pierce"].get("basic", {}) if os.path.exists(p) else {}


def pierce_row(cell, base):
    """For each pierce item in the cell's build: its slot, its best slot vs
    the archetype (this weighting), and vs the average enemy (step g's judge,
    from the baseline run, his basic build) when known."""
    lab = "answer"
    out = {}
    for item, d in (cell.get("pierce") or {}).get(lab, {}).items():
        b = base.get(item)
        out[item] = {"at": d["at"], "best_slot": d["best"][cell["weights"]],
                     "by_slot": {k: v[cell["weights"]] for k, v in d["by_slot"].items()},
                     "best_slot_vs_average_enemy": b["best"][cell["weights"]] if b else None}
    return out


def table(cells):
    arch = mb.archetypes()
    rules = mb.load_rules()
    plain = {a["name"]: a["plain"] for a in rules["archetypes"]}
    T = {"note": "Sim 2.0 step (h): what each jungler should buy against each enemy team archetype "
                 "(tools/matchup_builds.py; method notes/sim2/STEP_H.md).",
         "schema": SCHEMA, "tie": s2.TIE, "weights": mb.WEIGHTS,
         "archetypes": {a: dict(arch[a], plain=plain[a]) for a in mb.ARCHETYPES}, "shapers": {}}
    for sh, by_a in cells.items():
        base = baseline_pierce(sh)
        for a, by_w in by_a.items():
            for w, c in by_w.items():
                row = {k: c[k] for k in KEEP}
                row["where"] = c["where"]
                row["pierce"] = pierce_row(c, base)
                row["swaps_from_final"] = [{k: x[k] for k in ("slot", "t", "old", "new", "margin", "at_buy", "beats_tie")}
                                           for x in c["winning_swaps_from_final"]]
                T["shapers"].setdefault(sh, {}).setdefault(a, {})[w] = row
    return T


def fmt_t(t):
    t = int(round(t))
    return f"{t // 60}:{t % 60:02d}"


def stats_text(n):
    st = s2.item_stats(n)
    return ", ".join(f"{v:g} {k}" for k, v in st.items())


def why_slot(sh, arch, d, cell, threat):
    """One line: the two items' stats + tags, the threat table's number for
    the archetype's group, and the fight numbers at that buy."""
    k = d["slot"] - 1
    a, b = d["basic"], d["matchup"]
    tags = lambda n: ", ".join(t for t in (cl.item_tags(n) or []) if t != "legendary")
    g = THREAT_GROUP[arch]
    tv = ""
    if g:
        va, vb = cl.threat_value(sh, a, g), cl.threat_value(sh, b, g)
        if va is not None and vb is not None:
            tv = f"; vs {g} kits (threat table, 15:00 duel): {b} {vb:+.0f} vim, {a} {va:+.0f} vim over their average"
    pa, pb = cell["per_buy"]["basic"][k], cell["per_buy"]["answer"][k]
    fights = ", ".join(f"{j} {pb[j] - pa[j]:+.3f}" for j in ("duel", "gank", "reach") if j in pa)
    return (f"slot {d['slot']} ({fmt_t(pa['t'])}): **{a} -> {b}**. {b} = {stats_text(b)} [{tags(b)}]; "
            f"{a} = {stats_text(a)} [{tags(a)}]{tv}; at that buy (centre): {fights}")


def load_cross(sh):
    p = os.path.join(mb.OUT_DIR, "cross", f"{sh}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def cross_summary(cx, w):
    """From the cross table (every answer build on every team's grid), for
    weighting w: {loss[row][col] = col's own answer - row build on col's
    grid, best_foreign[col] = (row, margin) the best other build vs the
    col's answer (a margin > the tie = the search missed it), team_effect
    = mean over teams of (own answer - the balanced answer) on that team,
    kit_effect = the balanced answer - the basic build on the balanced grid}."""
    rows = ["basic"] + [f"{a}/{w}" for a in mb.ARCHETYPES]
    loss, best_foreign = {}, {}
    for col in mb.ARCHETYPES:
        m = cx["means"][col]
        own = m[f"{col}/{w}"][w]
        for r in rows:
            loss.setdefault(r, {})[col] = round(own - m[r][w], 4)
        others = [(lab, m[lab][w] - own) for lab in m if lab != f"{col}/{w}" and m[lab][w] is not None]
        best_foreign[col] = max(others, key=lambda x: x[1])
    team = [loss[f"balanced/{w}"][a] for a in mb.ARCHETYPES if a != "balanced"]
    return {"loss": loss, "best_foreign": best_foreign, "team_effect": round(sum(team) / len(team), 4),
            "team_effect_max": max(team),
            "kit_effect": round(cx["means"]["balanced"][f"balanced/{w}"][w] - cx["means"]["balanced"]["basic"][w], 4)}


def cross_lines(sh, cx):
    L = [f"### {sh.capitalize()}: does the team change the build? (every answer on every team's grid)", ""]
    for w in mb.WEIGHTS:
        s = cross_summary(cx, w)
        L.append(f"**{w}**: how much each build loses against each team, vs that team's own answer (0 = as good; - = better):")
        L.append("")
        L.append("| build \\ team | " + " | ".join(mb.ARCHETYPES) + " |")
        L.append("|---|" + "---|" * len(mb.ARCHETYPES))
        for r, by in s["loss"].items():
            L.append(f"| {r.split('/')[0]} | " + " | ".join(f"{v:+.3f}" for v in by.values()) + " |")
        L.append("")
        L.append(f"- Team effect (the balanced team's answer used against each other team, mean loss): **{s['team_effect']:+.3f}** "
                 f"(worst {s['team_effect_max']:+.3f}); kit-duel effect (balanced answer - basic build, balanced grid): "
                 f"**{s['kit_effect']:+.3f}**. Tie {s2.TIE}.")
        miss = [f"{c}: {lab} {m:+.3f}" for c, (lab, m) in s["best_foreign"].items() if m > s2.TIE]
        L.append("- A build from another cell beats a team's own answer by more than the tie: " + ("; ".join(miss) if miss else "none") + ".")
        L.append("")
    return L


def write(cells=None):
    cells = cells if cells is not None else load_cells()
    T = table(cells)
    T["cross"] = {}
    L = ["# Matchup builds: what each jungler buys against each enemy team (Sim 2.0 step h)", "",
         "Made by `tools/matchup_builds.py --report` from results/matchup_builds/cells/. Method, calls and limits: notes/sim2/STEP_H.md.",
         f"- A cell = one jungler x one enemy team archetype x one weighting. **CHANGE** = the matchup build beats his basic build "
         f"(step g) by more than the tie ({s2.TIE}) on the same 27-state grid against that team; **TIE** = keep the basic build.",
         "- Weights: default = duel 1, gank 1, reach 0.25 (the basic goals'); duel-heavy = duel 1.5 (junglers duel more than most).", "",
         "## The enemy team archetypes (from the step e1b sampler's 40 comps)", "",
         "| Archetype | rule | comps | physical share | duel kits (weight) | kits cover |", "|---|---|---|---|---|---|"]
    for a, d in T["archetypes"].items():
        L.append(f"| {a} | {d['plain']} | {len(d['comps'])} | {d['phys']:.0%} | "
                 f"{', '.join(f'{k} {w:.2f}' for k, w in d['kits'])} | {d['kit_cover']:.0%} |")
    L += ["", "## In one look", "", "| Jungler | " + " | ".join(mb.ARCHETYPES) + " |", "|---|" + "---|" * len(mb.ARCHETYPES)]
    for sh in mb.SHAPERS:
        if sh not in T["shapers"]:
            continue
        cellsx = []
        for a in mb.ARCHETYPES:
            ws = T["shapers"][sh].get(a, {})
            cellsx.append(" / ".join(f"{'**' if c['verdict'] == 'CHANGE' else ''}{c['verdict']} {c['gain']:+.3f}"
                                     f"{'**' if c['verdict'] == 'CHANGE' else ''}" for w, c in ws.items()) or "not run")
        L.append(f"| {sh.capitalize()} | " + " | ".join(cellsx) + " |")
    L += ["", "Each cell: default weights / duel-heavy. The gain is the best build found minus his basic build (grid mean).", ""]
    for sh in mb.SHAPERS:
        if sh not in T["shapers"]:
            continue
        L += [f"## {sh.capitalize()}", ""]
        first = next(iter(next(iter(cells[sh].values())).values()))
        L.append(f"- Basic build (step g): {', '.join(first['basic_build'])}.")
        for a in mb.ARCHETYPES:
            for w, c in cells[sh].get(a, {}).items():
                row = T["shapers"][sh][a][w]
                L.append(f"- **vs {a} ({w})**: {c['verdict']}, gain {c['gain']:+.3f} (basic {c['basic_grid_mean']:+.3f} -> best found "
                         f"{c['basic_grid_mean'] + c['best_found_gain']:+.3f}); best found wins {c['where']['win_share']:.0%} of the grid by more than the tie.")
                bf = c["best_found"]
                dd = [{"slot": k + 1, "basic": x, "matchup": y} for k, (x, y) in enumerate(zip(c["basic_build"], bf)) if x != y]
                if dd:
                    L.append(f"  - {'build' if c['verdict'] == 'CHANGE' else 'best found (inside the tie: not used)'}: {', '.join(bf)}")
                    if c["verdict"] == "CHANGE":
                        for d in dd:
                            L.append("    - " + why_slot(sh, a, d, c, None))
                    else:
                        L.append("    - changes: " + "; ".join(f"slot {d['slot']} {d['basic']} -> {d['matchup']}" for d in dd))
                for item, p in row["pierce"].items():
                    L.append(f"  - pierce {item}: slot {p['at']} now; best slot vs this team {p['best_slot']}"
                             + (f", vs the average enemy {p['best_slot_vs_average_enemy']}" if p["best_slot_vs_average_enemy"] else "")
                             + "; grid mean by slot " + ", ".join(f"{k}: {v:+.3f}" for k, v in p["by_slot"].items()))
        L.append("")
        cx = load_cross(sh)
        if cx and all(f"{a}/{w}" in cx["builds"] for a in mb.ARCHETYPES for w in mb.WEIGHTS):
            L += cross_lines(sh, cx)
            T["cross"][sh] = {w: cross_summary(cx, w) for w in mb.WEIGHTS}
    with open(os.path.join(RESULTS, "matchup_builds.md"), "w", encoding="utf-8", newline="") as f:
        f.write(chr(10).join(L) + chr(10))
    with open(os.path.join(RESULTS, "matchup_builds.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(T, f, indent=1, default=str)
    return T
