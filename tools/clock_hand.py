# Versions of the clock_search.py winners that stay closest to Muzzy's builds, on the same judges and situations.
# python tools/clock_hand.py [workers, 8] (needs PYLIBS)   -> results/clock_hand.json
import os, sys, json, itertools
import clock_search as cs
import numpy as np
pr, sp, K = cs.pr, cs.sp, cs.pr.KNOBS
P = lambda s: tuple(s.split())
HAND = {
    "desecrator:speedy-cc-tank": [P("Defiance Rebirth Order Hope Equilibrium Influence"), P("Defiance Rebirth Order Equilibrium Hope Influence"), P("Defiance Rebirth Order Creation Hope Equilibrium"), P("Defiance Rebirth Hope Order Equilibrium Influence")],
    "petrus:speedy-cc-tank": [P("Defiance Hope Rebirth Order Equilibrium Creation"), P("Defiance Hope Rebirth Equilibrium Order Creation")],
    "petrus:scaling-bruiser": [P("Strife Judgement Rampancy Faith Decay Subjugation"), P("Strife Judgement Decay Rampancy Faith Subjugation"), P("Strife Judgement Rampancy Decay Faith Subjugation"), P("Strife Judgement Decay Subjugation Rampancy Faith")],
    "petrus:armor-bruiser": [P("Decay Judgement Ambition Adamance Defiance Equilibrium"), P("Decay Judgement Ambition Adamance Defiance Vengeance"), P("Decay Judgement Ambition Adamance Subjugation Defiance"), P("Decay Ambition Adamance Vengeance Defiance Subjugation"), P("Decay Ambition Adamance Defiance Vengeance Subjugation"), P("Decay Judgement Adamance Defiance Vengeance Ambition")],
    "petrus:burst": [P("Destruction Judgement Potency Divinity Conquest Rage"), P("Destruction Judgement Potency Conquest Divinity Rage"), P("Destruction Judgement Conquest Potency Divinity Rage"), P("Destruction Judgement Divinity Potency Conquest Rage"), P("Destruction Judgement Potency Divinity Justice Conquest")],
    "freia:speedy-sustain": [],
}
if __name__ == "__main__":
    out = {}
    for which, orders in HAND.items():
        sp.quiet(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
        judge, rule, _, page = cs.style(which); sh = which.split(":")[0]; now = tuple(cs.COACH[which]["full"])
        setup, curves = pr.s2.shaper_setup(sh), pr.bb.tree_curves(sh)[0]
        sp.job, K["rework_judge"], K["fight_rhythm"], K["enemy_item_armor_mult"] = pr.job, sorted(judge), pr.RHYTHM, sp.SEARCH_ARMOR
        cache = {}
        if not orders:                              # his own six in every order that keeps his rules: the best three
            every = [o for o in itertools.permutations(now) if rule(o)]
            T = sp.play(cache, setup, curves, every, [sp.CENTRE], sp.COARSE)
            orders = sorted(every, key=lambda o: -sp.score(T[o][0], judge))[:3]
        scen = pr.s2.scenarios_grid(); w = np.array(pr.s2.scen_weights(scen)); res = {o: [] for o in dict.fromkeys([now] + orders)}
        for a in sp.ARMOR:
            K["enemy_item_armor_mult"] = a
            T = sp.play(cache, setup, curves, list(res), scen, sp.FINE)
            for o in res: res[o].append([float(np.array([sp.score(b, j) for b in T[o]]) @ w) for j in [judge] + [{q: 1} for q in judge]])
        share = [x[1] for x in T[now][next(i for i, s in enumerate(scen) if s["enemy"] == s["timing"] == 1.0)]]
        print(f"## {which} {list(judge)}, how much each buy counts: {' '.join(f'{x / sum(share):.0%}' for x in share)}", flush=True)
        for o, r in res.items():
            m = np.mean(r, axis=0); out.setdefault(which, []).append({"order": o, "score": m[0], "by_armor": [x[0] for x in r]})
            print(f"  {'NOW' if o == now else '   '} {m[0]:+.3f} ({' '.join(f'{x[0]:+.2f}' for x in r)}) {' '.join(f'{x:+.2f}' for x in m[1:])} rule {bool(rule(o))} legal {pr.legal(o)} {' > '.join(o)}", flush=True)
        sp.parallel.shutdown(); sp.parallel._POOL = None
    json.dump(out, open(os.path.join(cs.ROOT, "results/clock_hand.json"), "w", encoding="utf8", newline="\n"), indent=1)
