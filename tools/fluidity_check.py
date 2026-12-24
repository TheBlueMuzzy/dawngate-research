"""Sim 2.0 step (g), Fluidity checks (2026-12-24): Petrus's basic build keeps
Fluidity (35 Haste, 15 Power, 10% move speed; its passive Spirit Walk, "you
move through units", is not modelled: items.IGNORED). Muzzy: "i feel like that
item is rarely purchased ... i'd probably end up selling it late for something
more dmg dealing."

1. Sell late (--sell): at about 22, 25 and 28 minutes Petrus sells Fluidity
   (the game gives back its sell_value, 50% of the price: data/items.json,
   data/stats_and_economy.json sell_back_ratio) and buys another item of his
   pool in its slot, as soon as his Vim covers it (price - refund) from that
   minute on. Any item still to buy comes after the swap. Every pool item that
   isn't in the build (and doesn't share a unique passive with it) is tried.
   Judged on the basic build's 81-state grid, same judge, same yardstick.
2. Where its worth comes from (--split): the basic build with one part of
   Fluidity switched off at a time (its Haste on cooldowns, on attack speed,
   on move speed; its Power; its 10% move speed), through the run-time knob
   `fluidity_off` (a list of parts; absent = nothing changes). The knob is
   read by a wrapper around basko.compute_stats installed by this module: no
   shared default or shared code is edited.

    PYTHONHASHSEED=0 python tools/fluidity_check.py --sell     -> results/fluidity_sell.json
    PYTHONHASHSEED=0 python tools/fluidity_check.py --split    -> results/fluidity_split.json
    python tools/fluidity_check.py --report                     -> results/fluidity.md
"""
import hashlib
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basic_builds as bb  # noqa: E402
import basko as bk  # noqa: E402
import gamedata  # noqa: E402
import items as itm  # noqa: E402
import parallel  # noqa: E402
import search2 as s2  # noqa: E402
import sim2_cache  # noqa: E402
import sim2_picks as sp  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
SELL_PATH = os.path.join(RESULTS, "fluidity_sell.json")
SPLIT_PATH = os.path.join(RESULTS, "fluidity_split.json")
REPORT_PATH = os.path.join(RESULTS, "fluidity.md")
SELL_MINUTES = (22, 25, 28)
ITEM = "Fluidity"
PARTS = ("cd", "as", "move", "power", "move_pct")
PART_TEXT = {"cd": "its Haste on cooldowns", "as": "its Haste on attack speed", "move": "its Haste on move speed",
             "power": "its 15 Power", "move_pct": "its 10% move speed"}
SPLITS = [("full", []), ("no Haste on cooldowns", ["cd"]), ("no Haste on attack speed", ["as"]),
          ("no Haste on move speed", ["move"]), ("no Haste at all", ["cd", "as", "move"]), ("no Power", ["power"]),
          ("no 10% move speed", ["move_pct"]), ("no move speed at all", ["move", "move_pct"]),
          ("nothing (an empty slot)", list(PARTS))]


# ------------------------------------------------------------ 1. the knob: Fluidity's parts off
_ORIG_COMPUTE_STATS = getattr(bk, "_fluidity_orig_compute_stats", bk.compute_stats)


def compute_stats_parts(level, page, prof, temp, bs=None):
    """basko.compute_stats, then (only when KNOBS["fluidity_off"] is set and
    the item profile holds Fluidity) the chosen parts of Fluidity taken back
    out of the numbers that use them:
      cd       Haste on cooldowns (stats.haste: only haste_cooldown reads it)
      as       Haste on the basic-attack interval
      move     Haste on move speed (+0.5 per point)
      power    its Power (and the basic attack's Power share)
      move_pct its 10% move speed
    Each part is taken out the way compute_stats put it in (the page's %,
    Underdog, the fight's multipliers), so with nothing off the numbers are
    the same."""
    s = _ORIG_COMPUTE_STATS(level, page, prof, temp, bs)
    off = KNOBS.get("fluidity_off")
    if not off or ITEM not in (prof.get("names") or ()):
        return s
    return take_out(s, off, level, page, prof, temp, bs)


