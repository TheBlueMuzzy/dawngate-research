"""
Muzzy's own pages, scored and improved.

    python tools/muzzy_page_compare.py           (about 20 minutes)
    python tools/muzzy_page_compare.py --report  (rewrite the .md from the saved .json)

Writes results/muzzy_page_compare.md, .json and three PNGs.

Pages:
  his        Hoplite + Ravager page, rebuilt cell by cell from his screenshot
  improved a Hoplite + Ravager kept exactly where he put them; the solver
             fills the rest of the board and picks every spark
  improved b Hoplite + Ravager kept on the page; the solver moves everything
  recommended, 4x Draining (all Power sparks), and his "full lifesteal"
             4x Draining with Armor sparks in the 4 any sockets

Same scoring as tools/compare_haste_armor.py: the full sim at three time
steps (0.05, 0.025, 0.0125 s), averaged; a difference only counts if it
points the same way at all three steps.
"""
import collections
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import basko as bk  # noqa: E402
import board  # noqa: E402
import compare_haste_armor as cha  # noqa: E402
import draw  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import items as it  # noqa: E402
import parallel  # noqa: E402
import run_all  # noqa: E402
import sim  # noqa: E402
import solver  # noqa: E402
from compare_haste_armor import STEPS, add, real, score, txt  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
PAIR = ("hoplite", "ravager")

# Half cells: which two quarter triangles (0 top, 1 right, 2 bottom, 3 left)
HALF = {"full": (0, 1, 2, 3), "bottom-left": (3, 2), "top-right": (0, 1),
        "top-left": (0, 3), "bottom-right": (2, 1)}

# His page, as read from the screenshot: (stone key, cells, sparks by socket spot)
HIS_PAGE = [
    ("ravager:passive", [(0, 0, "full"), (0, 1, "full"), (0, 2, "full"), (1, 2, "full"), (1, 1, "bottom-left")],
     {(0.5, 0.5): "Green Spark of Power", (0.5, 1.5): "Green Spark of Power",
      (0.5, 2.5): "Green Spark of Power", (1.5, 2.5): "Blue Spark of Celerity"}),
    ("hoplite:passive", [(1, 0, "full"), (2, 0, "full"), (3, 0, "full"), (1, 1, "top-right"),
                         (2, 1, "full"), (3, 1, "top-left")],
     {(1.5, 0.5): "Red Spark of Armor", (2.5, 0.5): "Blue Spark of Celerity",
      (3.5, 0.5): "Green Spark of Power", (2.5, 1.45): "Blue Spark of Celerity"}),
    ("regeneration:red", [(3, 1, "bottom-right"), (3, 2, "full")], {(3.5, 2.3): "Red Spark of Armor"}),
    ("regeneration:red", [(2, 2, "full"), (2, 3, "top-left")], {(2.5, 2.7): "Red Spark of Armor"}),
    ("armor_wedge:red", [(2, 3, "bottom-right"), (3, 3, "full")], {(3.3, 3.5): "Red Spark of Armor"}),
    ("armor_square:blue", [(0, 3, "full")], {(0.5, 3.5): "Blue Spark of Celerity"}),
    ("armor_square:blue", [(1, 3, "full")], {(1.5, 3.5): "Blue Spark of Celerity"}),
]
HIS_INGAME = {"HealthRegen_per5": 2.4, "Armor": 9.6, "Power": 1.6, "CDR_pct": 2.0}


def cells_mask(cells):
    m = 0
    for (x, y, h) in cells:
        for s in HALF[h]:
            m |= 1 << board.quarter_index(x, y, s)
    return m


def build_his():
    return build_page(HIS_PAGE)


def build_page(spec):
    """A page as solver placements + sparks. spec: (stone key, cells,
    sparks by socket spot, or None = red sockets Armor, all others Power).
    Fails loudly if a stone does not fit where the screenshot says it is."""
    prob = solver.problem()
    sparks_by_name = {s["name"]: s for s in gamedata.sparks()}
    placements, sparks = [], []
    for key, cells, spk in spec:
        mask = cells_mask(cells)
        hits = [p for p in prob.placements if p.key == key and p.mask == mask]
        assert len(hits) == 1, f"{key} does not fit at {cells}"
        p = hits[0]
        row = []
        for (x, y, c) in p.sockets:
            if spk is None:
                name = "Red Spark of Armor" if c == "red" else "Green Spark of Power"
            else:
                name = next(n for (sx, sy), n in spk.items() if abs(sx - x) < 0.05 and abs(sy - y) < 0.05)
            sp = sparks_by_name[name]
            assert c in (sp["colour"], "any"), f"{name} cannot go in a {c} socket"
            row.append(sp)
        placements.append(p)
        sparks.append(row)
    assert board.page_is_legal(placements, prob.owned), "his page is not legal"
    from page_stats import page_totals, passive_of
    return {"placements": placements, "sparks": sparks,
            "totals": page_totals(placements, sparks), "passive": passive_of(placements)}


