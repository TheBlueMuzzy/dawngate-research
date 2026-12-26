# The missing builds of the Live Coach's playstyles (Muzzy 2026-12-26 named the styles and left the builds to Claude).
# python tools/playstyle_search.py <shaper:style | all> [workers, 10]   -> results/playstyle_<shaper>_<style>.json
# Same fights and numbers as specialty_search.py (kill, race = lives to get the kill over the whole loop, gank, reach), with his measured
# in-and-out rhythm on. Each style has rules (what makes it that style) and a judge (what it wants), so the sim can't answer
# "DoT Tank" with a burst build. Every item in every spot, orders too; the finalists play 27 situations at three enemy Armor levels.
import os, sys, json, time
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, search2 as s2, basic_builds as bb, gamedata
from freia_rhythm import RHYTHM
from knobs import KNOBS

_ALL = json.load(open(os.path.join(gamedata.ROOT, "data", "items.json"), encoding="utf8"))
_ALL = _ALL if isinstance(_ALL, list) else next(v for v in _ALL.values() if isinstance(v, list))
STATS = {i["name"]: i.get("stats") or {} for i in _ALL}
stat = lambda n, s: STATS[n].get(s, 0) or 0
TANKY = {n for n in s2.LEGENDARY if stat(n, "Health") >= 300 or stat(n, "Armor") >= 30 or stat(n, "Magic Resistance") >= 30}
FAST = {n for n in s2.LEGENDARY if stat(n, "Haste") >= 20}
BURN = {"Decay", "Vengeance", "Glory"}                       # they burn whoever he hits or stands next to
SLOW_BURN = BURN | {"Pestilence"}                             # Muzzy: no slow burns in burst
HITS = {"Ruin", "Finesse", "Fate", "Zeal", "Furor", "Insight", "Resonance", "Betrayal", "Voracity", "Vengeance", "Conquest"}   # do something on every basic attack
count = lambda o, group: len(group & set(o))

KILL = {"kill": 1.0, "race": 0.5, "gank": 0.5, "reach": 0.25}
TOUGH = {"kill": 0.5, "race": 1.0, "gank": 0.5, "reach": 0.25}
TANK = {"kill": 0.25, "race": 1.0, "gank": 0.25, "reach": 0.25}
burst = lambda o: not count(o, SLOW_BURN)
dot_tank = lambda o: count(o, BURN) >= 2 and count(o, TANKY) >= 4
STYLES = {
    "freia:burst": (KILL, burst, [("Destruction", "Conquest", "Judgement", "Ambition", "Potency", "Rampancy"), ("Destruction", "Judgement", "Rage", "Divinity", "Potency", "Conquest")]),
    "salous:dot-tank": (TANK, dot_tank, [("Vengeance", "Decay", "Ambition", "Subjugation", "Adamance", "Defiance"), ("Decay", "Glory", "Vengeance", "Passion", "Faith", "Rebirth")]),
    # Fast early: 2 of the first 3 work on every hit or give attack speed, 5 of the 6 in the end, and healing.
    # (All of the first 3 = he gets the kill alive in 11-27% of moments, -0.05: too weak on Salous.)
    # (With a looser rule the sim opened with Destruction > Judgement: a burst build that ends on-hit. Score +0.05 against the guide's +0.03.)
    "salous:speedy-on-hit": (TOUGH, lambda o: count(o, HITS) >= 3 and count(o[:3], HITS | FAST) >= 2 and count(o, HITS | FAST) >= 5 and count(o, sp.DRAIN) >= 1,
                             [("Destruction", "Conquest", "Vengeance", "Ambition", "Zeal", "Finesse"), ("Ambition", "Conquest", "Vengeance", "Voracity", "Ruin", "Finesse")]),
    "basko:burst": (KILL, burst, [("Destruction", "Conquest", "Judgement", "Divinity", "Potency", "Dominance"), ("Destruction", "Judgement", "Rage", "Wisdom", "Supremacy", "Conquest")]),
    "basko:dot-tank": (TANK, dot_tank, [("Decay", "Vengeance", "Ambition", "Subjugation", "Adamance", "Defiance"), ("Decay", "Glory", "Vengeance", "Passion", "Faith", "Rebirth")]),
    # Adamance or Preservation (they share the passive, so never both): abilities deal extra damage from his Armor
    "basko:armor-burst": ({"kill": 1.0, "race": 1.0, "gank": 0.5, "reach": 0.25}, lambda o: burst(o) and count(o, {"Adamance", "Preservation"}) == 1 and sum(stat(n, "Armor") for n in o) >= 150,
                          [("Adamance", "Passion", "Equilibrium", "Conquest", "Judgement", "Destruction"), ("Preservation", "Passion", "Subjugation", "Ambition", "Conquest", "Judgement")]),
    # Strife and Rampancy: Health and Power that keep growing, as in Petrus's Scaling tab
    "basko:scaling-bruiser": (TOUGH, lambda o: {"Strife", "Rampancy"} <= set(o) and count(o, TANKY | {"Strife", "Judgement", "Decay"}) >= 4,
                              [("Strife", "Subjugation", "Judgement", "Decay", "Faith", "Rampancy"), ("Strife", "Ambition", "Justice", "Rampancy", "Subjugation", "Rebirth")]),
    # The sim's enemy barely feels stuns, so Haste (his stuns back sooner) is a rule here, not something the score finds
    "desecrator:speedy-cc-tank": (TANK, lambda o: count(o, FAST) >= 4 and count(o, TANKY) >= 4,
                                  [("Equilibrium", "Subjugation", "Rebirth", "Creation", "Influence", "Faith"), ("Subjugation", "Ambition", "Equilibrium", "Vibrance", "Betrayal", "Rebirth")]),
    # Deathfog ticks for 8 s and every tick keeps Decay burning. Two burn items: with only Decay the sim made it a plain burst build
    # (Destruction > Decay > Judgement > Conquest > Rage > Wisdom, +0.39 at medium Armor)
    "desecrator:dot": (KILL, lambda o: "Decay" in o[:3] and count(o, SLOW_BURN) >= 2, [("Destruction", "Decay", "Judgement", "Vengeance", "Rage", "Wisdom"), ("Decay", "Destruction", "Oppression", "Judgement", "Wisdom", "Glory")]),
}
FINAL = 6