def take_out(s, off, level, page, prof, temp, bs=None):
    bs = bs or bk.BS
    fl = itm.item(ITEM)["stats"]
    pct = lambda k: 1 + page.get(k, 0.0) / 100.0
    ud = temp.get("underdog")
    h_item = fl.get("Haste", 0) * pct("Haste_pct") * (1 + bk.UNDERDOG_PCT if ud == "Haste" else 1) * temp.get("haste_mult", 1.0)
    p_item = fl.get("Power", 0) * pct("Power_pct") * (1 + bk.UNDERDOG_PCT if ud == "Power" else 1) * temp.get("power_mult", 1.0)
    h_cd = s.haste - (h_item if "cd" in off else 0.0)
    h_as = s.haste - (h_item if "as" in off else 0.0)
    h_mv = s.haste - (h_item if "move" in off else 0.0)
    move_pct = bk.permanent_flat(page, prof, "MoveSpeed_pct") + temp.get("move_pct", 0.0)
    move_pct -= fl.get("Movement Speed (%)", 0) if "move_pct" in off else 0.0
    s.move = bk.soft_cap_move((bs["movement_speed"] + 0.5 * h_mv) * (1 + move_pct / 100.0))
    growth = bs["attack_speed_growth_pct_per_level"] / 100.0 * (level - 1)
    s.attack_interval = bk.haste_attack_interval(bs["base_attack_time_seconds"], bs["attack_speed_per_haste_point"], h_as, growth)
    if "power" in off:
        s.power -= p_item
    s.attack_dmg = bk.base_line("basic_attack_damage", level, bs) + bs["basic_attack_power_ratio"] * s.power
    s.haste = h_cd
    return s


def install():
    """Put the wrapper in basko (idempotent; also runs in every worker that
    imports this module to run split_eval_job)."""
    bk._fluidity_orig_compute_stats = _ORIG_COMPUTE_STATS
    bk.compute_stats = compute_stats_parts


install()


def split_eval_job(*args):
    """search2.eval_job in a worker that has the wrapper (this module imported)."""
    return s2.eval_job(*args)


# ------------------------------------------------------------ 2. the timeline with a sell
def sell_value(name):
    return int(itm.item(name)["sell_value"])


def timeline(order, curves, timing=1.0, sell=None):
    """search2.checkpoints, plus one sell: sell = {"t": clock s, "out": item
    sold, "in": item bought in its slot}. Buys before sell["t"] are as in the
    build; then the swap is the next buy, made when his Vim covers
    price(in) - sell_value(out) (never before sell["t"]); the build's
    remaining buys follow. With sell None the output is search2.checkpoints'
    own (tested)."""
    if sell is None:
        return s2.checkpoints(order, curves, timing)
    vim = curves["vim"]
    events, spent, t_prev = [], 0.0, 0.0
    queue = [("buy", n) for n in order]
    swapped = False
    while queue or not swapped:
        nxt = queue[0] if queue else None
        if nxt is not None:
            t_buy = max(t_prev, s2.inv_interp(vim, (spent + itm.full_cost(nxt[1])) / timing))
        if not swapped and (nxt is None or t_buy >= sell["t"]):
            cost = itm.full_cost(sell["in"]) - sell_value(sell["out"])
            t = max(sell["t"], t_prev, s2.inv_interp(vim, (spent + cost) / timing))
            events.append(("swap", sell["out"], sell["in"], t))
            spent += cost
            swapped, t_prev = True, t
            continue
        queue.pop(0)
        spent += itm.full_cost(nxt[1])
        events.append(("buy", nxt[1], None, t_buy))
        t_prev = t_buy
    inv, bought, out = [], {}, []
    horizon = KNOBS["sim2_horizon_s"]
    for k, (what, a, b, t) in enumerate(events):
        if what == "buy":
            inv.append(a)
            bought[a] = t
        else:
            if a not in inv:
                raise ValueError(f"sell {a} at {t:.0f} s: not bought yet (inventory {inv})")
            inv[inv.index(a)] = b
            bought.pop(a)
            bought[b] = t
        nxt_t = events[k + 1][3] if k + 1 < len(events) else max(horizon, t + 60.0)
        held = list(inv)
        extra = {"bought_at": {m: bought[m] for m in held}, "soul_kills0": s2.interp(curves["kills"], curves["fb_t"])}
        if "Strife" in held:
            extra["soul_master_kills0"] = s2.interp(curves["kills"], bought["Strife"])
        out.append({"k": k + 1, "t": t, "level": s2.level_at(curves, t), "kills": s2.interp(curves["kills"], t),
                    "items": held, "cost": sum(itm.full_cost(m) for m in held), "v_std": s2.interp(curves["vim"], t),
                    "weight": max(1.0, nxt_t - t), "extra": extra, "event": what})
    return out


