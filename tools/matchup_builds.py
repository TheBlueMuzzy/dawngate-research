"""Sim 2.0 step (h): MATCHUP BUILDS. "What should this jungler buy against
THIS enemy team?" for all six junglers, as a table the Live Coach can look up.

Muzzy (ROADMAP Next #2): humans buy Armor heavier when an enemy physical
shaper is "popping off" (MR the same vs magic), but inside their role. Rage
is bought in answer to Armor stacking. Junglers duel more than most.

1. Enemy team archetypes (data/matchup.json): the step (e1b) sampler's 40
   comps, each classified by plain rules (coach_lookup.classify_comp):
   physical-heavy, magic-heavy, burst-heavy, cc-heavy, tanky, balanced. An
   archetype = the comps that fit it (a comp can fit several).
2. The fights against an archetype (knob "matchup", search2.matchup_duel):
   the duel is fought against the archetype's real enemy kits, weighted by
   how often each appears in its comps (the 8 most frequent). Each kit's
   item Armor / MR react to our jungler's damage type by role and by phase
   (x1 at 9:00 -> its peak by 25:00). Each kit gets the extra vim that makes
   a plain-stat shaper end that duel even (calibrate), reaction included,
   so a reacting enemy leans its stats to resists instead of being richer.
   The gank meets the archetype's damage mix (the roster-average lane, as in
   step g); reach is unchanged. The grid: the archetype's own mix x enemy
   behind / even / ahead x our buys late / on time / early x 3 sim steps
   (27 states).
3. Per (shaper, archetype, weights): the step (g) method: worth on his curve
   against that archetype, the two-stage search, the climb (every slot tried
   at its buy time), then the seed check with his basic build + every known
   build (results/basic_builds/seeds.json: the suggested build made legal,
   step g's builds, the live guide's). The answer: the final build if it
   beats the basic build on the same grid by more than the tie, else TIE
   (keep the basic build).
4. Pierce items (Rage and every Armor / MR cutter): each one in the answer
   build and the basic build is moved to every slot and judged on the grid,
   against the archetype and against the step (g) average enemy.

    python tools/matchup_builds.py --archetypes                  the archetypes and their kits
    python tools/matchup_builds.py --calib basko ...             the even-duel calibration (fast)
    python tools/matchup_builds.py basko:physical_heavy ...      cells (both weightings; resumable)
    python tools/matchup_builds.py --baseline basko ...          pierce positions vs the average enemy
    python tools/matchup_builds.py --report                      results/matchup_builds.md + .json
Use PYTHONHASHSEED=0 (tied slot order repeats byte for byte).
"""
import copy
import hashlib
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basic_builds as bb  # noqa: E402
import coach_lookup as cl  # noqa: E402
import enemy_pools as ep  # noqa: E402
import gamedata  # noqa: E402
import items as itm  # noqa: E402
import parallel  # noqa: E402
import search2 as s2  # noqa: E402
import sim2_cache  # noqa: E402
import sim2_picks as sp  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
RULES_PATH = os.path.join(gamedata.ROOT, "data", "matchup.json")
OUT_DIR = os.path.join(RESULTS, "matchup_builds")
CELL_DIR = os.path.join(OUT_DIR, "cells")
SHAPERS = bb.SHAPERS
CALIB_T = [300 + 90 * i for i in range(21)]        # 5:00 .. 35:00, every 1.5 min
CALIB_RANGE = (0.05, 50.0)                         # the kit damage multiplier's search range
CALIB_ITERS = 14                                   # log bisection: the range / 2^14 -> within 0.06% of the multiplier


