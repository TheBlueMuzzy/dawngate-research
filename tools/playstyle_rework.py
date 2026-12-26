# Muzzy's notes on the 9 new builds (2026-12-26): Destruction first feels wrong on tanks and bruisers; tanks want to live and cast, not to kill.
# python tools/playstyle_rework.py <shaper:style | all> [workers, 20]   -> results/rework_<shaper>_<style>.json
# Why Destruction came first: every judge in playstyle_search.py, also the tank one, asked "does he win a 1v1 kill?". New here, the "stand" test:
# an enemy that can't die hits him twice as hard as an even one (two people on him), with his measured in-and-out rhythm, until he drops.
#   live = seconds he lasts · casts = Q + W + E he gets off before that · burn = damage his burn items do before that   (as logs against plain stats)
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
CROWD, STAND_S = 2.0, 60.0
SPEEDY = {"casts": 1.0, "live": 1.0}                 # his words: abilities as much as possible while surviving, no care for damage
DOT = {"burn": 1.0, "live": 0.5}                     # burn = how hard it burns x how long he lives; then living again
ARMORED = {"kill": 1.0, "race": 1.0, "gank": 0.5, "reach": 0.25}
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
ARMOR_SEEDS = [("Ambition", "Preservation", "Conquest", "Passion", "Equilibrium", "Justice"), ("Passion", "Equilibrium", "Judgement", "Adamance", "Conquest", "Subjugation")]
DOT_SEEDS = [("Decay", "Glory", "Vengeance", "Faith", "Equilibrium", "Rampancy"), ("Decay", "Vengeance", "Passion", "Glory", "Rebirth", "Rampancy")]
STYLES = {f"{s}:speedy-cc-tank": (SPEEDY, speedy, TANK_SEEDS, None) for s in ("desecrator", "petrus", "salous", "freia")}
STYLES |= {k: (DOT, dots, DOT_SEEDS, None) for k in ("salous:dot-tank", "basko:dot-tank", "desecrator:dot")}
STYLES |= {f"{s}:armor-burst": (ARMORED, armored, ARMOR_SEEDS, HOPLITE) for s in ("basko", "salous", "petrus")}
STYLES |= {
    "basko:scaling-bruiser": (ps.TOUGH, scaling, [("Strife", "Decay", "Rampancy", "Prosperity", "Subjugation", "Rebirth"), ("Strife", "Decay", "Glory", "Ambition", "Rampancy", "Rebirth")], None),
    "freia:burst": (ps.KILL, procs, [("Judgement", "Destruction", "Conquest", "Potency", "Passion", "Ambition"), ("Conquest", "Potency", "Judgement", "Destruction", "Wisdom", "Rampancy")], None),
    "viridian:burst": (ps.KILL, crit, [("Conquest", "Ambition", "Divinity", "Passion", "Dominance", "Potency"), ("Destruction", "Conquest", "Potency", "Passion", "Dominance", "Judgement")], None),
}
EXTRA = {"viridian:burst": {"his 2014": ("Conquest", "Ambition", "Divinity", "Passion", "Dominance", "Potency")}}
STAND = {"live", "casts", "burn"}
_YARD = {}


def stand(setup, ctx, check, dt):
    """He stays in while CROWD x an even enemy's damage hits him; the enemy never dies."""
    KNOBS["dt"] = dt
    eng = sim.make_engine(dict(setup, kills0=ctx["kills"]), level=ctx["level"], t=ctx["t"])
    tgt = lg.make_enemy(ctx["level"], check["enemy_vim"])
    k = check["dmg_mult"] * CROWD
    phys, magic = enemy_damage_split()
    attack, power = tgt.attack * k, tgt.power * k
    magic_dps = magic * (attack + power) / tgt.interval
    tgt.immortal = tgt.credited = True
    eng.enemies, eng.in_combat, eng.grass_share, eng.enemy_shapers_near = [tgt], False, 0.0, 2
    eng.out_of_combat_since = eng.last_taken = eng.t - 60
    eng.tick(0.0, eng.stats())
    first = eng.stats()
    start, tgt.next_swing, burn = eng.t, eng.t, [0.0]
    hit = eng.hit
    def counted(*a, **kw):
        d = hit(*a, **kw)
        if kw.get("procs") is False: burn[0] += d    # only burns and Glory's aura hit this way
        return d
    eng.hit = counted
    eng.start_fight([tgt])
    r = RHYTHM
    while eng.hp > 0 and eng.t < start + STAND_S:
        eng.backed_off = (eng.t - start) % (r["in_s"] + r["out_s"]) >= r["in_s"] - 1e-9
        hurts = r["out_damage"] if eng.backed_off else 1.0
        tgt.attack, tgt.power = attack * phys * hurts, power * phys * hurts
        tgt.hp = tgt.max_hp * 0.6
        eng.step(dt, r_policy="opener" if ctx["level"] >= 6 else None)
        eng.take_magic(magic_dps * hurts * dt, eng.stats())
    return {"s": eng.t - start, "casts": sum(eng.casts[a] for a in "QWE"), "burn": burn[0], "enemy_hp": tgt.max_hp,
            "sheet": {"Health": first.max_hp, "Armor": first.armor, "MR": first.mr, "Haste": first.haste, "Power": first.power}}


