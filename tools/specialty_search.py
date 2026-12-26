# The best build for a shaper's specialty, where a kill only counts if he lives to get it.
# python tools/specialty_search.py viridian|freia|salous [workers, 6]   -> results/specialty_<shaper>.json
# Muzzy 2026-12-25: "kill builds are fragile, so if they are too easy to kill, they won't be able to kill. so while they may have
# a low ttk, it may not be as viable as a slightly more surviveable build."
# The old kill judge (viridian_kill_search.py) kept the clock running after he was dead. Here two numbers lead:
#   kill = how much sooner the enemy dies than with plain stats for the same Vim (as a log: twice as fast = +0.69)
#   race = how many times the even enemy's damage he can take and still finish the kill (as a log: 2x = +0.69, dead first = below 0)
#          mean of a normal enemy and one with twice the Health
# Since 2026-12-26 race plays the whole loop, not one fight (Muzzy asked for it): 43% the first fight alone ("fresh"), 57% fight, walk
# or farm, then fight again at the Health he has left ("again"). The shares are measured from his matches, see HURT below.
# Search as in viridian_kill_search.py: climb from several builds, then the finalists play 27 situations at three enemy Armor levels.
import os, sys, json, time, ctypes, math
from concurrent.futures import ProcessPoolExecutor
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import search2 as s2, basic_builds as bb, late_game as lg, gamedata, parallel, sim, evaluate as ev
from knobs import KNOBS

NEED = ("kill", "race", "gank", "reach")
GOALS = {
    "kill": {"kill": 1.0, "race": 0.5, "gank": 0.5, "reach": 0.25},          # assassin: speed leads, living through it is half
    "onhit": {"race": 1.0, "kill": 0.5, "gank": 0.5, "reach": 0.25},         # attack speed + on-hit + sustain: outlast them
}
# "attack speed sustain on hit" (Muzzy): at least 4 of the 6 from these, and at least one with Lifedrain
ONHIT = {"Ruin", "Finesse", "Fate", "Zeal", "Furor", "Insight", "Resonance", "Betrayal", "Ambition", "Voracity", "Creation", "Vengeance", "Conquest"}
DRAIN = {"Ambition", "Voracity", "Passion", "Assimilation"}
BUILDS = {
    "viridian": {"coach now": ("Destruction", "Conquest", "Judgement", "Passion", "Potency", "Dominance"),
                 "kill plan": ("Destruction", "Conquest", "Judgement", "Decay", "Potency", "Dominance"),
                 "his 2014": ("Conquest", "Ambition", "Divinity", "Passion", "Dominance", "Potency"),
                 "guide": ("Conquest", "Ambition", "Creation", "Subjugation", "Betrayal", "Equilibrium")},
    "freia": {"coach now": ("Ambition", "Strife", "Ruin", "Hope", "Voracity", "Finesse"),
              "live guide": ("Voracity", "Ambition", "Creation", "Justice", "Zeal", "Rebirth"),
              "basic": ("Ambition", "Strife", "Equilibrium", "Voracity", "Judgement", "Valor"),
              "on-hit seed": ("Ambition", "Finesse", "Voracity", "Ruin", "Betrayal", "Zeal"),
              "kill seed": ("Destruction", "Conquest", "Judgement", "Decay", "Potency", "Dominance")},
    "salous": {"coach now": ("Destruction", "Decay", "Conquest", "Judgement", "Assimilation", "Pain"),
               "guide": ("Judgement", "Strife", "Conquest", "Ambition", "Rampancy", "Justice"),
               "suggested": ("Vengeance", "Passion", "Betrayal", "Ambition", "Adamance", "Conquest"),
               "on-hit seed": ("Ambition", "Conquest", "Vengeance", "Voracity", "Ruin", "Finesse"),
               "kill seed": ("Destruction", "Conquest", "Judgement", "Decay", "Potency", "Dominance")},
}
SEARCH_ARMOR, ARMOR = 0.4, (0.0, 0.4, 1.0)     # share of the sim enemy's bought Armor; 0.4 = the enemies of his match
COARSE, FINE = (0.05,), (0.025,)
CENTRE = {"mix": s2.centre_mix(), "enemy": 1.0, "timing": 1.0}
ROUNDS, FINAL = 9, 5
_YARD = {}


