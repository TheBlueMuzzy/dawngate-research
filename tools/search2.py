"""Sim 2.0 step (b): one currency (vim), a two-stage build search judged on
power over time, and a robustness grid. Design: notes/sim2/REPORT.md section 3
and the ROBUSTNESS LAYER bullet in STATE.md. Runner: tools/sim2_picks.py.

1. Vim-value layer (vim_values). Every number is turned into vim, the game's
   gold. The yardstick is the "bundle": plain stats in the average legendary's
   mix, priced at the shop's stat rates (knobs stat_vim), so 1000 vim of
   bundle = 1000 vim of raw stats. At three moments of the game (knobs
   sim2_anchors) a shaper holds a bundle standing in for his other items and
   we measure each judge (duel, gank, kill, clear_hp) for
     - more bundle (the ladder: 0, 750, 1500 ... vim),
     - one item, and the same item's stats with its passive switched off.
   A result is read off the ladder: "this item does what X vim of plain stats
   does". Passive worth = item - its stats alone; against its price (item
   price - its stats at shop rates) that says whether the passive is worth it.
2. Stage 1 (stage1): from those values, a fast estimate of every legal
   6-legendary build of a goal, in every buy order: after each buy (at the time
   the vim curve says it is bought) the build is worth the sum of its items'
   values minus what it cost, times the judge's slope there; the states are
   weighted by how long they are held.
3. Stage 2 (judge_builds): the full sim judges the best ~50 the same way,
   after each buy, against a shaper who spent the same vim on the bundle at
   that minute (an even fight = 0).
4. Robustness grid (grid): the finalists across enemy damage mix x enemy
   behind/even/ahead x our buys late/on time/early x time steps.
   Top share = share of scenarios where a build is within TIE of the best.

Every knob is in knobs.py ("Sim 2.0 (b)" block); goals in data/goals.json.
"""
import collections
import itertools
import json
import math
import os
import sys
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import item_builds as ib  # noqa: E402
import items as itm  # noqa: E402
import items_search as isr  # noqa: E402
import late_game as lg  # noqa: E402
import second_loop as sl  # noqa: E402
import sim  # noqa: E402
import three_loadouts as tl  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

STEPS = ib.STEPS
TIE = ib.TIE
JUDGES = ("duel", "gank", "kill", "clear_hp", "reach")
GOALS_PATH = os.path.join(gamedata.ROOT, "data", "goals.json")
LEGENDARY = list(isr.LEGENDARY)


# ------------------------------------------------------------ goals
def load_goals(path=GOALS_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["goals"]


ITEM_POOLS_PATH = os.path.join(gamedata.ROOT, "data", "item_pools.json")


def goal_pool(goal):
    """The legendaries a goal may use: its pool (or all), minus forbidden,
    plus required and fixed-first items. Step (g): pool "item_pools" = the
    shaper's kit + role pool in data/item_pools.json (tools/item_pools.py)."""
    pool = goal.get("pool")
    if pool == "item_pools":
        with open(ITEM_POOLS_PATH, encoding="utf-8") as f:
            pool = json.load(f)["pools"][goal["shaper"]]
    pool = list(pool or LEGENDARY)
    for n in goal.get("required", []) + goal.get("first", []):
        if n not in pool:
            pool.append(n)
    bad = [n for n in pool if n not in LEGENDARY]
    if bad:
        raise ValueError(f"goal {goal.get('name')}: not legendaries: {bad}")
    forb = set(goal.get("forbidden", []))
    return [n for n in pool if n not in forb]


def legal(order, goal):
    """True if a 6-item buy order meets the goal's rules."""
    if len(order) != 6 or len(set(order)) != 6:
        return False
    if any(n in order for n in goal.get("forbidden", [])):
        return False
    if any(n not in order for n in goal.get("required", [])):
        return False
    first = goal.get("first", [])
    if list(order[:len(first)]) != list(first):
        return False
    pool = set(goal_pool(goal))
    if any(n not in pool for n in order):
        return False
    return not isr.same_passive_clash(list(order))


def legal_sets(goal):
    """Every legal item set (sorted tuple) of 6."""
    pool = goal_pool(goal)
    req = list(dict.fromkeys(goal.get("required", []) + goal.get("first", [])))
    rest = [n for n in pool if n not in req]
    out = []
    for extra in itertools.combinations(rest, 6 - len(req)):
        s = req + list(extra)
        if not isr.same_passive_clash(s):
            out.append(tuple(s))
    return out


def orders_of(item_set, goal):
    first = list(goal.get("first", []))
    rest = [n for n in item_set if n not in first]
    for p in itertools.permutations(rest):
        yield tuple(first) + p


# ------------------------------------------------------------ shapers
def shaper_setup(sh):
    """The shaper's guide setup: page, passive stone, route, ability order."""
    if sh in ("basko", "petrus", "salous"):
        return dict(ib.setups()[sh])
    if sh == "freia":
        fr = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))["pick"]
        his = dict(tl.HIS, duelist=("his Duelist page", {"Power": 10.3}))   # = freia_pipeline.PAGES
        b = dict(tl.bases()["basko"])
        b.update(shaper="freia", page=dict(his[fr["page"]][1]), passive=(fr["page"],),
                 order=fr["order"], route=fr["route"])
        return b
    if sh in NEW_SHAPERS:
        # Sim 2.0 (c): no guide build yet. Muzzy's own page closest to the
        # role (tl.HIS), the route every other shaper uses (Basko's current,
        # route_order.json), the kit spec's opener + max order (kits.md).
        page, order, max_order = NEW_SHAPERS[sh]
        ro = json.load(open(os.path.join(ib.RESULTS, "route_order.json"), encoding="utf-8"))
        b = dict(tl.bases()["basko"])
        b.update(shaper=sh, page=dict(tl.HIS[page][1]), passive=(page,), order=order, max_order=max_order,
                 route=list(ro["basko"]["current"]["route"]))
        return b
    raise ValueError(sh)


# Sim 2.0 (c) shapers without a guide build: (page, levels 1-5, max order).
#   Desecrator: tank -> his Warden page (Health + Lifedrain, like Basko and
#     Salous). Q at 1, E at 2, W at 3, max Q then E (kits.md section 3).
#   Viridian: physical assassin -> his Ravager page (Power ramp in long
#     fights, like Petrus). Q at 1, E at 2, W at 3, max E then Q: the
#     fastest first clear of 5 orders tried (kits.md suggested Q W E;
#     comparison in notes/sim2/STEP_C.md).
NEW_SHAPERS = {
    "desecrator": ("warden", "QEWQQ", "QEW"),
    "viridian": ("ravager", "QEWEE", "EQW"),
}


def default_first_back(sh):
    """First-back buys used for the vim curve (the guide's)."""
    if sh == "freia":
        return list(json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))["pick"]["first_back"])
    if sh == "petrus":
        return ["Life", "Might"]          # = tools/petrus_identity.py FIRST_BACK
    return []


# ------------------------------------------------------------ stats in vim
def item_stats(name):
    """The item's own stat lines (no passive)."""
    out = {}
    for k, v in itm.item(name)["stats"].items():
        key = gamedata.ITEM_STAT.get(k)
        if key:
            out[key] = out.get(key, 0.0) + v
    return out


def price_vim(stats):
    """What stats cost at the shop's rates (knobs stat_vim)."""
    rates = KNOBS["stat_vim"]
    return float(sum(v * rates.get(k, 0.0) for k, v in stats.items()))


def passive_budget(name):
    """The designers' price of the passive: item price - its stats at shop rates."""
    return itm.full_cost(name) - price_vim(item_stats(name))