def load_rules(path=RULES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


ARCHETYPES = tuple(a["name"] for a in load_rules()["archetypes"])
WEIGHTS = {k: v for k, v in load_rules()["weights"].items() if k != "why"}


# ------------------------------------------------------------ 1. the archetypes
def sample(rules=None):
    c = (rules or load_rules())["comps"]
    return ep.sample_comps(c["pool"], c["n"], c["seed"])


def archetypes(comps=None, rules=None, tables=None):
    """{name: {comps [index], teams [5 names each], phys (mean physical
    share, data/enemy_pools.json), kits [[kit, weight]] (the top_n most
    frequent modelled kits, weights sum to 1), kit_cover (their share of
    all appearances), unmodelled [names with no kit]}}. Membership by
    coach_lookup.classify_comp 'fits' (a comp can be in several)."""
    rules = rules or load_rules()
    comps = comps if comps is not None else sample(rules)
    import enemy_kits as ek
    kits = ek.all_kits()
    top_n = rules["duel_kits"]["top_n"]
    out = {}
    for a in ARCHETYPES:
        idx = [i for i, c in enumerate(comps) if a in cl.classify_comp(c["shapers"], tables)["fits"]]
        cnt = {}
        for i in idx:
            for s in comps[i]["shapers"]:
                cnt[s] = cnt.get(s, 0) + 1
        modelled = sorted((s for s in cnt if s in kits), key=lambda s: (-cnt[s], s))
        top = modelled[:top_n]
        tot = sum(cnt[s] for s in top)
        out[a] = {"comps": idx, "teams": [comps[i]["shapers"] for i in idx],
                  "phys": round(float(np.mean([comps[i]["phys"] for i in idx])), 4) if idx else None,
                  "kits": [[s, round(cnt[s] / tot, 6)] for s in top],
                  "kit_cover": round(tot / max(1, sum(cnt.values())), 3),
                  "appearances": {s: cnt[s] for s in sorted(cnt, key=lambda s: (-cnt[s], s))},
                  "unmodelled": sorted(s for s in cnt if s not in kits)}
    return out


# ------------------------------------------------------------ 2. the reacting enemy
def type_weights(sh, rules=None):
    """(physical, magic) weight of the enemy's reaction to our jungler: his
    damage shares (data/item_pools.json traits magic_share) on the
    type_share line (0 at 30%, 1 at 70%)."""
    rules = rules or load_rules()
    lo, hi = rules["reaction"]["type_share"]
    mag = json.load(open(os.path.join(gamedata.ROOT, "data", "item_pools.json"), encoding="utf-8"))["traits"][sh]["magic_share"]
    w = lambda s: min(1.0, max(0.0, (s - lo) / (hi - lo)))
    return w(1.0 - mag), w(mag)


def kit_peaks(sh, arch, kits, rules=None):
    """{kit: [Armor peak, MR peak]}: the multiplier on its item resists at
    25:00 (role peak; every role tanky_peak vs the tanky archetype), scaled
    by how much of our damage is that type."""
    rules = rules or load_rules()
    rc = rules["reaction"]
    slot = ep.load_pools()["shapers"]
    wp, wm = type_weights(sh, rules)
    out = {}
    for k in kits:
        peak = rc["tanky_peak"] if arch == "tanky" else rc["role_peak"][slot[k]["slot"]]
        out[k] = [round(1.0 + (peak - 1.0) * wp, 6), round(1.0 + (peak - 1.0) * wm, 6)]
    return out


def calib_job(setup, page, ctx, kit, peaks, steps):
    """The damage multiplier on the kit's hits that makes a plain-stat shaper
    (the yardstick: his base + plain stats worth the moment's vim) end the
    duel vs `kit` even (mean margin over the sim steps = 0), with the
    reaction at ctx t: step (g)'s average enemy is calibrated the same way
    (its dmg_mult). Played through search2._raw with a one-kit matchup knob,
    so it is exactly the judge's duel (Petrus's weave modes included).
    Bisection in log space. Returns (multiplier, flag) - flag 'low' / 'high'
    when even lies off the search range (the multiplier is the range end)."""
    ref = dict(setup, items=[], consumables=[], kills0=ctx["kills"], page=s2.add_stats(page, s2.bundle(ctx["enemy_vim"])))
    ramp = load_rules()["reaction"]["ramp"]

    def margin(k):
        KNOBS["matchup"] = {"id": f"calib-{kit}-{k}", "kits": [[kit, 1.0]], "ramp": ramp, "peaks": {kit: peaks},
                            "calib": {kit: [[0.0, k], [1.0, k]]}}
        ms = []
        for dt in steps:
            KNOBS["dt"] = dt
            ms.append(s2._raw(ref, ctx, [{}], ("duel",))["duel"])
        return float(np.mean(ms))

    lo, hi = CALIB_RANGE
    if margin(lo) <= 0:
        return lo, "low"
    if margin(hi) >= 0:
        return hi, "high"
    for _ in range(CALIB_ITERS):
        mid = (lo * hi) ** 0.5
        if margin(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo * hi) ** 0.5, None


def calibrate(sh, arch, kits, peaks, curves, log=print):
    """{kit: [[t, damage multiplier], ...]} over CALIB_T, his level / kills / vim read
    off his curve. Cached in results/matchup_builds/calib/<sh>_<arch>.json
    with its inputs; recomputed when they change."""
    setup = s2.shaper_setup(sh)
    page = setup.get("page") or {}
    path = os.path.join(OUT_DIR, "calib", f"{sh}_{arch}.json")
    inputs = {"kits": sorted(kits), "peaks": peaks, "t": CALIB_T, "steps": list(s2.STEPS), "code": bb.sim_code_hash(),
              "curves": hashlib.sha1(json.dumps(curves, sort_keys=True, default=str).encode()).hexdigest(),
              "knobs": {k: KNOBS.get(k) for k in ("weave_modes", "petrus_weave", "dt")}}
    if os.path.exists(path):
        old = json.load(open(path, encoding="utf-8"))
        if old["inputs"] == inputs:
            return old["calib"], old["flags"]
    jobs, keys = [], []
    for k in kits:
        for t in CALIB_T:
            ctx = {"key": f"calib-{sh}", "level": s2.level_at(curves, t), "t": float(t),
                   "kills": float(s2.interp(curves["kills"], t)), "enemy_vim": float(s2.interp(curves["vim"], t)),
                   "enemy_f": 1.0}
            jobs.append((setup, page, ctx, k, peaks[k], tuple(s2.STEPS)))
            keys.append((k, t))
    t0 = time.time()
    res = parallel.pmap(calib_job, jobs)
    calib, flags = {}, []
    for (k, t), (e, fl) in zip(keys, res):
        calib.setdefault(k, []).append([float(t), round(e, 4)])
        if fl:
            flags.append({"kit": k, "t": t, "flag": fl})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        json.dump({"inputs": inputs, "calib": calib, "flags": flags}, f, indent=1)
    log(f"  calibration {sh} / {arch}: {len(jobs)} kit x moment lines in {time.time() - t0:.0f} s; {len(flags)} off the range")
    return calib, flags


def mu_knob(sh, arch, arch_info, curves, rules=None, log=print):
    """The knob "matchup" for one shaper vs one archetype (search2.matchup_duel)."""
    rules = rules or load_rules()
    kits = [k for k, _ in arch_info["kits"]]
    peaks = kit_peaks(sh, arch, kits, rules)
    calib, flags = calibrate(sh, arch, kits, peaks, curves, log=log)
    mu = {"name": arch, "kits": arch_info["kits"], "ramp": rules["reaction"]["ramp"], "peaks": peaks, "calib": calib}
    mu["id"] = hashlib.sha1(json.dumps(mu, sort_keys=True).encode()).hexdigest()[:16]
    return mu, flags


def mix_file(arch, phys):
    """The archetype's one-mix damage-mix file (knob sim2_damage_mix_file):
    the grid plays the archetype's own mix only."""
    rel = os.path.join("results", "matchup_builds", "mix", f"{arch}.json")
    p = os.path.join(gamedata.ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    body = {"note": f"step (h): the {arch} archetype's mean physical share (its comps, data/enemy_pools.json)",
            "mixes": [{"physical_share": phys, "weight": 1.0, "label": arch}]}
    with open(p, "w", encoding="utf-8", newline="") as f:
        json.dump(body, f, indent=1)
    return rel


# ------------------------------------------------------------ 3. one cell
def basic_build(sh):
    return list(json.load(open(os.path.join(RESULTS, "basic_builds.json"), encoding="utf-8"))["goals"][f"{sh}_basic"]["basic_build"])


def pierce_items():
    """Every Armor / MR cutter: a 'shred' type tag (data/item_types.json:
    Rage's Furious Assault, Judgement, Destruction ...) or Penetration in
    its stats."""
    tags = json.load(open(os.path.join(gamedata.ROOT, "data", "item_types.json"), encoding="utf-8"))["items"]
    out = {n for n, d in tags.items() if "shred" in d["tags"] and n in s2.LEGENDARY}
    out |= {n for n in s2.LEGENDARY if s2.item_stats(n).get("Penetration")}
    return sorted(out)


def positions(order, item, goal):
    """`order` with `item` moved to each slot (the others keep their order);
    legal ones only: [(slot, order)]."""
    rest = [n for n in order if n != item]
    out = []
    for k in range(len(order)):
        o = tuple(rest[:k] + [item] + rest[k:])
        if s2.legal(o, goal):
            out.append((k + 1, o))
    return out


def grid_means(rows, grid_scen, weights):
    """{order: grid mean under `weights`} from judge_grid rows (their per-
    scenario comps), so both weightings come from one set of fights."""
    w = s2.scen_weights(grid_scen)
    return {tuple(r["order"]): float(np.dot([s2.combine(c, weights) for c in r["comps"]], w)) for r in rows}


def pierce_study(goal, setup, curves, builds, key, grid_scen):
    """Each pierce item in each build, moved to every slot, on the grid:
    {build label: {item: {at (its slot now), by_slot {slot: {weights: mean}},
    best {weights: slot}}}}."""
    pierce = set(pierce_items())
    jobs = {}
    for lab, b in builds.items():
        for p in [n for n in b if n in pierce]:
            jobs[(lab, p)] = positions(list(b), p, goal)
    orders = sorted({o for v in jobs.values() for _, o in v})
    if not orders:
        return {}
    rows = sp.judge_grid(goal, setup, curves, orders, grid_scen, key)
    means = {wn: grid_means(rows, grid_scen, wv) for wn, wv in WEIGHTS.items()}
    out = {}
    for (lab, p), pos in jobs.items():
        by = {str(k): {wn: round(means[wn][o], 4) for wn in WEIGHTS} for k, o in pos}
        best = {wn: int(max(by, key=lambda k: by[k][wn])) for wn in WEIGHTS}
        out.setdefault(lab, {})[p] = {"at": list(builds[lab]).index(p) + 1, "by_slot": by, "best": best}
    return out


def code_hash():
    """The fight cache's code key: basic_builds.sim_code_hash (step g's
    report-only files left out) without this step's own report / driver
    files (they only build the knob, which IS in every cache key)."""
    return bb.sim_code_hash()


def cell_path(sh, arch, wname):
    return os.path.join(CELL_DIR, f"{sh}_{arch}_{wname}.json")


def verdict_fields(goal, setup, curves, key, fin, basic):
    """The cell's answer from the best build found (fin) vs his basic build,
    on the same grid and judge (the knobs already set): gain, verdict
    (CHANGE when the gain beats the tie, else TIE = keep the basic build),
    the answer, its buy times, the slot diff, where on the grid it wins,
    the centre per-buy numbers, and the pierce study."""
    fin, basic = tuple(fin), list(basic)
    grid_scen = bb.the_grid()
    rows = sp.judge_grid(goal, setup, curves, list({fin: 0, tuple(basic): 0}), grid_scen, key)
    gm = grid_means(rows, grid_scen, goal["judge"])
    gs = {tuple(r["order"]): r for r in rows}
    centre = {tuple(r["order"]): r for r in s2.judge_builds(goal, setup, curves, [fin, tuple(basic)], goal_key=key)}
    gain = gm[fin] - gm[tuple(basic)]
    change = gain > s2.TIE
    answer = list(fin) if change else basic
    builds = {"answer": answer, "basic": basic}
    if list(fin) != answer:
        builds["best_found"] = list(fin)
    sc = [float(s2.combine(c, goal["judge"])) for c in gs[tuple(basic)]["comps"]]
    sf = [float(s2.combine(c, goal["judge"])) for c in gs[fin]["comps"]]
    return {"verdict": "CHANGE" if change else "TIE", "gain": round(gain, 4),
            "build": answer, "buy_times": [b["t"] for b in centre[tuple(answer)]["per_buy"]],
            "levels": [b["level"] for b in centre[tuple(answer)]["per_buy"]],
            "basic_build": basic, "basic_buy_times": [b["t"] for b in centre[tuple(basic)]["per_buy"]],
            "diff": [{"slot": k + 1, "basic": a, "matchup": b} for k, (a, b) in enumerate(zip(basic, answer)) if a != b],
            "best_found": list(fin), "best_found_gain": round(gain, 4),
            "grid_mean": round(gm[tuple(answer)], 4), "basic_grid_mean": round(gm[tuple(basic)], 4),
            "where": bb.scenario_wins(sc, sf, grid_scen),
            "per_buy": {"answer": centre[tuple(answer)]["per_buy"], "basic": centre[tuple(basic)]["per_buy"],
                        "best_found": centre[fin]["per_buy"]},
            "pierce": pierce_study(goal, setup, curves, builds, key, grid_scen)}


def arch_context(sh, arch, rules=None, arch_all=None, log=sp.log):
    """Set the knobs for one shaper vs one archetype (goal knobs, the matchup
    knob, the archetype's mix file, the fight cache). Returns (setup,
    curves, key, cache, restore()) - call restore() when done."""
    rules = rules or load_rules()
    arch_all = arch_all or archetypes(rules=rules)
    gk = s2.load_goals()[f"{sh}_basic"].get("knobs") or {}
    keep = {n: KNOBS.get(n) for n in list(gk) + ["sim2_damage_mix_file", "sim2_anchors"]}
    KNOBS.update(gk)
    setup = s2.shaper_setup(sh)
    curves, _ = sp.goal_curves(sh, setup, s2.default_first_back(sh))
    mu, _ = mu_knob(sh, arch, arch_all[arch], curves, rules, log=log)
    KNOBS["matchup"] = mu
    KNOBS["sim2_damage_mix_file"] = mix_file(arch, arch_all[arch]["phys"])
    KNOBS["sim2_anchors"] = [dict(a) for a in bb.load_values()["shapers"][sh]["anchors"]]
    key = f"h_{sh}_{arch}"
    cache = sim2_cache.Cache(key)
    cache.code = code_hash()
    s2.pmap = cache.pmap

    def restore():
        KNOBS.pop("matchup", None)
        KNOBS.update(keep)
        s2.pmap = parallel.pmap
    return setup, curves, key, cache, restore


def reseed(sh, log=sp.log, rounds=2):
    """The seed check, widened to every matchup build found for him: on each
    team's grid, every cell's answer and best-found build (all six teams,
    both weightings) plays against the cell's own best found. One that beats
    it by more than the tie gets the climb (every slot tried at its buy
    time, vs that team), and the climb's final replaces the cell's best
    found if it is better; the verdict vs the basic build is then made again.
    Why: the searches are path-dependent (stage 1 is a soft ranking), and
    the cross table showed another team's build beating a team's own answer
    by more than the tie. Repeated until nothing changes (at most `rounds`)."""
    rules = load_rules()
    arch_all = archetypes(rules=rules)
    goals = s2.load_goals()
    basic = basic_build(sh)
    for rnd in range(rounds):
        cells = {(a, w): json.load(open(cell_path(sh, a, w), encoding="utf-8")) for a in ARCHETYPES for w in WEIGHTS}
        seeds = {}
        for (a, w), c in cells.items():
            for lab, o in ((f"{a}/{w}", c["build"]), (f"{a}/{w}/best_found", c["best_found"])):
                seeds.setdefault(tuple(o), lab)
        changed = 0
        for a in ARCHETYPES:
            setup, curves, key, cache, restore = arch_context(sh, a, rules, arch_all, log)
            try:
                grid_scen = bb.the_grid()
                rows = sp.judge_grid(goals[f"{sh}_basic"], setup, curves, list(seeds), grid_scen, key)
                for w in WEIGHTS:
                    c = cells[(a, w)]
                    goal = copy.deepcopy(goals[f"{sh}_basic"])
                    goal["judge"] = dict(WEIGHTS[w])
                    m = grid_means(rows, grid_scen, goal["judge"])
                    cur = tuple(c["best_found"])
                    best = max(m, key=lambda o: (m[o], o))
                    rec = {"round": rnd + 1, "best_seed": list(best), "from": seeds[best],
                           "margin_vs_best_found": round(m[best] - m[cur], 4), "climbed": None}
                    if m[best] - m[cur] > s2.TIE:
                        cl2 = bb.climb(goal, setup, curves, best, key, log=log)
                        fin = tuple(cl2["final"]["order"])
                        mf = cl2["final"]["mean"]
                        rec["climbed"] = {"final": list(fin), "mean": mf, "swaps_taken": cl2["final"]["swaps_taken"]}
                        if mf > m[cur]:
                            vf = verdict_fields(goal, setup, curves, key, fin, basic)
                            c.setdefault("first_pass", {k: c[k] for k in ("verdict", "gain", "build", "best_found", "best_found_gain")})
                            c.update(vf)
                            changed += 1
                            log(f"  reseed {sh} / {a} / {w}: {seeds[best]} {list(best)} beat the best found by "
                                f"{m[best] - m[cur]:+.4f}; climbed to {list(fin)}: {c['verdict']} gain {c['gain']:+.4f}")
                    c.setdefault("reseed", []).append(rec)
                    with open(cell_path(sh, a, w), "w", encoding="utf-8", newline="") as f:
                        json.dump(c, f, indent=1, default=str)
            finally:
                restore()
        log(f"  reseed {sh} round {rnd + 1}: {changed} cells changed")
        if not changed:
            break


def run_cell(sh, arch, wname, arch_all=None, log=sp.log):
    """One cell: (shaper, archetype, weighting) -> results/matchup_builds/cells/<sh>_<arch>_<w>.json.
    Skipped when the file exists (resumable; the fight cache keeps a half-done run)."""
    path = cell_path(sh, arch, wname)
    if os.path.exists(path):
        log(f"  {sh} / {arch} / {wname}: done already ({os.path.relpath(path, gamedata.ROOT)})")
        return json.load(open(path, encoding="utf-8"))
    rules = load_rules()
    arch_all = arch_all or archetypes(rules=rules)
    info = arch_all[arch]
    goals = s2.load_goals()
    base = goals[f"{sh}_basic"]
    goal = copy.deepcopy(base)
    goal["judge"] = dict(WEIGHTS[wname])
    goal["name"] = f"Matchup vs {arch} ({wname})"
    basic = basic_build(sh)
    goal["compare"] = [basic]
    key = f"h_{sh}_{arch}"           # the same key for both weightings: their fights are shared (cache)
    vvg = bb.load_values()
    anc = vvg["shapers"][sh]["anchors"]
    gk = goal.get("knobs") or {}
    keep = {n: KNOBS.get(n) for n in list(gk) + ["sim2_damage_mix_file"]}
    t0 = time.time()
    KNOBS.update(gk)
    setup = s2.shaper_setup(sh)
    curves, _ = sp.goal_curves(sh, setup, goal.get("first_back") or s2.default_first_back(sh))
    mu, flags = mu_knob(sh, arch, info, curves, rules, log=log)
    KNOBS["matchup"] = mu
    KNOBS["sim2_damage_mix_file"] = mix_file(arch, info["phys"])
    cache = sim2_cache.Cache(key)
    cache.code = code_hash()
    s2.pmap = cache.pmap
    log(f"\n##### {sh} vs {arch} ({wname}): {len(info['comps'])} comps, kits {info['kits']}, physical share {info['phys']}")
    try:
        with bb.anchors_set(anc):
            vpath = os.path.join(OUT_DIR, "worth", f"{sh}_{arch}.json")
            vv = None
            if os.path.exists(vpath):
                vv = json.load(open(vpath, encoding="utf-8"))
                if vv.get("mu_id") != mu["id"]:
                    vv = None
            if vv is None:
                vv = s2.vim_values(sh, log=log)
                vv.pop("raw", None)
                vv["mu_id"] = mu["id"]
                os.makedirs(os.path.dirname(vpath), exist_ok=True)
                with open(vpath, "w", encoding="utf-8", newline="") as f:
                    json.dump(vv, f, indent=1)
            res = sp.run_goal(key, goal, {sh: copy.deepcopy(vv)}, None)
            setup = s2.shaper_setup(sh)
            climbed = bb.climb(goal, setup, res["curves"], res["pick"]["order"], key, suggested=res.get("live"), log=log)
            res["swaps"] = climbed.pop("first_round")
            res["climb"] = climbed
            seeds = [{"order": basic, "from": "his basic build (step g)"}] + bb.load_seeds().get(f"{sh}_basic", [])
            res["seeds"] = bb.seed_check(goal, setup, res, key, seeds, log=log)
            fin = tuple(res["climb"]["final"]["order"])
            vf = verdict_fields(goal, setup, res["curves"], key, fin, basic)
    finally:
        KNOBS.pop("matchup", None)
        KNOBS.update(keep)
        s2.pmap = parallel.pmap
    cell = {"shaper": sh, "archetype": arch, "weights": wname, "judge": goal["judge"], "tie": s2.TIE, **vf,
            "search_pick": res["pick"]["order"], "search_pick_mean": res["pick"]["mean"],
            "climb": {"swaps_taken": res["climb"]["final"]["swaps_taken"], "from_seed": res["climb"].get("from_seed"),
                      "steps": [{k: s[k] for k in ("round", "from", "judged", "wins_at_centre", "beat_tie_at_centre", "best_on_grid")}
                                for s in res["climb"]["steps"]]},
            "winning_swaps_from_final": bb.last_round(res)["wins"],
            "seed_check": res["seeds"],
            "stage1": {"count": res["stage1_count"], "winner_rank": res["check"]["stage2_winner_stage1_rank"],
                       "spearman_all": res["check"]["spearman_all_judged"]},
            "suggested": res.get("live_stats", {}).get("order"),
            "matchup_knob": {k: mu[k] for k in ("id", "kits", "peaks", "ramp")}, "calib_flags": flags,
            "archetype_info": {k: info[k] for k in ("comps", "phys", "kit_cover", "appearances", "unmodelled")},
            "cache": {"hits": cache.hits, "misses": cache.misses}, "seconds": round(time.time() - t0)}
    os.makedirs(CELL_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        json.dump(cell, f, indent=1, default=str)
    full = os.path.join(OUT_DIR, "full", f"{sh}_{arch}_{wname}.json")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    for k in ("stage2_all",):
        res.pop(k, None)
    with open(full, "w", encoding="utf-8", newline="") as f:
        json.dump(res, f, default=str)
    log(f"  CELL {sh} / {arch} / {wname}: {cell['verdict']} gain {cell['gain']:+.4f}; answer {cell['build']}; "
        f"diff {[(d['slot'], d['basic'], d['matchup']) for d in cell['diff']]}; {cell['seconds']} s")
    return cell


# ------------------------------------------------------------ 4. pierce vs the average enemy (step g's judge)
def baseline(sh, log=sp.log):
    """The pierce study for his basic build against step (g)'s average enemy
    (no matchup knob, the 81-state grid): where each pierce item wants to
    be when nobody reacts. -> results/matchup_builds/baseline/<sh>.json"""
    path = os.path.join(OUT_DIR, "baseline", f"{sh}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    goal = s2.load_goals()[f"{sh}_basic"]
    gk = goal.get("knobs") or {}
    keep = {n: KNOBS.get(n) for n in gk}
    KNOBS.update(gk)
    anc = bb.load_values()["shapers"][sh]["anchors"]
    cache = sim2_cache.Cache(f"h_{sh}_baseline")
    cache.code = code_hash()
    s2.pmap = cache.pmap
    try:
        with bb.anchors_set(anc):
            setup = s2.shaper_setup(sh)
            curves, _ = sp.goal_curves(sh, setup, s2.default_first_back(sh))
            out = {"shaper": sh, "pierce": pierce_study(goal, setup, curves, {"basic": basic_build(sh)}, f"h_{sh}_baseline", bb.the_grid())}
    finally:
        KNOBS.update(keep)
        s2.pmap = parallel.pmap
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1)
    log(f"  baseline {sh}: {out['pierce']}")
    return out


# ------------------------------------------------------------ 5. every answer vs every team (the cross table)
def cross(sh, log=sp.log):
    """Does the TEAM change the build, or only the kit duel? Every
    archetype's answer build (both weightings) and his basic build, played
    on every archetype's grid (its knob, its mix, its cache).
    -> results/matchup_builds/cross/<sh>.json {builds {label: order},
    means {archetype: {label: {weights: grid mean}}}}. Needs every cell of
    the shaper done."""
    path = os.path.join(OUT_DIR, "cross", f"{sh}.json")
    rules = load_rules()
    arch_all = archetypes(rules=rules)
    builds = {"basic": tuple(basic_build(sh))}
    for a in ARCHETYPES:
        for w in WEIGHTS:
            c = json.load(open(cell_path(sh, a, w), encoding="utf-8"))
            builds[f"{a}/{w}"] = tuple(c["build"])
            builds[f"{a}/{w}/best_found"] = tuple(c["best_found"])
    orders = list(dict.fromkeys(builds.values()))
    goal = copy.deepcopy(s2.load_goals()[f"{sh}_basic"])
    gk = goal.get("knobs") or {}
    keep = {n: KNOBS.get(n) for n in list(gk) + ["sim2_damage_mix_file"]}
    anc = bb.load_values()["shapers"][sh]["anchors"]
    out = {"shaper": sh, "builds": {k: list(v) for k, v in builds.items()}, "means": {}}
    KNOBS.update(gk)
    try:
        setup = s2.shaper_setup(sh)
        curves, _ = sp.goal_curves(sh, setup, s2.default_first_back(sh))
        for a in ARCHETYPES:
            mu, _ = mu_knob(sh, a, arch_all[a], curves, rules, log=log)
            KNOBS["matchup"] = mu
            KNOBS["sim2_damage_mix_file"] = mix_file(a, arch_all[a]["phys"])
            cache = sim2_cache.Cache(f"h_{sh}_{a}")
            cache.code = code_hash()
            s2.pmap = cache.pmap
            with bb.anchors_set(anc):
                grid_scen = bb.the_grid()
                rows = sp.judge_grid(goal, setup, curves, orders, grid_scen, f"h_{sh}_{a}")
            m = {wn: grid_means(rows, grid_scen, wv) for wn, wv in WEIGHTS.items()}
            out["means"][a] = {lab: {wn: round(m[wn][o], 4) for wn in WEIGHTS} for lab, o in builds.items()}
            log(f"  cross {sh} on {a}: {len(orders)} builds, cache {cache.hits} hits / {cache.misses} new")
    finally:
        KNOBS.pop("matchup", None)
        KNOBS.update(keep)
        s2.pmap = parallel.pmap
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1)
    return out


# ------------------------------------------------------------ main
def main(argv):
    if "--archetypes" in argv:
        for a, d in archetypes().items():
            print(a, len(d["comps"]), d["phys"], d["kits"], d["kit_cover"], d["unmodelled"])
        return
    if "--report" in argv:
        import matchup_report
        matchup_report.write()
        return
    if "--calib" in argv:
        arch_all = archetypes()
        for sh in [a for a in argv if not a.startswith("--")]:
            goal = s2.load_goals()[f"{sh}_basic"]
            KNOBS.update(goal.get("knobs") or {})
            setup = s2.shaper_setup(sh)
            curves, _ = sp.goal_curves(sh, setup, s2.default_first_back(sh))
            for a in ARCHETYPES:
                mu, flags = mu_knob(sh, a, arch_all[a], curves)
                print(sh, a, {k: [v[0][1], v[len(v) // 2][1], v[-1][1]] for k, v in mu["calib"].items()}, flags)
        parallel.shutdown()
        return
    if "--baseline" in argv:
        for sh in [a for a in argv if not a.startswith("--")]:
            baseline(sh)
        parallel.shutdown()
        return
    if "--cross" in argv:
        for sh in [a for a in argv if not a.startswith("--")]:
            cross(sh)
        parallel.shutdown()
        return
    if "--reseed" in argv:          # then --cross again: the cells may have changed
        for sh in [a for a in argv if not a.startswith("--")]:
            reseed(sh)
            cross(sh)
        parallel.shutdown()
        return
    arch_all = archetypes()
    if "--queue" in argv:
        # a worker: takes the next (shaper, archetype) nobody has claimed, in
        # shaper order (the shapers named, else all six), until none is left.
        # A claim is a file (results/matchup_builds/claims/), made atomically;
        # delete a dead worker's claim to hand its cell on (the cache keeps its fights).
        shs = [a for a in argv if not a.startswith("--")] or list(SHAPERS)
        cdir = os.path.join(OUT_DIR, "claims")
        os.makedirs(cdir, exist_ok=True)
        for sh in shs:
            for arch in ARCHETYPES:
                if all(os.path.exists(cell_path(sh, arch, w)) for w in WEIGHTS):
                    continue
                try:
                    fd = os.open(os.path.join(cdir, f"{sh}_{arch}.claim"), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                except FileExistsError:
                    continue
                os.write(fd, f"pid {os.getpid()} {time.ctime()}".encode())
                os.close(fd)
                for wname in WEIGHTS:
                    run_cell(sh, arch, wname, arch_all)
        parallel.shutdown()
        return
    for c in [a for a in argv if not a.startswith("--")]:
        sh, arch = c.split(":")
        for wname in WEIGHTS:
            run_cell(sh, arch, wname, arch_all)
    parallel.shutdown()


if __name__ == "__main__":
    main(sys.argv[1:])