def quiet(workers):
    """He may be playing: a few cores only, at below-normal priority (the workers inherit it)."""
    if os.name == "nt":
        k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass(ctypes.c_void_p(k32.GetCurrentProcess()), 0x4000)
    def pool():
        if parallel._POOL is None:
            parallel._POOL = ProcessPoolExecutor(max_workers=workers)
        return parallel._POOL
    parallel.pool = pool


def margin(r):
    """Health left at the end; below 0 once he touched 0 on the way (Lifedrain can't bring him back from the dead)."""
    return r["margin"] if r["lowest"] > 0 else min(r["margin"], r["lowest"], -0.001)


def solve(run):
    """The enemy damage multiple where run(multiple) crosses 0. It falls steadily with enemy damage, but not in a
    straight line: close in on the zero from both sides."""
    lo = hi = (1.0, run(1.0))
    while lo[1] < 0 and lo[0] > 0.15:
        hi, lo = lo, (lo[0] / 1.7, run(lo[0] / 1.7))
    while hi[1] > 0 and hi[0] < 8:
        lo, hi = hi, (hi[0] * 1.7, run(hi[0] * 1.7))
    if lo[1] < 0 or hi[1] > 0:                                # off the scale
        return lo[0] if lo[1] < 0 else hi[0]
    for i in range(6):
        share = lo[1] / max(1e-9, lo[1] - hi[1]) if i % 2 == 0 else 0.5
        m = lo[0] + (hi[0] - lo[0]) * share
        x = (m, run(m))
        if abs(x[1]) < 0.02:
            return m
        lo, hi = (x, hi) if x[1] > 0 else (lo, x)
    return (lo[0] + hi[0]) / 2


def fighter(setup, check, dt):
    """fight(damage multiple, start Health) -> Health left, with the R timing that is better in an even fight."""
    KNOBS["dt"] = dt
    k = check["dmg_mult"]
    run = lambda m, hp, p: margin(lg.run_duel(setup, dict(check, dmg_mult=k * m, start_hp=hp), p))
    pol = max(("finisher", "opener") if check["level"] >= 6 else (None,), key=lambda p: run(1.0, 1.0, p))
    return lambda m, hp=1.0: run(m, hp, pol)


def race(setup, check, dt):
    """The enemy damage multiple at which he ends at 0 Health just as the enemy dies."""
    return solve(fighter(setup, check, dt))


# Between two fights (tools/fight_gaps.py: 111 gaps in his 5 recorded matches) he recalls or dies 43% of the time, so the next
# fight starts full. Else he fights again about 28 s later. Camps on the way: before 18 min none 50%, one 25%, about three 25%; later none.
HURT, WALK_S, LATE_S = 0.57, 28.0, 1080
EARLY_GAPS, LATE_GAPS = {0: 0.5, 1: 0.25, 3: 0.25}, {0: 1.0}
STARTS = (0.15, 0.55)


def refill(cand, ctx, dt):
    """{camps on the way: function(Health share after a fight) -> Health share at the next one}."""
    KNOBS["dt"] = dt
    eng = sim.make_engine(cand, level=ctx["level"], t=ctx["t"])
    eng.in_combat, eng.out_of_combat_since, eng.hp = False, eng.t, 1.0
    eng.wait(WALK_S)
    rest = eng.hp / eng.stats().max_hp                        # what walking alone gives back
    out = {0: lambda h: min(1.0, h + rest)}
    most = max(gaps_at(ctx["t"]))
    if not most:
        return out
    make, camps, pigs, runs = sim.make_engine, sim.camps_for, KNOBS["pigs_after_clear"], []
    for h in STARTS:
        def hurt(*a, **k):
            e = make(*a, **k); e.hp = h * e.stats().max_hp
            return e
        sim.make_engine, sim.camps_for, KNOBS["pigs_after_clear"] = hurt, lambda s: camps(s)[:most], False
        try:
            r = sim.run_clear(dict(cand, tactic="all_in"), start_level=ctx["level"], start_time=ctx["t"])
        finally:
            sim.make_engine, sim.camps_for, KNOBS["pigs_after_clear"] = make, camps, pigs
        runs.append([x["hp"] / r["max_hp"] for x in r["log"]])
    for n in gaps_at(ctx["t"]):
        if n:                                                 # a straight line through the two starts; never worse than walking past the camp
            a, b = runs[0][n - 1], runs[1][n - 1]
            out[n] = lambda h, a=a, b=b: min(1.0, max(h + rest, a + (b - a) * (h - STARTS[0]) / (STARTS[1] - STARTS[0])))
    return out