def bundle_mix():
    """Stat mix of 1 vim of 'plain stats': the average legendary's stats per
    vim, scaled so it costs exactly 1 vim at stat_vim rates."""
    rates = KNOBS["stat_vim"]
    tot = collections.Counter()
    for n in LEGENDARY:
        c = itm.full_cost(n)
        for k, v in item_stats(n).items():
            if k in rates:
                tot[k] += v / c / len(LEGENDARY)
    cost = price_vim(tot)
    return {k: v / cost for k, v in tot.items()}


def bundle(vim):
    return {k: v * vim for k, v in bundle_mix().items()}


def add_stats(page, extra):
    out = dict(page or {})
    for k, v in extra.items():
        out[k] = out.get(k, 0.0) + v
    return out


# ------------------------------------------------------------ the curves
def interp(pts, x):
    xs, ys = zip(*pts)
    if x > xs[-1] and len(xs) > 1:       # past the last point: the last slope
        return ys[-1] + (ys[-1] - ys[-2]) / (xs[-1] - xs[-2]) * (x - xs[-1])
    return float(np.interp(x, xs, ys))


def inv_interp(pts, y):
    xs, ys = zip(*pts)
    if y > ys[-1] and len(xs) > 1:
        return xs[-1] + (y - ys[-1]) * (xs[-1] - xs[-2]) / (ys[-1] - ys[-2])
    return float(np.interp(y, ys, xs))


def make_curves(setup, first_back):
    """Vim / level / kill curves (lists of (t, value)) from the second loop
    (first clear, first back, farm to 10:00), then the knobs' anchors.
    Vim = vim earned that can go into legendaries (after the start)."""
    r0 = sl.run(dict(setup), None, buys=[], end_s=600)
    fb = next(x for x in r0["log"] if x["what"] == "recall + shop")
    r = sl.run(dict(setup), None, buys=list(first_back), end_s=600)
    start_spend = sum(itm.full_cost(n) for n in setup.get("items", []) + setup.get("consumables", []))
    v10 = r["vim_total"] - start_spend
    vim_pts = [(0.0, 0.0), (float(fb["t"]), float(fb["vim_left"])), (600.0, float(v10))]
    vim_pts += [tuple(map(float, p)) for p in KNOBS["sim2_vim_after_10"]]
    lv = [(0.0, 1.0)]
    for row in r["log"]:
        if "end" in row and "level" in row:
            lv.append((float(row["end"]), float(row["level"])))
    lv.append((600.0, float(r["level"])))
    lv += [tuple(map(float, p)) for p in KNOBS["sim2_level_after_10"]]
    lv.sort()
    lv = [(t, float(v)) for t, v in zip([p[0] for p in lv], np.maximum.accumulate([p[1] for p in lv]))]
    kp = [(0.0, 0.0), (600.0, float(r["kills"]))]
    kp += [(float(t), float(max(k, r["kills"]))) for t, k in KNOBS["sim2_kills_after_10"]]
    return {"vim": vim_pts, "level": lv, "kills": kp, "fb_t": float(fb["t"]),
            "vim_at_fb": float(fb["vim_left"]), "vim_10": float(v10), "kills_10": r["kills"], "level_10": r["level"]}


def level_at(curves, t):
    return int(min(18, max(1, math.floor(interp(curves["level"], t) + 1e-6))))


def checkpoints(order, curves, timing=1.0):
    """The build after each legendary buy: when (vim curve x timing), at what
    level / kills, what it owns, how long that state is held (weight), and
    the vim a standard shaper has then (v_std: the normal curve)."""
    cum, times = 0.0, []
    for n in order:
        cum += itm.full_cost(n)
        times.append(inv_interp(curves["vim"], cum / timing))
    bought = dict(zip(order, times))
    out = []
    horizon = KNOBS["sim2_horizon_s"]
    for k, n in enumerate(order):
        t = times[k]
        nxt = times[k + 1] if k + 1 < len(order) else max(horizon, t + 60.0)
        inv = list(order[:k + 1])
        extra = {"bought_at": {m: bought[m] for m in inv},
                 "soul_kills0": interp(curves["kills"], curves["fb_t"])}
        if "Strife" in inv:
            extra["soul_master_kills0"] = interp(curves["kills"], bought["Strife"])
        out.append({"k": k + 1, "t": t, "level": level_at(curves, t), "kills": interp(curves["kills"], t),
                    "items": inv, "cost": sum(itm.full_cost(m) for m in inv),
                    "v_std": interp(curves["vim"], t), "weight": max(1.0, nxt - t), "extra": extra})
    return out


# ------------------------------------------------------------ the judges (one moment)
_REF = {}


def _calib(ref_setup, check):
    """dmg_mult making ref_setup's duel end even (late_game.calibrate, one dt, no pool)."""
    dt = KNOBS["dt"]
    m1 = lg.duel(ref_setup, dict(check, dmg_mult=1.0), dt)["margin"]
    m2 = lg.duel(ref_setup, dict(check, dmg_mult=2.0), dt)["margin"]
    if abs(m1 - m2) < 1e-9:
        return 1.0
    return float(1.0 + m1 / (m1 - m2))


def _clear_hp(setup, level, t):
    """Lowest Health share during a full clear (the better tactic). The
    lowest point, not the end: with items, regen and Lifedrain refill him
    before the clear ends, so end Health is 100% for nearly every build."""
    best = -9.0
    for tac in ("all_in", "one_by_one"):
        c = sim.run_clear(dict(setup, tactic=tac), start_level=level, start_time=t)
        best = max(best, c["lowest_hp"] / c["max_hp"])
    return best


def weave_modes(setup):
    """The weave modes to try (knob weave_modes; None = just petrus_weave).
    'aftermath' is the same play as 'off' without Conquest's passive, so it
    is skipped then (no duplicate runs)."""
    modes = KNOBS.get("weave_modes")
    if not modes or setup.get("shaper") != "petrus":
        return [KNOBS.get("petrus_weave", "off")]
    has_am = any(p.get("name") == "Aftermath" for n in setup.get("items", []) for p in itm.item(n).get("passives", []))
    return [m for m in modes if m != "aftermath" or has_am]


def _raw(setup, ctx, checks, need):
    """Raw judge numbers for one setup at one moment. With several weave
    modes (knob weave_modes) each judge keeps its best mode: the player
    picks the better play, like R as opener or finisher."""
    modes = weave_modes(setup)
    if len(modes) > 1:
        old = KNOBS.get("petrus_weave", "off")
        runs = []
        try:
            for m in modes:
                KNOBS["petrus_weave"] = m
                runs.append(_raw_one(setup, ctx, checks, need))
        finally:
            KNOBS["petrus_weave"] = old
        out = {}
        for k in runs[0]:
            vals = [r[k] for r in runs]
            if k == "gank":
                out[k] = max(vals, key=lambda g: g["net"])
            elif k in ("ttk", "walk_s"):
                out[k] = min(vals)
            else:
                out[k] = max(vals)
        return out
    old = KNOBS.get("petrus_weave", "off")
    KNOBS["petrus_weave"] = modes[0]
    try:
        return _raw_one(setup, ctx, checks, need)
    finally:
        KNOBS["petrus_weave"] = old