def stand_job(cand, ref, ctx, need, dt, mix):
    KNOBS["dt"], KNOBS["enemy_magic_share"] = dt, mix
    key = json.dumps([ref["shaper"], ctx, dt, mix, KNOBS["enemy_item_armor_mult"]], sort_keys=True)
    if key not in _YARD:
        check = s2._ref(ref, ctx, ("kill",))[0][0]
        _YARD[key] = (check, stand(ref, ctx, check, dt))
    check, raw = _YARD[key]
    c = stand(cand, ctx, check, dt)
    return dict(c, live=math.log(c["s"] / raw["s"]), casts=math.log(max(1, c["casts"]) / max(1, raw["casts"])),
                burn=math.log(max(c["burn"] / c["enemy_hp"], 0.02)), n_casts=c["casts"], burned=c["burn"] / c["enemy_hp"])


def neighbours(o, rule):
    out = [o[:i] + (n,) + o[i + 1:] for i in range(6) for n in s2.LEGENDARY if n not in o]
    for i in range(6):
        for j in range(i + 1, 6):
            x = list(o); x[i], x[j] = x[j], x[i]; out.append(tuple(x))
    return [x for x in out if s2.legal(x, {"pool": None}) and rule(x)]


def search(which):
    t0 = time.time()
    (judge, rule, seeds, page), (sh, style) = STYLES[which], which.split(":")
    setup, curves = s2.shaper_setup(sh), bb.tree_curves(sh)[0]
    if page: setup = dict(setup, page=dict(page[0]), passive=page[1])
    standing = bool(STAND & set(judge))
    old_job = sp.job
    if standing: sp.job = stand_job
    KNOBS["fight_rhythm"], KNOBS["enemy_item_armor_mult"] = RHYTHM, sp.SEARCH_ARMOR
    for o in seeds: assert rule(o) and s2.legal(o, {"pool": None}), (which, o)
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
    if old and "Destruction" not in old[:1] and standing is False: pass
    for n, o in EXTRA.get(which, {}).items(): names.setdefault(o, n)
    for i, o in enumerate(picks): names.setdefault(o, f"pick {i + 1}")
    if judge is not ps.KILL: names.setdefault(("Destruction",) + picks[0][:5], "Destr. 1st")      # what his rule costs or saves
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    out = {"style": which, "judge": judge, "page": page, "settled": all(f in ends for f in fronts.values()), "climbs": [[list(f), seen[f]] for f in fronts.values()], "finalists": {n: {"order": list(o)} for o, n in names.items()}}
    for a in sp.ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = sp.play(cache, setup, curves, list(names), scen, sp.FINE)
        mean = lambda o, f: float(np.array([f(b) for b in T[o]]) @ w)
        cols = ("s", "n_casts", "burned") if standing else ("ttk", "race_x")
        print(f"{which} enemy Armor x{a}, settled {out['settled']}: score | parts {list(judge)} | per buy: {cols}", flush=True)
        for o in sorted(names, key=lambda o: -mean(o, lambda b: sp.score(b, judge))):
            parts = {q: mean(o, lambda b: sp.score(b, {q: 1})) for q in judge}
            per = {k: [mean(o, lambda b: b[i][0][k]) for i in range(6)] for k in cols}
            row = {"score": mean(o, lambda b: sp.score(b, judge)), **parts, "per_buy": per}
            if standing: row["sheet"] = {k: mean(o, lambda b: b[5][0]["sheet"][k]) for k in ("Health", "Armor", "MR", "Haste", "Power")}
            out["finalists"][names[o]][f"armor_{a:g}"] = row
            print(f"  {names[o]:10s} {row['score']:+.3f} | " + " ".join(f"{v:+.2f}" for v in parts.values()) + " | " + " | ".join(" ".join(f"{x:.1f}" if k != "race_x" else f"{x:.2f}" for x in v) for k, v in per.items())
                  + (" | " + " ".join(f"{k}{v:.0f}" for k, v in row["sheet"].items()) if standing else "") + f" | {' > '.join(o)}", flush=True)
    json.dump(out, open(os.path.join(gamedata.ROOT, "results", f"rework_{sh}_{style}.json"), "w", encoding="utf8", newline="\n"), indent=1)
    sp.job = old_job
    print(f"{which}: {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    which = list(STYLES) if sys.argv[1] == "all" else sys.argv[1].split(",")
    for w in which:                                  # a fresh pool per style (the workers pick up the right job by name)
        sp.quiet(int(sys.argv[2]) if len(sys.argv) > 2 else 20)
        search(w)
        sp.parallel.shutdown(); sp.parallel._POOL = None