def gaps_at(t):
    return LATE_GAPS if t >= LATE_S else EARLY_GAPS


def loop(fight, fill):
    """The enemy damage multiple at which he survives a fight, the gap, and the next fight at the Health he has left."""
    def two(m):
        left = fight(m)
        return left if left <= 0 else fight(m, fill(left))
    return solve(two)


def job(cand, ref, ctx, need, dt, mix):
    KNOBS["dt"], KNOBS["enemy_magic_share"] = dt, mix
    key = json.dumps([ref["shaper"], ctx, dt, mix, KNOBS["enemy_item_armor_mult"]], sort_keys=True)
    if key not in _YARD:
        checks, raw = s2._ref(ref, ctx, ("kill", "gank", "reach"))
        _YARD[key] = (checks, raw)
    checks, raw = _YARD[key]
    c = s2._raw(cand, ctx, checks, ("kill", "gank", "reach"))
    fights, fill, gaps = [fighter(cand, x, dt) for x in checks], refill(cand, ctx, dt), gaps_at(ctx["t"])
    races = [solve(f) for f in fights]
    loops = {n: [loop(f, fill[n]) for f in fights] for n in gaps}
    fresh = float(np.mean([math.log(r) for r in races]))
    again = sum(w * float(np.mean([math.log(r) for r in loops[n]])) for n, w in gaps.items())
    return {"kill": math.log(raw["ttk"] / max(1e-6, c["ttk"])), "race": (1 - HURT) * fresh + HURT * again, "fresh": fresh, "again": again,
            "gank": ev.gank_part(c["gank"], raw["gank_ref"]), "reach": raw["walk_s"] / max(1e-6, c["walk_s"]) - 1.0,
            "ttk": c["ttk"], "race_x": races[0], "loop_x": {str(n): v[0] for n, v in loops.items()},
            "heal": {str(n): f(0.35) for n, f in fill.items()}}         # Health at the next fight after ending one at 35%


def play(cache, setup, curves, orders, scen, steps):
    """{order: [per situation: [(numbers, weight, second) per buy]]}. A state two builds share is played once."""
    plan, todo, a = [], {}, KNOBS["enemy_item_armor_mult"]
    for o in orders:
        for sc in scen:
            cps, jobs = s2.build_jobs(setup, list(o), curves, f"specialty_{setup['shaper']}_{a}", NEED, sc, steps)
            keys = [json.dumps([a, j[0]["items"], j[0].get("bought_at"), j[2], j[4], j[5]], sort_keys=True) for j in jobs]
            todo.update({k: j for k, j in zip(keys, jobs) if k not in cache})
            plan.append((o, cps, keys))
    if todo:
        cache.update(zip(todo, s2.pmap(job, list(todo.values()))))
    out = {}
    for o, cps, keys in plan:
        out.setdefault(o, []).append([(cache[k], cp["weight"], cp["t"]) for cp, k in zip(cps, keys)])
    return out


def score(buys, judge):
    return sum(w * s2.combine(c, judge) for c, w, _ in buys) / sum(w for _, w, _ in buys)


def fits(o, goal):
    return s2.legal(o, {"pool": None}) and (goal != "onhit" or (len(ONHIT & set(o)) >= 4 and DRAIN & set(o)))


def neighbours(o, goal):
    out = [o[:i] + (n,) + o[i + 1:] for i in range(6) for n in s2.LEGENDARY if n not in o]
    for i in range(6):
        for j in range(i + 1, 6):
            x = list(o); x[i], x[j] = x[j], x[i]; out.append(tuple(x))
    return [x for x in out if fits(x, goal)]