def jobs_for(setup, cps, goal_key, need, scen, steps):
    """search2.build_jobs's jobs for a given checkpoint list (same dicts, so
    the same cache keys for the same states)."""
    page = setup.get("page") or {}
    jobs = []
    for cp in cps:
        v_std = cp["v_std"]
        cand = dict(setup, items=cp["items"], consumables=[], kills0=cp["kills"], **cp["extra"])
        ref = dict(setup, items=[], consumables=[], kills0=cp["kills"], page=s2.add_stats(page, s2.bundle(v_std)))
        ctx = {"key": goal_key, "level": cp["level"], "t": cp["t"], "kills": cp["kills"],
               "enemy_vim": v_std, "enemy_f": scen.get("enemy", 1.0)}
        for dt in steps:
            jobs.append((cand, ref, ctx, need, dt, scen.get("mix")))
    return jobs


def judge_timelines(goal, setup, curves, plans, grid_scen, key, func=None):
    """plans: [(label, order, sell or None)]. Each plan in each grid scenario
    (one dt each, as sim2_picks.judge_grid). Returns {label: [per scenario
    {"score", "comps", "cps": [{t, end, weight, score, items, event}]}]}.
    The whole-game score is judge_grid's (comps time-weighted, then the judge)."""
    func = func or s2.eval_job
    need = tuple(k for k, w in goal["judge"].items() if w)
    all_jobs, index = [], []
    for lab, order, sell in plans:
        for si, sc in enumerate(grid_scen):
            cps = timeline(list(order), curves, sc.get("timing", 1.0), sell)
            jobs = jobs_for(setup, cps, key, need, sc, (sc["dt"],))
            index.append((lab, si, cps, len(all_jobs), len(jobs)))
            all_jobs += jobs
    res = s2.pmap(func, all_jobs)
    out = {}
    for lab, si, cps, start, cnt in index:
        r = res[start:start + cnt]
        w = np.array([cp["weight"] for cp in cps], dtype=float)
        comp = {k: float(np.dot([x[k] for x in r], w) / w.sum()) for k in need}
        rows = [{"t": cp["t"], "end": cp["t"] + cp["weight"], "weight": cp["weight"], "items": cp["items"], "event": cp.get("event", "buy"),
                 "score": s2.combine({k: x[k] for k in need}, goal["judge"]), **{k: x[k] for k in need}} for cp, x in zip(cps, r)]
        out.setdefault(lab, [None] * len(grid_scen))[si] = {"score": s2.combine(comp, goal["judge"]), "comps": comp, "cps": rows}
    return out


def window_score(rows, t0, t1, field="score"):
    """Time-weighted mean of a field over [t0, t1] from checkpoint rows
    (each held from t to end)."""
    tot = acc = 0.0
    for r in rows:
        ov = min(r["end"], t1) - max(r["t"], t0)
        if ov > 0:
            tot += ov
            acc += ov * r[field]
    return acc / tot if tot else float("nan")


def sell_margins(base, var, need):
    """One scenario: the sell plan vs the build. whole = whole-game score
    margin; after = the margin from the swap to the end (both time-weighted
    over the same window); per judge too; t_swap = when the swap happened."""
    sw = next(r for r in var["cps"] if r["event"] == "swap")
    t0, t1 = sw["t"], max(var["cps"][-1]["end"], base["cps"][-1]["end"])
    out = {"whole": var["score"] - base["score"], "t_swap": t0,
           "after": window_score(var["cps"], t0, t1) - window_score(base["cps"], t0, t1)}
    for k in need:
        out[f"after_{k}"] = window_score(var["cps"], t0, t1, k) - window_score(base["cps"], t0, t1, k)
    return out


