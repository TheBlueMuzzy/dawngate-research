# Muzzy's notes on the 9 new builds (2026-12-26): Destruction first feels wrong on tanks and bruisers; tanks want to live and cast, not to kill.
# python tools/playstyle_rework.py <shaper:style | all> [workers, 20]   -> results/rework_<shaper>_<style>.json
# Why Destruction came first: every judge in playstyle_search.py, also the tank one, asked "does he win a 1v1 kill?". Muzzy: "your sim should care
# about what I told you to care about ... based on intention in the game. sometimes it's just survive. sometimes that means killing them first,
# sometimes that means not letting them play (CC), sometimes that means being able to get in and out". So every style gets the tests of its intention:
#   SURVIVE   stand: two even enemies who can't die hit him, with his in-and-out rhythm, until he drops. live = seconds he lasts
#   DENY      in the same stand: cc = enemy-seconds he takes away (a stunned enemy really stops hitting; a root counts half, a slow half its %)
#             and casts = Q + W + E he gets off
#   BURN      in the same stand: burn = damage his burn items do before he drops
#   KILL      burst = share of an enemy's Health gone in the first 3 s, no backing off (mean of a normal enemy and one with twice the Health)
#   IN + OUT  dive = how many times an even enemy's damage he can take, kill him in one go AND walk 600 away while still being hit
#   kill, race, gank, reach = as in specialty_search.py.     All as logs against plain stats for the same Vim, all higher = better.
import os, sys, json, time, math
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import specialty_search as sp, search2 as s2, basic_builds as bb, late_game as lg, gamedata, sim, items as itm
import playstyle_search as ps
from freia_rhythm import RHYTHM
from knobs import KNOBS, enemy_damage_split

stat, count, burst = ps.stat, ps.count, ps.burst
total = lambda o, s: sum(stat(n, s) for n in o)
STAND_S, EXIT = 60.0, 600.0
OUT = "rework"                                       # results/<OUT>_<shaper>_<style>.json (tools/clock_search.py writes "clock")
SPEEDY = {"cc": 1.0, "live": 1.0, "casts": 0.5}
DOT = {"burn": 1.0, "live": 0.5}                     # burn already grows with how long he lives
BURST = {"burst": 1.0, "dive": 1.0, "gank": 0.5, "reach": 0.25}
ARMORED = {"burst": 1.0, "dive": 0.5, "race": 0.5, "live": 0.5}
GROWING = {"race": 1.0, "live": 0.5, "kill": 0.5}
HOPLITE = ({"Lifedrain_pct": 2.0, "Armor": 6.7, "Power": 4.4}, ("ravager", "hoplite"))      # his own page v2 (late_game.V2_PAGE)
BURNS = {"Decay", "Vengeance", "Glory"}
GROWS = {"Strife", "Decay", "Prosperity", "Rampancy", "Glory"}         # stacks on kills or time, or a % of max Health
MASTERY = {n for n in s2.LEGENDARY if stat(n, "Mastery") >= 15}

speedy = lambda o: "Destruction" not in o and total(o, "Haste") >= 80
def dots(o): return "Destruction" not in o and BURNS <= set(o)
def armored(o):                                      # Armor first, then Power, Health and Haste next to it
    return (burst(o) and "Destruction" not in o and stat(o[0], "Armor") > 0 and sum(stat(n, "Armor") > 0 for n in o[:3]) >= 2
            and total(o, "Armor") >= 220 and total(o, "Haste") >= 75 and total(o, "Health") >= 200)
def scaling(o): return o[0] == "Strife" and {"Decay", "Rampancy"} <= set(o) and count(o, GROWS) >= 4 and count(o, ps.TANKY) >= 3 and total(o, "Haste") >= 45 and "Destruction" not in o
def procs(o): return burst(o) and {"Conquest", "Potency"} <= set(o) and not (MASTERY - {"Potency"}) & set(o) and "Assimilation" not in o
def crit(o): return burst(o) and "Dominance" in o and total(o, "Mastery") >= 60 and count(o, sp.DRAIN) >= 1 and total(o, "Haste") >= 50

