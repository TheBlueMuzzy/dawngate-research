# What every legendary is worth to each PLAYSTYLE, in Vim (value engine step 2, notes/VALUE-ENGINE-AUDIT.md). The Live Coach reads it.
# python tools/style_worth.py <shaper:style,... | all> [workers, 7]   -> results/style_worth/<shaper>_<style>.json   (needs PYLIBS, see STATE.md)
# python tools/style_worth.py table                                  -> results/style_worth.json (all styles, what the coach reads) + a summary
# Before this the coach rated items for all of a shaper's styles with one duel judge, so a tank's own items looked bad to it.
# How: real clock, the style's own judge (the one its build was searched with), at 9:00, 15:00 and 25:00. He owns the first items of his own
# build that his Vim pays for then (never the item being measured, or one it would waste a passive with), the rest of his Vim as plain stats.
# The item's worth = how much Vim of plain stats, in its place, would do the same job (a straight line through 0-6,000 Vim of them).
# Mean over enemy Armor, enemy strength and damage mix: all 27 combinations for the survival fights (quick, but one stun more or less makes
# them jump), 3 that cover every value once for the others.
import os, sys, json, time
os.environ["DG_CLOCK"] = "human"                     # before knobs is read; the workers inherit it
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import clock_search as cs
pr, sp, K = cs.pr, cs.sp, cs.pr.KNOBS
s2, bb, itm = pr.s2, pr.bb, pr.itm

ROOT, DT, ONE_LEGENDARY = cs.ROOT, 0.025, 2850.0
DIR = os.path.join(ROOT, "results", "style_worth")
LADDER = [0, 750, 1500, 2250, 3000, 4500, 6000]              # Vim of plain stats in the item's place
MOST = 2.0                                           # worth is kept between 0 and this many times its price (a first burn item is off every scale)
_grid = s2.scenarios_grid()
MIXES, FOES = sorted({c["mix"] for c in _grid}), sorted({c["enemy"] for c in _grid})
uniques = lambda n: {p["name"] for p in itm.item(n)["passives"] if p.get("type") != "stacking"}


def situations(judge, wide=False):
    """[(enemy Armor, enemy strength, magic share)]"""
    if set(judge) <= pr.STAND: return [(a, f, m) for a in sp.ARMOR for f in FOES for m in MIXES]
    return [(sp.ARMOR[i], FOES[(i + k) % 3], MIXES[(i + 2 * k) % 3]) for k in range(3 if wide else 1) for i in range(3)]


def judge_of(which):
    if which.endswith(":armor-burst"): return {"burst": 1.0, "live": 1.0}, pr.HOPLITE      # half tank, half burst (armor_burst_line.py)
    judge, _, _, page = cs.style(which)
    return judge, page


def held(build, item, vim):
    """The first items of his build that this much Vim pays for, without the measured one and what would clash with it."""
    out = []
    for n in build:
        if n == item or (item and uniques(n) & uniques(item)): continue
        if sum(map(itm.full_cost, out)) + itm.full_cost(n) > vim: break
        out.append(n)
    return out


def setup_at(base, curves, a, have, plain, item=None, bought=None):
    """He holds `have` (bought in order, when his Vim reached them) + `item` (bought at second `bought`) + `plain` Vim of plain stats."""
    kills, when, spent = (lambda t: s2.interp(curves["kills"], t)), {}, 0.0
    for n in have:
        spent += itm.full_cost(n); when[n] = min(float(a["t"]), s2.inv_interp(curves["vim"], spent))
    items = list(have)
    if item: items.append(item); when[item] = float(bought)
    s = dict(base, items=items, consumables=[], kills0=a["kills"], bought_at=when, soul_kills0=kills(curves["fb_t"]),
             page=s2.add_stats(base.get("page") or {}, s2.bundle(plain)))
    if item and any(p["name"] == "Soul Collector" for p in itm.item(item)["passives"]): s["soul_kills0"] = kills(bought)      # it starts growing when he buys it
    if "Strife" in items: s["soul_master_kills0"] = kills(when["Strife"])
    return s