# ------------------------------------------------------------ 3. the runs
def goal_context(key):
    """What run_basic sets up: the goal, its knobs, his anchors, his curves
    and setup (from the stored basic-build result)."""
    goals = s2.load_goals()
    goal = goals[key]
    res = json.load(open(os.path.join(bb.OUT_DIR, f"{key}.json"), encoding="utf-8"))
    vv = bb.load_values()
    return goal, res, vv["shapers"][goal["shaper"]]["anchors"]


class _Run:
    """KNOBS + anchors + cache as basic_builds.run_basic has them, restored after."""

    def __init__(self, goal, anchors, cache_name, preload=None, extra_code=""):
        self.goal, self.anchors, self.cache_name, self.preload, self.extra_code = goal, anchors, cache_name, preload, extra_code

    def __enter__(self):
        gk = self.goal.get("knobs") or {}
        self.old = {n: KNOBS.get(n) for n in gk}
        KNOBS.update(gk)
        self.anc = bb.anchors_set(self.anchors)
        self.anc.__enter__()
        self.cache = sim2_cache.Cache(self.cache_name)
        self.cache.code = bb.sim_code_hash() + self.extra_code
        if self.preload:          # another cache's results (read only), same keys
            for line in open(os.path.join(sim2_cache.CACHE_DIR, f"{self.preload}.jsonl"), encoding="utf-8"):
                k, _, v = line.rstrip("\n").partition("\t")
                if k and k not in self.cache.data:
                    try:
                        self.cache.data[k] = json.loads(v)
                    except ValueError:
                        pass
        s2.pmap = self.cache.pmap
        return self

    def __exit__(self, *exc):
        s2.pmap = parallel.pmap
        self.anc.__exit__(*exc)
        KNOBS.update(self.old)
        return False


def own_hash():
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def sell_candidates(build, pool, item=ITEM):
    """Every pool item not in the build that can take `item`'s slot (no
    unique passive shared with the rest): [(new item, None)], and the ones
    left out with why."""
    rest = [n for n in build if n != item]
    ok, skipped = [], []
    for n in pool:
        if n in build:
            continue
        if s2.isr.same_passive_clash(rest + [n]):
            skipped.append((n, "shares a unique passive with the build"))
        else:
            ok.append(n)
    return ok, skipped


DAMAGE_TAGS = {"on-hit", "ability-hit", "after-cast", "burst", "dot", "amp", "shred", "mr-shred", "anti-tank"}


def is_damage_item(name, types=None):
    """Damage item = it has Power or Penetration, or a damage passive tag (data/item_types.json)."""
    st = itm.item(name)["stats"]
    if st.get("Power", 0) > 0 or st.get("Defense Penetration", 0) > 0:
        return True
    types = types if types is not None else json.load(open(os.path.join(gamedata.ROOT, "data", "item_types.json"), encoding="utf-8"))
    return bool(DAMAGE_TAGS & set((types["items"].get(name) or {}).get("tags", [])))


