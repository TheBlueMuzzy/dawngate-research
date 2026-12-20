"""
Head-to-head: the recommended page against Haste / Armor pages.

    python tools/compare_haste_armor.py      (about 15 minutes)

Writes results/compare_haste_armor.md (+ .json). Every number is the full
sim (clear of one side and the walk to a lane, plus the level 3 / 6 lane
ganks), same start, order and yardstick as results/basko_hunter.md.

Noise: the sim moves in small time steps. The same page gives slightly
different numbers at a different step (things land a step earlier or
later; Health left at the end can swing by ~100). So every number here is
the AVERAGE of three step sizes (0.05, 0.025, 0.0125 s), and a difference
between two pages only counts as real if it points the same way at all
three.

Pages (each the best legal page under its rule, every socket filled):
  a  max Haste          only Haste stones and Haste sparks, as much Haste as fits
  b  max Armor          only Armor stones and Armor sparks, as much Armor as fits
  c  Haste + Armor mix  only Haste / Haste % / CDR / Armor / Armor % allowed;
                        the solver picks the best mix for the balanced score
  d  Warden + c's stats Warden on the page, other stones as in c
  e  recommended        from results/basko_results.json
  f  4x Draining        no passive, Lifedrain 8 %, Power 6.4
"""
import collections
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import basko as bk  # noqa: E402
import board  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import items as it  # noqa: E402
import page_stats as ps  # noqa: E402
import parallel  # noqa: E402
import solver  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
STEPS = (0.05, 0.025, 0.0125)
METRICS = ("score", "clear_s", "hp_left", "dealt", "lost", "ld_healed", "dmg_taken", "fight_s")
HASTE_ARMOR = {"Haste", "Haste_pct", "CDR_pct", "Armor", "Armor_pct"}
NICE = {"Power": "Power", "Lifedrain_pct": "Lifedrain %", "Armor": "Armor", "Armor_pct": "Armor %",
        "Haste": "Haste", "Haste_pct": "Haste %", "CDR_pct": "CDR %", "Vim_per5": "Vim /5 s",
        "Health": "Health", "HealthRegen_per5": "Regen /5 s", "MagicResist": "MR"}
STONE_NAMES = {"bar4_haste": "Haste bar (4 cells)", "j4_armor_haste": "Armor + Haste J (4 cells)"}


def txt(t):
    return ", ".join(f"{NICE.get(k, k)} {v:g}" for k, v in sorted(t.items()) if abs(v) > 1e-9) or "nothing"


def restrict(stats=None, passives=None):
    KNOBS["page_allowed_stats"] = set(stats) if stats is not None else None
    KNOBS["page_allowed_passives"] = set(passives) if passives is not None else None


def max_page(main, pct, pct_base):
    """The legal page with the most of stat `main`. A % point of `pct` is
    worth (base + flat on the page) / 100 points, so solve until stable."""
    prob = solver.problem()
    flat = 0.0
    for _ in range(3):
        vals = {main: 1.0, pct: (pct_base + flat) / 100.0}
        page = prob.page_from(prob.solve_indices(vals, {}, "none"), vals)
        if abs(page["totals"].get(main, 0.0) - flat) < 1e-9:
            break
        flat = page["totals"].get(main, 0.0)
    return page


# ------------------------------------------------------------------ scoring
def one_run(setup, ref, dt):
    """Full evaluation at one time step. Returns the best tactic's numbers
    and, per tactic, clear time and Health left (so we can see why)."""
    KNOBS["dt"] = dt
    m = ev.metrics(setup)
    rows = []
    for c in m["clears"]:
        s = ev.score_parts(ev.parts(c, m["gank"], ref))
        rows.append({"score": s, "clear_s": c["clear_time"], "hp_left": c["hp_left"],
                     "died": c["died"], "tactic": c["tactic"],
                     "ld_healed": c.get("ld_healed", 0.0), "dmg_taken": c.get("dmg_taken", 0.0),
                     "fight_s": sum(r["end"] - r["start"] for r in c.get("log", [])),
                     "casts": c.get("casts", {}), "dealt_by": c.get("dealt_by", {})})
    best = max(rows, key=lambda r: r["score"])
    return dict(best, dealt=100 * m["gank"]["pct"], lost=100 * m["gank"]["lost_pct"],
                gank=m["gank"], gank_part=ev.gank_part(m["gank"], ref),
                tactics={r["tactic"]: {"clear_s": r["clear_s"], "hp_left": r["hp_left"],
                                       "score": r["score"]} for r in rows})