if __name__ == "__main__":
    sh, workers = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6
    quiet(workers)
    t0 = time.time()
    setup, curves = s2.shaper_setup(sh), bb.tree_curves(sh)[0]
    named, cache = BUILDS[sh], {}
    KNOBS["enemy_item_armor_mult"] = SEARCH_ARMOR
    past = os.path.join(gamedata.ROOT, "results", f"specialty_{sh}.json")
    earlier = json.load(open(past, encoding="utf8")) if os.path.exists(past) else None
    out = {"shaper": sh,"judges": GOALS, "tie": s2.TIE, "goals": {}}
    finals = {}
    for goal in (["kill"] if sh == "viridian" else ["onhit", "kill"]):
        judge, seen, ends = GOALS[goal], {}, set()
        fronts = {n: o for n, o in named.items() if fits(o, goal)}
        if earlier:                                           # an earlier run's climbs: go on from where they stopped
            fronts |= {n: tuple(o) for n, (o, _) in earlier["goals"][goal]["climbs"].items()}
        for r in range(ROUNDS):
            cand = {n: [cur] + neighbours(cur, goal) for n, cur in fronts.items() if cur not in ends}
            if not cand: break
            new = list(dict.fromkeys(o for c in cand.values() for o in c if o not in seen))
            for o, sc in play(cache, setup, curves, new, [CENTRE], COARSE).items():
                seen[o] = score(sc[0], judge)
            for n, c in cand.items():
                best = max(c, key=seen.get)
                if best == fronts[n]: ends.add(best)
                fronts[n] = best
            print(f"{goal} round {r + 1}: {len(seen)} builds, best {max(seen.values()):+.3f}, {time.time() - t0:.0f} s", flush=True)
        picks, sets = [], set()
        for o in sorted(seen, key=lambda o: -seen[o]):
            if frozenset(o) not in sets:
                sets.add(frozenset(o)); picks.append(o)
            if len(picks) == FINAL: break
        finals[goal] = picks
        out["goals"][goal] = {"settled": all(f in ends for f in fronts.values()), "climbs": {n: [list(f), seen[f]] for n, f in fronts.items()}}
    names = {o: n for n, o in named.items()}
    for g, ps in finals.items():
        for i, o in enumerate(ps): names.setdefault(o, f"{g} {i + 1}")
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen)); centre = next(i for i, s in enumerate(scen) if s["timing"] == 1.0 and s["enemy"] == 1.0)
    out["finalists"] = {n: {"order": list(o)} for o, n in names.items()}
    for a in ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = play(cache, setup, curves, list(names), scen, FINE)
        print(f"\nenemy Armor x{a}: " + " ".join(finals) + " score | kill race gank reach | share of moments he gets the kill alive: even enemy, 1.5x damage | seconds to kill per buy")
        for o, n in sorted(names.items(), key=lambda x: -np.array([score(b, GOALS[next(iter(finals))]) for b in T[x[0]]]) @ w):
            sc = {g: float(np.array([score(b, GOALS[g]) for b in T[o]]) @ w) for g in finals}
            parts = {q: float(np.array([score(b, {q: 1}) for b in T[o]]) @ w) for q in NEED}
            alive = {m: float(np.array([sum(wt * (c["race_x"] >= m) for c, wt, _ in b) / sum(wt for _, wt, _ in b) for b in T[o]]) @ w) for m in (1.0, 1.5)}
            ttk = [round(c["ttk"], 1) for c, _, _ in T[o][centre]]
            out["finalists"][n][f"armor_{a:g}"] = {"scores": sc, **parts, "alive_even": alive[1.0], "alive_1.5x": alive[1.5], "seconds": ttk,
                                                    "race_x": [round(c["race_x"], 2) for c, _, _ in T[o][centre]], "minutes": [round(t / 60, 1) for _, _, t in T[o][centre]]}
            print(f"  {n:12s} " + " ".join(f"{v:+.3f}" for v in sc.values()) + " | " + " ".join(f"{parts[q]:+.2f}" for q in NEED)
                  + f" | {alive[1.0]:4.0%} {alive[1.5]:4.0%} | {ttk} {' > '.join(o)}", flush=True)
    json.dump(out, open(os.path.join(gamedata.ROOT, "results", f"specialty_{sh}.json"), "w", encoding="utf8", newline="\n"), indent=1)
    print(f"{time.time() - t0:.0f} s")
    parallel.shutdown()