def run(which, workers, wide=False):
    t0 = time.time()
    sp.quiet(workers)
    sh, name = which.split(":"); build = cs.COACH[which]["full"]
    judge, page = judge_of(which)
    base, curves = s2.shaper_setup(sh), bb.tree_curves(sh)[0]
    if page: base = dict(base, page=dict(page[0]), passive=page[1])
    anchors = bb.tree_anchors(curves)
    K["rework_judge"], K["fight_rhythm"] = sorted(judge), pr.RHYTHM
    jobs, ladders = {}, set()                        # {what: setup}
    for j, a in enumerate(anchors):
        for n in s2.LEGENDARY:
            have = held(build, n, a["other_vim"]); rest = a["other_vim"] - sum(map(itm.full_cost, have))
            ladders.add((j, tuple(have)))
            jobs["stats", j, n, j] = s2_stats(setup_at(base, curves, a, have, rest), n)
            for i in range(j + 1): jobs["item", j, n, i] = setup_at(base, curves, a, have, rest, n, anchors[i]["t"])
        for (jj, have) in [x for x in ladders if x[0] == j]:
            rest = a["other_vim"] - sum(map(itm.full_cost, have))
            for x in LADDER: jobs["ladder", j, have, x] = setup_at(base, curves, a, list(have), rest + x)
    args, keys = [], list(jobs)
    refs = [setup_at(base, curves, a, [], a["other_vim"] + ONE_LEGENDARY) for a in anchors]
    ctxs = [{"key": f"style-{which}-{j}", "level": a["level"], "t": float(a["t"]), "kills": float(a["kills"]), "enemy_vim": a["other_vim"] + ONE_LEGENDARY} for j, a in enumerate(anchors)]
    got = {k: [] for k in keys}
    many = situations(judge, wide)
    for armor, foe, mix in many:
        K["enemy_item_armor_mult"] = armor
        res = s2.pmap(pr.job, [(jobs[k], refs[k[1]], dict(ctxs[k[1]], enemy_f=foe), tuple(judge), DT, mix) for k in keys], chunksize=8)
        for k, r in zip(keys, res): got[k].append({q: r[q] for q in judge})
    point = {k: float(np.mean([s2.combine(r, judge) for r in v])) for k, v in got.items()}
    lad = {l: [point["ladder", l[0], l[1], x] for x in LADDER] for l in ladders}
    xs, slope = np.array(LADDER, float), []
    for j in range(len(anchors)):                    # one line per moment, through every set of items he may hold then
        ys = np.concatenate([np.array(v) - np.mean(v) for l, v in lad.items() if l[0] == j]); x = np.tile(xs - xs.mean(), len(ys) // len(xs))
        slope.append(float(x @ ys / (x @ x)))
        if slope[j] <= 0: raise SystemExit(f"{which}: plain stats do nothing at {anchors[j]['t']} s")

    def vim(j, n, y):
        ys = lad[j, tuple(held(build, n, anchors[j]["other_vim"]))]
        return xs.mean() + (y - float(np.mean(ys))) / slope[j]          # the line through this set's own points

    A, rows = len(anchors), {}
    for n in s2.LEGENDARY:
        price = itm.full_cost(n)
        raw = [[None if i > j else round(vim(j, n, point["item", j, n, i]) / price, 3) for j in range(A)] for i in range(A)]
        cut = lambda x: min(MOST, max(0.0, x))
        stats = [vim(j, n, point["stats", j, n, j]) for j in range(A)]
        rows[n] = {"price": price, "raw": raw, "by_anchor": [cut(raw[j][j]) for j in range(A)], "to_end": [cut(raw[i][A - 1]) for i in range(A)],
                   "passive": round(float(np.mean([raw[j][j] * price - stats[j] for j in range(A)])))}
    out = {"style": which, "build": build, "judge": judge, "anchors": anchors, "ladder": LADDER, "slope_per_1000": [round(1000 * v, 4) for v in slope], "situations": len(many),
           "ladders": {f"{j}:{'+'.join(h)}": [round(float(y), 4) for y in ys] for (j, h), ys in sorted(lad.items())}, "items": rows}
    os.makedirs(DIR, exist_ok=True)
    json.dump(out, open(os.path.join(DIR, f"{sh}_{name}.json"), "w", encoding="utf8", newline="\n"), indent=1)
    print(f"{which}: {len(keys) * len(many)} fights, {time.time() - t0:.0f} s", flush=True)
    sp.parallel.shutdown(); sp.parallel._POOL = None


def s2_stats(setup, n):
    """The same setup with the item's stats but not its passive."""
    return dict(setup, page=s2.add_stats(setup["page"], s2.item_stats(n)))


def table():
    out = {"_about": "What each legendary is worth to each playstyle, as a share of its price, against the style's own six items (1 = as good a buy as those six on average). Made by tools/style_worth.py; "
                     "by_anchor: bought at that moment and used then. to_end: bought at that moment, its worth at the last one (items that grow). passive: Vim its passive alone is worth to him.", "styles": {}}
    for which in cs.COACH:
        sh, name = which.split(":"); path = os.path.join(DIR, f"{sh}_{name}.json")
        if not os.path.exists(path): raise SystemExit(f"{which}: not run yet")
        d = json.load(open(path, encoding="utf8"))
        if d["build"] != cs.COACH[which]["full"]: raise SystemExit(f"{which}: the coach's build changed since, run it again")
        # Plain stats spread over everything, so for a specialist nearly every item beats them (his six average 1.3-1.7). The coach adds these to
        # numbers that stay the same size in every style (what the enemy team changes, its head starts), so each style's own six set the level.
        level = [float(np.mean([d["items"][n]["by_anchor"][j] for n in d["build"]])) for j in range(len(d["anchors"]))]
        for r in d["items"].values():
            r["by_anchor"] = [round(x / v, 3) for x, v in zip(r["by_anchor"], level)]
            r["to_end"] = [round(x / level[-1], 3) for x in r["to_end"]]
            r["passive"] = round(r["passive"] / float(np.mean(level)))
        out["styles"][which] = {"build": d["build"],
                                "enemy_items": round(float(np.mean([a["other_vim"] + ONE_LEGENDARY for a in d["anchors"]]) * np.mean(sp.ARMOR))),    # Vim of items whose Armor the enemy really had
                                "anchors": [a["t"] for a in d["anchors"]], "items": {n: {k: r[k] for k in ("by_anchor", "to_end", "passive")} for n, r in d["items"].items()}}
        mean = lambda n: float(np.mean(d["items"][n]["by_anchor"])); order = sorted(d["items"], key=mean, reverse=True)
        print(f"{which:27s} his six rank " + " ".join(f"{n} {order.index(n) + 1} ({mean(n):.2f})" for n in d["build"]) + "\n" + " " * 28 + "top: " + ", ".join(f"{n} {mean(n):.2f}" for n in order[:8]))
    json.dump(out, open(os.path.join(ROOT, "results", "style_worth.json"), "w", encoding="utf8", newline="\n"), separators=(",", ":"))


if __name__ == "__main__":
    if sys.argv[1] == "table": table()
    elif sys.argv[1] == "wide":                      # wide <shaper:style> [workers]: the fights judge on 9 situations, into results/style_worth/wide (a check)
        DIR = os.path.join(DIR, "wide"); run(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 7, True)
    else:
        for w in (list(cs.COACH) if sys.argv[1] == "all" else sys.argv[1].split(",")): run(w, int(sys.argv[2]) if len(sys.argv) > 2 else 7)