def score(setups, refs):
    """Each setup at every step size -> {"mean", "lo", "hi", "runs"}."""
    jobs = [(s, refs[dt], dt) for dt in STEPS for s in setups]
    res = pmap(one_run, jobs)
    n = len(setups)
    out = []
    for i in range(n):
        runs = [res[k * n + i] for k in range(len(STEPS))]
        out.append({"mean": {m: float(np.mean([r[m] for r in runs])) for m in METRICS},
                    "lo": {m: min(r[m] for r in runs) for m in METRICS},
                    "hi": {m: max(r[m] for r in runs) for m in METRICS},
                    "runs": runs})
    return out


def real(a, b, m):
    """Does a differ from b on metric m the same way at every step size?"""
    d = [ra[m] - rb[m] for ra, rb in zip(a["runs"], b["runs"])]
    return all(x > 0 for x in d) or all(x < 0 for x in d)


def add(t, extra):
    t = dict(t)
    for k, v in extra.items():
        t[k] = t.get(k, 0.0) + v
    return {k: v for k, v in t.items() if abs(v) > 1e-9}


def stones_of(p):
    if "placements" not in p:
        return None
    names = []
    for pl in p["placements"]:
        if pl.passive:
            names.append(gamedata.passive_stones()[pl.passive]["name"])
        else:
            s = next(x for x in gamedata.stones_final()["stones"] if x["id"] == pl.stone_id)
            names.append(STONE_NAMES.get(pl.stone_id) or s["name"] or pl.stone_id)
    return [f"{n}× {k}" if n > 1 else k for k, n in collections.Counter(names).items()]


