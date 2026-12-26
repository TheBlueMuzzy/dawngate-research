# Armor Burst has two goals that pull against each other: live and burst. Adding both into one score let a build win by being good at only one.
# The line (Muzzy 2026-12-26: "we gotta find that line"): this shaper's own tank build = 0% burst, 100% tough; his own burst build = 100% burst, 0% tough.
#   score = the SMALLER of the two percentages, so a build has to do both. Half over the whole match, half at six items.
#   burst = share of a double-Health enemy gone in 3 s (a normal enemy dies to everything late); tough = seconds he lasts against two enemies.
# His rules: armored first, Haste always, a real burst item is fine but late.
# PYLIBS=... python tools/armor_burst_line.py <shaper,shaper> [workers]   -> results/armor_burst_line_<shaper>.json
import os, sys, json, math, time
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import playstyle_rework as pr
sp, s2, bb, K, stat = pr.sp, pr.s2, pr.bb, pr.KNOBS, pr.stat

LATE = {"Potency", "Divinity", "Wisdom", "Dominance", "Supremacy", "Conquest", "Judgement"}     # real burst items
TANK = {"salous": ("Defiance", "Faith", "Hope", "Equilibrium", "Rebirth", "Subjugation"),
        "petrus": ("Defiance", "Equilibrium", "Hope", "Creation", "Order", "Rebirth"),
        "basko": ("Defiance", "Equilibrium", "Hope", "Creation", "Order", "Rebirth")}            # Basko has no tank build: Petrus's
SHOWN = {"salous": ("Preservation", "Strife", "Equilibrium", "Conquest", "Subjugation", "Passion"),
         "petrus": ("Preservation", "Judgement", "Equilibrium", "Hope", "Rebirth", "Subjugation"),
         "basko": ("Preservation", "Strife", "Hope", "Conquest", "Equilibrium", "Subjugation")}
OUT = "armor_burst_line"                                                                         # results/<OUT>_<shaper>.json
SEEDS = [("Preservation", "Equilibrium", "Subjugation", "Passion", "Divinity", "Potency"), ("Preservation", "Strife", "Equilibrium", "Hope", "Subjugation", "Potency"),
         ("Ambition", "Equilibrium", "Preservation", "Hope", "Wisdom", "Potency")]


def rule(o):
    return (pr.burst(o) and "Destruction" not in o and stat(o[0], "Armor") > 0 and sum(stat(n, "Armor") > 0 for n in o[:4]) >= 3
            and pr.total(o, "Armor") >= 200 and pr.total(o, "Haste") >= 75 and bool(LATE & set(o[4:])))