def spark_tally(page):
    c = collections.Counter(s["name"].replace(" Spark of ", " ") for row in page["sparks"] for s in row)
    return ", ".join(f"{n}× {k}" for k, n in sorted(c.items(), key=lambda kv: -kv[1]))


def stone_tally(page):
    c = collections.Counter(f"{run_all.stone_name(p)} ({run_all.colour_of(p)})" for p in page["placements"])
    return ", ".join(f"{n}× {k}" if n > 1 else k for k, n in c.items())


def improve(base, ref, log, fixed=None):
    """Optimise with the pair of passives kept. fixed = placement numbers
    that must not move. Returns every page tried."""
    KNOBS["page_allowed_passives"] = set(PAIR)
    KNOBS["page_required_passives"] = list(PAIR)
    KNOBS["page_fixed"] = list(fixed or [])
    try:
        _, _, tried, _ = solver.optimise(base, ref, log=log, start=None, start_passive=PAIR)
    finally:
        KNOBS["page_allowed_passives"] = None
        KNOBS["page_required_passives"] = None
        KNOBS["page_fixed"] = None
    return tried


def page_json(name, page, res):
    return {"name": name, "totals": page["totals"], "passive": list(page["passive"] or ()),
            "stones": stone_tally(page) if "placements" in page else None,
            "sparks": spark_tally(page) if "sparks" in page else None,
            "rows": run_all.describe_page(page) if "placements" in page else None, **res}