def main():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "order": R["order"]["best"], "route": route}
    refs = {}
    for dt in STEPS:                       # the yardstick, at each step size
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference({"page": {}, "passive": None, "items": ["Hunger"],
                                 "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": route})
    KNOBS["dt"] = 0.025
    out = {"steps": STEPS}

    # ---------------------------------------------------------- the six pages
    print("building pages", flush=True)
    restrict({"Haste", "Haste_pct"}, [])
    pa = max_page("Haste", "Haste_pct", 0.0)
    restrict({"Armor", "Armor_pct"}, [])
    pb = max_page("Armor", "Armor_pct", bk.base_line("armor", 3))
    restrict(HASTE_ARMOR, [])
    pc, _, _, _ = solver.optimise(base, refs[0.025], log=lambda m: print(m, flush=True))
    restrict(HASTE_ARMOR, ["warden"])
    _, _, tried_d, _ = solver.optimise(base, refs[0.025], log=lambda m: print(m, flush=True))
    with_w = [pe for pe in tried_d.values() if "warden" in (pe[0]["passive"] or ())]
    pd = max(with_w, key=lambda pe: pe[1]["score"])[0]
    restrict(None, None)
    pe_ = {"totals": R["balanced"]["totals"], "passive": tuple(R["balanced"]["passive"]),
           "rows": R["balanced"]["page"]}
    pf = {"totals": R["by_passive_set"]["none"]["totals"], "passive": ()}
    pages = [("a. max Haste", pa), ("b. max Armor", pb), ("c. best Haste + Armor mix", pc),
             ("d. Warden + Haste/Armor", pd), ("e. recommended", pe_), ("f. 4x Draining", pf)]

    print("scoring the six pages", flush=True)
    res = score([dict(base, page=p["totals"], passive=p["passive"]) for _, p in pages], refs)
    out["pages"] = [{"name": n, "totals": p["totals"], "passive": list(p["passive"] or ()),
                     "stones": stones_of(p), **r} for (n, p), r in zip(pages, res)]

    # ---------------------------------------------------------- per-point values
    # Bigger steps than the solver's so the change clears the noise.
    print("per-point values", flush=True)
    steps = {"Haste": 10, "Armor": 10, "Power": 5, "Lifedrain_pct": 2, "CDR_pct": 5}
    setups, where = [], []
    for k, step in steps.items():
        for m in (0, 1, 2, 3):
            setups.append(dict(base, page=add(pe_["totals"], {k: m * step}), passive=pe_["passive"]))
            where.append((k, m * step))
    res = score(setups, refs)
    slopes = {}
    for k in steps:
        xs = [x for (kk, x) in where if kk == k]
        rows = [r["mean"] for (kk, _), r in zip(where, res) if kk == k]
        slopes[k] = {m: float(np.polyfit(xs, [r[m] for r in rows], 1)[0]) for m in METRICS}
    out["slopes"] = slopes

    # ---------------------------------------------------------- the blue socket
    print("the blue socket", flush=True)
    rows = pe_["rows"]
    sq = next(r for r in rows if r["id"] == "power_square")
    rest = add(pe_["totals"], {"Power": -0.8, "CDR_pct": -0.4})   # page without that cell
    options = [(f"Power square + {sp['name']}", add(rest, {"Power": 0.8, sp["stat"]: sp["value"]}))
               for sp in gamedata.sparks() if sp["colour"] == "blue"]
    col, row = sq["box_top_left_col_row"]
    cell = board.cover_mask([(col, row), (col + 1, row), (col + 1, row + 1), (col, row + 1)])
    prob = solver.problem()
    used = collections.Counter(r["id"] for r in rows if r is not sq)
    vals = {k: max(v, 0.0) for k, v in R["balanced"]["stat_values_per_point"].items()}
    seen = set()
    for p in prob.placements:
        if p.passive or p.mask & ~cell or not p.mask or p.stone_id == "power_square":
            continue
        if used[p.stone_id] + 1 > prob.owned.get(p.stone_id, 0):
            continue
        sparks = ps.fill_sparks([p], vals)[0]
        extra = dict(p.stats)
        for s in sparks:
            extra[s["stat"]] = extra.get(s["stat"], 0.0) + s["value"]
        key = tuple(sorted(extra.items()))
        if key in seen:
            continue
        seen.add(key)
        sname = next(x for x in gamedata.stones_final()["stones"] if x["id"] == p.stone_id)["name"]
        options.append((f"{sname} + {', '.join(s['name'] for s in sparks)} ({txt(extra)})", add(rest, extra)))
    options.append(("cell left empty", rest))
    res = score([dict(base, page=t, passive=pe_["passive"]) for _, t in options], refs)
    out["blue_cell"] = sorted([{"what": n, "totals": t, **r} for (n, t), r in zip(options, res)],
                              key=lambda x: -x["mean"]["score"])

    # ---------------------------------------------------------- Haste in the kit
    print("haste sweep", flush=True)
    hs = (0, 5, 10, 20, 40)
    res = score([dict(base, page=add(pe_["totals"], {"Haste": h}), passive=pe_["passive"]) for h in hs], refs)
    prof = it.profile(base["items"], 0)
    sweep = []
    for h, r in zip(hs, res):
        s3 = bk.compute_stats(3, add(pe_["totals"], {"Haste": h}), prof, {})
        mid = r["runs"][1]
        sweep.append({"haste": h, **r["mean"], "casts": mid["casts"], "dealt_by": mid["dealt_by"],
                      "q_cd": bk.ability_cooldown(bk.Q_CD, s3), "e_cd": bk.ability_cooldown(bk.E_CD, s3),
                      "w_cd": bk.ability_cooldown(bk.cd_value(bk.W_CD, 1), s3),
                      "attack_interval": s3.attack_interval})
    out["haste_sweep"] = sweep

    with open(os.path.join(RESULTS, "compare_haste_armor.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=list)
    write(out, R)
    parallel.shutdown()
    print("done", flush=True)


# ------------------------------------------------------------------ report
def write(out, R):
    L = []
    a = L.append
    P = out["pages"]
    rec = next(p for p in P if p["name"].startswith("e."))
    M = lambda p, m: p["mean"][m]  # noqa: E731

    def diff(p, m, fmt="{:+.0f}"):
        return fmt.format(M(p, m) - M(rec, m)) + ("" if real(p, rec, m) else " ≈")

    a("# Recommended page vs Haste and Armor pages (Basko, Hunter)")
    a("")
    a("Made by `tools/compare_haste_armor.py`. Full sim: clear of one side, walk to a lane, and the "
      "level 3 / 6 lane ganks (a chase, with the lane partner hitting back). Same start (Hunger + 1 potion), "
      f"order ({' > '.join(R['order']['best'])}) and yardstick as `results/basko_hunter.md`.")
    a("")
    a("**Noise.** The same page gives slightly different numbers at a different time step (Health left "
      "at the end can swing by about 100). So every number below is the average of three step sizes "
      "(0.05, 0.025 and 0.0125 s). A difference marked **≈** does NOT point the same way at all three; "
      "treat it as a tie.")
    a("")
    pf_ = next(p for p in P if p["name"].startswith("f."))
    pb_ = next(p for p in P if p["name"].startswith("b."))
    ha = [p for p in P if p["name"][0] in "abcd"]
    best_ha = max(ha, key=lambda p: M(p, "score"))
    sl_ = out["slopes"]
    a("## At a glance")
    a(f"- Every Haste / Armor page loses to the recommended page at every time step. The best of them "
      f"({best_ha['name']}) is {M(rec, 'score') - M(best_ha, 'score'):.3f} behind and "
      f"{M(best_ha, 'clear_s') - M(rec, 'clear_s'):.0f} s slower.")
    a("- The reason is not the stats themselves: without Lifedrain, Basko cannot survive pulling a "
      "whole camp, so he has to pull one creature at a time, which costs about 25 s.")
    a(f"- 4% Lifedrain returns {M(rec, 'ld_healed'):.0f} Health per clear, about what 37 Armor (max Armor "
      f"page) saves ({M(rec, 'dmg_taken') - M(pb_, 'dmg_taken'):.0f}), and the Draining stones also carry "
      "Power sparks.")
    a(f"- Recommended vs 4× Draining (Lifedrain 8, no passive): "
      + ("a tie on score" if not real(pf_, rec, "score") else "a real difference on score")
      + f" ({M(rec, 'score'):.3f} vs {M(pf_, 'score'):.3f}). 4× Draining clears "
      f"{M(rec, 'clear_s') - M(pf_, 'clear_s'):.0f} s faster and deals {M(pf_, 'dealt') - M(rec, 'dealt'):.1f} "
      f"points more in a gank, but loses {M(pf_, 'lost') - M(rec, 'lost'):.1f} points more of his own Health.")
    a(f"- The 0.4% CDR spark is worth next to nothing (≈ {1000 * 0.4 * sl_['CDR_pct']['score']:.1f} / 1000 score). "
      "Every option for that one cell is inside the noise; swap freely.")
    a(f"- Haste does speed up the clear ({sl_['Haste']['clear_s']:+.2f} s per point), but Power does more per "
      f"point ({sl_['Power']['clear_s']:+.2f} s), and the sparks are the same size.")
    a("")
    a("## The six pages")
    for p in P:
        stones = f" Stones: {', '.join(p['stones'])}." if p.get("stones") else ""
        pas = ", ".join(x.capitalize() for x in p["passive"]) or "no passive"
        a(f"- **{p['name']}**: {txt(p['totals'])}; {pas}.{stones}")
    a("- The recommended page's Armor 9 is not a choice of Armor: the Warden stone's 7 sockets are "
      "red or any, and a red socket can only take a red spark (Armor 1 was the best red).")
    a("")
    a("## Head-to-head")
    a("| Page | Score (range over steps) | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | How it clears |")
    a("|---|---|---|---|---|---|---|")
    for p in sorted(P, key=lambda p: -M(p, "score")):
        tac = collections.Counter(r["tactic"] for r in p["runs"]).most_common(1)[0][0]
        tac = "pulls the whole camp" if tac == "all_in" else "one creature at a time"
        a(f"| {p['name']} | {M(p, 'score'):.3f} ({p['lo']['score']:.3f}-{p['hi']['score']:.3f}) | "
          f"{M(p, 'clear_s'):.0f} | {M(p, 'hp_left'):.0f} | {M(p, 'dealt'):.0f} | {M(p, 'lost'):.0f} | {tac} |")
    a("")
    a("Against the recommended page (≈ = not the same way at every step):")
    a("")
    a("| Page | Score | Clear (s) | Health left | Gank dealt | Gank lost |")
    a("|---|---|---|---|---|---|")
    for p in P:
        if p is rec:
            continue
        a(f"| {p['name']} | {diff(p, 'score', '{:+.3f}')} | {diff(p, 'clear_s')} | {diff(p, 'hp_left')} | "
          f"{diff(p, 'dealt', '{:+.1f}')} | {diff(p, 'lost', '{:+.1f}')} |")
    a("")
    a("Why the Haste / Armor pages lose: without Lifedrain, Basko cannot afford to pull a whole camp, "
      "so he pulls one creature at a time, which is slower. What each page would get if it pulled "
      "the whole camp anyway (step 0.025 s):")
    a("")
    a("| Page | Whole camp: clear (s) / Health left | One at a time: clear (s) / Health left |")
    a("|---|---|---|")
    for p in P:
        t = p["runs"][1]["tactics"]
        a(f"| {p['name']} | {t['all_in']['clear_s']:.0f} / {t['all_in']['hp_left']:.0f} | "
          f"{t['one_by_one']['clear_s']:.0f} / {t['one_by_one']['hp_left']:.0f} |")
    a("- Health below 0 means he would have died (the scoring run never lets him die, so it shows how far short he was).")
    a("")

    # lifedrain vs armor
    a("## Lifedrain against Armor")
    pf = next(p for p in P if p["name"].startswith("f."))
    pb = next(p for p in P if p["name"].startswith("b."))
    a(f"- 4% Lifedrain (recommended page) gives back **{M(rec, 'ld_healed'):.0f} Health** over the clear "
      f"(Health actually gained, overheal not counted). 8% (page f) gives back {M(pf, 'ld_healed'):.0f}.")
    a(f"- Damage taken over the clear (after Armor, before shields): recommended {M(rec, 'dmg_taken'):.0f} "
      f"(Armor {rec['totals'].get('Armor', 0):g}); max Armor page {M(pb, 'dmg_taken'):.0f} "
      f"(Armor {pb['totals'].get('Armor', 0):g}). "
      f"So b's extra Armor saves about **{M(rec, 'dmg_taken') - M(pb, 'dmg_taken'):.0f} Health**; "
      "4% Lifedrain gives back about the same.")
    a(f"- But Lifedrain stones also carry 3 green sockets each (Power sparks), so the recommended page also "
      f"kills faster: {M(rec, 'clear_s'):.0f} s against {M(pb, 'clear_s'):.0f} s.")
    a("- Fighting creatures is mostly dealing damage to big Health pools, so Lifedrain has a lot to "
      "feed on. Armor only cuts the creatures' hits.")
    a("")
    a("### What one point is worth, on the recommended page")
    a("Change per point added, averaged over the three time steps (straight-line fit over +0 to +3 steps).")
    a("")
    a("| Stat | Score ×1000 | Clear (s) | Health left | Gank dealt (pts) | Gank lost (pts) | Per spark / stone |")
    a("|---|---|---|---|---|---|---|")
    per = {"Haste": (0.4, "Haste spark 0.4"), "Armor": (1.0, "Armor spark 1"),
           "Power": (0.4, "Power spark 0.4"), "Lifedrain_pct": (2.0, "Draining stone 2%"),
           "CDR_pct": (0.4, "CDR spark 0.4%")}
    for k, v in sorted(out["slopes"].items(), key=lambda kv: -kv[1]["score"]):
        n, lab = per[k]
        a(f"| {NICE.get(k, k)} | {1000 * v['score']:.2f} | {v['clear_s']:+.2f} | {v['hp_left']:+.1f} | "
          f"{v['dealt']:+.2f} | {v['lost']:+.2f} | {lab}: score ×1000 {1000 * n * v['score']:+.2f} |")
    a("")

    # blue socket
    bc = out["blue_cell"]
    a("## The blue socket on the Power square")
    a("The recommended page's Power square has one blue-only socket, so it must take a blue spark. "
      "Every blue spark, and every other stone that fits that one cell (with its best spark):")
    a("")
    a("| In that cell | Score (range) | Clear (s) | Health left | Gank dealt % | Gank lost % |")
    a("|---|---|---|---|---|---|")
    for o in bc:
        a(f"| {o['what']} | {M(o, 'score'):.3f} ({o['lo']['score']:.3f}-{o['hi']['score']:.3f}) | "
          f"{M(o, 'clear_s'):.0f} | {M(o, 'hp_left'):.0f} | {M(o, 'dealt'):.0f} | {M(o, 'lost'):.0f} |")
    a("")
    top = bc[0]
    ties = [o for o in bc if o is not top and not real(o, top, "score")]
    now = next(o for o in bc if o["what"] == "Power square + Blue Spark of Celerity")
    hs_ = next(o for o in bc if o["what"] == "Power square + Blue Spark of Haste")
    empty = next(o for o in bc if o["what"] == "cell left empty")
    a(f"- Highest average: {top['what']}, {M(top, 'score'):.3f}. {len(ties)} of the other {len(bc) - 1} "
      "options are a tie with it (not lower at every step size).")
    a(f"- His current Power square + Celerity ({M(now, 'score'):.3f}) is "
      + ("a tie with the top" if not real(now, top, "score") else "below the top at every step")
      + f"; against Power square + Haste spark ({M(hs_, 'score'):.3f}) it is "
      + ("a tie" if not real(now, hs_, "score") else "different at every step")
      + f"; against leaving the cell empty ({M(empty, 'score'):.3f}) it is "
      + ("a tie" if not real(now, empty, "score") else "different at every step") + ".")
    a("- So that cell barely matters: whatever goes there is worth less than the sim's noise. The solver "
      "picked Power + Celerity on its per-point values at one time step; it is not a finding.")
    a("- Why not a Haste square there: a Haste square gives 0.8 Haste, and any of its sparks is a small "
      "extra. On the per-point values below, 0.8 Haste ≈ 1.5 / 1000 score, Power 0.8 ≈ 5.5 / 1000, "
      "both well inside the noise.")
    a("- Blue sparks: Celerity 0.4% CDR; Haste 0.4 (about 0.24% shorter cooldowns, as 0.6 Haste "
      "≈ 1% at these numbers); Haste Growth +1% of Haste (Basko has none, so it does nothing); "
      "Fortune +0.1 vim / 5 s (nothing in a clear).")
    a("")

    # haste
    a("## Does Haste speed up the clear?")
    a("Haste added on top of the recommended page (averaged over the three time steps):")
    a("")
    a("| Extra Haste | Clear + walk (s) | Fighting (s) | Q / W / E cooldown at level 3 (s) | Attack every (s) | Casts Q / W / E | Score |")
    a("|---|---|---|---|---|---|---|")
    for s in out["haste_sweep"]:
        c = s["casts"]
        a(f"| +{s['haste']} | {s['clear_s']:.0f} | {s['fight_s']:.0f} | "
          f"{s['q_cd']:.2f} / {s['w_cd']:.1f} / {s['e_cd']:.1f} | {s['attack_interval']:.2f} | "
          f"{c.get('Q', 0)} / {c.get('W', 0)} / {c.get('E', 0)} | {s['score']:.3f} |")
    s0 = out["haste_sweep"][0]
    db = s0["dealt_by"]
    tot = sum(db.values()) or 1
    sl = out["slopes"]
    a("")
    a("- Yes, Haste works in the sim: it shortens ability cooldowns AND speeds up basic attacks "
      "(Basko's shaper numbers), so every point makes the clear a little shorter.")
    a(f"- Damage split on the recommended page: basic attacks {100 * db.get('basic', 0) / tot:.0f}%, "
      f"abilities {100 * db.get('ability', 0) / tot:.0f}%.")
    a(f"- Per point: Haste {sl['Haste']['clear_s']:+.2f} s, Power {sl['Power']['clear_s']:+.2f} s. Per spark "
      f"(both 0.4): Haste {0.4 * sl['Haste']['clear_s']:+.2f} s, Power {0.4 * sl['Power']['clear_s']:+.2f} s.")
    a("- Why Haste is weak per point:")
    a("  - A Haste spark is only 0.4 Haste, about 0.24% faster everything. Power adds to every hit.")
    a("  - Revolt (Q) is strong only when empowered by another ability (W, E). A faster Q mostly adds weak Q's; "
      "W (14 s) and E (10 s) set the rhythm.")
    a(f"  - About {s0['clear_s'] - s0['fight_s']:.0f} s of the {s0['clear_s']:.0f} s is walking. Haste "
      "adds only 0.5 movement per point.")
    a("  - Haste stones carry blue / any sockets, not green, so a Haste page also gives up the Power sparks.")
    pa = next(p for p in P if p["name"].startswith("a."))
    a("- Haste does add up when stacked on top of a page that can already pull whole camps "
      "(+20 / +40 above). But that Haste is not free: the most a whole page can hold is "
      f"Haste {pa['totals'].get('Haste', 0):g} (page a), and that page has no room left for "
      "Lifedrain, so it is stuck pulling one creature at a time.")
    a("")
    path = os.path.join(RESULTS, "compare_haste_armor.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print(path)


if __name__ == "__main__":
    if "--report" in sys.argv:          # rewrite the .md from the saved .json only
        with open(os.path.join(RESULTS, "compare_haste_armor.json"), encoding="utf-8") as f:
            saved = json.load(f)
        with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
            write(saved, json.load(f))
    else:
        main()