TANK_SEEDS = [("Subjugation", "Rebirth", "Equilibrium", "Faith", "Creation", "Defiance"), ("Equilibrium", "Vibrance", "Stability", "Rebirth", "Hope", "Influence")]
ARMOR_SEEDS = [("Ambition", "Preservation", "Equilibrium", "Judgement", "Subjugation", "Passion"), ("Passion", "Equilibrium", "Judgement", "Adamance", "Conquest", "Subjugation")]
DOT_SEEDS = [("Decay", "Glory", "Vengeance", "Faith", "Equilibrium", "Rampancy"), ("Decay", "Vengeance", "Passion", "Glory", "Rebirth", "Rampancy")]
STYLES = {f"{s}:speedy-cc-tank": (SPEEDY, speedy, TANK_SEEDS, None) for s in ("desecrator", "petrus", "salous", "freia")}
STYLES |= {k: (DOT, dots, DOT_SEEDS, None) for k in ("salous:dot-tank", "basko:dot-tank", "desecrator:dot")}
STYLES |= {f"{s}:armor-burst": (ARMORED, armored, ARMOR_SEEDS, HOPLITE) for s in ("basko", "salous", "petrus")}
STYLES |= {
    "basko:scaling-bruiser": (GROWING, scaling, [("Strife", "Decay", "Rampancy", "Prosperity", "Subjugation", "Rebirth"), ("Strife", "Decay", "Glory", "Ambition", "Rampancy", "Rebirth")], None),
    "freia:burst": (BURST, procs, [("Judgement", "Destruction", "Conquest", "Potency", "Passion", "Ambition"), ("Conquest", "Potency", "Judgement", "Destruction", "Wisdom", "Rampancy")], None),
    "viridian:burst": (BURST, crit, [("Conquest", "Ambition", "Divinity", "Passion", "Dominance", "Potency"), ("Destruction", "Conquest", "Potency", "Passion", "Dominance", "Divinity")], None),
}
EXTRA = {"viridian:burst": {"his 2014": ("Conquest", "Ambition", "Divinity", "Passion", "Dominance", "Potency")}}
STAND, GO, OLD_JOB = {"live", "casts", "burn", "cc"}, {"burst", "dive"}, sp.job
_YARD = {}


def stand(setup, ctx, check, dt):
    """Two even enemies on him who never die; he stays, in and out, until he drops."""
    eng = sim.make_engine(dict(setup, kills0=ctx["kills"]), level=ctx["level"], t=ctx["t"])
    foes = [lg.make_enemy(ctx["level"], check["enemy_vim"]) for _ in range(2)]
    k, (phys, magic) = check["dmg_mult"], enemy_damage_split()
    attack, power = foes[0].attack * k, foes[0].power * k
    magic_dps = magic * (attack + power) / foes[0].interval
    eng.enemies, eng.in_combat, eng.grass_share, eng.enemy_shapers_near = foes, False, 0.0, 2
    eng.out_of_combat_since = eng.last_taken = eng.t - 60
    eng.tick(0.0, eng.stats())
    first, start, burn, cc = eng.stats(), eng.t, [0.0], 0.0
    for i, f in enumerate(foes): f.immortal = f.credited = True; f.next_swing = start + i * f.interval / 2
    hit = eng.hit
    def counted(*a, **kw):
        d = hit(*a, **kw)
        if kw.get("procs") is False: burn[0] += d    # only burns and Glory's aura hit this way
        return d
    eng.hit = counted
    eng.start_fight(foes)
    r = RHYTHM
    while eng.hp > 0 and eng.t < start + STAND_S:
        eng.backed_off = (eng.t - start) % (r["in_s"] + r["out_s"]) >= r["in_s"] - 1e-9
        hurts = r["out_damage"] if eng.backed_off else 1.0
        for f in foes:
            f.attack, f.power, f.hp = attack * phys * hurts, power * phys * hurts, f.max_hp * 0.6
            if f.stunned_until > eng.t: f.next_swing = max(f.next_swing, f.stunned_until)
        eng.step(dt, r_policy="opener" if ctx["level"] >= 6 else None)
        for f in foes:
            if f.stunned_until > eng.t: cc += dt     # he can't play: no swings, no spells
            else:
                eng.take_magic(magic_dps * hurts * dt, eng.stats())
                cc += dt * (0.5 if f.rooted_until > eng.t else 0.5 * (f.slow_pct or 0) if f.slow_until > eng.t else 0.0)
    return {"s": eng.t - start, "n_casts": sum(eng.casts[a] for a in "QWE"), "burned": burn[0] / foes[0].max_hp, "cc_s": cc,
            "sheet": {"Health": first.max_hp, "Armor": first.armor, "MR": first.mr, "Haste": first.haste, "Power": first.power}}


