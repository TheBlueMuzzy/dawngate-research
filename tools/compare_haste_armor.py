"""
Head-to-head: the recommended page against Haste / Armor pages.

    python tools/compare_haste_armor.py      (about 10 minutes)

Writes results/compare_haste_armor.md. Everything is scored with the full
sim at the finer time step (0.025 s), against the same yardstick as the
main pipeline (empty page, Hunger + 1 Vitality Potion, order QEWQQ). The
noise floor is how much the numbers move at a step half as long again.

Pages (each the best legal page under its rule, every socket filled):
  a  max Haste          only Haste stones and Haste sparks, as much Haste as fits
  b  max Armor          only Armor stones and Armor sparks, as much Armor as fits
  c  Haste + Armor mix  only Haste / Haste % / CDR / Armor / Armor % allowed;
                        the solver picks the best mix for the balanced score
  d  Warden + c's stats Warden on the page, other stones as in c
  e  recommended        from results/basko_results.json
  f  4x Draining        no passive, Lifedrain 8 %, Power 6.4 (the first version's page)
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import basko as bk  # noqa: E402
import board  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import page_stats as ps  # noqa: E402
import parallel  # noqa: E402
import sim  # noqa: E402
import solver  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
FINE, FINER = 0.025, 0.0125
HASTE_ARMOR = {"Haste", "Haste_pct", "CDR_pct", "Armor", "Armor_pct"}
NICE = {"Power": "Power", "Lifedrain_pct": "Lifedrain %", "Armor": "Armor", "Armor_pct": "Armor %",
        "Haste": "Haste", "Haste_pct": "Haste %", "CDR_pct": "CDR %", "Vim_per5": "Vim /5 s",
        "Health": "Health", "HealthRegen_per5": "Regen /5 s", "MagicResist": "MR"}


def txt(t):
    return ", ".join(f"{NICE.get(k, k)} {v:g}" for k, v in sorted(t.items()) if abs(v) > 1e-9) or "nothing"


def restrict(stats=None, passives=None):
    KNOBS["page_allowed_stats"] = set(stats) if stats is not None else None
    KNOBS["page_allowed_passives"] = set(passives) if passives is not None else None


def max_page(main, pct, pct_base):
    """The legal page with the most of stat `main`. A % point of `pct` is
    worth (base + flat on the page) / 100 points, so solve twice."""
    prob = solver.problem()
    flat = 0.0
    for _ in range(3):
        vals = {main: 1.0, pct: (pct_base + flat) / 100.0}
        idx = prob.solve_indices(vals, {}, "none")
        page = prob.page_from(idx, vals)
        new_flat = page["totals"].get(main, 0.0)
        if abs(new_flat - flat) < 1e-9:
            break
        flat = new_flat
    return page


def summary(e):
    c = e["clear"]
    return {"score": e["score"], "clear_s": c["clear_time"], "hp_left": c["hp_left"],
            "dealt": 100 * e["gank"]["pct"], "lost": 100 * e["gank"]["lost_pct"],
            "ld_healed": c.get("ld_healed", 0.0), "dmg_taken": c.get("dmg_taken", 0.0),
            "tactic": c["tactic"]}


def score_all(base, pages, ref):
    """[(name, page)] -> summaries at the fine step, plus the finer step."""
    jobs = [(dict(base, page=p["totals"], passive=p["passive"]), ref) for _, p in pages]
    KNOBS["dt"] = FINE
    fine = [summary(e) for e in pmap(ev.evaluate, jobs)]
    KNOBS["dt"] = FINER
    finer = [summary(e) for e in pmap(ev.evaluate, jobs)]
    KNOBS["dt"] = FINE
    return fine, finer


def slopes(base, page, ref, stats, steps):
    """Per point of each stat, at the recommended page: change in score,
    clear seconds, Health left, gank dealt / lost (points). Straight-line
    fit through +1, +2, +3 steps and the page itself."""
    jobs, where = [], []
    for k in stats:
        for m in (0, 1, 2, 3):
            t = dict(page["totals"])
            t[k] = t.get(k, 0.0) + m * steps[k]
            jobs.append((dict(base, page=t, passive=page["passive"]), ref))
            where.append((k, m * steps[k]))
    res = [summary(e) for e in pmap(ev.evaluate, jobs)]
    import numpy as np
    out = {}
    for k in stats:
        xs = [x for (kk, x) in where if kk == k]
        rows = [r for (kk, _), r in zip(where, res) if kk == k]
        out[k] = {m: float(np.polyfit(xs, [r[m] for r in rows], 1)[0])
                  for m in ("score", "clear_s", "hp_left", "dealt", "lost")}
    return out


def main():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "order": R["order"]["best"], "route": route}
    KNOBS["dt"] = FINE
    ref = ev.Reference({"page": {}, "passive": None, "items": ["Hunger"],
                        "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": route})
    out = {}

    # ---------------------------------------------------------- the six pages
    print("building pages", flush=True)
    restrict({"Haste", "Haste_pct"}, [])
    pa = max_page("Haste", "Haste_pct", 0.0)
    restrict({"Armor", "Armor_pct"}, [])
    pb = max_page("Armor", "Armor_pct", bk.base_line("armor", 3))
    restrict(HASTE_ARMOR, [])
    pc, _, _, _ = solver.optimise(base, ref, log=lambda m: print(m, flush=True))
    restrict(HASTE_ARMOR, ["warden"])
    _, _, tried_d, _ = solver.optimise(base, ref, log=lambda m: print(m, flush=True))
    with_w = [pe for pe in tried_d.values() if "warden" in (pe[0]["passive"] or ())]
    pd = max(with_w, key=lambda pe: pe[1]["score"])[0]
    restrict(None, None)
    pe_ = {"totals": R["balanced"]["totals"], "passive": tuple(R["balanced"]["passive"]),
           "rows": R["balanced"]["page"]}
    pf = {"totals": R["by_passive_set"]["none"]["totals"], "passive": ()}
    pages = [("a. max Haste", pa), ("b. max Armor", pb), ("c. best Haste + Armor mix", pc),
             ("d. Warden + Haste/Armor", pd), ("e. recommended", pe_), ("f. 4x Draining", pf)]

    def stones_of(p):
        if "placements" not in p:
            return None
        names = []
        for pl in p["placements"]:
            if pl.passive:
                names.append(gamedata.passive_stones()[pl.passive]["name"].replace("Spiritstone of the ", ""))
            else:
                s = next(x for x in gamedata.stones_final()["stones"] if x["id"] == pl.stone_id)
                names.append(s["name"] or pl.stone_id)
        return names

    print("scoring", flush=True)
    fine, finer = score_all(base, pages, ref)
    noise = {m: max(abs(a[m] - b[m]) for a, b in zip(fine, finer))
             for m in ("score", "clear_s", "hp_left", "dealt", "lost")}
    out["pages"] = [{"name": n, "totals": p["totals"], "passive": list(p["passive"] or ()),
                     "stones": stones_of(p), **s} for (n, p), s in zip(pages, fine)]
    out["noise"] = noise

    # ---------------------------------------------------------- per-point values
    print("per-point values", flush=True)
    steps = {"Haste": 3, "Armor": 3, "Power": 3, "Lifedrain_pct": 2, "CDR_pct": 2}
    out["slopes"] = slopes(base, pe_, ref, list(steps), steps)

    # ---------------------------------------------------------- the blue socket
    print("the blue socket", flush=True)
    rows = pe_["rows"]
    sq = next(r for r in rows if r["id"].startswith("power_square"))
    sq_stats = {k: float(v) for k, v in (x.split(" ") for x in sq["stats"].split(", "))}
    cdr_now = 0.4
    rest = dict(pe_["totals"])
    for k, v in sq_stats.items():
        rest[k] = rest.get(k, 0.0) - v
    rest["CDR_pct"] = rest.get("CDR_pct", 0.0) - cdr_now

    def add(t, extra):
        t = dict(t)
        for k, v in extra.items():
            t[k] = t.get(k, 0.0) + v
        return {k: v for k, v in t.items() if abs(v) > 1e-9}
    options = []
    for sp in gamedata.sparks():
        if sp["colour"] == "blue":
            options.append((f"Power square + {sp['name']}", add(rest, {**sq_stats, sp["stat"]: sp["value"]})))
    # every other stone that fits in that one cell
    col, row = sq["box_top_left_col_row"]
    cell = board.cover_mask([(col, row), (col + 1, row), (col + 1, row + 1), (col, row + 1)])
    prob = solver.problem()
    used = {}
    for r in rows:
        if r is not sq:
            used[r["id"]] = used.get(r["id"], 0) + 1
    vals = {k: max(v, 0.0) for k, v in R["balanced"]["stat_values_per_point"].items()}
    seen = set()
    for p in prob.placements:
        if p.passive or p.mask & ~cell or p.mask == 0:
            continue
        if used.get(p.stone_id, 0) + 1 > prob.owned.get(p.stone_id, 0):
            continue
        sparks = ps.fill_sparks([p], vals)[0]
        extra = dict(p.stats)
        for s in sparks:
            extra[s["stat"]] = extra.get(s["stat"], 0.0) + s["value"]
        key = (p.key, tuple(sorted(extra.items())))
        if key in seen:
            continue
        seen.add(key)
        sname = next(x for x in gamedata.stones_final()["stones"] if x["id"] == p.stone_id)["name"] or p.stone_id
        options.append((f"{sname} ({p.key.split(':')[1]}) + " + ", ".join(s["name"] for s in sparks),
                        add(rest, extra)))
    options.append(("cell left empty", {k: v for k, v in rest.items() if abs(v) > 1e-9}))
    jobs = [(dict(base, page=t, passive=pe_["passive"]), ref) for _, t in options]
    res = [summary(e) for e in pmap(ev.evaluate, jobs)]
    out["blue_cell"] = sorted([{"what": n, "totals": t, **r} for (n, t), r in zip(options, res)],
                              key=lambda x: -x["score"])

    # ---------------------------------------------------------- Haste in the kit
    print("haste sweep", flush=True)
    sweep = []
    for h in (0, 5, 10, 20, 40):
        t = add(pe_["totals"], {"Haste": h})
        KNOBS["dt"] = FINE
        e = ev.evaluate(dict(base, page=t, passive=pe_["passive"]), ref)
        c = e["clear"]
        st_ = bk.compute_stats(3, t, __import__("items").profile(base["items"], 0), {})
        fight_s = sum(r["end"] - r["start"] for r in c["log"])
        sweep.append({"haste": h, "clear_s": c["clear_time"], "fight_s": fight_s,
                      "walk_s": c["clear_time"] - fight_s, "casts": c["casts"],
                      "dealt_by": c["dealt_by"], "q_cd": bk.ability_cooldown(bk.Q_CD, st_),
                      "e_cd": bk.ability_cooldown(bk.E_CD, st_),
                      "w_cd": bk.ability_cooldown(bk.cd_value(bk.W_CD, 1), st_),
                      "attack_interval": st_.attack_interval, "score": e["score"]})
    out["haste_sweep"] = sweep
    rec = ev.evaluate(dict(base, page=pe_["totals"], passive=pe_["passive"]), ref)["clear"]
    out["camp_fights"] = [{"camp": r["camp"], "fight_s": r["end"] - r["start"]} for r in rec["log"]]
    hp_by_camp = {}
    for c in sim.side_camps():
        hp = sum(gamedata.jungle()["creatures"][cr["creature_id"]]["health"]["base"] * cr["count"]
                 for cr in c["camp"]["creatures"])
        hp_by_camp[c["place"]] = hp
    out["camp_hp"] = hp_by_camp

    with open(os.path.join(RESULTS, "compare_haste_armor.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=list)
    write(out, R)
    parallel.shutdown()
    print("done", flush=True)


# ------------------------------------------------------------------ report
def write(out, R):
    L = []
    a = L.append
    nz = out["noise"]
    P = out["pages"]
    rec = next(p for p in P if p["name"].startswith("e."))

    def mark(d, m):
        return f"{d:+.1f}" + ("" if abs(d) > nz[m] else " ≈")

    a("# Recommended page vs Haste and Armor pages (Basko, Hunter)")
    a("")
    a("Made by `tools/compare_haste_armor.py`. Every number is the full sim (clear of one side, "
      "then walk to a lane; level 3 and 6 lane ganks as a chase with the lane partner hitting back), "
      f"at the finer time step ({FINE} s). Same start (Hunger + 1 potion), order "
      f"({' > '.join(R['order']['best'])}) and yardstick as `results/basko_hunter.md`.")
    a("")
    a("## The six pages")
    for p in P:
        stones = f" Stones: {', '.join(p['stones'])}." if p.get("stones") else ""
        pas = ", ".join(x.capitalize() for x in p["passive"]) or "no passive"
        a(f"- **{p['name']}**: {txt(p['totals'])}; {pas}.{stones}")
    a("")
    a("## Head-to-head")
    a(f"Noise floor (change at a time step half as long): score {nz['score']:.3f}, clear "
      f"{nz['clear_s']:.1f} s, Health {nz['hp_left']:.0f}, gank dealt {nz['dealt']:.1f} / lost "
      f"{nz['lost']:.1f} points. Differences marked ≈ are inside it.")
    a("")
    a("| Page | Score | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | vs recommended: clear / Health / dealt / lost |")
    a("|---|---|---|---|---|---|---|")
    for p in sorted(P, key=lambda p: -p["score"]):
        if p is rec:
            vs = "—"
        else:
            vs = (f"{mark(p['clear_s'] - rec['clear_s'], 'clear_s')} s / "
                  f"{mark(p['hp_left'] - rec['hp_left'], 'hp_left')} / "
                  f"{mark(p['dealt'] - rec['dealt'], 'dealt')} / {mark(p['lost'] - rec['lost'], 'lost')}")
        sc = f"{p['score']:.3f}" + ("" if p is rec or abs(p["score"] - rec["score"]) > nz["score"] else " ≈")
        a(f"| {p['name']} | {sc} | {p['clear_s']:.0f} | {p['hp_left']:.0f} | {p['dealt']:.0f} | "
          f"{p['lost']:.0f} | {vs} |")
    a("")
    best = max(P, key=lambda p: p["score"])
    worst = min(P, key=lambda p: p["score"])
    a(f"- Best: **{best['name']}** ({best['score']:.3f}); last: {worst['name']} ({worst['score']:.3f}).")
    a("")

    # lifedrain vs armor
    a("## Lifedrain against Armor")
    pf = next(p for p in P if p["name"].startswith("f."))
    pb = next(p for p in P if p["name"].startswith("b."))
    a(f"- 4% Lifedrain (recommended page) gives back **{rec['ld_healed']:.0f} Health** over the clear "
      f"(Health actually gained, not counting overheal). 8% (page f) gives back {pf['ld_healed']:.0f}.")
    a(f"- Damage Basko takes over the clear (after Armor, before shields): recommended "
      f"{rec['dmg_taken']:.0f}; max Armor page (b, Armor {pb['totals'].get('Armor', 0):g}) "
      f"{pb['dmg_taken']:.0f}; so b's Armor saves {rec['dmg_taken'] - pb['dmg_taken']:.0f} against "
      f"the recommended page's Armor {rec['totals'].get('Armor', 0):g}.")
    a(f"- Net: the recommended page ends with {rec['hp_left'] - pb['hp_left']:+.0f} Health against "
      f"page b, and clears {rec['clear_s'] - pb['clear_s']:+.0f} s faster (Lifedrain stones also "
      "carry 3 green sockets each, which take Power sparks; Armor stones do not add damage).")
    a("- Why Lifedrain pays on a jungler: it heals from damage dealt, and the clear is almost all "
      "dealing damage to big Health pools. Armor only cuts creature basic attacks, which are a small "
      "part of a fight's numbers.")
    a("")
    a("### Value of one point, on the recommended page (whole clear, levels 1-5, and the level 3 / 6 ganks)")
    a("| Stat | Score ×1000 | Clear (s) | Health left | Gank dealt (pts) | Gank lost (pts) |")
    a("|---|---|---|---|---|---|")
    for k, v in sorted(out["slopes"].items(), key=lambda kv: -kv[1]["score"]):
        a(f"| {NICE.get(k, k)} | {1000 * v['score']:.2f} | {v['clear_s']:+.2f} | {v['hp_left']:+.1f} | "
          f"{v['dealt']:+.2f} | {v['lost']:+.2f} |")
    a("- What the stones give per stone, so the table compares like with like: Draining = 2% Lifedrain "
      "+ 3 green sockets (Power sparks 0.4 each) + 1 any socket; an Armor stone or spark = about 1-4 Armor; "
      "a Haste spark = 0.4 Haste.")
    a("")

    # blue socket
    a("## The blue socket on the Power square")
    a("The recommended page's Power square has one blue-only socket, so it takes a blue spark. "
      "Every blue spark, and every other stone that fits in that one cell:")
    a("")
    a("| In that cell | Score | Clear (s) | Health left | Gank dealt % | Gank lost % |")
    a("|---|---|---|---|---|---|")
    for o in out["blue_cell"]:
        a(f"| {o['what']} | {o['score']:.3f} | {o['clear_s']:.0f} | {o['hp_left']:.0f} | "
          f"{o['dealt']:.0f} | {o['lost']:.0f} |")
    a("")
    top = out["blue_cell"][0]["score"]
    spread = top - out["blue_cell"][-1]["score"]
    a(f"- The whole spread across every option for that cell is {spread:.3f}, against a noise floor of "
      f"{nz['score']:.3f}. That cell barely matters; the solver picked the Power square + Celerity "
      "because, by the measured per-point values, Power 0.8 + CDR 0.4% was worth a hair more than "
      "the alternatives. It is a tie, not a finding.")
    a("- Blue sparks: Celerity 0.4% CDR, Haste 0.4, Fortune 0.1 vim/5 s, Haste Growth 1% Haste. 0.4% "
      "CDR shortens a 3 s Q by 0.012 s; 0.4 Haste shortens it by about the same "
      "(100 / (100 + 0.6 × 0.4) ≈ 0.24%). Haste Growth multiplies Basko's Haste, which is 0 with no "
      "Haste items, so it does nothing. Vim does nothing in a clear.")
    a("")

    # haste
    a("## Does Haste speed up the clear?")
    a("| Extra Haste | Clear + walk (s) | Fighting (s) | Walking (s) | Q / W / E cooldown at level 3 (s) | Attack every (s) | Casts Q / W / E | Score |")
    a("|---|---|---|---|---|---|---|---|")
    for s in out["haste_sweep"]:
        c = s["casts"]
        a(f"| +{s['haste']} | {s['clear_s']:.0f} | {s['fight_s']:.0f} | {s['walk_s']:.0f} | "
          f"{s['q_cd']:.2f} / {s['w_cd']:.1f} / {s['e_cd']:.1f} | {s['attack_interval']:.2f} | "
          f"{c['Q']} / {c['W']} / {c['E']} | {s['score']:.3f} |")
    s0 = out["haste_sweep"][0]
    db = s0["dealt_by"]
    tot = sum(db.values())
    a("")
    a(f"- Where the damage comes from (recommended page): basic attacks {100 * db.get('basic', 0) / tot:.0f}%, "
      f"abilities {100 * db.get('ability', 0) / tot:.0f}%, items {100 * db.get('item', 0) / tot:.0f}%.")
    a("- Haste works in the sim: each point cuts ability cooldowns by about 0.6% and "
      "speeds basic attacks by 0.6% (Basko's numbers from the shaper file).")
    a("- Why it is weak per point:")
    a("  - Revolt (Q) is only strong when empowered, and it is empowered only within 3 s of another "
      "ability. W (14 s) and E (10 s) set that rhythm, so a faster Q mostly adds weak Q's.")
    a("  - A Haste spark is 0.4 Haste, about 0.24% shorter cooldowns. A Power spark is 0.4 Power, which "
      "adds to every hit, basic attacks included, and those are half the damage.")
    a(f"  - About {s0['walk_s']:.0f} s of the {s0['clear_s']:.0f} s is walking, which Haste does not touch "
      "(0.5 movement per point).")
    big = max(out["camp_fights"], key=lambda r: r["fight_s"])
    a(f"  - The longest fight is {big['camp']} ({big['fight_s']:.0f} s, level 1, "
      f"{out['camp_hp'].get(big['camp'], 0):.0f} creature Health): there, damage per hit matters more "
      "than how often W and E come back.")
    a("")
    path = os.path.join(RESULTS, "compare_haste_armor.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print(path)


if __name__ == "__main__":
    main()