def neighbours(o, rule):
    out = [o[:i] + (n,) + o[i + 1:] for i in range(6) for n in s2.LEGENDARY if n not in o]
    for i in range(6):
        for j in range(i + 1, 6):
            x = list(o); x[i], x[j] = x[j], x[i]; out.append(tuple(x))
    return [x for x in out if s2.legal(x, {"pool": None}) and rule(x)]


def search(which):
    t0 = time.time()
    (judge, rule, seeds), (sh, style) = STYLES[which], which.split(":")
    setup, curves = s2.shaper_setup(sh), bb.tree_curves(sh)[0]
    KNOBS["fight_rhythm"], KNOBS["enemy_item_armor_mult"] = RHYTHM, sp.SEARCH_ARMOR
    for o in seeds: assert rule(o) and s2.legal(o, {"pool": None}), (which, o)
    fronts, ends, seen, cache = dict(enumerate(seeds)), set(), {}, {}
    for r in range(sp.ROUNDS):
        cand = {n: [cur] + neighbours(cur, rule) for n, cur in fronts.items() if cur not in ends}
        if not cand: break
        new = list(dict.fromkeys(o for c in cand.values() for o in c if o not in seen))
        for o, sc in sp.play(cache, setup, curves, new, [sp.CENTRE], sp.COARSE).items(): seen[o] = sp.score(sc[0], judge)
        for n, c in cand.items():
            best = max(c, key=seen.get)
            if best == fronts[n]: ends.add(best)
            fronts[n] = best
        print(f"{which} round {r + 1}: {len(seen)} builds, best {max(seen.values()):+.3f} {' > '.join(max(seen, key=seen.get))}, {time.time() - t0:.0f} s", flush=True)
    picks, sets = [], set()
    for o in sorted(seen, key=lambda o: -seen[o]):
        if frozenset(o) not in sets: sets.add(frozenset(o)); picks.append(o)
        if len(picks) == FINAL: break
    guide = json.load(open(os.path.join(gamedata.ROOT, "site/src/data/guide.json"), encoding="utf8"))["builds_sim"][sh]["full"]
    names = {tuple(guide): "guide"} | {o: f"pick {i + 1}" for i, o in enumerate(picks)}
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    out = {"style": which, "judge": judge, "rhythm": RHYTHM, "settled": all(f in ends for f in fronts.values()), "climbs": [[list(f), seen[f]] for f in fronts.values()],
           "finalists": {n: {"order": list(o)} for o, n in names.items()}}
    for a in sp.ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
        mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
        print(f"{which}, enemy Armor x{a}: score | kill race gank reach | gets the kill alive | seconds to kill per buy | survived per buy", flush=True)
        for o in sorted(names, key=lambda o: -mean(o, lambda b: sp.score(b, judge))):
            parts = {q: mean(o, lambda b: sp.score(b, {q: 1})) for q in sp.NEED}
            alive = mean(o, lambda b: sum(wt * (c["race_x"] >= 1) for c, wt, _ in b) / sum(wt for _, wt, _ in b))
            n = len(T[o][0]); secs, live = ([mean(o, lambda b: b[i][0][k]) for i in range(n)] for k in ("ttk", "race_x"))
            out["finalists"][names[o]][f"armor_{a:g}"] = {"score": mean(o, lambda b: sp.score(b, judge)), **parts, "alive": alive, "seconds": secs, "race_x": live}
            print(f"  {names[o]:7s} {mean(o, lambda b: sp.score(b, judge)):+.3f} | " + " ".join(f"{parts[q]:+.2f}" for q in sp.NEED) + f" | {alive:4.0%} | " + " ".join(f"{x:.1f}" for x in secs) + " | " + " ".join(f"{x:.2f}" for x in live) + f" | {' > '.join(o)}", flush=True)
    json.dump(out, open(os.path.join(gamedata.ROOT, "results", f"playstyle_{sh}_{style}.json"), "w", encoding="utf8", newline="\n"), indent=1)
    print(f"{which}: {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    sp.quiet(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    for which in (STYLES if sys.argv[1] == "all" else sys.argv[1].split(",")): search(which)
    sp.parallel.shutdown()
