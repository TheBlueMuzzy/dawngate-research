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


def comp_value(table, comp):
    lanes = [lane_value(table, l) for l in comp["lanes"]]
    out = {k: sum(l[k] for l in lanes) / len(lanes) for k in KEYS}
    out["lanes"] = lanes
    return out


def summarize(table, comps):
    vals = [comp_value(table, c) for c in comps]
    n = len(vals)
    out = {k: sum(v[k] for v in vals) / n for k in KEYS}
    mean = out["net"]
    out["sd"] = math.sqrt(sum((v["net"] - mean) ** 2 for v in vals) / max(1, n - 1))
    out["n"] = n
    out["by_comp"] = vals
    return out


# ------------------------------------------------------------------ the e2 hook
def gank_value(setup, level, comp=None, lane=None, preset=None, start_health=None, pool=None,
               n=None, seed=1, seeds=SEEDS, cache=None):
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
    gank_seen_value with p_seen from the walk in, as sim.best_gank."""
    preset = KNOBS["enemy_preset"] if preset is None else preset
    pool = KNOBS["enemy_pool"] if pool is None else pool
    if lane is not None:
        comps = [{"lanes": [list(lane)], "pool": None, "mix": None}]
    elif comp is not None:
        comps = [comp]
    else:
        comps = enumerate_comps(pool) if n == "all" else sample_comps(pool, n, seed)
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
    a = ap.parse_args(argv)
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
                    rows.append({"jungler": sh, "level": lv, "pool": pool, "preset": pr,
                                 **{k: v[k] for k in KEYS + ("sd", "n", "ev")},
                                 "best_lane": max(v["by_comp"], key=lambda c: c["net"])["lanes"][0]["target"],
                                 "targets": _target_summary(v, comps)})
    return rows


def _target_summary(v, comps):
    """Mean net per target shaper he chose (who is worth ganking)."""
    acc = {}
    for c in v["by_comp"]:
        for l in c["lanes"]:
            acc.setdefault(l["target"], []).append(l["net"])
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
                    cells.append(f"k{r['kill']*100:3.0f}% d{r['died']*100:3.0f}% hp{r['hp_end']*100:3.0f}% "
                                  f"net{r['net']:+.2f}")
                print(f"  {pr:10s} " + "  ".join(f"{c:>30s}" for c in cells))
        print(f"\n== {pool}: who ganks best (net), per level and preset")
        for lv in LEVELS:
            for pr in PRESETS + ("e1",):
                rs = sorted([x for x in rows if x["pool"] == pool and x["level"] == lv and x["preset"] == pr],
                            key=lambda x: -x["net"])
                if rs:
                    print(f"  L{lv} {pr:10s} " + " > ".join(f"{x['jungler']} {x['net']:+.2f}" for x in rs))
        print(f"\n== {pool}: best and worst target he chose at L6 (mean net), per preset")
        for sh in ek.JUNGLERS:
            for pr in PRESETS + ("e1",):
                r = next((x for x in rows if x["jungler"] == sh and x["level"] == 6 and x["pool"] == pool
                          and x["preset"] == pr), None)
                if r is None or not r["targets"]:
                    continue
                t = sorted(r["targets"].items(), key=lambda kv: -kv[1])
                print(f"  {sh:10s} {pr:10s} best {t[0][0]} {t[0][1]:+.2f}  worst {t[-1][0]} {t[-1][1]:+.2f}")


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
