# All 20 playstyles searched again on the real clock (value engine step 1, notes/VALUE-ENGINE-AUDIT.md).
# python tools/clock_search.py <shaper:style,... | all> [workers, 7]   -> results/clock_<shaper>_<style>.json
# python tools/clock_search.py report                                 -> the coach's build against the best found, per style
# Each style keeps its own judge and Muzzy's rules. The items he never wants swapped out ("keep" in playstyles.json) are part of the rule,
# and the coach's build is always a starting point, so it can only be beaten on the same terms. A gap under 0.04 is a tie: the build stays.
import os, sys, json, random
os.environ["DG_CLOCK"] = "human"                     # before knobs is read; the workers inherit it
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import playstyle_rework as pr, playstyle_search as ps, armor_burst_line as al
sp, stat, count, total, burst = pr.sp, pr.stat, pr.count, pr.total, pr.burst

ROOT = pr.gamedata.ROOT
COACH = {f"{sh}:{s['id']}": s for sh, L in json.load(open(os.path.join(ROOT, "tools/live_coach/playstyles.json"), encoding="utf8")).items()
         if isinstance(L, list) for s in L if s.get("full")}
FAST_HITS = ps.HITS | ps.FAST
calm = lambda o: "Destruction" not in o


def sustain(o):          # Muzzy: do everything fast and heal through it, no Hope, no Strife, Creation only after two Lifedrain items
    return (not {"Hope", "Strife"} & set(o) and count(o, sp.ONHIT) >= 4 and count(o, sp.DRAIN) >= 2 and total(o, "Haste") >= 100
            and ("Creation" not in o or count(o[:o.index("Creation")], sp.DRAIN) >= 2))


RULES = {                # style: (judge, rule). Not listed = playstyle_rework.py's own
    "freia:speedy-sustain": (sp.GOALS["onhit"], sustain),
    "viridian:burst": (pr.BURST, lambda o: burst(o) and total(o, "Haste") >= 50),
    "salous:burst": (sp.GOALS["kill"], burst),
    "salous:speedy-on-hit": (ps.TOUGH, lambda o: count(o, ps.HITS) >= 3 and count(o[:3], FAST_HITS) >= 1 and count(o, FAST_HITS) >= 4 and count(o, sp.DRAIN) >= 1),
    "basko:burst": (ps.KILL, burst),
    "petrus:burst": (ps.KILL, lambda o: burst(o) and {"Potency", "Judgement"} <= set(o)),
    "petrus:armor-bruiser": (ps.TOUGH, lambda o: calm(o) and {"Adamance", "Defiance"} <= set(o) and total(o, "Armor") >= 150),
    "petrus:scaling-bruiser": (pr.GROWING, lambda o: calm(o) and o[0] == "Strife" and {"Decay", "Rampancy"} <= set(o) and count(o, ps.TANKY) >= 3),
    "salous:dot-tank": (pr.DOT, lambda o: pr.dots(o) and total(o, "Haste") >= 30),       # his pick over the same build without Haste
    "basko:dot-tank": (pr.DOT, lambda o: pr.dots(o) and total(o, "Haste") >= 30),
    "desecrator:dot": (pr.DOT, lambda o: pr.dots(o) and total(o, "Haste") >= 30),
}


def style(which):
    judge, rule, seeds, page = pr.STYLES.get(which, (None, None, [], None))
    judge, rule = RULES.get(which, (judge, rule))
    if which in ps.STYLES and not seeds: seeds = ps.STYLES[which][2]
    keep, now = set(COACH[which].get("keep", [])), tuple(COACH[which]["full"])
    full = lambda o: keep <= set(o) and rule(o)
    assert full(now) and pr.legal(now), f"{which}: the coach's own build breaks the rule"
    starts = [now] + [tuple(o) for o in seeds if tuple(o) != now and full(tuple(o)) and pr.legal(tuple(o))]
    rng = random.Random(which)                       # at least 3 starts: fill up with builds far from the ones we have, the same every run
    while len(starts) < 3:
        o = tuple(rng.sample(sorted(pr.s2.LEGENDARY), 6))
        if keep: o = tuple(rng.sample(sorted(keep) + [n for n in o if n not in keep][:6 - len(keep)], 6))
        if full(o) and pr.legal(o) and all(len(set(o) & set(s) - keep) <= 3 for s in starts): starts.append(o)
    return judge, full, starts, page


def armor_rule(o):       # armor_burst_line.py's, loosened until Basko's approved build fits
    return (burst(o) and calm(o) and stat(o[0], "Armor") > 0 and sum(stat(n, "Armor") > 0 for n in o[:3]) >= 2
            and total(o, "Armor") >= 150 and total(o, "Haste") >= 75 and bool(al.LATE & set(o[4:])))


def run(which, workers):
    sp.quiet(workers)
    sh, name = which.split(":")
    if name == "armor-burst":                        # has its own line between tank and burst
        now, keep = tuple(COACH[which]["full"]), set(COACH[which].get("keep", []))
        al.OUT, al.SHOWN[sh], al.rule = "clock_line", now, lambda o: keep <= set(o) and armor_rule(o)
        assert al.rule(now), which
        al.SEEDS = [now] + [o for o in al.SEEDS if o != now and al.rule(o) and pr.legal(o)]
        al.main(sh)
    else:
        pr.OUT, pr.STYLES[which] = "clock", style(which)
        pr.search(which)
    sp.parallel.shutdown(); sp.parallel._POOL = None


def report():
    mean = lambda v: sum(v[f"armor_{a:g}"]["score"] for a in sp.ARMOR) / len(sp.ARMOR)
    for which in COACH:
        sh, name = which.split(":"); line = name == "armor-burst"
        path = os.path.join(ROOT, "results", f"clock_line_{sh}.json" if line else f"clock_{sh}_{name}.json")
        if not os.path.exists(path): print(f"{which}: not run yet"); continue
        d = json.load(open(path, encoding="utf8"))
        rows = d["builds"] if line else [v for n, v in d["finalists"].items() if n != "Destr. 1st"]      # that one only shows what his no-Destruction rule costs
        if line: rows = [r for r in rows if r["name"] not in ("TANK", "BURST")]
        now = next(r for r in rows if list(r["order"]) == COACH[which]["full"]); best = max(rows, key=mean)
        tie = 4.0 if line else pr.s2.TIE              # the armor line counts in percent
        gap = mean(best) - mean(now)
        wins = sum(best[f"armor_{a:g}"]["score"] > now[f"armor_{a:g}"]["score"] + tie for a in sp.ARMOR)
        print(f"{which:27s} settled {d['settled']} | coach {mean(now):+.3f} best {mean(best):+.3f} gap {gap:.3f} {'BETTER at ' + str(wins) + ' of 3 Armor levels' if gap > tie else 'tie, stays'}\n    now  {' > '.join(now['order'])}\n    best {' > '.join(best['order'])}")


if __name__ == "__main__":
    if sys.argv[1] == "report": report()
    else:
        for w in (list(COACH) if sys.argv[1] == "all" else sys.argv[1].split(",")): run(w, int(sys.argv[2]) if len(sys.argv) > 2 else 7)
