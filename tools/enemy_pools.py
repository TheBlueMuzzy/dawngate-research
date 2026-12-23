"""
Sim 2.0 step (e1b): enemy pools, varied team comps, the gank table v2 and
the gank value for step (e2).

  data/enemy_pools.json      who can be in the enemy team (two pools)
  data/enemy_behaviour.json  how they behave (presets)
  tools/enemy_kits.py        one gank against a kit (run_kit_gank)

A COMP is a full enemy team: two lanes of two (target + lane partner) and
a jungler. Dawngate has two lanes (no mid). A gank meets one lane: the
jungler hits the better of its two laners (he chooses), the other one is
the lane partner. A comp's gank value = the mean of its two lanes.

Noise: a gank under a preset has random draws (ward, partner mode,
skillshots). The ward (seen / not) and the partner's mode (help / peel /
leave) are not drawn: every branch is run and weighted by its chance, so
only the skillshots are random (knob-free: `seeds` runs per branch).

Entry points:
  gank_value(setup, level, ...)     THE call for step (e2) (see its doc)
  sample_comps(pool, n, seed)       a covering, deterministic comp sample
  python tools/enemy_pools.py --coverage   the comp coverage report
  python tools/enemy_pools.py --noise      how much a comp sample moves
  python tools/enemy_pools.py --table      the gank table v2
"""
import argparse
import itertools
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

import enemy_kits as ek                 # noqa: E402
import gamedata                         # noqa: E402
import sim                              # noqa: E402
from knobs import KNOBS                 # noqa: E402

PRESETS = ("human", "passive", "aggressive")
POOLS = ("bots", "human2014", "both")
LEVELS = (3, 4, 6)
MIN_PER_SHAPER = 3          # coverage: every lane shaper in at least this many comps
DEFAULT_N = 40              # comps per pool sample (set from the noise check: STEP_E1B.md)
SEEDS = 4                   # skillshot seeds per branch: vs 8 seeds, net within 0.012 (human), 0.029 (aggressive); STEP_E1B.md


# ------------------------------------------------------------------ pools
def load_pools():
    with open(os.path.join(gamedata.ROOT, "data", "enemy_pools.json"), encoding="utf-8") as fh:
        return json.load(fh)


def lane_shapers(pool, data=None):
    """Every shaper that can stand in a lane in `pool` (bots / human2014 / both)."""
    d = data or load_pools()
    names = []
    for p in (("bots", "human2014") if pool == "both" else (pool,)):
        pd = d["pools"][p]
        keys = ("gladiators", "tacticians") if p == "bots" else ("carry", "mage", "tank", "rsupport")
        for k in keys:
            for n in pd[k]:
                if n not in names:
                    names.append(n)
    return names


def mix_type(phys, data=None):
    d = data or load_pools()
    for m in d["mix_types"]:
        if phys >= m["min_phys"]:
            return m["name"]
    return d["mix_types"][-1]["name"]


def _comp(pool, lanes, jungle, d):
    shapers = [lanes[0][0], lanes[0][1], lanes[1][0], lanes[1][1], jungle]
    phys = sum(d["shapers"][s]["phys"] for s in shapers) / 5.0
    return {"pool": pool, "lanes": [list(lanes[0]), list(lanes[1])], "jungle": jungle,
            "shapers": shapers, "phys": round(phys, 4), "mix": mix_type(phys, d)}


def enumerate_comps(pool, data=None):
    """Every team the pool's lane rule allows (data/enemy_pools.json):
    bots: two different carries, each with a different tactician, + the
    bot jungler. human2014: carry + (tank or ranged support), mage + the
    other one, + a jungler."""
    d = data or load_pools()
    if pool == "both":
        return enumerate_comps("bots", d) + enumerate_comps("human2014", d)
    pd = d["pools"][pool]
    out = []
    if pool == "bots":
        for c1, c2 in itertools.combinations(pd["gladiators"], 2):
            for t1, t2 in itertools.permutations(pd["tacticians"], 2):
                for j in pd["jungle"]:
                    out.append(_comp(pool, ((c1, t1), (c2, t2)), j, d))
        return out
    for c in pd["carry"]:
        for m in pd["mage"]:
            for tk in pd["tank"]:
                for rs in pd["rsupport"]:
                    for j in pd["jungle"]:
                        out.append(_comp(pool, ((c, tk), (m, rs)), j, d))
                        out.append(_comp(pool, ((c, rs), (m, tk)), j, d))
    return out


def lane_pairs(pool, data=None):
    """Every lane pair the pool can field (unordered, as sorted tuples)."""
    return sorted({tuple(sorted(l)) for c in enumerate_comps(pool, data) for l in c["lanes"]})