def main(sh):
    t0 = time.time()
    setup, curves = s2.shaper_setup(sh), bb.tree_curves(sh)[0]
    setup = dict(setup, page=dict(pr.HOPLITE[0]), passive=pr.HOPLITE[1])
    sp.job, K["rework_judge"], K["fight_rhythm"] = pr.job, ["burst", "live"], pr.RHYTHM
    coach = json.load(open(os.path.join(pr.gamedata.ROOT, "tools/live_coach/playstyles.json"), encoding="utf8"))[sh]
    pure = tuple(next(s["full"] for s in coach if s["id"] == "burst"))
    cache = {}

    def raw(orders, scen, w, steps):
        """{order: [whole match (log burst, log tough), six items (log burst, log tough)]}"""
        out = {}
        for o, per in sp.play(cache, setup, curves, orders, scen, steps).items():
            rows = []
            for b in per:
                v = [dict(x, big=math.log(max(x["burst3_big"], 0.01)), tough=math.log(x["s"])) for x, _, _ in b]
                both = [(a, bb_[1], bb_[2]) for a, bb_ in zip(v, b)]
                rows.append([sp.score(both, {"big": 1}), sp.score(both, {"tough": 1}), v[-1]["big"], v[-1]["tough"]])
            m = np.array(rows).T @ w
            out[o] = m
        return out

    def line(m, T, B):
        p = lambda i, lo, hi: 100 * (m[i] - lo[i]) / (hi[i] - lo[i])
        whole, full = (p(0, T, B), p(1, B, T)), (p(2, T, B), p(3, B, T))
        return {"score": 0.5 * min(whole) + 0.5 * min(full), "whole": whole, "full": full}

    def rate(orders, scen, w, steps):
        r = raw(list(dict.fromkeys([TANK[sh], pure] + orders)), scen, w, steps)
        return {o: line(m, r[TANK[sh]], r[pure]) for o, m in r.items()}

    K["enemy_item_armor_mult"] = sp.SEARCH_ARMOR
    seen, fronts, ends = {}, dict(enumerate(SEEDS)), set()
    for o in SEEDS: assert rule(o) and pr.legal(o), o
    for r in range(9):
        cand = {n: [cur] + pr.neighbours(cur, rule) for n, cur in fronts.items() if cur not in ends}
        if not cand: break
        new = [o for o in dict.fromkeys(o for c in cand.values() for o in c) if o not in seen]
        got = rate(new, [sp.CENTRE], np.array([1.0]), sp.COARSE) if new else {}
        seen.update({o: got[o]["score"] for o in new})
        for n, c in cand.items():
            best = max(c, key=seen.get)
            if best == fronts[n]: ends.add(best)
            fronts[n] = best
        print(f"{sh} round {r + 1}: {len(seen)}, {time.time() - t0:.0f} s", flush=True)
    picks, sets = [], set()
    for o in sorted(seen, key=lambda o: -seen[o]):
        if frozenset(o) not in sets: sets.add(frozenset(o)); picks.append(o)
        if len(picks) == 10: break
    names = {TANK[sh]: "TANK", pure: "BURST", SHOWN[sh]: "shown him"}
    for late in ("Potency", "Divinity", "Wisdom"):                    # his idea: the shown build with one real burst item last
        for i in range(1, 6):
            o = tuple(x for j, x in enumerate(SHOWN[sh]) if j != i) + (late,)
            if pr.legal(o): names.setdefault(o, f"shown-{SHOWN[sh][i][:5]}")
    for i, o in enumerate(picks): names.setdefault(o, f"pick {i + 1}")
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen)); w = w / w.sum()
    out = {"tank": TANK[sh], "burst": pure, "settled": all(f in ends for f in fronts.values()), "builds": [{"name": n, "order": o} for o, n in names.items()]}
    for a in sp.ARMOR:
        K["enemy_item_armor_mult"] = a
        r = rate(list(names), scen, w, sp.FINE)
        T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
        print(f"## {sh} enemy Armor x{a} settled {out['settled']}: score | whole match burst% tough% | six items burst% tough% | seconds, burst per buy", flush=True)
        for b in sorted(out["builds"], key=lambda b: -r[b["order"]]["score"]):
            o = b["order"]; q = r[o]
            mean = lambda f: float(np.array([f(x) for x in T[o]]) @ w)
            q["s"] = [mean(lambda x: x[i][0]["s"]) for i in range(6)]; q["big"] = [mean(lambda x: x[i][0]["burst3_big"]) for i in range(6)]
            b[f"armor_{a:g}"] = q; sheet = {k: mean(lambda x: x[5][0]["sheet"][k]) for k in ("Health", "Armor", "Haste", "Power")}
            print(f"  {b['name']:12s} {q['score']:4.0f} | {q['whole'][0]:4.0f} {q['whole'][1]:4.0f} | {q['full'][0]:4.0f} {q['full'][1]:4.0f} | " + " ".join(f"{x:.1f}" for x in q["s"]) + " | " + " ".join(f"{x:.2f}" for x in q["big"])
                  + " | " + " ".join(f"{k}{v:.0f}" for k, v in sheet.items()) + " | " + " > ".join(o), flush=True)
    json.dump(out, open(os.path.join(pr.gamedata.ROOT, "results", f"{OUT}_{sh}.json"), "w", encoding="utf8", newline="\n"), indent=1)
    print(f"{sh}: {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    sp.quiet(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
    for sh in sys.argv[1].split(","): main(sh)
    sp.parallel.shutdown()