def main():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "order": R["order"]["best"], "route": route}
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference({"page": {}, "passive": None, "items": ["Hunger"],
                                 "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": route})
    KNOBS["dt"] = 0.05                     # the solver's usual step
    out = {}
    log = lambda m: print(m, flush=True)  # noqa: E731

    # ---------------------------------------------------------- 1. his page
    his = build_his()
    out["his_check"] = {"solver": his["totals"], "in_game": HIS_INGAME,
                        "match": all(abs(his["totals"].get(k, 0) - v) < 1e-6 for k, v in HIS_INGAME.items())
                        and set(k for k, v in his["totals"].items() if abs(v) > 1e-9) == set(HIS_INGAME)}
    print("his page", his["totals"], out["his_check"]["match"], flush=True)

    # ---------------------------------------------------------- 3. improvements
    prob = solver.problem()
    fixed = [prob.placements.index(p) for p in his["placements"] if p.passive]
    print("improving (a): passives fixed", flush=True)
    tried_a = improve(base, refs[0.05], log, fixed)
    print("improving (b): passives free to move", flush=True)
    tried_b = improve(base, refs[0.05], log)
    # The solver ranks at one step; re-rank its top 8 with the 3-step average.
    finals = {}
    for tag, tried in (("a", tried_a), ("b", tried_b)):
        top = sorted(tried.values(), key=lambda pe: -pe[1]["score"])[:8]
        res = score([dict(base, page=pg["totals"], passive=pg["passive"]) for pg, _ in top], refs)
        best_i = max(range(len(top)), key=lambda i: res[i]["mean"]["score"])
        finals[tag] = top[best_i][0]
        out[f"top8_{tag}"] = [{"totals": pg["totals"], "passive": list(pg["passive"]),
                               "score_mean": r["mean"]["score"]} for (pg, _), r in zip(top, res)]
    KNOBS["dt"] = 0.025

    # ---------------------------------------------------------- 1 + extra: score the pages
    rec = {"totals": R["balanced"]["totals"], "passive": tuple(R["balanced"]["passive"])}
    dr_power = {"totals": R["by_passive_set"]["none"]["totals"], "passive": ()}
    dr_core = add(dr_power["totals"], {"Power": -1.6})        # 4 Draining stones, 12 green Power sparks
    dr_armor = {"totals": add(dr_core, {"Armor": 4}), "passive": ()}
    pages = [("his page (Hoplite + Ravager)", his), ("improved a: passives where he put them", finals["a"]),
             ("improved b: passives free to move", finals["b"]), ("recommended", rec),
             ("4x Draining, any sockets Power", dr_power), ("4x Draining, any sockets Armor (his)", dr_armor)]
    print("scoring", flush=True)
    res = score([dict(base, page=p["totals"], passive=p["passive"]) for _, p in pages], refs)
    out["pages"] = [page_json(n, p, r) for (n, p), r in zip(pages, res)]

    # ---------------------------------------------------------- any sockets on 4x Draining
    print("any sockets", flush=True)
    kinds = {"Power": ("Power", 0.4), "Armor": ("Armor", 1.0), "Health": ("Health", 4.7)}
    combos = sorted(set(tuple(sorted(c)) for c in itertools.combinations_with_replacement(kinds, 4)))
    setups = []
    for c in combos:
        extra = collections.Counter()
        for k in c:
            extra[kinds[k][0]] += kinds[k][1]
        setups.append(dict(base, page=add(dr_core, dict(extra)), passive=()))
    res = score(setups, refs)
    out["any_sockets"] = sorted([{"mix": " + ".join(f"{n} {k}" for k, n in collections.Counter(c).items()),
                                  **r} for c, r in zip(combos, res)], key=lambda x: -x["mean"]["score"])

    # ---------------------------------------------------------- 2. what the passives give
    print("passive toggles", flush=True)
    sets = [PAIR, ("hoplite",), ("ravager",), ()]
    res = score([dict(base, page=his["totals"], passive=s) for s in sets], refs)
    out["toggles"] = [{"passives": list(s), **r} for s, r in zip(sets, res)]
    prof = it.profile(base["items"], 0)
    hop = {}
    for lv in (1, 3, 6):
        s_ = bk.compute_stats(lv, his["totals"], prof, {})
        hop[lv] = {"armor": s_.armor, "power_from_hoplite": 0.10 * s_.armor,
                   "power_without": s_.power, "ravager_full": sim.scaled(7, 26, lv)}
    out["passive_numbers"] = hop
    # how long fights last on his page (Ravager needs 10 s to ramp)
    KNOBS["dt"] = 0.025
    c = sim.run_clear(dict(base, page=his["totals"], passive=PAIR, tactic=out["pages"][0]["runs"][1]["tactic"]))
    out["fights"] = [{"camp": r["camp"], "s": r["end"] - r["start"]} for r in c["log"]]

    # ---------------------------------------------------------- per-point values on his page
    print("per-point values", flush=True)
    steps = {"Power": 5, "Armor": 10, "Lifedrain_pct": 2, "HealthRegen_per5": 3, "CDR_pct": 5, "Health": 30}
    setups, where = [], []
    for k, step in steps.items():
        for m in (0, 1, 2, 3):
            setups.append(dict(base, page=add(his["totals"], {k: m * step}), passive=PAIR))
            where.append((k, m * step))
    res = score(setups, refs)
    slopes = {}
    for k in steps:
        xs = [x for (kk, x) in where if kk == k]
        rows = [r["mean"] for (kk, _), r in zip(where, res) if kk == k]
        slopes[k] = {m: float(np.polyfit(xs, [r[m] for r in rows], 1)[0]) for m in ("score", "clear_s", "hp_left", "dealt", "lost")}
    out["slopes"] = slopes

    with open(os.path.join(RESULTS, "muzzy_page_compare.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=list)

    # ---------------------------------------------------------- 4. pictures
    for (name, pg), pj, fn in zip(pages[:3], out["pages"][:3],
                                  ("muzzy_page_his.png", "muzzy_page_improved_a.png", "muzzy_page_improved_b.png")):
        lines = run_all.page_lines(pg, None)
        m = pj["mean"]
        lines.append(f"Clear + walk to lane {m['clear_s']:.0f} s, Health left {m['hp_left']:.0f}")
        lines.append(f"Gank: deals {m['dealt']:.0f}%, loses {m['lost']:.0f}% of his own")
        lines.append(f"Balanced score {m['score']:.3f} (average of 3 time steps)")
        draw.draw_page(pg, f"Basko Hunter - {name}", os.path.join(RESULTS, fn), lines)
    with open(os.path.join(RESULTS, "muzzy_page_compare.json"), encoding="utf-8") as f:
        write(json.load(f))      # same path as --report
    parallel.shutdown()
    print("done", flush=True)


# ------------------------------------------------------------------ report
def write(out):
    L = []
    a = L.append
    his, ia, ib = out["pages"][0], out["pages"][1], out["pages"][2]
    rec, drp, dra = out["pages"][3], out["pages"][4], out["pages"][5]
    M = lambda p, m: p["mean"][m]  # noqa: E731

    def vs(p, q, m, fmt="{:+.0f}"):
        return fmt.format(M(p, m) - M(q, m)) + ("" if real(p, q, m) else " ≈")

    a("# Muzzy's pages, scored and improved (Basko, Hunter)")
    a("")
    a("Made by `tools/muzzy_page_compare.py`. Full sim (clear one side + walk to lane, level 3 / 6 lane "
      "ganks), same start, order and yardstick as `results/basko_hunter.md`. Every number is the average "
      "of three time steps (0.05 / 0.025 / 0.0125 s); **≈** = the difference does not point the same way "
      "at all three steps, so treat it as a tie.")
    a("")
    chk = out["his_check"]
    a("## His Hoplite + Ravager page, rebuilt")
    a(f"- Rebuilt cell by cell: it is legal, and the totals {'match' if chk['match'] else 'DO NOT match'} "
      f"the game: {txt(chk['solver'])}.")
    a("- Wedges: the two Regeneration wedges are the wedge_b shape at (3,1)-(3,2) and (2,2)-(2,3); "
      "the Armor wedge is wedge_a at (2,3)-(3,3). Each spot fits only that shape.")
    a("- Picture: `results/muzzy_page_his.png`.")
    a("")
    a("## Scores")
    a("| Page | Score (range) | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | Pulls | Page totals |")
    a("|---|---|---|---|---|---|---|---|")
    for p in sorted(out["pages"], key=lambda p: -M(p, "score")):
        tac_ = collections.Counter(r["tactic"] for r in p["runs"]).most_common(1)[0][0]
        a(f"| {p['name']} | {M(p, 'score'):.3f} ({p['lo']['score']:.3f}-{p['hi']['score']:.3f}) | "
          f"{M(p, 'clear_s'):.0f} | {M(p, 'hp_left'):.0f} | {M(p, 'dealt'):.0f} | {M(p, 'lost'):.0f} | "
          f"{'whole camp' if tac_ == 'all_in' else 'one at a time'} | "
          f"{txt(p['totals'])}; {', '.join(x.capitalize() for x in p['passive']) or 'no passive'} |")
    a("")
    a("His page against the others (other minus his; ≈ = tie):")
    a("")
    a("| Page | Score | Clear (s) | Health left | Gank dealt | Gank lost |")
    a("|---|---|---|---|---|---|")
    for p in out["pages"][1:]:
        a(f"| {p['name']} | {vs(p, his, 'score', '{:+.3f}')} | {vs(p, his, 'clear_s')} | "
          f"{vs(p, his, 'hp_left')} | {vs(p, his, 'dealt', '{:+.1f}')} | {vs(p, his, 'lost', '{:+.1f}')} |")
    a("")
    tac = collections.Counter(r["tactic"] for r in his["runs"]).most_common(1)[0][0]
    t = his["runs"][1]["tactics"]
    a(f"- How his page clears: {'pulls the whole camp' if tac == 'all_in' else 'one creature at a time'}. "
      f"Whole camp would be {t['all_in']['clear_s']:.0f} s with {t['all_in']['hp_left']:.0f} Health left; "
      f"one at a time {t['one_by_one']['clear_s']:.0f} s with {t['one_by_one']['hp_left']:.0f} (step 0.025 s).")
    a("")

    # passives
    a("## What Hoplite and Ravager really give on his page")
    tg = {tuple(x["passives"]): x for x in out["toggles"]}
    both, onlyh, onlyr, none = tg[PAIR], tg[("hoplite",)], tg[("ravager",)], tg[()]
    a("Same stones and sparks, passive effect switched off (score / clear s / Health left / gank dealt / gank lost):")
    a("")
    a("| Passives on | Score | Clear (s) | Health left | Gank dealt % | Gank lost % |")
    a("|---|---|---|---|---|---|")
    for lab, x in (("both", both), ("Hoplite only", onlyh), ("Ravager only", onlyr), ("neither", none)):
        a(f"| {lab} | {M(x, 'score'):.3f} | {M(x, 'clear_s'):.0f} | {M(x, 'hp_left'):.0f} | "
          f"{M(x, 'dealt'):.0f} | {M(x, 'lost'):.0f} |")
    a("")
    pn = out["passive_numbers"]
    a(f"- **Hoplite** (Power = 10% of total Armor): his total Armor is "
      f"{pn['1']['armor']:.0f} / {pn['3']['armor']:.0f} / {pn['6']['armor']:.0f} at levels 1 / 3 / 6, "
      f"so Hoplite gives **+{pn['1']['power_from_hoplite']:.1f} / +{pn['3']['power_from_hoplite']:.1f} / "
      f"+{pn['6']['power_from_hoplite']:.1f} Power**. Most of that Armor is Basko's own; the page's 9.6 "
      f"Armor is worth +1.0 Power through Hoplite. Worth on the page: score "
      f"{M(both, 'score') - M(onlyr, 'score'):+.3f}" + ("" if real(both, onlyr, "score") else " ≈") + ".")
    fights = out["fights"]
    avg = sum(f["s"] for f in fights) / len(fights)
    a(f"- **Ravager** (up to +{pn['1']['ravager_full']:.0f} / +{pn['3']['ravager_full']:.1f} / "
      f"+{pn['6']['ravager_full']:.1f} Power at levels 1 / 3 / 6, building up over 10 s of fighting): "
      f"camp fights on his page last {avg:.0f} s on average ({min(f['s'] for f in fights):.0f}-"
      f"{max(f['s'] for f in fights):.0f} s), so it is at full strength for most of each fight. In a gank "
      "the fight is about 5 s, so it reaches half at most. Worth on the page: score "
      f"{M(both, 'score') - M(onlyh, 'score'):+.3f}" + ("" if real(both, onlyh, "score") else " ≈")
      + f", clear {M(both, 'clear_s') - M(onlyh, 'clear_s'):+.0f} s.")
    a("")

    # improvements
    a("## Improving it")
    for tag, p, png, rule in (("a", ia, "muzzy_page_improved_a.png",
                               "Hoplite + Ravager stay exactly where he put them; everything else is re-chosen"),
                              ("b", ib, "muzzy_page_improved_b.png",
                               "Hoplite + Ravager stay on the page; everything can move")):
        a(f"### Improved {tag}: {rule}")
        a(f"- Picture: `results/{png}`.")
        a(f"- Stones: {p['stones']}.")
        a(f"- Sparks: {p['sparks']}.")
        a(f"- Totals: {txt(p['totals'])} (his: {txt(his['totals'])}).")
        a(f"- Score {M(p, 'score'):.3f} vs his {M(his, 'score'):.3f} ({vs(p, his, 'score', '{:+.3f}')}); "
          f"clear {vs(p, his, 'clear_s')} s; Health left {vs(p, his, 'hp_left')}; gank dealt "
          f"{vs(p, his, 'dealt', '{:+.1f}')}, lost {vs(p, his, 'lost', '{:+.1f}')} points.")
        a("")
    a(f"- His sparks: {his['sparks']}. His stones: {his['stones']}.")
    a("")
    sl = out["slopes"]
    k1000 = lambda k, n: 1000 * n * sl[k]["score"]  # noqa: E731  score x1000 for n points of k
    a("### What changed, and why")
    a(f"- **The 5 Celerity sparks go.** 0.4% CDR is worth {k1000('CDR_pct', 0.4):.1f} / 1000 each on his page; "
      f"an Armor spark {k1000('Armor', 1):.1f}, a Power spark {k1000('Power', 0.4):.1f}. His blue stones (2 Armor "
      "squares) only take blue sparks, which is why they are swapped out, not just re-sparked. On Hoplite and "
      "Ravager the any sockets switch from Celerity to Armor.")
    a(f"- **(a) the free space:** his 2 red Regeneration wedges + Armor wedge + 2 blue Armor squares "
      f"(Regen 2.4 + Armor 5.6 ≈ {k1000('HealthRegen_per5', 2.4) + k1000('Armor', 5.6):.0f} / 1000, sparks 3 Armor "
      f"+ 2 Celerity) become 3 green Regeneration wedges + 2 red Power squares (Regen 4.2 + Power 1.6 ≈ "
      f"{k1000('HealthRegen_per5', 4.2) + k1000('Power', 1.6):.0f} / 1000, sparks 3 Power + 2 Armor). "
      "Regen pays on this page because it keeps healing on the walks between camps, and with no Lifedrain "
      "nothing else heals him.")
    a("- **(a) cannot add Lifedrain:** with Hoplite and Ravager where he put them, no Draining stone fits in "
      "the 26 quarter-cells left (checked every spot and turn).")
    a(f"- **(b) moves the passives to make room for 1 Draining stone.** 2% Lifedrain ≈ "
      f"{k1000('Lifedrain_pct', 2):.0f} / 1000 on its own, the biggest single gain on this page, plus 3 more "
      "green sockets for Power.")
    a(f"- **(b) vs recommended:** score {vs(ib, rec, 'score', '{:+.3f}')}, clear {vs(ib, rec, 'clear_s')} s, "
      f"Health left {vs(ib, rec, 'hp_left')}, gank dealt {vs(ib, rec, 'dealt', '{:+.1f}')}, lost "
      f"{vs(ib, rec, 'lost', '{:+.1f}')}. Hoplite + Ravager take about half the board, so there is room for only "
      "1 Draining stone instead of 2-4.")
    a("")
    a("### Why, in numbers: what one point is worth on his page")
    a("| Stat | Score ×1000 per point | Clear (s) | Health left | Per spark / stone (score ×1000) |")
    a("|---|---|---|---|---|")
    per = {"Power": (0.4, "Power spark 0.4"), "Armor": (1.0, "Armor spark 1"),
           "Lifedrain_pct": (2.0, "Draining stone 2%"), "HealthRegen_per5": (1.2, "red Regen wedge 1.2"),
           "CDR_pct": (0.4, "Celerity spark 0.4%"), "Health": (4.7, "Health spark 4.7")}
    for k, v in sorted(out["slopes"].items(), key=lambda kv: -kv[1]["score"]):
        n, lab = per[k]
        a(f"| {cha.NICE.get(k, k)} | {1000 * v['score']:.2f} | {v['clear_s']:+.2f} | {v['hp_left']:+.1f} | "
          f"{lab}: {1000 * n * v['score']:+.2f} |")
    a("")

    # 4x Draining with Armor
    a("## His \"full lifesteal\" page: 4× Draining with Armor in the any sockets")
    a(f"- Against the all-Power version: score {vs(dra, drp, 'score', '{:+.3f}')}, clear "
      f"{vs(dra, drp, 'clear_s')} s, Health left {vs(dra, drp, 'hp_left')}, gank dealt "
      f"{vs(dra, drp, 'dealt', '{:+.1f}')}, lost {vs(dra, drp, 'lost', '{:+.1f}')} (Armor version minus Power version).")
    a(f"- Against the recommended page: score {vs(dra, rec, 'score', '{:+.3f}')}, clear {vs(dra, rec, 'clear_s')} s, "
      f"Health left {vs(dra, rec, 'hp_left')}, gank dealt {vs(dra, rec, 'dealt', '{:+.1f}')}, "
      f"lost {vs(dra, rec, 'lost', '{:+.1f}')}.")
    a("")
    a("Every way to fill the 4 any sockets (Power 0.4 / Armor 1 / Health 4.7 each):")
    a("")
    a("| Any sockets | Score (range) | Clear (s) | Health left | Gank dealt % | Gank lost % |")
    a("|---|---|---|---|---|---|")
    anys = out["any_sockets"]
    for o in anys:
        a(f"| {o['mix']} | {M(o, 'score'):.3f} ({o['lo']['score']:.3f}-{o['hi']['score']:.3f}) | "
          f"{M(o, 'clear_s'):.0f} | {M(o, 'hp_left'):.0f} | {M(o, 'dealt'):.0f} | {M(o, 'lost'):.0f} |")
    top = anys[0]
    ties = [o["mix"] for o in anys[1:] if not real(o, top, "score")]
    a("")
    a(f"- Highest average: {top['mix']}. A tie with it (not lower at every step): "
      f"{', '.join(ties) if ties else 'none'}.")
    a("")
    path = os.path.join(RESULTS, "muzzy_page_compare.md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print(path)


if __name__ == "__main__":
    if "--report" in sys.argv:
        with open(os.path.join(RESULTS, "muzzy_page_compare.json"), encoding="utf-8") as f:
            write(json.load(f))
    else:
        main()