def _quota(comps, n, d):
    """How many comps of each damage-mix type: the damage_mix weights
    (.35/.40/.25), shared out over the types this pool can make. A type
    with fewer comps than its share gives all it has; the rest goes to
    the other types by their weights."""
    avail = {}
    for c in comps:
        avail[c["mix"]] = avail.get(c["mix"], 0) + 1
    n = min(n, len(comps))
    q = {m["name"]: 0 for m in d["mix_types"] if m["name"] in avail}
    open_types = [m for m in d["mix_types"] if m["name"] in avail]
    left = n
    while left > 0 and open_types:
        tot = sum(m["target_share"] for m in open_types)
        raw = {m["name"]: left * m["target_share"] / tot for m in open_types}
        give = {k: int(math.floor(v)) for k, v in raw.items()}
        rest = left - sum(give.values())
        for k in sorted(raw, key=lambda k: -(raw[k] - math.floor(raw[k]))):
            if rest <= 0:
                break
            give[k] += 1
            rest -= 1
        used = 0
        for k, g in give.items():
            g = min(g, avail[k] - q[k])
            q[k] += g
            used += g
        left -= used
        open_types = [m for m in open_types if q[m["name"]] < avail[m["name"]]]
        if used == 0:
            break
    return q


def sample_comps(pool="both", n=None, seed=1, data=None, min_per_shaper=MIN_PER_SHAPER):
    """A deterministic sample of `n` comps from `pool` that covers: every
    lane shaper at least `min_per_shaper` times, every lane pair at least
    once (when n allows), and each damage-mix type in the damage_mix
    proportions (as far as the pool can make that type). Picks the comp
    that fills the most coverage still missing, ties broken by the seeded
    random draw; once covered, the rest is a random draw. "both" = half
    from each pool."""
    d = data or load_pools()
    n = DEFAULT_N if n is None else n
    if pool == "both":
        a = sample_comps("bots", n // 2, seed, d, min_per_shaper)
        b = sample_comps("human2014", n - n // 2, seed, d, min_per_shaper)
        return a + b
    rng = random.Random(f"{pool}-{seed}")
    comps = enumerate_comps(pool, d)
    quota = _quota(comps, n, d)
    shapers = lane_shapers(pool, d)
    pairs = lane_pairs(pool, d)
    cnt_s = {s: 0 for s in shapers}
    cnt_p = {p: 0 for p in pairs}
    left = {k: v for k, v in quota.items()}
    chosen, used = [], set()
    for _ in range(n):
        best, best_score = None, None
        for i, c in enumerate(comps):
            if i in used or left.get(c["mix"], 0) <= 0:
                continue
            lane_s = [s for l in c["lanes"] for s in l]
            score = sum(max(0, min_per_shaper - cnt_s[s]) for s in lane_s)
            score += 2 * sum(1 for l in c["lanes"] if cnt_p[tuple(sorted(l))] == 0)
            score += rng.random() * 0.5
            if best_score is None or score > best_score:
                best, best_score = i, score
        if best is None:
            break
        used.add(best)
        c = comps[best]
        chosen.append(c)
        left[c["mix"]] -= 1
        for l in c["lanes"]:
            cnt_p[tuple(sorted(l))] += 1
            for s in l:
                cnt_s[s] += 1
    return chosen


def coverage(comps, pool, data=None):
    d = data or load_pools()
    cs = {s: 0 for s in lane_shapers(pool, d)}
    cp = {p: 0 for p in lane_pairs(pool, d)}
    cm = {m["name"]: 0 for m in d["mix_types"]}
    for c in comps:
        cm[c["mix"]] += 1
        for l in c["lanes"]:
            cp[tuple(sorted(l))] = cp.get(tuple(sorted(l)), 0) + 1
            for s in l:
                cs[s] = cs.get(s, 0) + 1
    return {"shapers": cs, "pairs": cp, "mix": cm, "n": len(comps)}


# ------------------------------------------------------------------ one lane pair
# hash() of a tuple of strings changes between Python runs (hash seed);
# the seed must not. A stable one:
def _stable_seed(*parts):
    h = 2166136261
    for ch in "|".join(str(p) for p in parts).encode("utf-8"):
        h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
    return h


def pair_stats_job(setup, level, preset, target, partner, seeds, start_health, ap):
    """Top-level for the process pool / disk cache."""
    return _pair_stats(setup, level, preset, target, partner, seeds, start_health, ap)


def _pair_stats(setup, level, preset, target, partner, seeds, start_health, ap):
    beh = ek.behaviour(preset)
    if beh is None:
        branches = [(None, None, 1.0, 1)]
    else:
        w = beh["ward_chance"]
        if "Nissa" in (target, partner):
            w = 1 - (1 - w) * (1 - beh["pet_vision_chance"])
        branches = []
        for seen, pw in ((True, w), (False, 1 - w)):
            for m in ("help", "peel", "leave"):
                pm = beh["partner"][m]
                if pw * pm > 0:
                    # a seen gank is called off (no random draws): one run is enough
                    branches.append((seen, m, pw * pm, 1 if seen else seeds))
    policies = ("finisher", "opener") if level >= 6 else (None,)
    best = None
    for pol in policies:
        acc = {"net": 0.0, "kill": 0.0, "died": 0.0, "hp_end": 0.0, "pct": 0.0, "escaped": 0.0,
               "called_off": 0.0}
        for seen, mode, wgt, ns in branches:
            for sd in range(ns):
                r = ek.run_kit_gank(setup, level, target, pol, approach=ap, start_health=start_health,
                                    preset=preset, partner=partner,
                                    seed=_stable_seed(target, partner, level, sd, seen, mode),
                                    seen=seen, partner_mode=mode)
                k = wgt / ns
                acc["net"] += k * r["net"]
                acc["kill"] += k * (1.0 if r["killed"] else 0.0)
                acc["died"] += k * (1.0 if r["died"] else 0.0)
                acc["hp_end"] += k * r["hp_end"]
                acc["pct"] += k * r["pct"]
                acc["escaped"] += k * (1.0 if r["enemy_escaped"] else 0.0)
                acc["called_off"] += k * (1.0 if r.get("called_off") else 0.0)
        acc["policy"] = pol
        if best is None or acc["net"] > best["net"]:
            best = acc
    return best


# ------------------------------------------------------------------ e2a: parts + v3
# The vision model gives a different P(seen) per lane, camp and minute, but
# the runs themselves don't depend on it: a seen gank is called off (one
# fixed result) and an unseen one doesn't know the chance it was seen. So
# each pair's runs are kept apart ("parts") and mixed with any P(seen)
# afterwards (_mix), in the same order and with the same weights as
# _pair_stats: with the flat ward_chance the mix gives _pair_stats' numbers
# bit for bit (tests/test_vision.py).

V3_KEYS = ("net3", "v3_dmg", "v3_kill", "v3_hp", "v3_death", "v3_burn", "v3_out", "v3_time")


def v3_prices():
    """What one second is worth, in the gank value's currency (share of a
    target's Health), priced from the kill bonus (knobs v3_*):
    lane = a laner's second in lane, jungle = his second of clearing."""
    per_vim = KNOBS["gank_kill_bonus"] / (
        KNOBS["v3_kill_vim"]
        + KNOBS["v3_kill_out_s"] * (KNOBS["v3_lane_vim_per_s"] + KNOBS["v3_lane_xp_per_s"] * KNOBS["v3_xp_in_vim"]))
    lane = (KNOBS["v3_lane_vim_per_s"] + KNOBS["v3_lane_xp_per_s"] * KNOBS["v3_xp_in_vim"]) * per_vim
    jungle = (KNOBS["v3_jungle_vim_per_s"] + KNOBS["v3_jungle_xp_per_s"] * KNOBS["v3_xp_in_vim"]) * per_vim
    return {"per_vim": per_vim, "lane_s": lane, "jungle_s": jungle}


def v3_context(setup, level, ap):
    """Everything v3 needs that depends on the jungler and the lane, not on
    the run (picklable, for the workers)."""
    import terrain
    eng = sim.make_engine(setup, level=level)
    st = eng.stats()
    tgt_units = sim.partner_move()                   # the roster's average speed (units/s)
    side = ap["lane"]
    walk_back_m = terrain.walk_m("fountain-spirit", side) if KNOBS["use_terrain_paths"] else \
        terrain.table()["straight"]["fountain-spirit"][side]
    pr = v3_prices()
    return {"walk_s": ap["walk_s"], "brush_wait_s": KNOBS["gank_brush_wait_s"],
            "regen_share_per_s": st.regen5 / 5.0 / st.max_hp, "move_mps": st.move / sim.UNITS_PER_M,
            "lane_s": pr["lane_s"], "jungle_s": pr["jungle_s"],
            "recall_out_s": KNOBS["recall_channel_s"] + walk_back_m * sim.UNITS_PER_M / tgt_units,
            "target_units_per_s": tgt_units}


def v3_run(r, ctx):
    """Gank value v3 of one run: v2's net (damage share + kill bonus -
    Health lost - death cost) plus what the gank buys and costs:
      dmg / kill   our laners join (chance v3_our_laners_join) only a gank
                   where he reached the target and hit it (pct > 0), and
                   add what he landed, at most v3_our_laners_damage of the
                   target's Health: min(v3_our_laners_damage, pct). A gank
                   that lands nothing gets no help. A kill when the total
                   reaches 100%
      hp           Health lost, minus what comes back walking out (his
                   regen over the walk back, walk_s)
      burn         the target's dash cooldown left (at most
                   v3_dash_burn_max_s) x lane value x v3_dash_burn_share
                   (it can't step up without it); none if it recalls
      out          target out of lane, counted only while it is beyond the
                   wave's XP radius (v3_lane_xp_radius_m): the part of its
                   run past it, going out (at most the chase) and walking
                   back. Below v3_target_recall_below Health it recalls:
                   that part of the chase + the recall's lane time beyond
                   the damage already counted (dmg + out = max of the two)
      time         his time: walk in + back, brush wait, chase, escape
                   (x his clearing value per second), if v3_count_time
    A called-off gank: the laner backs off v3_seen_backoff_s, he loses
    the walk in and back."""
    k = KNOBS
    t_on = 1.0 if k["v3_count_time"] else 0.0
    if r.get("called_off"):
        out = {"v3_dmg": 0.0, "v3_kill": 0.0, "v3_hp": 0.0, "v3_death": 0.0, "v3_burn": 0.0,
               "v3_out": ctx["lane_s"] * k["v3_seen_backoff_s"],
               "v3_time": -t_on * ctx["jungle_s"] * 2 * ctx["walk_s"]}
        out["net3"] = sum(out[x] for x in V3_KEYS[1:])
        return out
    died = bool(r["died"])
    # our laners join only a gank where he landed damage, and add at most
    # what he landed (e2a review A1: a flat +0.3 paid for ganks that hit nothing)
    pj = k["v3_our_laners_join"] if r["pct"] > 0 else 0.0
    add = min(k["v3_our_laners_damage"], r["pct"])
    acc = {x: 0.0 for x in V3_KEYS}
    for w, extra in ((1.0 - pj, 0.0), (pj, add)):
        if w <= 0:
            continue
        pct = min(1.0, r["pct"] + extra)
        killed = bool(r["killed"]) or r["pct"] + extra >= 1.0 - 1e-12
        dmg = pct
        kill = k["gank_kill_bonus"] if killed else 0.0
        if died:
            hp = -k["gank_hp_weight"] * r["lost_pct"]
            death = -ek.death_cost()
        else:
            back = ctx["regen_share_per_s"] * ctx["walk_s"]
            hp = -k["gank_hp_weight"] * max(0.0, r["lost_pct"] - back)
            death = 0.0
        if killed:
            burn, out_ = 0.0, 0.0             # dead: its lane time is in the kill bonus
        else:
            # out of lane = only while it is beyond the wave's XP radius
            # (e2a review A5): the part of its run past v3_lane_xp_radius_m,
            # going out (at most the chase) and walking back
            v = ctx["target_units_per_s"]
            beyond_s = max(0.0, r["run_units"] - k["v3_lane_xp_radius_m"] * sim.UNITS_PER_M) / v
            if 1.0 - pct < k["v3_target_recall_below"]:
                # it recalls: no dash burn (its dash is back before it is),
                # and the recall's lane time is the way it pays back the
                # Health already counted in dmg: credit max(dmg, recall),
                # i.e. only the recall's value beyond the damage
                burn = 0.0
                out_ = ctx["lane_s"] * min(r["chase_s"], beyond_s) + \
                    max(0.0, ctx["lane_s"] * ctx["recall_out_s"] - pct)
            else:
                cd = r.get("dash_cd_left")
                burn = min(cd or 0.0, k["v3_dash_burn_max_s"]) * ctx["lane_s"] * k["v3_dash_burn_share"]
                out_ = ctx["lane_s"] * (min(r["chase_s"], beyond_s) + beyond_s)
        time = -t_on * ctx["jungle_s"] * (2 * ctx["walk_s"] + ctx["brush_wait_s"] + r["chase_s"] + r["escape_s"])
        for key, v in (("v3_dmg", dmg), ("v3_kill", kill), ("v3_hp", hp), ("v3_death", death),
                       ("v3_burn", burn), ("v3_out", out_), ("v3_time", time)):
            acc[key] += w * v
    acc["net3"] = sum(acc[x] for x in V3_KEYS[1:])
    return acc


def pair_parts_job(setup, level, preset, target, partner, seeds, start_health, ap, ctx):
    """Top-level for the process pool / disk cache."""
    return _pair_parts(setup, level, preset, target, partner, seeds, start_health, ap, ctx)


def _run_vals(r, ctx):
    v = {"net": r["net"], "kill": 1.0 if r["killed"] else 0.0, "died": 1.0 if r["died"] else 0.0,
         "hp_end": r["hp_end"], "pct": r["pct"], "escaped": 1.0 if r["enemy_escaped"] else 0.0,
         "called_off": 1.0 if r.get("called_off") else 0.0}
    if ctx is not None:
        v.update(v3_run(r, ctx))
    return v


def _pair_parts(setup, level, preset, target, partner, seeds, start_health, ap, ctx):
    """Every run of one (target, partner) pair, per R policy, unweighted:
    {"policies": [pol...], "seen": {mode: vals}, "unseen": {pol: {mode: [vals per seed]}}}.
    Same seeds as _pair_stats. ctx (v3_context) adds the v3 values."""
    beh = ek.behaviour(preset)
    policies = ("finisher", "opener") if level >= 6 else (None,)
    out = {"policies": list(policies), "seen": {}, "unseen": {}}
    modes = (None,) if beh is None else ("help", "peel", "leave")
    for pol in policies:
        out["unseen"][str(pol)] = {}
        for m in modes:
            if beh is not None and beh["partner"][m] <= 0:
                continue
            ns = seeds if beh is not None else 1
            runs = []
            for sd in range(ns):
                if beh is None:
                    r = ek.run_kit_gank(setup, level, target, pol, approach=ap, start_health=start_health,
                                        preset=preset, partner=partner, seed=_stable_seed(target, partner, level, sd,
                                                                                          None, None),
                                        seen=None, partner_mode=None, extras=ctx is not None)
                else:
                    r = ek.run_kit_gank(setup, level, target, pol, approach=ap, start_health=start_health,
                                        preset=preset, partner=partner,
                                        seed=_stable_seed(target, partner, level, sd, False, m),
                                        seen=False, partner_mode=m, extras=ctx is not None)
                runs.append(_run_vals(r, ctx))
            out["unseen"][str(pol)][str(m)] = runs
        if beh is not None:
            for m in modes:
                if beh["partner"][m] <= 0 or m in out["seen"]:
                    continue
                r = ek.run_kit_gank(setup, level, target, pol, approach=ap, start_health=start_health,
                                    preset=preset, partner=partner,
                                    seed=_stable_seed(target, partner, level, 0, True, m),
                                    seen=True, partner_mode=m, extras=ctx is not None)
                out["seen"][m] = _run_vals(r, ctx)
    return out


def _mix(parts, preset, w, keys):
    """One pair's stats for P(seen) = w: _pair_stats' sum, same order and
    weights (seen branches first, then unseen, per partner mode), best R
    policy by net (v2, as before)."""
    beh = ek.behaviour(preset)
    best = None
    for pol in parts["policies"]:
        acc = {k: 0.0 for k in keys}
        if beh is None:
            for r in parts["unseen"][str(pol)]["None"]:
                for k in keys:
                    acc[k] += 1.0 * r[k]
        else:
            for seen, pw in ((True, w), (False, 1 - w)):
                for m in ("help", "peel", "leave"):
                    pm = beh["partner"][m]
                    if pw * pm > 0:
                        wgt = pw * pm
                        runs = [parts["seen"][m]] if seen else parts["unseen"][str(pol)][m]
                        ns = len(runs)
                        for r in runs:
                            kk = wgt / ns
                            for k in keys:
                                acc[k] += kk * r[k]
        acc["policy"] = pol
        if best is None or acc["net"] > best["net"]:
            best = acc
    return best


def parts_table(setup, level, preset, pairs, seeds=SEEDS, start_health=None, cache=None, v3=True):
    """{(target, partner): parts} for every ordered pair (memo + disk cache, parallel)."""
    ap = sim.gank_approach(setup, level)
    ctx = v3_context(setup, level, ap) if v3 else None
    skey = json.dumps(setup, sort_keys=True, default=str)
    kn = json.dumps(KNOBS, sort_keys=True, default=str)
    todo, out = [], {}
    for tp in pairs:
        key = ("parts", skey, kn, level, preset, tp, seeds, start_health, v3)
        if key in _MEMO:
            out[tp] = _MEMO[key]
        else:
            todo.append((key, tp))
    if todo:
        args = [(setup, level, preset, tp[0], tp[1], seeds, start_health, ap, ctx) for _, tp in todo]
        if cache is not None:
            res = cache.pmap(pair_parts_job, args, chunksize=4)
        elif len(args) > 8:
            import parallel
            res = parallel.pmap(pair_parts_job, args, chunksize=4)
        else:
            res = [pair_parts_job(*a) for a in args]
        for (key, tp), r in zip(todo, res):
            _MEMO[key] = r
            out[tp] = r
    return out, ap, ctx


_MEMO = {}


def pairs_table(setup, level, preset, pairs, seeds=SEEDS, start_health=None, cache=None):
    """{(target, partner): stats} for every ordered pair needed. In-process
    memo + optional disk cache (sim2_cache.Cache); parallel when many."""
    ap = sim.gank_approach(setup, level)
    skey = json.dumps(setup, sort_keys=True, default=str)
    kn = json.dumps(KNOBS, sort_keys=True, default=str)
    todo, out = [], {}
    for tp in pairs:
        key = (skey, kn, level, preset, tp, seeds, start_health)
        if key in _MEMO:
            out[tp] = _MEMO[key]
        else:
            todo.append((key, tp))
    if todo:
        args = [(setup, level, preset, tp[0], tp[1], seeds, start_health, ap) for _, tp in todo]
        if cache is not None:
            res = cache.pmap(pair_stats_job, args, chunksize=4)
        elif len(args) > 8:
            import parallel
            res = parallel.pmap(pair_stats_job, args, chunksize=4)
        else:
            res = [pair_stats_job(*a) for a in args]
        for (key, tp), r in zip(todo, res):
            _MEMO[key] = r
            out[tp] = r
    return out


def _ordered(comps):
    need = set()
    for c in comps:
        for a, b in c["lanes"]:
            need.add((a, b))
            need.add((b, a))
    return sorted(need)


KEYS = ("net", "kill", "died", "hp_end", "pct", "escaped", "called_off")


def lane_value(table, lane):
    """He ganks this lane and hits the better target (higher net)."""
    a, b = lane
    ra, rb = table[(a, b)], table[(b, a)]
    r = ra if ra["net"] >= rb["net"] else rb
    return dict(r, target=a if r is ra else b, partner=b if r is ra else a)


def comp_value(table, comp, keys=KEYS):
    lanes = [lane_value(table, l) for l in comp["lanes"]]
    out = {k: sum(l[k] for l in lanes) / len(lanes) for k in keys}
    out["lanes"] = lanes
    return out


def summarize(table, comps, keys=KEYS):
    vals = [comp_value(table, c, keys) for c in comps]
    n = len(vals)
    out = {k: sum(v[k] for v in vals) / n for k in keys}
    mean = out["net"]
    out["sd"] = math.sqrt(sum((v["net"] - mean) ** 2 for v in vals) / max(1, n - 1))
    out["n"] = n
    out["by_comp"] = vals
    return out


# ------------------------------------------------------------------ the e2 hook
def gank_value(setup, level, comp=None, lane=None, preset=None, start_health=None, pool=None,
               n=None, seed=1, seeds=SEEDS, cache=None, minute=None, from_camp=None):
    """THE call for step (e2): the expected value of one gank.

    What it ganks (pick one):
      lane=(a, b)   that lane: he hits the better of a and b, the other
                    is the lane partner
      comp=dict     one team (from sample_comps / enumerate_comps): the
                    mean of its two lanes
      neither       the mean over the comps of `pool` ("bots" | "human2014"
                    | "both"): n comps from a covering sample (seed), or
                    n="all" = every comp the pool allows (no sample noise)
    preset: None = knob enemy_preset ("human"); "passive" | "aggressive" | "e1".
    pool: None = knob enemy_pool ("both").
    start_health: None = full; 0.4 = he starts at 40%.
    Returns: net (gank value: damage share + kill bonus - Health lost,
    death penalty included), kill, died (rates), hp_end, pct (damage
    share), escaped (rate the target got away), sd (spread over comps;
    0 for one lane), n (comps), called_off (share of ganks the lane saw
    coming and he called off: they are in net at knob gank_seen_value),
    p_seen + ev, walk_s (the walk in, s), and by_comp / lanes for the
    detail.
    ev: under a preset the ward is already in net (called-off ganks), so
    ev = net and p_seen = called_off (vision is charged once, e1b
    review). Under "e1" (no wards) ev = (1 - p_seen) x net + p_seen x
    gank_seen_value with p_seen from the walk in, as sim.best_gank.

    Step e2a (knob vision_model "wards", the default): under a preset the
    chance the lane sees him comes from tools/vision.py - the enemy
    laners' wards at game time `minute` (MINUTES; None = when this jungler
    first reaches `level` in his own clear + second loop,
    vision.seconds_for_level(level, setup)), his walk in from `from_camp` (None = the route's last
    camp, as the walk in walk_s) into the lane nearest it; Nissa's pet on
    top. "flat" = e1b's ward_chance. Adds "vision" (vision.p_seen's dict:
    p, p_wards, p_flask, up, detour_s, via) and "minute".
    Knob gank_value_version "v3" (default) adds net3 / ev3 and its parts
    (v3_dmg, v3_kill, v3_hp, v3_death, v3_burn, v3_out, v3_time; see
    v3_run). net / ev stay the v2 value. With "flat" + "v2" the dict is
    exactly e1b's."""
    preset = KNOBS["enemy_preset"] if preset is None else preset
    pool = KNOBS["enemy_pool"] if pool is None else pool
    if lane is not None:
        comps = [{"lanes": [list(lane)], "pool": None, "mix": None}]
    elif comp is not None:
        comps = [comp]
    else:
        comps = enumerate_comps(pool) if n == "all" else sample_comps(pool, n, seed)
    v3 = KNOBS["gank_value_version"] == "v3"
    if KNOBS["vision_model"] != "flat" or v3 or minute is not None or from_camp is not None:
        return _gank_value_e2a(setup, level, comps, preset, pool, start_health, seeds, cache, minute,
                               from_camp, v3)
    table = pairs_table(setup, level, preset, _ordered(comps), seeds, start_health, cache)
    out = summarize(table, comps)
    if len(comps) == 1:
        out["sd"] = 0.0
    ap = sim.gank_approach(setup, level)
    if ek.behaviour(preset) is not None:
        out["p_seen"] = out["called_off"]
        out["ev"] = out["net"]
    else:
        p = ap["p_seen"]
        out["p_seen"] = p
        out["ev"] = (1 - p) * out["net"] + p * KNOBS["gank_seen_value"]
    out["walk_s"] = ap["walk_s"]
    out["preset"], out["pool"], out["level"] = preset, pool, level
    return out


def _gank_value_e2a(setup, level, comps, preset, pool, start_health, seeds, cache, minute, from_camp, v3):
    """gank_value with the vision model and / or gank value v3 (see its doc)."""
    import vision
    # the gank's time: his own first reach of the level (from his own route,
    # before from_camp changes it), unless a minute is given
    t = minute * 60.0 if minute is not None else vision.seconds_for_level(level, setup)
    if from_camp is not None:
        vision.check_own_camp(from_camp)
        # the walk in from that camp: the route's last camp decides the lane
        # and the walk (sim.lane_and_tower), so make it the route
        setup = dict(setup, route=[from_camp])
    parts, ap, ctx = parts_table(setup, level, preset, _ordered(comps), seeds, start_health, cache, v3=v3)
    beh = ek.behaviour(preset)
    keys = KEYS + (V3_KEYS if v3 else ())
    vis = None
    if beh is None:
        w0 = 0.0
    elif KNOBS["vision_model"] == "flat":
        w0 = beh["ward_chance"]
    else:
        move = ctx["move_mps"] if ctx is not None else \
            sim.make_engine(setup, level=level).stats().move / sim.UNITS_PER_M
        vis = vision.p_seen(ap["lane"], ap["last_camp"], t, preset, move)
        w0 = vis["p"]
    table = {}
    detour_cost = 0.0
    if v3 and vis is not None and KNOBS["v3_count_time"]:
        detour_cost = ctx["jungle_s"] * vis["detour_s"]       # he walked the detour, seen or not
    for tp, pp in parts.items():
        w = w0
        if beh is not None and "Nissa" in tp:          # her pet sits in a bush (passive), as e1b
            w = 1 - (1 - w) * (1 - beh["pet_vision_chance"])
        st = _mix(pp, preset, w, keys)
        if detour_cost:
            st["net3"] -= detour_cost
            st["v3_time"] -= detour_cost
        table[tp] = st
    out = summarize(table, comps, keys)
    if len(comps) == 1:
        out["sd"] = 0.0
    if beh is not None:
        out["p_seen"] = out["called_off"]
        out["ev"] = out["net"]
        if v3:
            out["ev3"] = out["net3"]
    else:
        p = ap["p_seen"]
        out["p_seen"] = p
        out["ev"] = (1 - p) * out["net"] + p * KNOBS["gank_seen_value"]
        if v3:
            out["ev3"] = (1 - p) * out["net3"] + p * v3_run({"called_off": True}, ctx)["net3"]
    if v3:
        n3 = [c["net3"] for c in out["by_comp"]]
        m3 = out["net3"]
        out["sd3"] = 0.0 if len(n3) == 1 else math.sqrt(sum((x - m3) ** 2 for x in n3) / max(1, len(n3) - 1))
    out["walk_s"] = ap["walk_s"]
    out["vision"] = vis
    out["minute"] = t / 60.0
    out["preset"], out["pool"], out["level"] = preset, pool, level
    return out


# ------------------------------------------------------------------ reports
def print_coverage(pool, n=None, seed=1):
    d = load_pools()
    comps = sample_comps(pool, n, seed, d)
    cv = coverage(comps, pool, d)
    print(f"\n== {pool}: {cv['n']} comps (seed {seed}) of {len(enumerate_comps(pool, d))} possible")
    print("  mix types:", ", ".join(f"{k} {v}" for k, v in cv["mix"].items()))
    print("  per shaper:", ", ".join(f"{k} {v}" for k, v in sorted(cv["shapers"].items(), key=lambda kv: -kv[1])))
    miss = [p for p, v in cv["pairs"].items() if v == 0]
    print(f"  lane pairs: {sum(1 for v in cv['pairs'].values() if v)} of {len(cv['pairs'])} covered;"
          f" min {min(cv['pairs'].values())} max {max(cv['pairs'].values())}"
          + (f"; missing {miss}" if miss else ""))
    return cv


def main(argv=None):
    ap = argparse.ArgumentParser(description="enemy pools, comps, gank table v2")
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--noise", action="store_true")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--n", default=None, help="comps per pool: a number, or all (table default: all)")
    ap.add_argument("--json", help="write the table rows here")
    ap.add_argument("--vision", choices=("wards", "flat"), help="knob vision_model (default: the knob)")
    ap.add_argument("--value", choices=("v3", "v2"), help="knob gank_value_version (default: the knob)")
    a = ap.parse_args(argv)
    if a.vision:
        KNOBS["vision_model"] = a.vision
    if a.value:
        KNOBS["gank_value_version"] = a.value
    if a.n is not None and a.n != "all":
        a.n = int(a.n)
    if a.coverage:
        for p in POOLS:
            print_coverage(p, None if a.n == "all" else a.n)
    if a.noise:
        noise_report()
    if a.table:
        rows = table_v2(n=a.n or "all")
        print_table_v2(rows)
        if a.json:
            with open(a.json, "w", encoding="utf-8") as fh:
                json.dump(rows, fh, indent=1, default=float)
    if not (a.coverage or a.noise or a.table):
        ap.print_help()


def table_v2(junglers=None, levels=LEVELS, pools=("bots", "human2014"), presets=PRESETS + ("e1",), n="all",
             seed=1, seeds=SEEDS):
    import search2
    import sim2_cache
    cache = sim2_cache.Cache("enemy_pools")
    rows = []
    for sh in junglers or ek.JUNGLERS:
        setup = search2.shaper_setup(sh)
        for lv in levels:
            for pool in pools:
                comps = enumerate_comps(pool) if n == "all" else sample_comps(pool, n, seed)
                for pr in presets:
                    v = gank_value(setup, lv, preset=pr, pool=pool, n=n, seed=seed, seeds=seeds, cache=cache)
                    row = {"jungler": sh, "level": lv, "pool": pool, "preset": pr,
                           **{k: v[k] for k in KEYS + ("sd", "n", "ev")},
                           "best_lane": max(v["by_comp"], key=lambda c: c["net"])["lanes"][0]["target"],
                           "targets": _target_summary(v, comps)}
                    # e2a additions (absent with vision_model "flat" + gank_value_version "v2")
                    for k in V3_KEYS + ("ev3", "sd3", "minute"):
                        if k in v:
                            row[k] = v[k]
                    if v.get("vision") is not None:
                        row["vision"] = {k: v["vision"][k] for k in ("p", "p_wards", "p_flask", "up", "detour_s")}
                    if "net3" in v:
                        row["targets3"] = _target_summary(v, comps, "net3")
                    rows.append(row)
    return rows


def _target_summary(v, comps, key="net"):
    """Mean net (or `key`) per target shaper he chose (who is worth ganking)."""
    acc = {}
    for c in v["by_comp"]:
        for l in c["lanes"]:
            acc.setdefault(l["target"], []).append(l[key])
    return {k: sum(x) / len(x) for k, x in acc.items()}


def print_table_v2(rows):
    for pool in sorted({r["pool"] for r in rows}):
        print(f"\n######## pool {pool}")
        for sh in ek.JUNGLERS:
            print(f"\n== {sh}")
            print(f"  {'':10s} " + "  ".join(f"{'L' + str(lv):>30s}" for lv in LEVELS))
            for pr in PRESETS + ("e1",):
                cells = []
                for lv in LEVELS:
                    r = next((x for x in rows if x["jungler"] == sh and x["level"] == lv and x["pool"] == pool
                              and x["preset"] == pr), None)
                    if r is None:
                        cells.append(f"{'-':>30s}")
                        continue
                    c = (f"k{r['kill']*100:3.0f}% d{r['died']*100:3.0f}% hp{r['hp_end']*100:3.0f}% "
                         f"net{r['net']:+.2f}")
                    if "net3" in r:       # e2a: share seen + called off, and gank value v3
                        c += f" off{r['called_off']*100:3.0f}% v3{r['net3']:+.2f}"
                    cells.append(c)
                print(f"  {pr:10s} " + "  ".join(f"{c:>30s}" for c in cells))
        print(f"\n== {pool}: who ganks best (net), per level and preset")
        for lv in LEVELS:
            for pr in PRESETS + ("e1",):
                rs = sorted([x for x in rows if x["pool"] == pool and x["level"] == lv and x["preset"] == pr],
                            key=lambda x: -x["net"])
                if rs:
                    print(f"  L{lv} {pr:10s} " + " > ".join(f"{x['jungler']} {x['net']:+.2f}" for x in rs))
                rs3 = sorted([x for x in rs if "net3" in x], key=lambda x: -x["net3"])
                if rs3:
                    print(f"  L{lv} {pr:10s} v3: " + " > ".join(f"{x['jungler']} {x['net3']:+.2f}" for x in rs3))
        print(f"\n== {pool}: best and worst target he chose at L6 (mean net), per preset")
        for sh in ek.JUNGLERS:
            for pr in PRESETS + ("e1",):
                r = next((x for x in rows if x["jungler"] == sh and x["level"] == 6 and x["pool"] == pool
                          and x["preset"] == pr), None)
                if r is None or not r["targets"]:
                    continue
                t = sorted(r["targets"].items(), key=lambda kv: -kv[1])
                line = f"  {sh:10s} {pr:10s} best {t[0][0]} {t[0][1]:+.2f}  worst {t[-1][0]} {t[-1][1]:+.2f}"
                if r.get("targets3"):
                    t3 = sorted(r["targets3"].items(), key=lambda kv: -kv[1])
                    line += f"  | v3 best {t3[0][0]} {t3[0][1]:+.2f}  worst {t3[-1][0]} {t3[-1][1]:+.2f}"
                print(line)


def noise_report(pools=("bots", "human2014"), sizes=(10, 20, 40, 80), junglers=("basko", "freia", "petrus"),
                 levels=(3, 6), preset="human"):
    """How much the gank value moves between two different comp samples of
    the same size (seeds 1 and 2), and how far each is from all comps."""
    import search2
    import sim2_cache
    cache = sim2_cache.Cache("enemy_pools")
    print(f"\n== noise ({preset}): |sample A - sample B| and |sample - all comps| of net, kill, death rate")
    for pool in pools:
        allc = enumerate_comps(pool)
        for sh in junglers:
            setup = search2.shaper_setup(sh)
            for lv in levels:
                table = pairs_table(setup, lv, preset, _ordered(allc), SEEDS, None, cache)
                truth = summarize(table, allc)
                line = []
                for n in sizes:
                    a = summarize(table, sample_comps(pool, n, 1))
                    b = summarize(table, sample_comps(pool, n, 2))
                    line.append(f"n{n}: A-B {abs(a['net'] - b['net']):.3f} "
                                f"(k {abs(a['kill'] - b['kill'])*100:.1f} d {abs(a['died'] - b['died'])*100:.1f}) "
                                f"A-all {abs(a['net'] - truth['net']):.3f}")
                print(f"  {pool:9s} {sh:8s} L{lv} all={truth['net']:+.3f} sd {truth['sd']:.3f} | " + " | ".join(line))


if __name__ == "__main__":
    main()