def go(setup, check, dt):
    """One go, no backing off: (share of the enemy's Health gone in 3 s, damage multiple he survives with the walk out)."""
    old, KNOBS["fight_rhythm"] = KNOBS["fight_rhythm"], None
    try:
        k, pol = check["dmg_mult"], "opener" if check["level"] >= 6 else None
        one = lg.run_duel(setup, check, pol)
        eng = sim.make_engine(dict(setup, kills0=check["creature_kills"]), level=check["level"], t=check["game_time_s"])
        st, foe, (phys, magic) = eng.stats(), lg.make_enemy(check["level"], check["enemy_vim"]), enemy_damage_split()
        dps = k * (foe.attack + foe.power) / foe.interval * (phys * 100 / (100 + max(0, st.armor)) + magic * 100 / (100 + max(0, st.mr)))
        walk = 0.65 * dps * EXIT / st.move / st.max_hp
        return one["burst3"], sp.solve(lambda m: sp.margin(lg.run_duel(setup, dict(check, dmg_mult=k * m), pol)) - m * walk)
    finally:
        KNOBS["fight_rhythm"] = old


def job(cand, ref, ctx, need, dt, mix):
    KNOBS["dt"], KNOBS["enemy_magic_share"] = dt, mix
    want = set(KNOBS["rework_judge"])
    out = OLD_JOB(cand, ref, ctx, need, dt, mix) if want - STAND - GO else {}
    key = json.dumps([ref["shaper"], ctx, dt, mix, KNOBS["enemy_item_armor_mult"], sorted(want)], sort_keys=True)
    KNOBS["dt"] = dt
    if key not in _YARD:
        checks = s2._ref(ref, ctx, ("kill", "gank", "reach"))[0]
        KNOBS["dt"] = dt
        _YARD[key] = (checks, stand(ref, ctx, checks[0], dt) if want & STAND else None, [go(ref, c, dt) for c in checks] if want & GO else None)
    checks, st, gone = _YARD[key]
    if want & STAND:
        c = stand(cand, ctx, checks[0], dt)
        out |= dict(c, live=math.log(c["s"] / st["s"]), casts=math.log((c["n_casts"] + 1) / (st["n_casts"] + 1)),
                    cc=math.log((c["cc_s"] + 0.5) / (st["cc_s"] + 0.5)), burn=math.log(max(c["burned"], 0.02)))
    if want & GO:
        c = [go(cand, x, dt) for x in checks]
        out |= {"burst": float(np.mean([math.log(a[0] / b[0]) for a, b in zip(c, gone)])), "dive": math.log(c[0][1] / gone[0][1]), "burst3": c[0][0], "burst3_big": c[1][0], "dive_x": c[0][1]}
    return out


def legal(o):
    """Six different items; the same UNIQUE passive twice is a waste, but passives the game marks as stacking may share a build
    (Preservation + Adamance, Prosperity + Rampancy). The sim counts a shared one once, except Vanguard: a little too low, never too high."""
    names = [p["name"] for n in o for p in itm.item(n)["passives"] if p.get("type") != "stacking"]
    return len(set(o)) == 6 and len(names) == len(set(names))


def neighbours(o, rule):
    out = [o[:i] + (n,) + o[i + 1:] for i in range(6) for n in s2.LEGENDARY if n not in o]
    for i in range(6):
        for j in range(i + 1, 6):
            x = list(o); x[i], x[j] = x[j], x[i]; out.append(tuple(x))
    return [x for x in out if legal(x) and rule(x)]