def _raw_one(setup, ctx, checks, need):
    """Raw judge numbers for one setup at one moment, one way of playing."""
    out = {}
    if "duel" in need:
        mu = KNOBS.get("matchup")
        if mu:      # step (h): the duel vs the archetype's real enemy kits (None = the average enemy, as before)
            out["duel"] = matchup_duel(setup, ctx, mu)
        else:
            out["duel"] = float(np.mean([lg.duel(setup, c, KNOBS["dt"])["margin"] for c in checks]))
    if "kill" in need:
        out["ttk"] = lg.run_duel(setup, checks[0], "opener" if ctx["level"] >= 6 else None)["ttk"]
    if "gank" in need:
        out["gank"] = sim.best_gank(setup, ctx["level"])
    if "clear_hp" in need:
        out["clear_hp"] = _clear_hp(setup, ctx["level"], ctx["t"])
    if "reach" in need:
        # the walk from the last camp to the lane brush (sim.gank_approach):
        # move speed, Haste's move speed, Outrider, grass all count
        out["walk_s"] = sim.gank_approach(dict(setup, kills0=ctx["kills"]), ctx["level"])["walk_s"]
    return out


def _flat_line(pts, x):
    """Straight line through pts [[x, y], ...], held flat before the first and
    after the last (search2.interp runs on past the last point)."""
    xs, ys = zip(*pts)
    return float(np.interp(x, xs, ys))


def reaction_mults(mu, kit, t):
    """Step (h): (Armor multiplier, MR multiplier) on this enemy kit's item
    resists at game time t: 1 + (its peak - 1) x the ramp at t (data/matchup.json
    reaction: x1 until 9:00, its full peak by 25:00). mu["peaks"][kit] = its
    (Armor, MR) peak, set by role and by our jungler's damage type."""
    r = _flat_line(mu["ramp"], t)
    pa, pm = mu["peaks"][kit]
    return 1.0 + (pa - 1.0) * r, 1.0 + (pm - 1.0) * r


def matchup_duel(setup, ctx, mu):
    """Step (h): the duel judge against an enemy team archetype (knob
    "matchup", made by tools/matchup_builds.py). The weighted mean of his
    margin vs each of the archetype's kits (late_game.duel with enemy=kit).
    Each kit has the vim of the moment (ctx enemy_vim) times the grid's
    enemy strength (enemy_f), its item Armor / MR react by reaction_mults,
    and every hit it lands is x its calibrated damage multiplier
    (mu["calib"][kit], a line over game time: what makes a plain-stat
    shaper end that duel even, the same calibration as the average enemy's
    dmg_mult). Knobs are put back after."""
    t, f = ctx["t"], ctx.get("enemy_f", 1.0)
    old = (KNOBS["enemy_item_armor_mult"], KNOBS["enemy_item_mr_mult"])
    tot = 0.0
    try:
        for kit, w in mu["kits"]:
            KNOBS["enemy_item_armor_mult"], KNOBS["enemy_item_mr_mult"] = reaction_mults(mu, kit, t)
            c = {"level": ctx["level"], "game_time_s": t, "creature_kills": ctx["kills"],
                 "enemy_vim": ctx["enemy_vim"] * f, "kit_dmg_mult": _flat_line(mu["calib"][kit], t)}
            tot += w * lg.duel(setup, c, KNOBS["dt"], enemy=kit)["margin"]
    finally:
        KNOBS["enemy_item_armor_mult"], KNOBS["enemy_item_mr_mult"] = old
    return float(tot)


def _ref(ref_setup, ctx, need):
    """The yardstick at one moment (cached per worker): calibrated duels
    (ref_setup ends the duel even vs an enemy of ctx['enemy_vim'] at enemy_f 1;
    enemy_f then makes it weaker / stronger) and its own judge numbers."""
    # the worker pool lives across runs: every knob that moves the ref is in the key
    key = (ctx["key"], ctx["level"], round(ctx["t"]), round(ctx["kills"]), round(ctx["enemy_vim"]),
           ctx.get("enemy_f", 1.0), KNOBS.get("enemy_magic_share"), KNOBS["dt"], tuple(sorted(need)),
           KNOBS.get("haste_model"), KNOBS.get("haste_cut_cap"), KNOBS.get("attack_speed_sum"), KNOBS.get("rage_pierce_creatures"),
           KNOBS.get("petrus_weave"), tuple(KNOBS.get("weave_modes") or ()),
           tuple(sorted((ref_setup.get("page") or {}).items())),
           KNOBS.get("enemy_item_armor_mult"), KNOBS.get("enemy_item_mr_mult"), (KNOBS.get("matchup") or {}).get("id"))
    if key in _REF:
        return _REF[key]
    base = {"level": ctx["level"], "game_time_s": ctx["t"], "creature_kills": ctx["kills"],
            "enemy_vim": ctx["enemy_vim"]}
    checks = []
    for hpm in (1.0, 2.0):
        c = dict(base, hp_mult=hpm)
        c["dmg_mult"] = _calib(ref_setup, c)
        c["enemy_vim"] = ctx["enemy_vim"] * ctx.get("enemy_f", 1.0)
        checks.append(c)
    raw = _raw(ref_setup, ctx, checks, need)
    if "gank" in raw:
        g = SimpleNamespace()
        ev.set_gank_ref(g, raw["gank"])
        raw["gank_ref"] = g
    _REF[key] = (checks, raw)
    return _REF[key]


def eval_job(cand, ref_setup, ctx, need, dt, mix=None):
    """One setup at one moment, every judge in `need`, relative to ref_setup:
    duel = Health-share margin (ref ~ 0 at enemy_f 1), kill = ref kill time /
    kill time - 1, gank = evaluate.gank_part vs the ref's gank, clear_hp =
    lowest Health share during a clear minus the ref's, reach = ref walk
    time to a fight / walk time - 1 (how much sooner it gets there)."""
    KNOBS["dt"] = dt
    KNOBS["enemy_magic_share"] = mix
    need = tuple(need)
    checks, r = _ref(ref_setup, ctx, need)
    c = _raw(cand, ctx, checks, need)
    out = {}
    if "duel" in need:
        out["duel"] = c["duel"]
    if "kill" in need:
        out["kill"] = r["ttk"] / max(1e-6, c["ttk"]) - 1.0
    if "gank" in need:
        out["gank"] = ev.gank_part(c["gank"], r["gank_ref"])
    if "clear_hp" in need:
        out["clear_hp"] = c["clear_hp"] - r["clear_hp"]
    if "reach" in need:
        out["reach"] = r["walk_s"] / max(1e-6, c["walk_s"]) - 1.0
    return out


def combine(comps, weights):
    tot = sum(w for k, w in weights.items() if w)
    return sum(w * comps[k] for k, w in weights.items() if w) / tot


# ------------------------------------------------------------ 1. vim-value layer
LADDER_MIN_RANGE = 0.02     # a judge must move at least this much over the ladder


def monotone(ys):
    """Least-squares non-decreasing fit (pool adjacent violators)."""
    blocks = [[float(y), 1] for y in ys]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] > blocks[i + 1][0]:
            v = (blocks[i][0] * blocks[i][1] + blocks[i + 1][0] * blocks[i + 1][1]) / (blocks[i][1] + blocks[i + 1][1])
            blocks[i] = [v, blocks[i][1] + blocks[i + 1][1]]
            del blocks[i + 1]
            i = max(0, i - 1)
        else:
            i += 1
    out = []
    for v, n in blocks:
        out += [v] * n
    return np.array(out)