def run_sell(key="petrus_basic", minutes=SELL_MINUTES, item=ITEM, log=print):
    goal, res, anc = goal_context(key)
    sh = goal["shaper"]
    build = res["climb"]["final"]["order"]
    if item not in build:
        raise ValueError(f"{key}'s basic build {build} has no {item}")
    pool = s2.goal_pool(goal)
    cands, skipped = sell_candidates(build, pool, item)
    grid = bb.the_grid()
    need = tuple(k for k, w in goal["judge"].items() if w)
    plans = [("build", build, None)] + [(f"{m}:{n}", build, {"t": 60.0 * m, "out": item, "in": n}) for m in minutes for n in cands]
    t0 = time.time()
    log(f"{key}: {len(cands)} items x {len(minutes)} sell times on {len(grid)} grid states")
    with _Run(goal, anc, f"g_fluidity_{key}", preload=f"g_{key}"):
        setup = s2.shaper_setup(sh)
        out = judge_timelines(goal, setup, res["curves"], plans, grid, key)
    w = s2.scen_weights(grid)
    base_scores = [x["score"] for x in out["build"]]
    stored = res["climb"]["final"]["mean"]
    rows = []
    types = json.load(open(os.path.join(gamedata.ROOT, "data", "item_types.json"), encoding="utf-8"))
    for lab, _, sell in plans[1:]:
        per = [sell_margins(b, v, need) for b, v in zip(out["build"], out[lab])]
        after = np.array([p["after"] for p in per])
        whole = np.array([p["whole"] for p in per])
        g = bb.scenario_wins([0.0] * len(grid), list(after), grid)
        rows.append({"minute": int(sell["t"] // 60), "new": sell["in"], "damage_item": is_damage_item(sell["in"], types),
                     "price": itm.full_cost(sell["in"]), "net_cost": itm.full_cost(sell["in"]) - sell_value(item),
                     "t_swap_centre": round(float(np.dot([p["t_swap"] for p in per], w))),
                     "whole_margin": round(float(whole @ w), 4), "after_margin": round(float(after @ w), 4),
                     "after_by_judge": {k: round(float(np.dot([p[f"after_{k}"] for p in per], w)), 4) for k in need},
                     "after_worst": round(float(after.min()), 4), "after_best": round(float(after.max()), 4),
                     "after_win_share": g["win_share"], "after_by": g["by"],
                     "beats_tie_after": bool(float(after @ w) > s2.TIE), "beats_tie_whole": bool(float(whole @ w) > s2.TIE)})
    rows.sort(key=lambda r: (r["minute"], -r["after_margin"]))
    doc = {"note": "tools/fluidity_check.py --sell: Petrus sells Fluidity late (sell_value back) for each pool item, "
                   "judged on the basic build's 81-state grid. whole_margin = whole-game score - the basic build's; "
                   "after_margin = the same from the swap to the end of the game (30:00); after_win_share = share of the "
                   "grid where after_margin > tie; beats_tie_* = the grid mean margin > tie.",
           "goal": key, "build": build, "item": item, "sell_value": sell_value(item), "minutes": list(minutes), "tie": s2.TIE,
           "build_grid_mean": round(float(np.dot(base_scores, w)), 4), "build_grid_mean_stored": stored,
           "skipped": [{"item": n, "why": why} for n, why in skipped], "rows": rows,
           "runtime_s": round(time.time() - t0)}
    with open(SELL_PATH, "w", encoding="utf-8", newline="") as f:
        json.dump(doc, f, indent=1)
    log(f"  build grid mean {doc['build_grid_mean']:+.4f} (stored {stored:+.4f}); {doc['runtime_s']} s")
    return doc


def run_split(key="petrus_basic", splits=SPLITS, log=print):
    goal, res, anc = goal_context(key)
    sh = goal["shaper"]
    build = res["climb"]["final"]["order"]
    grid = bb.the_grid()
    need = tuple(k for k, w in goal["judge"].items() if w)
    w = s2.scen_weights(grid)
    t0 = time.time()
    out = {}
    with _Run(goal, anc, f"g_fluidity_split_{key}", extra_code=own_hash()):
        setup = s2.shaper_setup(sh)
        for lab, off in splits:
            old = KNOBS.get("fluidity_off")
            KNOBS["fluidity_off"] = list(off) or None
            try:
                out[lab] = judge_timelines(goal, setup, res["curves"], [("x", build, None)], grid, key, func=split_eval_job)["x"]
            finally:
                if old is None:
                    KNOBS.pop("fluidity_off", None)
                else:
                    KNOBS["fluidity_off"] = old
            log(f"  {lab}: {time.time() - t0:.0f} s")
    k_fl = build.index(ITEM)
    full = out["full"]
    rows = []
    for lab, off in splits:
        sc = out[lab]
        t_fl = [x["cps"][k_fl]["t"] for x in sc]
        t_end = [x["cps"][-1]["end"] for x in sc]
        held = {k: float(np.dot([window_score(a["cps"], t, e, k) - window_score(b["cps"], t, e, k)
                                 for a, b, t, e in zip(full, sc, t_fl, t_end)], w)) for k in ("score",) + need}
        by_buy = []
        for q in range(k_fl, len(build)):
            by_buy.append({"t": round(float(np.dot([x["cps"][q]["t"] for x in sc], w))), "item": build[q],
                           **{k: round(float(np.dot([a["cps"][q][k] - b["cps"][q][k] for a, b in zip(full, sc)], w)), 4)
                              for k in ("score",) + need}})
        rows.append({"label": lab, "off": list(off), "grid_mean": round(float(np.dot([x["score"] for x in sc], w)), 4),
                     "worth_whole": round(float(np.dot([a["score"] - b["score"] for a, b in zip(full, sc)], w)), 4),
                     "worth_while_held": {k: round(v, 4) for k, v in held.items()}, "by_buy": by_buy})
    doc = {"note": "tools/fluidity_check.py --split: the basic build with parts of Fluidity switched off (knob fluidity_off, "
                   "a wrapper on basko.compute_stats). worth_* = full Fluidity's score - this one's (how much that part is worth); "
                   "worth_while_held = the same from Fluidity's buy to the end, per judge.",
           "goal": key, "build": build, "fluidity_slot": k_fl + 1, "tie": s2.TIE, "rows": rows,
           "stored_grid_mean": res["climb"]["final"]["mean"], "runtime_s": round(time.time() - t0)}
    with open(SPLIT_PATH, "w", encoding="utf-8", newline="") as f:
        json.dump(doc, f, indent=1)
    return doc


# ------------------------------------------------------------ 4. what 35 Haste does for him, in numbers
def plain_numbers(level=10, haste_without=None):
    """Fluidity's parts on Petrus at one level, from the sim's own formulas,
    with the rest of his basic build at its Fluidity buy (Judgement, Conquest)."""
    build = ["Judgement", "Conquest"]
    prof0 = itm.profile(build)
    prof1 = itm.profile(build + [ITEM])
    page = s2.shaper_setup("petrus").get("page") or {}
    old = KNOBS.get("fluidity_off")
    KNOBS.pop("fluidity_off", None)
    try:
        s0 = bk.compute_stats(level, page, prof0, {})
        s1 = bk.compute_stats(level, page, prof1, {})
        import petrus as pt
        spin = {"move_pct": pt.E_MOVE_PCT}
        s0s = bk.compute_stats(level, page, prof0, spin)
        s1s = bk.compute_stats(level, page, prof1, spin)
    finally:
        if old is not None:
            KNOBS["fluidity_off"] = old
    cd0, cd1 = bk.haste_cooldown(10.0, s0), bk.haste_cooldown(10.0, s1)
    return {"level": level, "haste": [round(s0.haste, 1), round(s1.haste, 1)],
            "cooldown_10s": [round(cd0, 2), round(cd1, 2)], "cooldown_cut_pct": round(100 * (1 - cd1 / cd0), 1),
            "attack_interval": [round(s0.attack_interval, 3), round(s1.attack_interval, 3)],
            "attack_speed_gain_pct": round(100 * (s0.attack_interval / s1.attack_interval - 1), 1),
            "move": [round(s0.move, 1), round(s1.move, 1)], "move_spin": [round(s0s.move, 1), round(s1s.move, 1)],
            "move_gain_pct": round(100 * (s1.move / s0.move - 1), 1), "move_gain_spin_pct": round(100 * (s1s.move / s0s.move - 1), 1)}


# ------------------------------------------------------------ report
def fmt(t):
    t = int(round(t))
    return f"{t // 60}:{t % 60:02d}"


def write_report():
    L = ["# Fluidity on Petrus (Sim 2.0 step g, 2026-12-24)", "",
         "Made by `tools/fluidity_check.py --report` from results/fluidity_sell.json and results/fluidity_split.json. "
         "Plain-words reading: notes/sim2/STEP_G.md, section Fluidity.", ""]
    if os.path.exists(SELL_PATH):
        d = json.load(open(SELL_PATH, encoding="utf-8"))
        L += [f"## Selling Fluidity late ({', '.join(d['build'])})", "",
              f"- Fluidity sells for {d['sell_value']} (half its 2100). The new item is bought as soon as his Vim covers "
              "its price minus that, from the sell minute on; anything still to buy comes after.",
              f"- Basic build on the grid: {d['build_grid_mean']:+.4f} (stored {d['build_grid_mean_stored']:+.4f}). Tie {d['tie']}.",
              "- **after** = the margin from the swap to 30:00 (the part of the game the sell changes); **whole** = the whole game "
              "(the basic build's own measure, mostly the 7-23 minutes the sell doesn't touch).", ""]
        for m in d["minutes"]:
            rs = [r for r in d["rows"] if r["minute"] == m]
            L += [f"### At {m}:00", "", "| new item | damage item | swap at (centre) | after | whole | after: duel / gank / reach | "
                  "wins after (> tie) on | worst / best state |", "|---|---|---|---|---|---|---|---|"]
            for r in rs:
                j = r["after_by_judge"]
                L.append(f"| {r['new']} | {'yes' if r['damage_item'] else 'no'} | {fmt(r['t_swap_centre'])} | {r['after_margin']:+.4f}"
                         f"{' **beats tie**' if r['beats_tie_after'] else ''} | {r['whole_margin']:+.4f} | "
                         f"{j.get('duel', 0):+.3f} / {j.get('gank', 0):+.3f} / {j.get('reach', 0):+.3f} | {r['after_win_share']:.0%} | "
                         f"{r['after_worst']:+.3f} / {r['after_best']:+.3f} |")
            L.append("")
        if d["skipped"]:
            L += ["Not tried (can't take the slot): " + ", ".join(f"{s['item']} ({s['why']})" for s in d["skipped"]), ""]
    if os.path.exists(SPLIT_PATH):
        d = json.load(open(SPLIT_PATH, encoding="utf-8"))
        L += [f"## Where Fluidity's worth comes from ({', '.join(d['build'])})", "",
              "Each row = the build with that part of Fluidity switched off. **worth** = how much the build loses without it "
              "(full Fluidity's score minus this one). 'While held' = from Fluidity's buy to the end.", "",
              "| switched off | grid mean | worth (whole game) | worth while held | duel / gank / reach (while held) |",
              "|---|---|---|---|---|"]
        for r in d["rows"]:
            h = r["worth_while_held"]
            L.append(f"| {r['label']} | {r['grid_mean']:+.4f} | {r['worth_whole']:+.4f} | {h['score']:+.4f} | "
                     f"{h.get('duel', 0):+.3f} / {h.get('gank', 0):+.3f} / {h.get('reach', 0):+.3f} |")
        L.append("")
        L.append(f"- Stored basic-build grid mean {d['stored_grid_mean']:+.4f} (the 'full' row must match it).")
        L.append("")
    pn = plain_numbers()
    L += ["## What Fluidity does to his numbers (level 10, with Judgement + Conquest)", "",
          f"- Haste {pn['haste'][0]} -> {pn['haste'][1]}: a 10 s cooldown becomes {pn['cooldown_10s'][1]} s (was {pn['cooldown_10s'][0]}), "
          f"{pn['cooldown_cut_pct']}% shorter.",
          f"- Basic attack every {pn['attack_interval'][0]} s -> {pn['attack_interval'][1]} s ({pn['attack_speed_gain_pct']:+}% attack speed).",
          f"- Move speed {pn['move'][0]} -> {pn['move'][1]} ({pn['move_gain_pct']:+}%); while spinning {pn['move_spin'][0]} -> "
          f"{pn['move_spin'][1]} ({pn['move_gain_spin_pct']:+}%).", ""]
    with open(REPORT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(L) + "\n")


def main(argv):
    if "--sell" in argv:
        run_sell(log=sp.log)
    if "--split" in argv:
        run_split(log=sp.log)
    if "--sell" in argv or "--split" in argv or "--report" in argv:
        write_report()
    parallel.shutdown()


if __name__ == "__main__":
    main(sys.argv[1:])