def search(which):
    t0 = time.time()
    (judge, rule, seeds, page), (sh, style) = STYLES[which], which.split(":")
    setup, curves = s2.shaper_setup(sh), bb.tree_curves(sh)[0]
    if page: setup = dict(setup, page=dict(page[0]), passive=page[1])
    standing = bool(STAND & set(judge))
    sp.job, KNOBS["rework_judge"] = job, sorted(judge)
    KNOBS["fight_rhythm"], KNOBS["enemy_item_armor_mult"] = RHYTHM, sp.SEARCH_ARMOR
    for o in seeds: assert rule(o) and legal(o), (which, o)
    fronts, ends, seen, cache = dict(enumerate(seeds)), set(), {}, {}
    for r in range(sp.ROUNDS + 3):
        cand = {n: [cur] + neighbours(cur, rule) for n, cur in fronts.items() if cur not in ends}
        if not cand: break
        new = list(dict.fromkeys(o for c in cand.values() for o in c if o not in seen))
        for o, sc in sp.play(cache, setup, curves, new, [sp.CENTRE], sp.COARSE).items(): seen[o] = sp.score(sc[0], judge)
        for n, c in cand.items():
            best = max(c, key=seen.get)
            if best == fronts[n]: ends.add(best)
            fronts[n] = best
        print(f"{which} round {r + 1}: {len(seen)}, {time.time() - t0:.0f} s", flush=True)
    picks, sets = [], set()
    for o in sorted(seen, key=lambda o: -seen[o]):
        if frozenset(o) not in sets: sets.add(frozenset(o)); picks.append(o)
        if len(picks) == 8: break
    names = {}
    coach = json.load(open(os.path.join(gamedata.ROOT, "tools/live_coach/playstyles.json"), encoding="utf8"))[sh]
    old = next((s["full"] for s in coach if s["id"] == style), None)
    if old: names[tuple(old)] = "OLD"
    for n, o in EXTRA.get(which, {}).items(): names.setdefault(o, n)
    for i, o in enumerate(picks): names.setdefault(o, f"pick {i + 1}")
    if judge is not BURST and "Destruction" not in picks[0]: names.setdefault(("Destruction",) + picks[0][:5], "Destr. 1st")      # what his rule costs or saves
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    out = {"style": which, "judge": judge, "page": page, "settled": all(f in ends for f in fronts.values()), "climbs": [[list(f), seen[f]] for f in fronts.values()], "finalists": {n: {"order": list(o)} for o, n in names.items()}}
    for a in sp.ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
        mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
        cols = [c for c in ("s", "n_casts", "cc_s", "burned", "burst3", "burst3_big", "dive_x", "ttk", "race_x") if c in T[picks[0]][0][0][0]]
        print(f"{which} enemy Armor x{a}, settled {out['settled']}: score | parts {list(judge)} | per buy: {cols}", flush=True)
        for o in sorted(names, key=lambda o: -mean(o, lambda b: sp.score(b, judge))):
            parts = {q: mean(o, lambda b: sp.score(b, {q: 1})) for q in judge}
            per = {k: [mean(o, lambda b: b[i][0][k]) for i in range(6)] for k in cols}
            row = {"score": mean(o, lambda b: sp.score(b, judge)), **parts, "per_buy": per}
            if standing: row["sheet"] = {k: mean(o, lambda b: b[5][0]["sheet"][k]) for k in ("Health", "Armor", "MR", "Haste", "Power")}
            out["finalists"][names[o]][f"armor_{a:g}"] = row
            print(f"  {names[o]:10s} {row['score']:+.3f} | " + " ".join(f"{v:+.2f}" for v in parts.values()) + " | " + " | ".join(" ".join(f"{x:.1f}" if k in ("s", "n_casts", "cc_s", "ttk") else f"{x:.2f}" for x in v) for k, v in per.items())
                  + (" | " + " ".join(f"{k}{v:.0f}" for k, v in row["sheet"].items()) if standing else "") + f" | {' > '.join(o)}", flush=True)
    json.dump(out, open(os.path.join(gamedata.ROOT, "results", f"{OUT}_{sh}_{style}.json"), "w", encoding="utf8", newline="\n"), indent=1)
    print(f"{which}: {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    which = list(STYLES) if sys.argv[1] == "all" else sys.argv[1].split(",")
    for w in which:                                  # a fresh pool per style (the workers pick up the right job by name)
        sp.quiet(int(sys.argv[2]) if len(sys.argv) > 2 else 20)
        search(w)
        sp.parallel.shutdown(); sp.parallel._POOL = None