def converter(ladder, lad):
    """judge number -> vim, per anchor j and judge k, from the ladder values
    lad[j][k] (j an int or its str). Each ladder is made monotone
    (pool-adjacent-violators: more stats never score lower) and read
    piecewise-linearly; past its ends with the straight-line slope of the
    whole ladder. A judge whose ladder spans under LADDER_MIN_RANGE does not
    move with stats at that moment (e.g. the clear after 15:00: he never
    drops low) -> None. Returns (to_vim(j, k, y), slope[j][k])."""
    xs = np.array(ladder, dtype=float)
    js = [int(j) for j in lad]
    get = {int(j): v for j, v in lad.items()}
    mono = {(j, k): monotone(get[j][k]) for j in js for k in JUDGES}
    slope = {j: {k: float(np.polyfit(xs, np.array(get[j][k]), 1)[0]) for k in JUDGES} for j in js}

    def to_vim(j, k, y):
        j = int(j)
        ys = mono[(j, k)]
        if ys[-1] - ys[0] < LADDER_MIN_RANGE or slope[j][k] <= 1e-9:
            return None
        if y <= ys[0]:
            return float(xs[0] + (y - ys[0]) / slope[j][k])
        if y >= ys[-1]:
            return float(xs[-1] + (y - ys[-1]) / slope[j][k])
        idx = int(np.searchsorted(ys, y, side="left"))
        x0, x1, y0, y1 = xs[idx - 1], xs[idx], ys[idx - 1], ys[idx]
        return float(x0 + (y - y0) / (y1 - y0) * (x1 - x0)) if y1 > y0 else float(x0)
    return to_vim, slope


STAT_STEPS = {"Power": 1000, "Haste": 1000, "Mastery": 1000, "Penetration": 1000, "Health": 1000,
              "Armor": 1000, "MagicResist": 1000, "Lifedrain_pct": 1000, "MoveSpeed_pct": 1000}   # vim of each stat added


def anchor_setup(setup, j, extra_vim, items=(), bought_i=None, more=None):
    """The setup at anchor j: the anchor's other items as bundle (+ extra_vim
    of bundle) on the page, plus `items` (bought at anchor bought_i) and
    `more` raw stats."""
    a = KNOBS["sim2_anchors"][j]
    s = dict(setup, items=list(items), consumables=[], kills0=a["kills"],
             page=add_stats(add_stats(setup.get("page") or {}, bundle(a["other_vim"] + extra_vim)), more or {}))
    if items and bought_i is not None:
        b = KNOBS["sim2_anchors"][bought_i]
        s["bought_at"] = {n: float(b["t"]) for n in items}
        s["soul_kills0"] = float(b["kills"])
        s["soul_master_kills0"] = float(b["kills"])
    return s


def _anchor_ctx(sh, j):
    a = KNOBS["sim2_anchors"][j]
    return {"key": f"anchor-{sh}-{j}", "level": a["level"], "t": float(a["t"]), "kills": float(a["kills"]),
            "enemy_vim": a["other_vim"] + 2850.0}


def vim_values(sh, setup=None, steps=STEPS, log=print, mix=None):
    """Per shaper: every legendary's value in vim at each anchor, per judge,
    with its passive and with its stats alone, and each stat's value per
    1000 vim. Returns a dict (saved to results/vim_values.json).
    mix (step g): the enemy's magic share for every job (None = the centre
    mix, as before): the coach table's physical-heavy / magic-heavy reads."""
    mix = centre_mix() if mix is None else mix
    setup = dict(setup or shaper_setup(sh))
    anchors = KNOBS["sim2_anchors"]
    ladder = KNOBS["sim2_bundle_ladder"]
    variants = []      # (kind, anchor j, bought anchor i, item/stat, x)

    def ctx_setup(j, extra_vim, items=(), bought_i=None, more=None):
        return anchor_setup(setup, j, extra_vim, items, bought_i, more)

    jobs = []
    for j in range(len(anchors)):
        ref = ctx_setup(j, 2850.0)
        ctx = _anchor_ctx(sh, j)
        for x in ladder:
            variants.append(("ladder", j, None, None, x))
            jobs.append(ctx_setup(j, x))
        for st, v in STAT_STEPS.items():
            variants.append(("stat", j, None, st, v))
            jobs.append(ctx_setup(j, 0.0, more={st: v / KNOBS["stat_vim"][st]}))
        for n in LEGENDARY:
            variants.append(("stats_only", j, None, n, None))
            jobs.append(ctx_setup(j, 0.0, more=item_stats(n)))
            for i in range(j + 1):
                variants.append(("item", j, i, n, None))
                jobs.append(ctx_setup(j, 0.0, items=[n], bought_i=i))
    args = []
    for (kind, j, i, n, x), s in zip(variants, jobs):
        ref = ctx_setup(j, 2850.0)
        for dt in steps:
            args.append((s, ref, _anchor_ctx(sh, j), JUDGES, dt, mix))
    log(f"  vim values {sh}: {len(variants)} variants x {len(steps)} steps = {len(args)} sims")
    res = pmap(eval_job, args)
    n = len(steps)
    vals = [{k: float(np.mean([r[k] for r in res[q * n:(q + 1) * n]])) for k in JUDGES}
            for q in range(len(variants))]
    # ladders: per anchor, per judge, value at each ladder point
    lad = {j: {k: [] for k in JUDGES} for j in range(len(anchors))}
    for (kind, j, i, nm, x), v in zip(variants, vals):
        if kind == "ladder":
            for k in JUDGES:
                lad[j][k].append(v[k])

    to_vim, slope = converter(ladder, lad)
    out = {"shaper": sh, "anchors": anchors, "ladder": ladder, "bundle_mix": bundle_mix(),
           "ladder_values": {str(j): lad[j] for j in lad}, "slope_per_vim": {str(j): slope[j] for j in slope},
           "stats": {}, "items": {},
           "raw": [{"kind": kind, "now": j, "bought": i, "name": nm, "x": x, **{k: round(v[k], 5) for k in JUDGES}}
                   for (kind, j, i, nm, x), v in zip(variants, vals)]}
    for (kind, j, i, nm, x), v in zip(variants, vals):
        if kind == "stat":
            out["stats"].setdefault(nm, {})[str(j)] = {k: to_vim(j, k, v[k]) for k in JUDGES}
        elif kind == "stats_only":
            out["items"].setdefault(nm, {"price": itm.full_cost(nm), "stat_price": round(price_vim(item_stats(nm))),
                                         "passive_price": round(passive_budget(nm)), "stats_only": {}, "with": {}})
            out["items"][nm]["stats_only"][str(j)] = {k: to_vim(j, k, v[k]) for k in JUDGES}
        elif kind == "item":
            out["items"][nm]["with"][f"{j}/{i}"] = {k: to_vim(j, k, v[k]) for k in JUDGES}
    return out


def pair_key(a, b):
    return "|".join(sorted((a, b)))


def pair_values(sh, names, vv, setup=None, steps=STEPS, log=print):
    """Two items together, at each anchor (both bought then), in vim per
    judge (read on vv's ladders). Stage 1 uses pair - item a - item b as an
    interaction: Health x Armor multiply (effective Health), and some
    passives feed each other. Only pairs not already in vv["pairs"]."""
    setup = dict(setup or shaper_setup(sh))
    have = vv.get("pairs", {})
    todo = [(a, b) for a, b in itertools.combinations(sorted(set(names)), 2)
            if pair_key(a, b) not in have and not isr.same_passive_clash([a, b])]
    if not todo:
        return have
    A = len(KNOBS["sim2_anchors"])
    args, index = [], []
    for j in range(A):
        ref = anchor_setup(setup, j, 2850.0)
        for a, b in todo:
            s = anchor_setup(setup, j, 0.0, items=[a, b], bought_i=j)
            index.append((j, a, b))
            for dt in steps:
                args.append((s, ref, _anchor_ctx(sh, j), JUDGES, dt, centre_mix()))
    log(f"  pair values {sh}: {len(todo)} pairs x {A} anchors x {len(steps)} steps = {len(args)} sims")
    res = pmap(eval_job, args)
    to_vim, _ = converter(vv["ladder"], vv["ladder_values"])
    n = len(steps)
    out = dict(have)
    for q, (j, a, b) in enumerate(index):
        v = {k: float(np.mean([r[k] for r in res[q * n:(q + 1) * n]])) for k in JUDGES}
        out.setdefault(pair_key(a, b), {})[str(j)] = {k: to_vim(j, k, v[k]) for k in JUDGES}
    return out


def _weighted(cell, ws):
    parts = [(w, cell[k]) for k, w in ws.items() if cell.get(k) is not None]
    tot = sum(w for w, _ in parts)
    return sum(w * x for w, x in parts) / tot if tot else 0.0


def value_table(vv, weights):
    """From vim_values: V[item] -> array (now anchor, bought anchor) of the
    goal-weighted item value in vim, slope[now] (judge points per vim), and
    I[pair key] -> array (now anchor) of the pair's interaction in vim
    (pair - each item alone; judges missing in any of the three are left out)."""
    A = len(vv["anchors"])
    ws = {k: w for k, w in weights.items() if w}
    V = {}
    for n, d in vv["items"].items():
        arr = np.zeros((A, A))
        for j in range(A):
            for i in range(A):
                arr[j, i] = _weighted(d["with"][f"{j}/{min(i, j)}"], ws)
        V[n] = arr
    sl_ = np.array([sum(w * vv["slope_per_vim"][str(j)][k] for k, w in ws.items()) / sum(ws.values())
                    for j in range(A)])
    I = {}
    for key, d in vv.get("pairs", {}).items():
        a, b = key.split("|")
        arr = np.zeros(A)
        for j in range(A):
            pa, ia, ib_ = d[str(j)], vv["items"][a]["with"][f"{j}/{j}"], vv["items"][b]["with"][f"{j}/{j}"]
            cell = {k: (pa[k] - ia[k] - ib_[k]) for k in JUDGES
                    if None not in (pa.get(k), ia.get(k), ib_.get(k))}
            arr[j] = _weighted(cell, ws)
        I[key] = arr * KNOBS["sim2_pair_shrink"]
    return V, sl_, I


# ------------------------------------------------------------ 2. stage 1
def stage1(goal, vv, curves, log=print, orders=None, mode="slope", pairs=True):
    """Rank every legal build of the goal (every buy order) by the vim-value
    estimate. Returns [(order, estimate)] best first. orders: score only
    these. mode "slope": each buy's surplus (value - cost) x the judge's
    points per vim at that minute; "vim": the surplus in vim as it is.
    pairs: add the pair interactions held at each buy (vv["pairs"])."""
    V, slope, I = value_table(vv, goal["judge"])
    if not pairs:
        I = {}
    if mode == "vim":
        slope = np.ones_like(slope)
    anchors_t = np.array([a["t"] for a in vv["anchors"]], dtype=float)
    A = len(anchors_t)
    sets = [tuple(o) for o in orders] if orders is not None else legal_sets(goal)
    n_sets = len(sets)
    if orders is None and n_sets > KNOBS["sim2_stage1_max_sets"]:
        # order-free estimate: each item at the last anchor, bought at the middle
        quick = sorted(sets, key=lambda s: -sum(V[n][A - 1, A // 2] - itm.full_cost(n) for n in s))
        sets = quick[:KNOBS["sim2_stage1_max_sets"]]
        log(f"  stage 1: {n_sets} sets, kept the best {len(sets)} by an order-free estimate")
    names = sorted({n for s in sets for n in s})
    idx = {n: q for q, n in enumerate(names)}
    cost = np.array([itm.full_cost(n) for n in names], dtype=float)
    VT = np.stack([V[n] for n in names])            # (items, A now, A bought)
    vim_x = np.array([p[1] for p in curves["vim"]])
    vim_t = np.array([p[0] for p in curves["vim"]])
    last_rate = (vim_x[-1] - vim_x[-2]) / (vim_t[-1] - vim_t[-2])

    def t_of(v):
        t = np.interp(v, vim_x, vim_t)
        over = v > vim_x[-1]
        t[over] = vim_t[-1] + (v[over] - vim_x[-1]) / last_rate
        return t

    def u_of(t):
        return np.interp(t, anchors_t, np.arange(A, dtype=float))

    def lookup(it, un, ub):
        """Bilinear read of VT[it] at fractional (now, bought) anchors."""
        j0 = np.clip(np.floor(un).astype(int), 0, A - 1)
        j1 = np.clip(j0 + 1, 0, A - 1)
        fj = un - j0
        i0 = np.clip(np.floor(ub).astype(int), 0, A - 1)
        i1 = np.clip(i0 + 1, 0, A - 1)
        fi = ub - i0
        v00, v01 = VT[it, j0, i0], VT[it, j0, i1]
        v10, v11 = VT[it, j1, i0], VT[it, j1, i1]
        return (1 - fj) * ((1 - fi) * v00 + fi * v01) + fj * ((1 - fi) * v10 + fi * v11)

    # pair interactions: IT[PI[a, b]] = interaction by anchor (row 0 = none)
    PI = np.zeros((len(names), len(names)), dtype=int)
    rows_ = [np.zeros(A)]
    for key, arr in I.items():
        a, b = key.split("|")
        if a in idx and b in idx:
            rows_.append(arr)
            PI[idx[a], idx[b]] = PI[idx[b], idx[a]] = len(rows_) - 1
    IT = np.stack(rows_)

    def lookup_pair(pi, un):
        j0 = np.clip(np.floor(un).astype(int), 0, A - 1)
        j1 = np.clip(j0 + 1, 0, A - 1)
        fj = un - j0
        return (1 - fj) * IT[pi, j0] + fj * IT[pi, j1]

    horizon = KNOBS["sim2_horizon_s"]
    out = []
    batch = []

    def flush():
        if not batch:
            return
        O = np.array([[idx[n] for n in o] for o in batch])          # (N, 6)
        cum = np.cumsum(cost[O], axis=1)
        t = t_of(cum.ravel()).reshape(cum.shape)
        u = u_of(t)
        nxt = np.concatenate([t[:, 1:], np.maximum(horizon, t[:, -1:] + 60.0)], axis=1)
        w = np.maximum(1.0, nxt - t)
        score = np.zeros(len(O))
        for k in range(6):
            P = np.zeros(len(O))
            for i in range(k + 1):
                P += lookup(O[:, i], u[:, k], u[:, i])
                if len(IT) > 1:
                    for m in range(i):
                        P += lookup_pair(PI[O[:, m], O[:, i]], u[:, k])
            sl_k = np.interp(u[:, k], np.arange(A, dtype=float), slope)
            score += w[:, k] * sl_k * (P - cum[:, k])
        score /= w.sum(axis=1)
        out.extend(zip(batch, score.tolist()))
        batch.clear()

    for s in sets:
        for o in ([s] if orders is not None else orders_of(s, goal)):
            batch.append(o)
            if len(batch) >= 200000:
                flush()
    flush()
    out.sort(key=lambda r: -r[1])
    return out


# ------------------------------------------------------------ 3. stage 2 (full sim)
def build_jobs(setup, order, curves, goal_key, need, scen, steps):
    """Jobs for one build in one scenario: every checkpoint x time step."""
    cps = checkpoints(order, curves, scen.get("timing", 1.0))
    page = setup.get("page") or {}
    jobs = []
    for cp in cps:
        v_std = cp["v_std"]       # a standard shaper's vim at that minute (= cost at timing 1)
        cand = dict(setup, items=cp["items"], consumables=[], kills0=cp["kills"], **cp["extra"])
        ref = dict(setup, items=[], consumables=[], kills0=cp["kills"], page=add_stats(page, bundle(v_std)))
        ctx = {"key": goal_key, "level": cp["level"], "t": cp["t"], "kills": cp["kills"],
               "enemy_vim": v_std, "enemy_f": scen.get("enemy", 1.0)}
        for dt in steps:
            jobs.append((cand, ref, ctx, need, dt, scen.get("mix")))
    return cps, jobs


def judge_builds(goal, setup, curves, orders, scenarios=None, steps=STEPS, goal_key="g"):
    """Full sim: each order in each scenario -> power-over-time score.
    Returns rows {order, scores: [per scenario], comps (centre), per_buy}."""
    scenarios = scenarios or [{"mix": centre_mix(), "enemy": 1.0, "timing": 1.0}]
    need = tuple(k for k, w in goal["judge"].items() if w)
    all_jobs, index = [], []
    for o in orders:
        for si, sc in enumerate(scenarios):
            cps, jobs = build_jobs(setup, list(o), curves, goal_key, need, sc, steps)
            index.append((tuple(o), si, cps, len(all_jobs), len(jobs)))
            all_jobs += jobs
    res = pmap(eval_job, all_jobs)
    rows = {}
    n = len(steps)
    for o, si, cps, start, cnt in index:
        r = res[start:start + cnt]
        per_buy = []
        for q, cp in enumerate(cps):
            runs = r[q * n:(q + 1) * n]
            comps = {k: float(np.mean([x[k] for x in runs])) for k in need}
            per_buy.append({"k": cp["k"], "t": round(cp["t"]), "level": cp["level"], "weight": cp["weight"],
                            "score": combine(comps, goal["judge"]), **{k: round(v, 4) for k, v in comps.items()}})
        wsum = sum(p["weight"] for p in per_buy)
        score = sum(p["weight"] * p["score"] for p in per_buy) / wsum
        row = rows.setdefault(o, {"order": list(o), "scores": [None] * len(scenarios)})
        row["scores"][si] = score
        if si == 0:
            row["per_buy"] = per_buy
    out = list(rows.values())
    for r in out:
        r["score"] = float(np.mean(r["scores"]))
    return out


# ------------------------------------------------------------ 4. robustness grid
def load_damage_mix(path=None):
    """The enemy damage mixes the grid plays: data/damage_mix.json (knobs
    sim2_damage_mix_file), {"mixes": [{physical_share, weight, label}]}.
    Never hard-coded here. Returns [{magic, weight (sums to 1), label}]."""
    path = path or os.path.join(gamedata.ROOT, KNOBS["sim2_damage_mix_file"])
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is missing: the grid's damage mixes come from it (see notes/sim2/damage_mix.md)")
    with open(path, encoding="utf-8") as f:
        mixes = json.load(f)["mixes"]
    tot = sum(float(m["weight"]) for m in mixes)
    return [{"magic": round(1.0 - float(m["physical_share"]), 6), "weight": float(m["weight"]) / tot,
             "label": m.get("label", "")} for m in mixes]


def scenarios_grid(mix_path=None):
    """mix (from the damage-mix file, with its weight) x enemy x timing; each
    scenario's weight = its mix's weight / (enemy x timing count)."""
    g = KNOBS["sim2_grid"]
    mixes = load_damage_mix(mix_path)
    n = len(g["enemy"]) * len(g["timing"])
    return [{"mix": m["magic"], "enemy": e, "timing": t, "w": m["weight"] / n, "label": m["label"]}
            for m in mixes for e in g["enemy"] for t in g["timing"]]


def centre_mix(mix_path=None):
    """The centre game's magic share: the weighted mean of the file's mixes."""
    return round(sum(m["magic"] * m["weight"] for m in load_damage_mix(mix_path)), 4)


def scen_weights(scen_list):
    """Normalised weights of a scenario list (each scenario's "w", else equal)."""
    w = np.array([float(sc.get("w", 1.0)) for sc in scen_list])
    return w / w.sum()


def top_share_table(table, tie=TIE, weights=None):
    """table: {build: [score per scenario]} -> {build: {mean, worst, top_share}}.
    top share = (weighted) share of scenarios where the build is within `tie`
    of that scenario's best; mean is weighted the same way (weights = the
    scenarios' weights, e.g. the damage-mix file's; None = equal)."""
    keys = list(table)
    M = np.array([table[k] for k in keys], dtype=float)       # (builds, scenarios)
    w = np.ones(M.shape[1]) / M.shape[1] if weights is None else np.asarray(weights, dtype=float) / np.sum(weights)
    best = M.max(axis=0)
    top = M >= best - tie - 1e-12
    return {k: {"mean": float(M[i] @ w), "worst": float(M[i].min()), "top_share": float(top[i] @ w)}
            for i, k in enumerate(keys)}


def best_mean(stats):
    return max(stats, key=lambda k: (stats[k]["mean"], stats[k]["top_share"]))


def robust_pick(stats):
    """Highest top share; ties -> highest mean."""
    return max(stats, key=lambda k: (round(stats[k]["top_share"], 9), stats[k]["mean"]))


def slot_confidence(table, scen_list, core, slots=(3, 4, 5), share_needed=None, tie=TIE):
    # shares are weighted by the scenarios' "w" (the damage-mix file's weights)
    """For builds sharing `core` (their first 3 items): per slot, how often
    each item sits in that slot of a build in the scenario's top group
    (within `tie` of the group's best), "share". Confident = one item tops
    >= share_needed of the scenarios and no other item does too (if two do,
    they are listed in "equal"). Not confident: the 2 options, and per
    scenario value (mix=0.7, ...) how often each tops there."""
    share_needed = KNOBS["sim2_confident_share"] if share_needed is None else share_needed
    group = [k for k in table if tuple(k[:3]) == tuple(core)]
    out = {}
    if not group:
        return out
    M = np.array([table[k] for k in group], dtype=float)
    best = M.max(axis=0)
    top = M >= best - tie - 1e-12            # (builds, scenarios): in the scenario's top group
    nsc = M.shape[1]
    wsc = scen_weights(scen_list) if scen_list and len(scen_list) == nsc else np.ones(nsc) / nsc
    for s in slots:
        # tops[c] = the items that sit in slot s of some top-group build in scenario c
        tops = [{group[b][s] for b in range(len(group)) if top[b, c]} for c in range(nsc)]
        in_top = collections.Counter()
        for c, t in enumerate(tops):
            for n in t:
                in_top[n] += wsc[c]
        ranked = in_top.most_common()
        first = ranked[0]
        share = first[1]
        also = [n for n, v in ranked[1:] if v >= share_needed]
        row = {"wins": {k: v for k, v in ranked}, "item": first[0], "share": share,
               "confident": share >= share_needed and not also, "equal": also}
        if not row["confident"]:
            row["options"] = []
            for name, _ in ranked[:2]:
                where = collections.defaultdict(lambda: [0, 0])
                for c in range(nsc):
                    for dim, val in scen_list[c].items():
                        if dim in ("w", "label"):
                            continue
                        where[(dim, val)][1] += 1
                        if name in tops[c]:
                            where[(dim, val)][0] += 1
                row["options"].append({"item": name, "wins_by": {f"{d}={v}": f"{a}/{b}" for (d, v), (a, b) in
                                                                 sorted(where.items(), key=lambda x: str(x[0]))}})
        out[s + 1] = row
    # order-free view: how often each item is in slots 4-6 of a top build
    late = collections.Counter()
    for c in range(nsc):
        for n in {n for b in range(len(group)) if top[b, c] for n in group[b][slots[0]:]}:
            late[n] += wsc[c]
    out["late_items"] = {n: v for n, v in late.most_common()}
    return out


def spearman(a, b):
    ra = np.argsort(np.argsort(a))
    rb = np.argsort(np.argsort(b))
    if len(a) < 3:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])



# ------------------------------------------------------------ 5. playstyle layer + gap flags
# Engineering calls (Sim 2.0 (b), 2026-12-22), the why in one line each:
# - identity = where the damage comes from (biggest source) + body (Health x
#   resists vs the ref's) + tempo (kill time vs the ref's): the three things
#   a player feels in a fight.
# - "clearer" identity = a bigger share of the damage from its single biggest
#   source: one thing to press to win is easier to play and to write a guide for.
# - stacked stat: >= sim2_stack_share of the build's stat vim in one stat AND
#   >= sim2_stack_ratio x the next stat. The average legendary's biggest
#   stat is a third (Power 0.33), so half in one line at 2.5x the next is a
#   one-stat build, far from the mixes the vim values were measured in.
def stat_vim_shares(items):
    """Share of the build's stat vim (stat_vim prices) per stat, biggest first."""
    rates = KNOBS["stat_vim"]
    tot = collections.Counter()
    for n in items:
        for k, v in item_stats(n).items():
            tot[k] += v * rates.get(k, 0.0)
    s = sum(tot.values()) or 1.0
    return dict(sorted(((k, v / s) for k, v in tot.items() if v > 0), key=lambda x: -x[1]))


def stacked_stat(items):
    """(stat, share, x next) if one stat is stacked far past the others, else None."""
    sh = list(stat_vim_shares(items).items())
    if len(sh) < 2:
        return (sh[0][0], 1.0, float("inf")) if sh else None
    (k, a), (_, b) = sh[0], sh[1]
    if a >= KNOBS["sim2_stack_share"] and a >= KNOBS["sim2_stack_ratio"] * b:
        return k, round(a, 3), round(a / b, 2)
    return None


def haste_past_cap(haste, cdr, coef):
    """(Haste where cooldowns stop shrinking, Haste past it). Past the cap
    Haste still gives attack speed and move speed, not shorter cooldowns.
    flat_pct: cap = (cap - CDR) / coef x 100. ratio: 100/(100 + coef x H)
    x (1 - CDR) = 1 - cap."""
    cap = KNOBS.get("haste_cut_cap")
    if cap is None or coef <= 0:
        return None, 0.0
    if KNOBS.get("haste_model", "flat_pct") == "ratio":
        need = (1 - cdr) / (1 - cap)
        h_cap = max(0.0, (need - 1) * 100.0 / coef)
    else:
        h_cap = max(0.0, (cap - cdr) * 100.0 / coef)
    return h_cap, max(0.0, haste - h_cap)


def source_group(src):
    """'tag:fn1>fn2>...' (sim.Engine.dealt_src) -> a damage source:
    attacks / item_on_hit (folded into attacks later) / spin / Q W E R /
    item_dot / item_spell / other."""
    tag, _, chain = src.partition(":")
    fns = chain.split(">")
    if tag == "basic":
        return "attacks"
    if tag == "item":
        if fns[0] in ("on_hit", "basic_attack"):
            return "item_on_hit"
        if fns[0] == "tick":
            return "item_dot"
        if fns[0] == "ability_hit":
            return "item_spell"
        return "other"
    if tag == "ability":
        for f in fns:
            if f == "spin_tick":
                return "spin"
            for pre in ("cast_", "w_", "q_", "e_", "r_"):
                if f.startswith(pre) and len(f) > len(pre):
                    letter = (f[len(pre)] if pre == "cast_" else pre[0]).upper()
                    if letter in "QWER":
                        return letter
        return "other"
    return "other"


def damage_sources(dealt_src):
    """{group: share of damage}; on-hit item damage counts with the attacks
    (it needs the attack), kept separately as 'on_hit_part' of it."""
    tot = sum(dealt_src.values()) or 1.0
    g = collections.Counter()
    for k, v in dealt_src.items():
        g[source_group(k)] += v / tot
    on_hit = g.pop("item_on_hit", 0.0)
    if on_hit:
        g["attacks"] += on_hit
    out = dict(sorted(g.items(), key=lambda x: -x[1]))
    out["on_hit_part"] = on_hit / out["attacks"] if out.get("attacks") else 0.0
    return out


SOURCE_WORDS = {"attacks": "auto-attack", "spin": "spin-to-win", "item_dot": "burn",
                "item_spell": "spell-proc", "other": "mixed"}


def identity(sources, ehp_ratio, kill_ratio, healed_share, ability_names=None):
    """One line + clarity. sources = damage_sources(); ehp_ratio = its
    effective Health / the ref's; kill_ratio = the ref's kill time / its
    own (> 1 = kills faster); healed_share = Health healed in the duel /
    max Health. Returns (text, clarity, parts)."""
    ability_names = ability_names or {}
    groups = [(k, v) for k, v in sources.items() if k != "on_hit_part"]
    top, share = groups[0] if groups else ("other", 0.0)
    fam = {"abilities": sum(v for k, v in groups if len(k) == 1 or k == "spin"),
           "items": sum(v for k, v in groups if k.startswith("item"))}
    if share < KNOBS["sim2_identity_min_share"]:
        # no single source leads: name the family if one carries the fight
        word = ("ability-combo" if fam["abilities"] >= 0.6 else
                "item-proc" if fam["items"] >= 0.4 else "all-round")
    elif top == "attacks":
        word = "on-hit" if sources.get("on_hit_part", 0.0) >= 0.25 else "auto-attack"
    elif len(top) == 1 and top in "QWER":
        word = f"{ability_names.get(top, top)} ({top})"
    else:
        word = SOURCE_WORDS.get(top, top)
    tank = ehp_ratio >= KNOBS["sim2_tank_ehp"]
    glass = ehp_ratio <= KNOBS["sim2_glass_ehp"]
    fast = kill_ratio >= KNOBS["sim2_fast_kill"]
    role = {(True, False, True): "juggernaut", (True, False, False): "tank",
            (False, True, True): "assassin", (False, True, False): "glass cannon",
            (False, False, True): "skirmisher", (False, False, False): "bruiser"}[(tank, glass, fast)]
    text = f"{word} {role}" + (" with sustain" if healed_share >= KNOBS["sim2_sustain_share"] else "")
    return text, round(share, 3), {"source": top, "role": role, "ehp_ratio": round(ehp_ratio, 3),
                                   "kill_ratio": round(kill_ratio, 3), "healed_share": round(healed_share, 3)}


def power_spikes(per_buy, field, n=2):
    """per_buy: [{t, k, score}] of one build; field: {build: per_buy} (the
    finalists). The field curve at time t = the median of every build's
    score at t (each build holds its last checkpoint's score). Spike = a
    buy where (own - field) jumps most. Returns the n biggest positive jumps
    [{t, k, jump, vs_field}] in time order, and the moment it is strongest
    vs the field."""
    def at(pb, t):
        v = pb[0]["score"]
        for p in pb:
            if p["t"] <= t + 1e-9:
                v = p["score"]
        return v

    def rel(t):
        return at(per_buy, t) - float(np.median([at(pb, t) for pb in field.values()]))

    jumps = []
    for i, p in enumerate(per_buy):
        before = rel(p["t"] - 1) if i else 0.0
        now = rel(p["t"])
        jumps.append({"t": p["t"], "k": p["k"], "jump": round(now - before, 4), "vs_field": round(now, 4)})
    up = sorted([j for j in jumps if j["jump"] > 0], key=lambda j: -j["jump"])[:n]
    peak = max(jumps, key=lambda j: j["vs_field"]) if jumps else None
    return sorted(up, key=lambda j: j["t"]), peak


def tie_group(stats, tie=TIE):
    """Every build whose (weighted) mean is within `tie` of the best mean:
    Muzzy's "equally good"."""
    top = max(v["mean"] for v in stats.values())
    return [b for b in stats if stats[b]["mean"] >= top - tie - 1e-12]


def tie_break(stats, info, pick=None, tie=TIE):
    """The pick from the tie group (tie_group: within `tie` of the best mean):
    fewest gap flags first, then the clearer identity (bigger share of damage
    from one source; only a gap over sim2_clarity_margin counts), then top
    share, then mean. info[build] = {"flags": [...], "clarity": x}. `pick`
    is ignored (kept for old callers). Returns (pick, the group in order)."""
    group = [b for b in tie_group(stats, tie) if b in info] or tie_group(stats, tie)
    # clarity only counts when it is clearly bigger: within sim2_clarity_margin
    # of the clearest build with as few flags, top share and mean decide
    nflags = {b: len(info.get(b, {}).get("flags", [])) for b in group}
    best_c = {n: max(info.get(b, {}).get("clarity", 0.0) for b in group if nflags[b] == n) for n in set(nflags.values())}
    margin = KNOBS["sim2_clarity_margin"]

    def key(b):
        c = info.get(b, {}).get("clarity", 0.0)
        clear_enough = c >= best_c[nflags[b]] - margin - 1e-12
        return (nflags[b], not clear_enough, -stats[b]["top_share"], -stats[b]["mean"], -c)
    group.sort(key=key)
    return group[0], group


def tie_reason(stats, info, group):
    """Why the tie-break put group[0] first, in plain words (the same steps
    as tie_break: flags, clarity with its margin, top share, mean)."""
    p = group[0]
    if len(group) == 1:
        return "it is the only build within the tie of the best mean"
    nf = {b: len(info.get(b, {}).get("flags", [])) for b in group}
    cl = {b: info.get(b, {}).get("clarity", 0.0) for b in group}
    ip = info.get(p, {})
    parts = []
    more_flags = [b for b in group if nf[b] > nf[p]]
    if more_flags:
        parts.append(f"fewer gap flags ({nf[p]}) than {len(more_flags)} of the {len(group) - 1} others")
    same = [b for b in group if nf[b] == nf[p]]
    margin = KNOBS["sim2_clarity_margin"]
    best_c = max(cl[b] for b in same)
    clear = [b for b in same if cl[b] >= best_c - margin - 1e-12]
    less_clear = [b for b in same if b not in clear]
    if less_clear:
        parts.append(f"a clearer identity ('{ip.get('identity', '?')}', {cl[p]:.0%} of its damage from one source) "
                     f"than {len(less_clear)} others (at most {max(cl[b] for b in less_clear):.0%})")
    rivals = [b for b in clear if b != p]
    if rivals:
        if stats[p]["top_share"] > max(stats[b]["top_share"] for b in rivals) + 1e-9:
            parts.append(f"the highest top share ({stats[p]['top_share']:.0%}) of the {len(rivals) + 1} equally clear ones")
        else:
            parts.append(f"the highest mean ({stats[p]['mean']:+.3f}) of the equally clear ones with the top share "
                         f"({stats[p]['top_share']:.0%})")
    return "; ".join(parts) or "first in the tie-break order"


def detail_job(cand, ref_setup, ctx, dt, mix=None):
    """One centre look at a build at one moment: damage sources, body and
    tempo vs the ref, sustained damage on the tanky check (Health x2, a
    stand-in for long single-target fights like the Parasite)."""
    KNOBS["dt"] = dt
    KNOBS["enemy_magic_share"] = mix
    checks, _ = _ref(ref_setup, ctx, ("duel",))
    pol = "opener" if ctx["level"] >= 6 else None
    out = {}
    old_weave = KNOBS.get("petrus_weave", "off")
    for name, setup in (("cand", cand), ("ref", ref_setup)):
        # the way of playing the kill judge keeps (fastest kill; weave_modes)
        modes = weave_modes(setup)
        if len(modes) > 1:
            def ttk_of(m):
                KNOBS["petrus_weave"] = m
                return lg.run_duel(setup, checks[0], pol)["ttk"]
            KNOBS["petrus_weave"] = min(modes, key=ttk_of)
        else:
            KNOBS["petrus_weave"] = modes[0]
        r1 = lg.run_duel(dict(setup, trace_sources=True), checks[0], pol)
        r2 = lg.run_duel(setup, checks[1], pol)
        KNOBS["petrus_weave"] = old_weave
        e = sim.make_engine(dict(setup, kills0=ctx["kills"]), level=ctx["level"], t=ctx["t"])
        st = e.stats()
        ehp = st.max_hp * (2 + (st.armor + st.mr) / 100.0) / 2.0
        out[name] = {"ttk": r1["ttk"], "dps_long": r2["dealt"] / max(1e-6, r2["ttk"]), "ehp": ehp,
                     "healed_share": r1["healed"] / max(1.0, r1["max_hp"]), "dealt_src": r1["dealt_src"],
                     "haste": st.haste, "cdr": st.cdr, "cdr_coef": getattr(st, "cdr_coef", 0.0),
                     "stats": {k: round(getattr(st, k), 2) for k in ("max_hp", "armor", "mr", "power", "haste",
                                                                      "mastery", "attack_interval")}}
    return out


# ------------------------------------------------------------ 6. the vim curve (Sim 2.0 b, 2026-12-22)
def item_curve(vv, name, weights):
    """Is the item under, on or over the curve for this shaper and goal?
    Worth = its stats at the shop's vim rates (knobs stat_vim) + its
    passive's measured worth (item with its passive minus its stats alone,
    in vim, judges weighted as the goal does, mean over the anchors), vs its
    price. Over = worth > price x (1 + sim2_curve_band), under < (1 - band)."""
    d = vv["items"][name]
    ws = {k: w for k, w in weights.items() if w}
    A = len(vv["anchors"])
    passive = [_weighted(d["with"][f"{j}/{j}"], ws) - _weighted(d["stats_only"][str(j)], ws) for j in range(A)]
    whole = [_weighted(d["with"][f"{j}/{j}"], ws) for j in range(A)]
    pw = float(np.mean(passive))
    eff = (d["stat_price"] + pw) / d["price"]
    band = KNOBS["sim2_curve_band"]
    verdict = "over" if eff > 1 + band else "under" if eff < 1 - band else "on"
    return {"item": name, "price": d["price"], "stat_price": d["stat_price"], "passive_price": d["passive_price"],
            "passive_worth": round(pw, 1), "passive_by_anchor": [round(x, 1) for x in passive],
            "whole_measured": round(float(np.mean(whole)), 1), "efficiency": round(eff, 3), "verdict": verdict}


def build_efficiency(vv, build, weights):
    """The build's worth (stats at vim rates + measured passives) / its price."""
    cs = [item_curve(vv, n, weights) for n in build]
    return round(sum(c["stat_price"] + c["passive_worth"] for c in cs) / sum(c["price"] for c in cs), 3)
