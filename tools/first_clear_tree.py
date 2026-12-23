"""
Sim 2.0 step (e2b): the first clear as a decision tree.

    python tools/first_clear_tree.py --table              every jungler x preset x pool (writes results/first_clear_tree.json)
    python tools/first_clear_tree.py --jungler freia      one jungler, every preset x pool, with the decision lists
    python tools/first_clear_tree.py --sens               the two open questions (our laners join; human first-ward time)

What it does (notes/sim2/STEP_E2B.md):
  From 0:00 to 8:00 he makes a choice after every camp:
    next        keep clearing his route (the default)
    camp:X      skip ahead to the nearest camp that is up (X)
    route:X     (at 0:00 only) start one of the existing route options (first camp X, then the shortest walk)
    pigs        take his Money Pigs now
    gank        gank the lane nearest this camp (enemy_pools.gank_value at this level, minute, camp, Health)
    parasite    take the Parasite (parasite.parasite_take), only when it is safe
    back        recall + shop (the second loop's back), then the second loop to 8:00
    back+parasite   back, then the Parasite, then the second loop
  Every path is finished by the DEFAULT policy (his route in order, his pigs,
  the gank at the lane, back, the second loop's farming to 8:00), so the
  root's path is the fixed route = second_loop.run() exactly.
  The search is a beam search: each depth keeps the BEAM best nodes, each
  judged by its finished path's score.

Score (in Vim, at 8:00): his kill Vim + XP x v3_xp_in_vim + every gank's v3
value without its time part (the clock already pays his time: what he did
not farm) / v3 per_vim, minus a detour's time, minus a collapse; + the
teammates' Parasite Vim; minus the expected camp steals (his loss + the
enemy's gain). Ties: Vim spent at the first back (power).

Enemy map behaviour (data/enemy_behaviour.json "map", per preset, each value with its why):
  invade at the start (a root chance branch), the enemy jungler's counter-
  jungling (a chance per camp-minute on his far side; higher when it knows
  where he is: its ward on his buff side, or seeing him gank), laners dipping
  into the camp nearest their lane between waves, and collapses on his ganks.
Every old path is unchanged: nothing outside this file calls it.
"""
import argparse
import copy
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gamedata  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS, passive_vim  # noqa: E402

SHAPERS = ("basko", "petrus", "salous", "freia", "desecrator", "viridian")
PRESETS = ("human", "passive", "aggressive")
POOLS = ("bots", "human2014")
RESULTS = os.path.join(gamedata.ROOT, "results", "first_clear_tree.json")

# The search's own settings (not the game's): each with its why.
TREE = {
    "horizon_s": 480.0,      # 8:00: past every jungler's fixed first back (5:00-6:05) and a minute of the second loop, so an early back and a late one are judged at the same clock
    "beam": 16,              # nodes kept per depth (+ the seeds of --polish). 32 found a better path on Basko human/human2014 (+51: a second gank) but takes ~115 s per branch vs ~40 s (16) and ~25 s (8): the table at 32 would be ~2.5 h, so 16 + seeds, with the runner-up and its gap reported per cell (STEP_E2B.md)
    "max_ganks": 2,          # ganks before the first back (the default path has 1, at the end): a third never paid in the checks
    "min_gank_level": 2,     # a level-1 gank has no second ability: never worth it in e1b's tables
    "min_gank_hp": 0.35,     # below this share of Health he doesn't gank (he'd be the one killed)
    "wait_max_s": 30.0,      # a camp or the Parasite is a choice only if he waits at most this long for it
    "team_parasite_vim": True,   # count the teammates' Parasite Vim (4 of the 5 shares): a gank's value counts the team too
    "steal_enemy_gain": 1.0,     # a stolen camp: his loss + the enemy's gain at the same price (a gank counts the target's loss too)
    "max_depth": 24,
    "min_camp_start_hp": 0.20,   # below this share of Health he doesn't START a camp after a choice: it counts as "would kill him" (refused as a choice; ends the default clear with a back). The engine lets him clear on to ~5% (it only checks he survives), which a player wouldn't risk: an enemy jungler or laner showing up kills him (e2b review: Freia cleared ugger-w down to 6%). 20% ~ one camp's worth of damage margin. 0 = off. The fixed route (the baseline, = second_loop.run) is not changed
    "target_dmg_by_effect": True,  # the target's damage counts only when it kills or makes it recall (e2b review fix 10): damage that does neither regenerates; what it costs the target in lane is already in 'out' / the recall, the kill in 'kill'. False = v3 as it is (damage share at the currency rate)
    "tie_vim": 25.0,             # a runner-up policy within this many Vim of the best is a tie (the table says so): smaller than one small camp (fungus ~60 Vim with its XP) and than the model's guessed parts
    "parasite": False,           # a SOLO Parasite take is a choice. Off by default (step f): Muzzy (2026-12-23): "Some builds and shapers could do it, but it's a big risk. Generally the debuffs and damage that the parasite do mean you need someone else to also help. solo sometimes, but not usually". The solo take stays reachable: every cell also reports it as the "risky option" reading (solo_parasite: its Vim and the Health he keeps). True = e2b's default (the old path, no_parasite reading instead). Team takes (a laner helps): a later step
    "parasite_probe": True,      # with "parasite" off: the take is still simulated where it would be a choice and noted (PARASITE_TRIES), never taken: the search is the same, and the notes say whether the risky reading can differ (run_combo searches it only then)
    "parasite_safe_margin": 0.05,  # Health share he must keep ABOVE the 25% "safe" line (knob parasite_safe_hp_share) for the tree to take the Parasite: the tree picks the one back time + items out of ~10 that clears the line (a selection, like the horizon), and one item swap at the first back moves his Health left by 7 points (Freia Time -> Clarity: 24% -> 31%; Petrus Power -> Might: dies -> 25.4%); 5 points is about half of that, so a take kept by less is noise (e2b review doubt 1)
}

ACTION_WORDS = {"next": "keep clearing his route", "pigs": "take his Money Pigs", "gank": "gank",
                "parasite": "take the Parasite", "back": "go back (recall + shop)",
                "back+parasite": "go back, then take the Parasite"}


# ------------------------------------------------------------------ data
_MAP = None


def map_values(preset):
    """The map-level enemy behaviour of a preset (flat dict). None for 'e1'."""
    global _MAP
    if preset in (None, "e1"):
        return None
    if _MAP is None:
        with open(os.path.join(gamedata.ROOT, "data", "enemy_behaviour.json"), encoding="utf-8") as fh:
            _MAP = json.load(fh)["map"]
    p = _MAP["presets"][preset]
    return {k: (v["value"] if isinstance(v, dict) and "value" in v else v) for k, v in p.items() if k != "what"}


def _with_pigs(fn, *a):
    old = KNOBS["include_money_pigs"]
    KNOBS["include_money_pigs"] = True
    try:
        return fn(*a)
    finally:
        KNOBS["include_money_pigs"] = old


_PLACES = {}


def all_places():
    """His side's camps + his Money Pigs, as the second loop sees them."""
    if "all" not in _PLACES:
        _PLACES["all"] = {c["place"]: c for c in _with_pigs(sim.side_camps)}
    return _PLACES["all"]


def own_camps():
    """His side's camps without the pigs (vision's and gank_value's camps)."""
    if "own" not in _PLACES:
        old = KNOBS["include_money_pigs"]
        KNOBS["include_money_pigs"] = False
        try:
            _PLACES["own"] = [c["place"] for c in sim.side_camps()]
        finally:
            KNOBS["include_money_pigs"] = old
    return _PLACES["own"]


def side_of(place):
    """'top' / 'bottom' (the lane nearest it), 'base', or 'mid' (the Parasite)."""
    if place == sim.FOUNTAIN_ID:
        return "base"
    if place == "parasite":
        return "mid"
    if place.startswith("lane-"):
        return place.split("-", 1)[1]
    return sim.nearest_lane(place)[0].split("-", 1)[1]


def invade_camp():
    """The buff an invading team takes at the start: his buff nearest their
    fountain by walk (buff-ugger-w: 486 m, the other two 500 m)."""
    buffs = [p for p in own_camps() if p.startswith("buff-")]
    return min(buffs, key=lambda p: sim.walk_m("fountain-spirit", p))


def dip_camps(n_per_lane):
    """The camps a laner can take between waves: the n nearest each lane middle."""
    out = []
    for lane in ("lane-top", "lane-bottom"):
        out += sorted(own_camps(), key=lambda p: sim.walk_m(p, lane))[:int(n_per_lane)]
    return out


_EJ = {}


def ej_ward():
    """The enemy jungler's smart ward on his jungle (vision model: walls block
    sight, 29 m): of every walkable spot within 29 m of one of his buffs, the
    one that sees the most of his camps (buff 1, small camp 0.5; ties: the
    buff nearest the enemy fountain). Returns {spot, sees: [camps]}."""
    if "w" in _EJ:
        return _EJ["w"]
    import terrain
    import vision
    sight = vision.ward("sight_m")
    camps = {p: np.array([terrain.snap(*xy)], dtype=float) for p, xy in vision.own_camps().items()}
    g = vision._grid()
    step = max(1, int(round(2.0 / terrain.m_per_px())))
    rad = int(math.ceil(sight / terrain.m_per_px()))
    best = None
    order = sorted([p for p in camps if p.startswith("buff-")],
                   key=lambda p: sim.walk_m("fountain-spirit", p))
    for rank, b in enumerate(order):
        bc, br = camps[b][0]
        for dc in range(-rad, rad + 1, step):
            for dr in range(-rad, rad + 1, step):
                c, r = int(bc + dc), int(br + dr)
                if not (0 <= r < g.shape[0] and 0 <= c < g.shape[1]) or not g[r, c]:
                    continue
                sees = [p for p, px in camps.items() if vision.visible((c, r), px, sight)[0]]
                if b not in sees:
                    continue
                score = sum(1.0 if p.startswith("buff-") else 0.5 for p in sees)
                key = (score, -rank)
                if best is None or key > best[0]:
                    best = (key, (c, r), sees)
    _EJ["w"] = {"spot_px": best[1], "sees": sorted(best[2]), "score": best[0][0]}
    return _EJ["w"]


def ej_up(t, mv):
    """Chance the enemy jungler's ward is on his buff side at time t (s)."""
    if t < mv["ej_ward_from_s"]:
        return 0.0
    if t < mv["ej_ward_from_s"] + 180.0:     # its first ward lives 180 s (ability_Item_Ward)
        return 1.0
    return float(mv["ej_ward_use"])


# ------------------------------------------------------------------ the gank values
_GCACHE = {}


def _code_hash():
    """Every tools/*.py except this file + every data/*.json: the parts cache
    (sim2_cache) key, so editing the tree doesn't throw away gank sims."""
    h = hashlib.sha1()
    for sub, ext in (("tools", ".py"), ("data", ".json")):
        d = os.path.join(gamedata.ROOT, sub)
        for n in sorted(os.listdir(d)):
            if n.endswith(ext) and n != "first_clear_tree.py":
                with open(os.path.join(d, n), "rb") as f:
                    blob = f.read().replace(b"\r\n", b"\n")
                if n == "enemy_behaviour.json":      # the map section is read only here
                    j = json.loads(blob)
                    j.pop("map", None)
                    blob = json.dumps(j, sort_keys=True).encode("utf-8")
                h.update(n.encode("utf-8") + b"\0" + blob)
    return h.hexdigest()


_PARTS_CACHE = []


def parts_cache():
    if not _PARTS_CACHE:
        import sim2_cache
        c = sim2_cache.Cache("first_clear_tree_parts")
        c.code = _code_hash()
        _PARTS_CACHE.append(c)
    return _PARTS_CACHE[0]


def hp_bucket(share):
    """Gank start Health in three buckets (each one a set of gank sims):
    >= 0.85 full (None), >= 0.55 -> 0.7, else 0.4."""
    if share >= 0.85:
        return None
    return 0.7 if share >= 0.55 else 0.4


DMG_CHECK = {"runs": 0, "mismatch": 0}     # the damage rebuilt per run vs the stored v3_dmg


def dmg_by_effect(run):
    """One gank run (enemy_pools._run_vals) with the target's damage priced
    by its effect: kept only in the branches (our laners join or not, as
    v3_run) where the gank kills or makes the target recall
    (Health under v3_target_recall_below); else 0. Our laners' added damage
    counts only through those two checks. net3 moves with it. The damage
    is rebuilt from pct and kill exactly as v3_run does (checked against the
    stored v3_dmg: DMG_CHECK)."""
    if "v3_dmg" not in run or run.get("called_off"):
        return run
    k = KNOBS
    pct = run["pct"]
    pj = k["v3_our_laners_join"] if pct > 0 else 0.0
    add = min(k["v3_our_laners_damage"], pct)
    full = eff = 0.0
    for w, extra in ((1.0 - pj, 0.0), (pj, add)):
        if w <= 0:
            continue
        p = min(1.0, pct + extra)
        killed = run["kill"] >= 1.0 or pct + extra >= 1.0 - 1e-12
        recall = (not killed) and 1.0 - p < k["v3_target_recall_below"]
        full += w * p
        eff += w * (p if (killed or recall) else 0.0)
    DMG_CHECK["runs"] += 1
    if abs(full - run["v3_dmg"]) > 1e-9:
        DMG_CHECK["mismatch"] += 1
        return run
    out = dict(run)
    out["v3_dmg"] = eff
    out["net3"] = run["net3"] - run["v3_dmg"] + eff
    return out


def _parts_by_effect(parts):
    out = {"policies": parts["policies"], "seen": {m: dmg_by_effect(r) for m, r in parts["seen"].items()},
           "unseen": {pol: {m: [dmg_by_effect(r) for r in runs] for m, runs in ms.items()}
                      for pol, ms in parts["unseen"].items()}}
    return out


def gank_lookup(setup, level, preset, pool, from_camp, t_s, hp_share, disk=True):
    """The v3 gank value of one gank (enemy_pools.gank_value), trimmed. With
    TREE target_dmg_by_effect the runs' damage is priced by its effect
    (dmg_by_effect) on the way out of parts_table (copies; nothing cached
    or used by old paths changes)."""
    import enemy_pools as ep
    hb = hp_bucket(hp_share)
    key = (json.dumps(setup, sort_keys=True, default=str), level, preset, pool, from_camp, round(t_s), hb,
           json.dumps(KNOBS, sort_keys=True, default=str), json.dumps(WHAT_IF, sort_keys=True),
           TREE["target_dmg_by_effect"])
    if key not in _GCACHE:
        orig = ep.parts_table
        if TREE["target_dmg_by_effect"]:
            def parts_table(*a, **kw):
                tab, ap, ctx = orig(*a, **kw)
                return {tp: _parts_by_effect(pp) for tp, pp in tab.items()}, ap, ctx
            ep.parts_table = parts_table
        try:
            g = ep.gank_value(setup, level, preset=preset, pool=pool, minute=round(t_s) / 60.0,
                              from_camp=from_camp, start_health=hb, cache=parts_cache() if disk else None)
        finally:
            ep.parts_table = orig
        vis = g.get("vision") or {}
        _GCACHE[key] = {k: float(g[k]) for k in ("net3", "v3_time", "v3_dmg", "v3_kill", "v3_burn", "v3_out",
                                                 "v3_hp", "v3_death", "called_off", "died", "hp_end", "kill",
                                                 "net")}
        _GCACHE[key].update(start=1.0 if hb is None else hb, detour_s=float(vis.get("detour_s") or 0.0),
                            p_wards=float(vis.get("p_wards") or 0.0), up=float(vis.get("up") or 0.0),
                            lane=sim.nearest_lane(from_camp)[0])
    return _GCACHE[key]


# ------------------------------------------------------------------ the state
class Node:
    """One point in the tree: his engine + where he is + the camps' timers."""

    def __init__(self):
        self.eng = None
        self.pos = sim.FOUNTAIN_ID
        self.up_at = {}          # place -> time it is (next) up
        self.route_left = []     # his route's camps not yet taken
        self.pigs = None         # his pigs' place
        self.pigs_done = False
        self.last_own = None     # the last own camp he took (the gank's way in)
        self.last_kind = None
        self.ganks = 0
        self.parasite_done = False
        self.events = []
        self.owned = []
        self.spent = 0.0
        self.start_pots = 0
        self.done = False        # backed: the rest is the second loop
        self.dead = False
        self.actions = []        # the decisions that led here (labels)
        self.targets = []
        self.invaded = None
        # search bookkeeping (main process only)
        self.value = None
        self.detail = None
        self.children = []
        self.best_desc = None
        self.parent = None
        self.label = None
        self.info = None


def new_root(setup, sh, invaded=None):
    import parasite
    n = Node()
    n.setup = dict(setup)
    n.sh = sh
    n.eng = sim.make_engine(dict(setup))
    places = all_places()
    route = [c["place"] for c in sim.camps_for(setup)]
    n.pigs = sim.own_pigs_after(route[-1])["place"] if KNOBS["pigs_after_clear"] else None
    for p, c in places.items():
        n.up_at[p] = c["spawn_s"]
    n.route_left = list(route)
    n.start_pots = setup.get("consumables", []).count("Vitality Potion")
    n.spent = KNOBS["starting_vim"]
    n.owned = list(setup.get("items", []))
    n.targets = parasite.build_list(sh)
    if invaded:
        n.invaded = invaded
        n.up_at[invaded["camp"]] = invaded["done_s"] + sim._mmss(places[invaded["camp"]]["camp"]["respawn"])
        n.route_left = [p for p in n.route_left if p != invaded["camp"]]
    return n


def _child(n):
    """A copy of n for one action (engine copied; search fields reset)."""
    keep = (n.children, n.parent, n.value, n.detail, n.best_desc)
    n.children, n.parent, n.value, n.detail, n.best_desc = [], None, None, None, None
    try:
        c = copy.deepcopy(n)
    finally:
        n.children, n.parent, n.value, n.detail, n.best_desc = keep
    return c


def _creatures(place, t):
    c = all_places()[place]
    return [sim.make_creature(cr["creature_id"], t) for cr in c["camp"]["creatures"] for _ in range(cr["count"])]


def _go_clear(e, here, place, up_at):
    """One camp, as sim.run_clear's go_and_fight (recall on)."""
    c = all_places()[place]
    t_walk = e.t
    e.walk(sim.walk_m(here, place))
    e.leg_walk_s = e.t - t_walk
    if e.t < up_at:
        e.wait(up_at - e.t)
    e.quiet_s = e.t - e.last_taken
    enemies = _creatures(place, e.t)
    t0 = e.t
    e.vanq_used = e.vanquish(enemies, c["camp"].get("type")) > 0
    e.fight_camp_type = c["camp"].get("type")
    try:
        return t0, e.fight(enemies, no_death=False)
    finally:
        e.fight_camp_type = None


def _go_loop(e, here, place, up_at):
    """One camp, as second_loop.run's go()."""
    c = all_places()[place]
    e.walk(sim.walk_m(here, place))
    if e.t < up_at:
        e.wait(up_at - e.t)
    e.quiet_s = e.t - e.last_taken
    enemies = _creatures(place, e.t)
    e.vanquish(enemies, c["camp"].get("type"))
    t0 = e.t
    return t0, e.fight(enemies, no_death=False)


def total_xp(e):
    """His XP since 0:00 (the engine keeps only the XP into this level)."""
    need = KNOBS["xp_to_next_level"]
    return sum(need[:e.level - 1]) + e.xp


def _record_camp(n, place, t_from, t0, vim0, xp0, kind):
    e = n.eng
    c = all_places()[place]
    n.events.append({"kind": kind, "place": place, "t_from": t_from, "t0": t0, "t1": e.t,
                     "vim": e.vim - vim0, "xp": total_xp(e) - xp0, "level": e.level,
                     "hp": e.hp / e.stats().max_hp})
    n.up_at[place] = e.t + sim._mmss(c["camp"]["respawn"])
    if place in n.route_left:
        n.route_left.remove(place)
    if place == n.pigs:
        n.pigs_done = True
    if place in own_camps():
        n.last_own = place
    n.last_kind = "camp"
    n.pos = place


def step_clear_camp(n, place, on_death="heal"):
    """Take one camp in the first clear. If it would kill him:
      "heal"   as run_clear (recall on): he recalls and heals (no shop) when
               he is out, then takes it (the fixed route)
      "back"   he goes back instead (recall + shop) and the clear is over
               (the rollout's default after a choice)
      "refuse" it is not a choice (returns False)
    In "back" and "refuse", starting it under TREE min_camp_start_hp of
    his Health (before the walk) counts as "would kill him" too."""
    e = n.eng
    trial = copy.deepcopy(e)
    _, ok = _go_clear(trial, n.pos, place, n.up_at[place])
    if on_death != "heal" and e.hp / e.stats().max_hp < TREE["min_camp_start_hp"]:
        ok = False                 # too low to start a camp (TREE min_camp_start_hp); not on the fixed route
    if not ok:
        if on_death == "refuse":
            return False
        if on_death == "back":
            recall_and_shop(n)
            n.done = True
            return True
        if n.pos != sim.FOUNTAIN_ID:
            t = e.t
            e.wait(KNOBS["recall_channel_s"])
            n.pos = sim.FOUNTAIN_ID
            e.wait(KNOBS["fountain_heal_s"])
            e.hp = e.stats().max_hp
            n.events.append({"kind": "heal", "place": sim.FOUNTAIN_ID, "t_from": t, "t0": t, "t1": e.t})
    t_from, vim0, xp0 = e.t, e.vim, total_xp(e)
    t0, alive = _go_clear(e, n.pos, place, n.up_at[place])
    if not alive:
        n.dead = True
        return False
    _record_camp(n, place, t_from, t0, vim0, xp0, "camp")
    return True


def recall_and_shop(n):
    """second_loop.run's recall_and_shop (targets = parasite.build_list)."""
    import second_loop
    e = n.eng
    t = e.t
    e.wait(KNOBS["recall_channel_s"])
    e.wait(KNOBS["loop2_shop_s"])
    e.hp = e.stats().max_hp
    e.potions = n.start_pots
    vim_now = KNOBS["starting_vim"] + e.vim + passive_vim(e.t) - n.spent
    left = vim_now
    owned = n.owned
    if n.buys is not None:
        # policy_curves (step f): as second_loop.run's `buys`: the first
        # back buys exactly these, later backs buy nothing (the Vim is kept)
        if not n.bought:
            for b in n.buys:
                owned, left = second_loop.shop(owned, b, left)
            n.bought = True
    else:
        for tg in n.targets:
            owned, left = second_loop.shop(owned, tg, left)
            if tg not in owned:
                break
    n.owned = owned
    n.spent += vim_now - left
    second_loop.set_items(e, owned)
    n.events.append({"kind": "back", "place": sim.FOUNTAIN_ID, "t_from": t, "t0": t, "t1": e.t,
                     "spent": vim_now - left, "items": list(owned), "vim_now": vim_now})
    n.pos = sim.FOUNTAIN_ID
    n.last_kind = "back"


def second_loop_to(n, end_s):
    """second_loop.run's farming: the camp he can start soonest, recall when a
    camp would kill him, until end_s."""
    e = n.eng
    places = all_places()
    while e.t < end_s:
        best = None
        for p in places:
            arrive = e.t + sim.walk_m(n.pos, p) * 34.0 / e.stats().move
            start = max(arrive, n.up_at[p])
            key = (start, sim.walk_m(n.pos, p))
            if best is None or key < best[0]:
                best = (key, p)
        (start, _), p = best
        if start >= end_s:
            e.wait(end_s - e.t)
            break
        trial = copy.deepcopy(e)
        if not _go_loop(trial, n.pos, p, n.up_at[p])[1]:
            recall_and_shop(n)
            continue
        t_from, vim0, xp0 = e.t, e.vim, total_xp(e)
        t0, _ = _go_loop(e, n.pos, p, n.up_at[p])
        _record_camp(n, p, t_from, t0, vim0, xp0, "loop")


PARASITE_TRIES = []      # (time, Health left, won) of every Parasite take tried (main process; search() resets it)


def do_parasite(n, from_fountain=False):
    """A solo Parasite take from where he is (parasite.parasite_take). Only
    when it is 'safe' (wins with >= parasite_safe_hp_share Health) with
    TREE's parasite_safe_margin on top, and TREE["parasite"] is on."""
    import parasite
    if not (TREE["parasite"] or TREE["parasite_probe"]) or n.parasite_done or n.pos not in parasite.WALK_M:
        return False
    e = n.eng
    if e.t + parasite.WALK_M[n.pos] * 34.0 / e.stats().move < 300.0 - TREE["wait_max_s"]:
        return False
    r = parasite.parasite_take(engine=e, from_place=n.pos)
    PARASITE_TRIES.append((e.t, float(r["hp_share"]), bool(r["won"]), bool(r["safe"])))
    if not TREE["parasite"]:
        return False               # the probe: tried and noted, never taken
    if not r["safe"] or r["hp_share"] < KNOBS["parasite_safe_hp_share"] + TREE["parasite_safe_margin"]:
        return False
    t_from = e.t
    n.eng = r["engine"]
    n.parasite_done = True
    n.events.append({"kind": "parasite", "place": "parasite", "t_from": t_from, "t0": r["start_t"],
                     "t1": r["start_t"] + r["fight_s"], "vim": r["vim"], "xp": r["xp"],
                     "team_vim": r["team_vim"], "level": n.eng.level,
                     "hp": r["hp_share"]})
    n.pos = KNOBS["parasite_walk_out_to"]
    n.last_kind = "parasite"
    return True


def finish(n, horizon, fixed=False):
    """The default policy from n to the horizon (engine only; the gank at the
    end is a query valued later): his route in order, his pigs, the walk to
    the lane, the gank there (second loop: loop2_gank_s), back + shop, the
    second loop's farming.
    fixed=True: the fixed route exactly (a camp that would kill him: recall,
    heal, take it, as run_clear): the root's finish = second_loop.run.
    fixed=False (after a choice): a camp that would kill him ends the clear
    with a back instead (he wouldn't walk back out for one camp)."""
    mode = "heal" if fixed else "back"
    if not n.done:
        while n.route_left and not n.dead and not n.done:
            step_clear_camp(n, n.route_left[0], mode)
        if n.dead:
            return n
        if n.pigs and not n.pigs_done and not n.done:
            if not step_clear_camp(n, n.pigs, mode):
                return n
    if not n.done:
        if n.last_kind != "gank":
            e = n.eng
            here = n.pos
            lane, lane_m = sim.nearest_lane(here)
            t = e.t
            if KNOBS["clear_ends_at_lane"]:
                e.walk(lane_m)
                n.pos = lane
            frm, opts = end_gank_way_in(here, lane)
            n.events.append({"kind": "gank", "default": True, "from": frm, "from_options": opts, "lane": lane,
                             "move_mps": e.stats().move / sim.UNITS_PER_M, "t_from": t, "t0": e.t,
                             "level": e.level, "hp": e.hp / e.stats().max_hp, "place": lane})
            e.wait(KNOBS["loop2_gank_s"])
            n.events[-1]["t1"] = e.t
        recall_and_shop(n)
        n.done = True
    second_loop_to(n, horizon)
    return n


def end_gank_way_in(here, lane):
    """The default end gank's way in: (camp, None) when he walks to the lane
    from one of his camps; else (None, options) - he walks in from his pigs
    (or the Parasite), which no gank sim has as a start, so the score values
    it from the more-seen (the conservative pick) of the two camps of that
    lane's side nearest where he is (the pigs: ugger-wnw and buff-ugger-w)."""
    if here in own_camps():
        return here, None
    side = [p for p in own_camps() if sim.nearest_lane(p)[0] == lane]
    side.sort(key=lambda p: (sim.walk_m(here, p), p))
    return None, side[:2]


_SEEN = {}


def p_seen_way(lane, camp, t, preset, move_mps):
    """vision.p_seen's p (the lane's wards + Flask see this way in), cached."""
    import vision
    key = (lane, camp, round(t), preset, round(move_mps, 3), json.dumps(WHAT_IF, sort_keys=True))
    if key not in _SEEN:
        _SEEN[key] = float(vision.p_seen(lane, camp, t, preset, move_mps)["p"])
    return _SEEN[key]


def end_gank_from(ev, preset):
    """The camp the default end gank is valued from (end_gank_way_in)."""
    if ev.get("from") is not None or not ev.get("from_options"):
        return ev.get("from")
    opts = ev["from_options"]
    return max(opts, key=lambda c: (p_seen_way(ev["lane"], c, ev["t0"], preset, ev["move_mps"]), c))


def rollout_job(n, horizon, fixed=False):
    """Top-level for the process pool: finish a copy of n; return what the
    score needs (events + the end state), not the engine."""
    m = finish(copy.deepcopy(n), horizon, fixed)
    e = m.eng
    return {"events": m.events, "dead": m.dead, "vim": e.vim, "xp": total_xp(e), "level": e.level, "t": e.t,
            "items": list(m.owned), "hp": e.hp, "actions": list(m.actions)}


# ------------------------------------------------------------------ the choices
def actions(n):
    """The choices at node n (labels)."""
    if n.done or n.dead:
        return []
    e = n.eng
    out = []
    horizon = TREE["horizon_s"]
    if not n.events and not n.actions:
        # 0:00: the existing route options (every first camp, then the shortest walk)
        import route_order
        cur = list(n.route_left)
        for r in route_order.routes():
            r = [p for p in r if p in n.route_left]
            if r and r != cur:
                out.append("route:" + ",".join(r))
        return ["next"] + out
    if n.route_left:
        out.append("next")
        up = [p for p in n.route_left[1:]
              if n.up_at[p] - (e.t + sim.walk_m(n.pos, p) * 34.0 / e.stats().move) <= TREE["wait_max_s"]]
        if up:
            near = min(up, key=lambda p: sim.walk_m(n.pos, p))
            out.append("camp:" + near)
    if n.pigs and not n.pigs_done:            # also once his route is done (e2b review: "route, pigs, back")
        if n.up_at[n.pigs] - (e.t + sim.walk_m(n.pos, n.pigs) * 34.0 / e.stats().move) <= TREE["wait_max_s"]:
            out.append("pigs")
    if (n.pos in own_camps() and n.ganks < TREE["max_ganks"] and n.last_kind != "gank"
            and e.level >= TREE["min_gank_level"] and e.hp / e.stats().max_hp >= TREE["min_gank_hp"]
            and e.t < horizon - 60):
        out.append("gank")
    if not n.parasite_done:
        out.append("parasite")
    if n.pos != sim.FOUNTAIN_ID:
        out.append("back")
        if not n.parasite_done:
            out.append("back+parasite")
    if not n.route_left and (not n.pigs or n.pigs_done):
        out.append("end")          # the default end (walk to the lane, gank, back)
    return out


def apply(n, a, ctx):
    """The child of n after choice a, or None if a isn't possible."""
    c = _child(n)
    c.actions = n.actions + [a]
    e = c.eng
    info = {"t": e.t, "level": e.level, "hp": e.hp / e.stats().max_hp, "at": n.pos}
    if a == "next":
        if not step_clear_camp(c, c.route_left[0], "refuse"):
            return None
    elif a.startswith("route:"):
        c.route_left = a.split(":", 1)[1].split(",")
        if not step_clear_camp(c, c.route_left[0], "refuse"):
            return None
    elif a.startswith("camp:"):
        if not step_clear_camp(c, a.split(":", 1)[1], "refuse"):
            return None
    elif a == "pigs":
        if not step_clear_camp(c, c.pigs, "refuse"):
            return None
    elif a == "gank":
        lane, lane_m = sim.nearest_lane(c.pos)
        t = e.t
        e.walk(lane_m)
        hp = e.hp / e.stats().max_hp
        g = ctx["gank"](e.level, c.pos, e.t, hp)
        c.events.append({"kind": "gank", "default": False, "from": c.pos, "t_from": t, "t0": e.t,
                         "level": e.level, "hp": hp, "place": lane, "g": g})
        e.wait(KNOBS["loop2_gank_s"])
        c.events[-1]["t1"] = e.t
        loss = 0.0 if ctx.get("no_gank_hp") else max(0.0, g["start"] - g["hp_end"])
        e.hp = max(0.05, hp - loss) * e.stats().max_hp
        if loss > 0:
            e.last_taken = e.t
        c.pos = lane
        c.ganks += 1
        c.last_kind = "gank"
        info.update(p_seen=g["called_off"], up=g["up"], lane=lane)
    elif a == "parasite":
        if not do_parasite(c):
            return None
    elif a in ("back", "back+parasite"):
        recall_and_shop(c)
        c.done = True
        if a == "back+parasite":
            if not do_parasite(c):
                return None
    elif a == "end":
        c.end_now = True             # the default end is the rollout itself
    else:
        raise ValueError(a)
    c.label, c.info = a, info
    return c


Node.end_now = False
Node.buys = None        # policy_curves: the first back's buys (None: shop n.targets, the tree's own rule)
Node.bought = False


# ------------------------------------------------------------------ the score
def timeline(events, horizon):
    """[(t_start, t_end, place)]: where he is (a walk counts as being at
    where he walks to)."""
    out = []
    t = 0.0
    for ev in events:
        t_from = ev.get("t_from", ev["t0"])
        if t_from > t:
            out.append((t, t_from, out[-1][2] if out else sim.FOUNTAIN_ID))
        out.append((t_from, max(t_from, ev.get("t1", ev["t0"])), ev["place"]))
        t = max(t, ev.get("t1", ev["t0"]))
    if t < horizon:
        out.append((t, horizon, out[-1][2] if out else sim.FOUNTAIN_ID))
    return out


def knowledge(events, preset, mv, seen=None):
    """[(t_start, t_end, side, p)]: when the enemy knows where he is.
    A gank (seen by a ward or done in the open): p 1 on that lane's side.
    seen: {event index: p} for ganks he didn't go in on (the default end
    gank when it doesn't pay: he only waits at the lane, seen with the
    lane's ward chance; score() fills it).
    A camp the enemy jungler's ward sees: p = ward up x notice. A camp a
    laner's ward sees: vision.p_knows_camp. The Parasite: p 1, the centre."""
    import vision
    w = ej_ward()
    win = mv["know_window_s"]
    out = []
    for i, ev in enumerate(events):
        k = ev["kind"]
        if k == "gank":
            p = 1.0 if seen is None else seen.get(i, 1.0)
            if p > 0:
                out.append((ev["t0"], ev["t0"] + win, side_of(ev["place"]), p))
        elif k == "parasite":
            out.append((ev["t0"], ev["t1"] + win, "mid", 1.0))
        elif k in ("camp", "loop") and ev["place"] in own_camps():
            fight = max(0.0, ev["t1"] - ev["t0"])
            p = 0.0
            if ev["place"] in w["sees"]:
                p = ej_up(ev["t0"], mv) * (1.0 - math.exp(-mv["ej_notice_rate_per_s"] * fight))
            q = vision.p_knows_camp(ev["place"], ev["t0"], preset)["p"]
            p = 1.0 - (1.0 - p) * (1.0 - q)
            if p > 0:
                out.append((ev["t0"], ev["t1"] + win, side_of(ev["place"]), p))
    return out


def known_at(kn, t, before=None):
    """(p, side) the enemy knows where he is at t (sources that started
    before `before`, if given)."""
    q, side, last = 1.0, None, -1.0
    for a, b, s, p in kn:
        if a <= t < b and (before is None or a < before):
            q *= 1.0 - p
            if a > last:
                side, last = s, a
    return 1.0 - q, side


def steal_rates(place, t, my_side, known, mv, dips, n_far):
    """Steal chance per minute of one of his camps at t. known = (p, side)
    the enemy knows where he is (known_at). n_far = (far camps up from his
    side, far camps up from the known side): the enemy jungler's rate is for
    his whole far side, shared by the far camps that are up."""
    lam = 0.0
    camp_side = side_of(place)
    if t >= mv["cj_from_s"]:
        if my_side in ("base", "mid") or camp_side != my_side:
            lam += mv["cj_blind_per_min"] / max(1, n_far[0])
        p, ks = known
        if p > 0 and (ks in ("base", "mid") or camp_side != ks):
            lam += p * mv["cj_known_per_min"] / max(1, n_far[1])
    if place in dips and t >= mv["dip_from_s"]:
        lam += mv["dip_per_min"]
    return lam


def camp_value(place, t):
    """Vim + XP x v3_xp_in_vim of a camp's creatures at time t (Hunter bonus included)."""
    v = 0.0
    for cr in _creatures(place, t):
        v += cr.vim + (KNOBS["hunter_bonus_vim_expected"] if sim.hunter_on(cr) else 0.0) + \
            cr.xp * KNOBS["v3_xp_in_vim"]
    return v


def steals(events, horizon, preset, mv, invaded=None, dt=2.0, seen=None):
    """Expected Vim lost to camp steals: for each camp, the chance it is gone
    when he arrives (1 - exp(-sum of rates)) x (his Vim + XP from it) x
    (1 + steal_enemy_gain); a camp still up at the horizon: the chance it
    was taken x its value x steal_enemy_gain."""
    places = all_places()
    tl = timeline(events, horizon)
    kn = knowledge(events, preset, mv, seen)
    dips = set(dip_camps(mv["dip_camps_per_lane"]))
    gain = TREE["steal_enemy_gain"]
    takes = {}
    for ev in events:
        if ev["kind"] in ("camp", "loop"):
            takes.setdefault(ev["place"], []).append(ev)
    grid = np.arange(0.0, horizon, dt)
    where, kat = [], []
    j = 0
    for t in grid:
        while j < len(tl) - 1 and tl[j][1] <= t:
            j += 1
        where.append(side_of(tl[j][2]))
        kat.append(known_at(kn, t))
    # each camp's up intervals: from its spawn (or respawn) to his take
    intervals = {}
    for p, c in places.items():
        spawn = c["spawn_s"]
        if invaded and p == invaded["camp"]:
            spawn = invaded["done_s"] + sim._mmss(c["camp"]["respawn"])
        start, iv = spawn, []
        for ev in sorted(takes.get(p, []), key=lambda ev: ev["t0"]):
            iv.append((start, ev["t0"], ev))
            start = ev["t1"] + sim._mmss(c["camp"]["respawn"])
        iv.append((start, horizon, None))
        intervals[p] = iv
    up = {p: np.zeros(len(grid), dtype=bool) for p in places}
    for p, iv in intervals.items():
        for a, b, _ in iv:
            if b > a:
                up[p] |= (grid >= a) & (grid < b)
    sides = {p: side_of(p) for p in places}

    def n_far_up(i, s):
        return sum(1 for p in places if up[p][i] and (s in ("base", "mid", None) or sides[p] != s))

    nf = [(n_far_up(i, where[i]), n_far_up(i, kat[i][1])) for i in range(len(grid))]
    total, by = 0.0, {}
    for p, iv in intervals.items():
        loss = 0.0
        respawn = sim._mmss(places[p]["camp"]["respawn"])
        for a, b, ev in iv:
            if ev is not None:
                # a steal more than one respawn before his take would be back
                # up by then (e2b review doubt 2): only that last stretch counts
                a = max(a, b - respawn)
            if b <= a:
                continue
            h = 0.0
            for i in np.nonzero((grid >= a) & (grid < b))[0]:
                h += steal_rates(p, grid[i], where[i], kat[i], mv, dips, nf[i]) * dt / 60.0
            pg = 1.0 - math.exp(-h)
            if ev is None:
                loss += pg * camp_value(p, a) * gain
            else:
                loss += pg * (ev["vim"] + ev["xp"] * KNOBS["v3_xp_in_vim"]) * (share_before(ev, horizon) + gain)
        if loss:
            by[p] = loss
        total += loss
    return total, by


def share_before(ev, horizon):
    """The share of a camp's (or the Parasite's) fight before the horizon: a
    fight in progress at 8:00 pays only that share of its Vim and XP (the
    engine, as second_loop.run, counts any camp started before 8:00 in full;
    the tree's score pro-rates it, so a path isn't picked for a camp that
    happens to straddle 8:00)."""
    t0, t1 = ev["t0"], ev.get("t1", ev["t0"])
    if t1 <= horizon:
        return 1.0
    if t0 >= horizon:
        return 0.0
    return (horizon - t0) / (t1 - t0)


def overhang(events, horizon):
    """Vim + XP x v3_xp_in_vim earned in fights after the horizon."""
    o = 0.0
    for ev in events:
        if ev["kind"] in ("camp", "loop", "parasite"):
            o += (1.0 - share_before(ev, horizon)) * (ev["vim"] + ev["xp"] * KNOBS["v3_xp_in_vim"])
    return o


def jungle_vim_per_s():
    return KNOBS["v3_jungle_vim_per_s"] + KNOBS["v3_jungle_xp_per_s"] * KNOBS["v3_xp_in_vim"]


def gank_vim(g, known_p, mv):
    """One gank in Vim: v3 without its time part (the clock pays for it) and
    without its Health part (v3_hp; e2b review doubt 3): a gank taken
    mid-clear has its Health loss taken off his engine (apply), which pays
    for it in the camps after; at the default end gank he recalls at once,
    so he pays nothing for the Health. Minus a detour's time, minus a
    collapse."""
    import enemy_kits as ek
    import enemy_pools as ep
    per_vim = ep.v3_prices()["per_vim"]
    base = g["net3"] - g["v3_time"] - g["v3_hp"]
    coll = 0.0
    if mv is not None:
        pc = min(1.0, mv["collapse_base"] + mv["collapse_known"] * known_p)
        gains = g["v3_dmg"] + g["v3_kill"] + max(0.0, g["v3_burn"]) + max(0.0, g["v3_out"])
        coll = pc * (mv["collapse_cut"] * gains + mv["collapse_death"] * (1.0 - g["called_off"]) * ek.death_cost())
    return (base - coll) / per_vim - g["detour_s"] * jungle_vim_per_s(), coll / per_vim


def score(r, ctx):
    """The path's score (Vim at the horizon) and its parts."""
    if r["dead"]:
        return -1e9, {"dead": True}
    mv = ctx["mv"]
    events = r["events"]
    kn = knowledge(events, ctx["preset"], mv) if mv else []
    over = overhang(events, ctx["horizon"])
    farm = r["vim"] + r["xp"] * KNOBS["v3_xp_in_vim"] - over
    gv, coll, ganks = 0.0, 0.0, []
    seen = {}            # the ganks he didn't go in on: seen only with the lane's ward chance
    for i, ev in enumerate(events):
        if ev["kind"] != "gank":
            continue
        g = ev.get("g")
        frm = ev["from"]
        if g is None:
            # the default gank at the end of the clear: he goes in only with
            # enough Health (else he only waits at the lane, as the second loop)
            frm = end_gank_from(ev, ctx["preset"])
            if frm is None or ev["hp"] < TREE["min_gank_hp"]:
                seen[i] = 0.0 if frm is None or not mv else \
                    p_seen_way(ev["lane"], frm, ev["t0"], ctx["preset"], ev["move_mps"])
                continue
            g = ctx["gank"](ev["level"], frm, ev["t0"], ev["hp"])
        kp = known_at(kn, ev["t0"], before=ev["t0"])[0] if mv else 0.0
        v, cl = gank_vim(g, kp, mv)
        if ev["default"] and v < 0:
            # the default gank at the lane: he goes in only if it pays (as
            # best_gank's "gank or not"); else he waits there (the clock is
            # the second loop's either way), seen only if a ward sees him
            v, cl = 0.0, 0.0
            seen[i] = g["called_off"]
        gv += v
        coll += cl
        ganks.append({"t": ev["t0"], "lane": g["lane"], "from": frm, "level": ev["level"],
                      "vim": v, "called_off": g["called_off"], "up": g["up"], "default": ev["default"],
                      "known": kp})
    team = 0.0
    if TREE["team_parasite_vim"]:
        team = sum(ev["team_vim"] * 4 / 5 * share_before(ev, ctx["horizon"]) for ev in events
                   if ev["kind"] == "parasite")
    st, st_by = steals(events, ctx["horizon"], ctx["preset"], mv, ctx["invaded"], seen=seen) if mv else (0.0, {})
    backs = [ev for ev in events if ev["kind"] == "back"]
    total = farm + gv + team - st
    return total, {"farm": farm, "overhang": over, "ganks": gv, "collapse": coll, "team_parasite": team, "steals": st,
                   "steals_by": st_by, "gank_list": ganks, "waited_seen": {str(k): v for k, v in seen.items()},
                   "first_back_t": backs[0]["t0"] if backs else None,
                   "first_back_spent": backs[0]["spent"] if backs else 0.0, "level": r["level"],
                   "items": r["items"]}


# ------------------------------------------------------------------ the search
def make_ctx(sh, preset, pool, invaded=None, disk=True, horizon=None):
    import search2
    setup = search2.shaper_setup(sh)
    ctx = {"sh": sh, "setup": setup, "preset": preset, "pool": pool, "mv": map_values(preset),
           "horizon": horizon or TREE["horizon_s"], "invaded": invaded}
    ctx["gank"] = lambda level, camp, t, hp: gank_lookup(setup, level, preset, pool, camp, t, hp, disk=disk)
    return ctx


def shadow_job(setup, sh, invaded, acts, gs, horizon, tree):
    """Top-level for the process pool: the same policy with its ganks'
    Health loss NOT applied (each gank keeps its value g, in order). None if
    one of its choices isn't possible that way."""
    TREE.update(tree)
    it = iter(gs)
    ctx = {"gank": lambda *a: next(it), "no_gank_hp": True}
    n = new_root(setup, sh, invaded)
    for a in acts:
        c = apply(n, a, ctx)
        if c is None:
            return None
        n = c
    return rollout_job(n, horizon)


def mid_gank_hp_price(r):
    """His Health lost in the ganks he took mid-clear, at the gank value's
    own price (-v3_hp, in Vim)."""
    import enemy_pools as ep
    per = ep.v3_prices()["per_vim"]
    return sum(-ev["g"]["v3_hp"] / per for ev in r["events"] if ev["kind"] == "gank" and ev.get("g") is not None)


def score_all(rs, ctx, parallel_ok=True):
    """[(value, detail)] for finished paths, with each mid-clear gank's
    Health charged once, at the larger of two prices (e2b review, fix 11):
      the engine's own charge: what the lower Health cost him on the path
        (the same policy replayed without the ganks' Health loss: its
        score minus this one), and
      the gank value's price for it (-v3_hp).
    The engine only charges for low Health when a camp would kill him (he
    clears on at 10% for free), so where it charges less than v3_hp the
    rest is taken off the score."""
    sf = ctx.get("score_fn")
    if sf is not None:
        return [sf(r, ctx) for r in rs]
    out = [score(r, ctx) for r in rs]
    jobs, idx = [], []
    for i, r in enumerate(rs):
        if r["dead"] or not any(ev["kind"] == "gank" and ev.get("g") is not None for ev in r["events"]):
            continue
        gs = [ev["g"] for ev in r["events"] if ev["kind"] == "gank" and ev.get("g") is not None]
        jobs.append((ctx["setup"], ctx["sh"], ctx["invaded"], list(r["actions"]), gs, ctx["horizon"], dict(TREE)))
        idx.append(i)
    if jobs:
        import parallel
        sh_rs = parallel.pmap(shadow_job, jobs) if parallel_ok and len(jobs) > 2 else [shadow_job(*j) for j in jobs]
        for i, r2 in zip(idx, sh_rs):
            v, d = out[i]
            price = mid_gank_hp_price(rs[i])
            eng = max(0.0, score(r2, ctx)[0] - v) if r2 is not None and not r2["dead"] else 0.0
            unpaid = max(0.0, price - eng)
            d = dict(d, hp_price=price, hp_engine=eng, hp_unpaid=unpaid)
            out[i] = (v - unpaid, d)
    return out


def _rollouts(nodes, horizon, parallel_ok=True, fixed=False):
    import parallel
    args = [(n, horizon, fixed) for n in nodes]
    if parallel_ok and len(args) > 2:
        return parallel.pmap(rollout_job, args)
    return [rollout_job(*a) for a in args]


def _signature(n):
    return (n.pos, tuple(sorted(n.route_left)), n.pigs_done, n.ganks, n.parasite_done, n.done,
            round(n.eng.t / 5.0))


def search(sh, preset, pool, invaded=None, beam=None, parallel_ok=True, disk=True, log=None, score_fn=None,
           seeds=None):
    """Beam search of one jungler's first clear. Returns the root (with its
    tree), the best path's node, its score and the fixed route's.
    score_fn (tests): a stand-in for score(r, ctx).
    seeds: action lists (best policies found elsewhere, e.g. the jungler's
    other cells): every node on a seed's path stays in the beam, so the
    result is at least as good as each seed that is possible here (a beam
    can drop the best path early; seeds make the cells consistent)."""
    beam = beam or TREE["beam"]
    del PARASITE_TRIES[:]
    ctx = make_ctx(sh, preset, pool, invaded, disk)
    if score_fn is not None:
        ctx["score_fn"] = score_fn
    root = new_root(ctx["setup"], sh, invaded)
    r0 = _rollouts([root], ctx["horizon"], False, fixed=True)[0]
    root.value, root.detail = ctx.get("score_fn", score)(r0, ctx)
    root.raw = r0
    best = root
    frontier = [root]
    depth = 0
    n_eval = 1
    while frontier and depth < TREE["max_depth"]:
        kids = []
        for n in frontier:
            for a in actions(n):
                c = apply(n, a, ctx)
                if c is None:
                    continue
                c.parent = n
                n.children.append(c)
                kids.append(c)
        if not kids:
            break
        res = _rollouts(kids, ctx["horizon"], parallel_ok)
        n_eval += len(kids)
        scored = score_all(res, ctx, parallel_ok)
        for c, r, (v, d) in zip(kids, res, scored):
            c.value, c.detail = v, d
            c.raw = r
            if (c.value, c.detail.get("first_back_spent", 0)) > (best.value, best.detail.get("first_back_spent", 0)):
                best = c
        open_ = {}
        for c in kids:
            if c.done or c.dead or c.end_now:
                continue
            sig = _signature(c)
            if sig not in open_ or c.value > open_[sig].value:
                open_[sig] = c
        frontier = sorted(open_.values(), key=lambda c: -c.value)[:beam]
        if seeds:
            for c in kids:
                if c in frontier or c.done or c.dead or c.end_now:
                    continue
                if any(list(sd[:len(c.actions)]) == c.actions for sd in seeds):
                    frontier.append(c)
        depth += 1
        if log:
            log(f"    depth {depth}: {len(kids)} children, best {best.value:.0f}")
    _best_desc(root)
    return {"root": root, "best": best, "ctx": ctx, "n_eval": n_eval, "parasite_tries": list(PARASITE_TRIES),
            "runner_up": runner_up(root, best)}


def path_signature(r):
    """What a finished path does (every event's kind, place and second): two
    action lists with the same signature are the same policy."""
    return tuple((ev["kind"], ev.get("place"), round(ev["t0"])) for ev in r["events"])


def runner_up(root, best):
    """The best evaluated node whose finished path differs from best's."""
    bs = path_signature(best.raw)
    out, stack = None, [root]
    while stack:
        n = stack.pop()
        stack.extend(n.children)
        if n.value is None or getattr(n, "raw", None) is None or n.value <= -1e8:
            continue
        if path_signature(n.raw) == bs:
            continue
        if out is None or n.value > out.value:
            out = n
    return out


def replay(sh, preset, pool, acts, invaded=None, horizon=None):
    """One policy (an action list) in this cell: its node, or None if one of
    its choices isn't possible here. horizon: score it at another end time
    (the choices are still judged as at TREE's horizon)."""
    ctx = make_ctx(sh, preset, pool, invaded, horizon=horizon)
    n = new_root(ctx["setup"], sh, invaded)
    for a in acts:
        if a not in actions(n):
            return None
        c = apply(n, a, ctx)
        if c is None:
            return None
        c.parent = n
        n = c
    r = rollout_job(n, ctx["horizon"])
    n.value, n.detail = score_all([r], ctx, False)[0]
    n.raw = r
    return n


def _best_desc(n):
    n.best_desc = n.value
    for c in n.children:
        n.best_desc = max(n.best_desc, _best_desc(c))
    return n.best_desc


# ------------------------------------------------------------------ the build picks' curves (step f)
def _policy_run(setup, sh, acts, buys, end_s, preset, pool, invaded=None):
    """One policy played to end_s with the first back buying `buys`
    (later backs buy nothing), as second_loop.run(buys=...). acts == []:
    the fixed route exactly (finish(fixed=True), = second_loop.run).
    Returns the finished node (None: a choice isn't possible)."""
    ctx = make_ctx(sh, preset, pool, invaded)
    ctx["setup"] = dict(setup)
    n = new_root(ctx["setup"], sh, invaded)
    n.buys = list(buys)
    for a in acts:
        if a not in actions(n):
            return None
        c = apply(n, a, ctx)
        if c is None:
            return None
        n = c
    return finish(n, end_s, fixed=not acts)


def _curve_logs(n):
    """second_loop.run's log, rebuilt from a finished node: the first clear's
    end ('end', level), each loop camp (rounded 'end', level), and the first
    back's event (its 'vim_now' = the Vim before he shops). The first clear's end = the end of his last
    fight before the first back (a camp, a gank's 15 s or the Parasite)."""
    ev = n.events
    backs = [i for i, x in enumerate(ev) if x["kind"] == "back"]
    i0 = backs[0] if backs else len(ev)
    log = []
    before = [x for x in ev[:i0] if x["kind"] in ("camp", "parasite")]
    if before:
        log.append({"what": "first clear", "end": before[-1]["t1"], "level": before[-1]["level"]})
    for x in ev[i0 + 1:]:
        if x["kind"] in ("loop", "camp", "parasite"):
            log.append({"what": x["place"], "end": round(x["t1"]), "level": x["level"]})
    return log, (ev[i0] if backs else None)


def policy_curves(setup, first_back, sh, acts, preset="human", pool="human2014", invaded=None):
    """search2.make_curves for one tree policy (an action list from
    results/first_clear_tree.json): his route order, his first back's time
    and the Vim he carries into it come from the policy, not the fixed
    route. Same fields as make_curves, plus 'policy' facts. acts == [] gives
    make_curves' numbers (the fixed route; tested).
    The Parasite on a policy (the risky reading) needs TREE parasite on."""
    end_s = 600.0
    n1 = _policy_run(setup, sh, acts, first_back, end_s, preset, pool, invaded)
    if n1 is None or n1.dead:
        return None
    log1, fb0 = _curve_logs(n1)
    e = n1.eng
    vim_total = KNOBS["starting_vim"] + e.vim + passive_vim(e.t)
    start_spend = sum(_full_cost(x) for x in setup.get("items", []) + setup.get("consumables", []))
    v10 = vim_total - start_spend
    fb_t = float(round(fb0["t1"]))
    vim_left = float(round(fb0["vim_now"]))        # = make_curves' run without buys: the Vim before he shops
    vim_pts = [(0.0, 0.0), (fb_t, vim_left), (600.0, float(v10))]
    vim_pts += [tuple(map(float, p)) for p in KNOBS["sim2_vim_after_10"]]
    lv = [(0.0, 1.0)]
    for row in log1:
        lv.append((float(row["end"]), float(row["level"])))
    lv.append((600.0, float(e.level)))
    lv += [tuple(map(float, p)) for p in KNOBS["sim2_level_after_10"]]
    lv.sort()
    lv = [(t, float(v)) for t, v in zip([p[0] for p in lv], np.maximum.accumulate([p[1] for p in lv]))]
    kp = [(0.0, 0.0), (600.0, float(e.kills))]
    kp += [(float(t), float(max(k, e.kills))) for t, k in KNOBS["sim2_kills_after_10"]]
    pe = [x for x in n1.events if x["kind"] == "parasite"]
    return {"vim": vim_pts, "level": lv, "kills": kp, "fb_t": fb_t, "vim_at_fb": vim_left, "vim_10": float(v10),
            "kills_10": e.kills, "level_10": e.level,
            "policy": {"actions": list(acts), "preset": preset, "pool": pool,
                       "route": [x["place"] for x in n1.events if x["kind"] == "camp"],
                       "ganks": sum(1 for x in n1.events if x["kind"] == "gank"),
                       "parasite_hp": pe[0]["hp"] if pe else None}}


class parasite_allowed:
    """TREE parasite set for a block (the risky reading's replays)."""

    def __init__(self, on):
        self.on = on

    def __enter__(self):
        self.old = TREE["parasite"]
        TREE["parasite"] = self.on
        return self

    def __exit__(self, *a):
        TREE["parasite"] = self.old


READINGS = ("default", "solo_parasite")


def picks_policy(sh, preset="human", pool="human2014", reading="default", path=None):
    """The policy the build picks start from: one cell of the tree table
    (normal branch: not invaded). reading "default" = the best policy (no
    solo Parasite since step f); "solo_parasite" = the risky option's.
    Returns {actions, value, gain, horizons (7:30 / 8:00 / 8:30), runner_up,
    parasite (bool: the risky reading's replays need TREE parasite on)}."""
    assert reading in READINGS, reading
    rows = json.load(open(path or RESULTS, encoding="utf-8"))
    o = next((r for r in rows if r["jungler"] == sh and r["preset"] == preset and r["pool"] == pool), None)
    if o is None:
        raise KeyError(f"no tree cell {sh}/{preset}/{pool} in {path or RESULTS}")
    if "solo_parasite" not in o:
        raise ValueError("the tree table predates step f (no solo_parasite reading): re-run it")
    if reading == "solo_parasite" and not o["solo_parasite"]["same"]:
        sp = o["solo_parasite"]
        # "gain" = the normal branch's (value - the fixed route), as the default's
        # (f review 3). The table's solo_parasite "gain" is the EV with the invade
        # branch: kept as "ev_gain". The fixed route is the same in both readings
        # (it never takes the Parasite).
        gain = sp.get("normal_gain", sp["value"] - o["normal"]["fixed"])
        return horizon_tie_break(sh, {"actions": sp["actions"], "value": sp["value"], "gain": gain,
                                      "ev_gain": sp["gain"], "horizons": sp["horizons"], "runner_up": sp["runner_up"], "parasite": True,
                                      "reading": reading, "hp_kept": sp.get("hp_kept"), "cell": [sh, preset, pool]})
    b = o["normal"]
    pol = {"actions": b["actions"], "value": b["value"], "gain": b["gain"], "horizons": b["horizons"],
           "runner_up": b["runner_up"], "parasite": reading == "solo_parasite", "reading": reading,
           "same_as_default": reading == "solo_parasite", "cell": [sh, preset, pool]}
    return horizon_tie_break(sh, pol)


def horizon_tie_break(sh, pol):
    """A tie at 8:00 (runner-up within TREE tie_vim) is broken by the three
    end times: the policy with the higher mean value at 7:30 / 8:00 / 8:30
    is the picks' policy (an 8:00-only winner by a few Vim can be behind at
    both other times: Petrus human / human2014 in step f). A runner-up
    behind by tie_vim or more at 8:00 never replaces the best (it is only
    flagged, policy_alternatives). Adds 'chosen' (why this policy)."""
    pol = dict(pol)
    ru = pol.get("runner_up")
    pol["chosen"] = "best at 8:00"
    if not ru or not ru.get("actions") or ru["gap"] >= TREE["tie_vim"]:
        return pol
    _, preset, pool = pol["cell"]
    with parasite_allowed(pol["parasite"]):
        hz = horizon_gains(sh, preset, pool, ru["actions"])
        live = horizon_gains(sh, preset, pool, pol["actions"])
    # both policies replayed now (f review 4): a table made on other knobs or
    # code would otherwise be compared, stored numbers vs a replay today
    stored = [(pol["horizons"].get(h) or {}).get("value") for h in hz]
    mine = [(live.get(h) or {}).get("value") for h in hz]
    if any(a is None or b is None or abs(a - b) > 1.0 for a, b in zip(stored, mine)):
        pol["stale"] = ("the tree table's numbers for this policy differ from a replay now (stored "
                        + ", ".join("-" if v is None else f"{v:.0f}" for v in stored) + "; now "
                        + ", ".join("-" if v is None else f"{v:.0f}" for v in mine)
                        + "): the table may be from other knobs or code; re-run the tree")
    theirs = [x["value"] for x in hz.values()]
    if None in mine or None in theirs or sum(theirs) <= sum(mine):
        return pol
    old = {"actions": pol["actions"], "value": pol["value"], "gap": ru["gap"], "tie": True,
           "note": "the best at 8:00, behind on the mean of 7:30 / 8:00 / 8:30"}
    pol.update(actions=ru["actions"], value=ru["value"], gain=ru["value"] - (pol["value"] - pol["gain"]),
               horizons=hz, runner_up=old,
               chosen=f"a tie at 8:00 ({ru['gap']:.0f} Vim behind) broken by 7:30 / 8:30: "
                      + ", ".join(f"{mmss(float(h))} {t - m:+.0f}" for h, t, m in zip(hz, theirs, mine)))
    return pol


def policy_alternatives(sh, pol):
    """Policies that tie the picks' policy: its runner-up when the gap at
    8:00 is under TREE tie_vim, or when the runner-up is ahead by at least
    tie_vim at 7:30 or 8:30 (each replayed at the three end times, gains
    over the fixed route pro-rated). [(actions, why, {horizon: gap})]."""
    ru = pol.get("runner_up")
    if not ru or not ru.get("actions"):
        return []
    _, preset, pool = pol["cell"]
    with parasite_allowed(pol["parasite"]):
        hz = horizon_gains(sh, preset, pool, ru["actions"])
    gaps = {}
    for h, x in hz.items():
        mine = (pol["horizons"].get(h) or {}).get("value")
        gaps[h] = None if x["value"] is None or mine is None else mine - x["value"]
    why = []
    if ru["gap"] < TREE["tie_vim"]:
        why.append(f"a tie at 8:00 ({ru['gap']:.0f} Vim)")
    for h in ("450", "510"):
        if gaps.get(h) is not None and gaps[h] <= -TREE["tie_vim"]:
            why.append(f"ahead at {mmss(float(h))} by {-gaps[h]:.0f}")
    return [(ru["actions"], "; ".join(why), gaps)] if why else []


def _full_cost(name):
    import items as itm
    return itm.full_cost(name)


# ------------------------------------------------------------------ the report
def mmss(t):
    t = int(round(t))
    return f"{t // 60}:{t % 60:02d}"


def say(label, info=None):
    if label.startswith("route:"):
        r = label.split(":", 1)[1].split(",")
        return f"start at {r[0]} (route {' > '.join(r)})"
    if label.startswith("camp:"):
        return f"skip ahead to {label.split(':', 1)[1]} (the nearest camp up)"
    if label == "gank" and info:
        return f"gank {info['lane'].split('-')[1]} (lane ward up {info['up']:.0%}, called off {info['p_seen']:.0%})"
    if label == "end":
        return "end the clear (walk to the lane, gank, back)"
    return ACTION_WORDS.get(label, label)


def path_of(node):
    out = []
    while node.parent is not None:
        out.append(node)
        node = node.parent
    return out[::-1]


def decision_list(best):
    """The best path as plain lines, consecutive 'next' merged, then what
    the default does after the last decision."""
    lines = []
    run = []
    for c in path_of(best):
        i = c.info
        prev = c.parent.actions[-1] if c.parent.actions else None
        at = "the Parasite" if prev == "parasite" else \
            (f"the gank {i['at'].split('-')[1]}" if i["at"].startswith("lane-") else i["at"])
        where = "0:00" if i["at"] == sim.FOUNTAIN_ID and i["t"] == 0 else \
            f"after {at} at {mmss(i['t'])}, L{i['level']}, {i['hp']:.0%} Health"
        if c.label == "next":
            ev = [e for e in c.events if e["kind"] == "camp"][-1]
            run.append(ev["place"])
            continue
        if run:
            lines.append(f"keep clearing: {', '.join(run)}")
            run = []
        lines.append(f"{where}: {say(c.label, c.info)}")
        if c.label.startswith("route:") or c.label.startswith("camp:"):
            pass
    if run:
        lines.append(f"keep clearing: {', '.join(run)}")
    d = best.detail
    rest = []
    if not best.done:
        rest.append("then the default: the rest of his route, his pigs, the gank at the lane, back")
    if d.get("first_back_t") is not None:
        rest.append(f"first back {mmss(d['first_back_t'])} ({d['first_back_spent']:.0f} Vim spent)")
    lines.append("; ".join(rest) + "; then the second loop to 8:00")
    return lines


def key_decisions(best, k=3):
    """The decisions on the best path that matter most. First the places it
    leaves the default (keep clearing his route): what that choice is worth
    against the best path that keeps clearing there ('vs default'). Then, to
    fill k, the other decisions by regret: best value minus the best value
    reachable from any other choice at that node."""
    dev, other = [], []
    for c in path_of(best):
        p = c.parent
        alts = [s for s in p.children if s is not c]
        if not alts:
            continue
        default = [s for s in alts if s.label == "next"]
        alt = default[0] if c.label != "next" and default else max(alts, key=lambda s: s.best_desc)
        row = {"at": c.info["at"], "t": c.info["t"], "level": c.info["level"], "choice": c.label,
               "say": say(c.label, c.info), "alt": alt.label, "alt_say": say(alt.label, alt.info),
               "regret": best.value - alt.best_desc, "vs_default": bool(default) and c.label != "next"}
        (dev if row["vs_default"] else other).append(row)
    dev.sort(key=lambda x: -x["regret"])
    other.sort(key=lambda x: -x["regret"])
    return (dev + other)[:k]


HORIZONS = (450.0, 480.0, 510.0)      # 7:30 / 8:00 / 8:30: the gain at each, so ties made by the end time show


def fixed_value(sh, preset, pool, invaded=None, horizon=None):
    """The fixed route's score (the root) at a horizon."""
    ctx = make_ctx(sh, preset, pool, invaded, horizon=horizon)
    r = rollout_job(new_root(ctx["setup"], sh, invaded), ctx["horizon"], True)
    return score(r, ctx)[0]


def horizon_gains(sh, preset, pool, acts, invaded=None):
    """{horizon: (policy, fixed, gain)} for one policy (both pro-rated)."""
    out = {}
    for h in HORIZONS:
        n = replay(sh, preset, pool, acts, invaded, horizon=h)
        f = fixed_value(sh, preset, pool, invaded, horizon=h)
        v = n.value if n is not None else None
        out[f"{h:g}"] = {"value": v, "fixed": f, "gain": None if v is None else v - f}
    return out


def summarize(res):
    best, root = res["best"], res["root"]
    won = [hp for _, hp, w, _s in res.get("parasite_tries", []) if w]
    out = {"value": best.value, "fixed": root.value, "gain": best.value - root.value,
           "actions": best.actions, "decisions": decision_list(best), "key": key_decisions(best),
           "detail": _clean(best.detail), "fixed_detail": _clean(root.detail), "n_eval": res["n_eval"],
           "parasite_best_hp": max(won) if won else None, "runner_up": _runner(res)}
    if not TREE["parasite"]:
        out["parasite_n_tries"] = len(res.get("parasite_tries", []))
        out["parasite_ok_tries"] = len(solo_ok(res.get("parasite_tries", [])))
    return out


def _runner(res):
    ru = res.get("runner_up")
    if ru is None:
        return None
    gap = res["best"].value - ru.value
    return {"value": ru.value, "gap": gap, "tie": gap < TREE["tie_vim"], "actions": ru.actions,
            "decisions": decision_list(ru) if ru.parent is not None else ["the fixed route"]}


def uses_parasite(acts):
    return any("parasite" in a for a in acts or [])


def _clean(d):
    return {k: v for k, v in d.items() if k not in ("items",)}


def seeds_from(rows, sh):
    """Every best policy (both branches) the table found for jungler sh."""
    out = []
    for o in rows or []:
        if o["jungler"] != sh:
            continue
        for br in ("normal", "invaded"):
            if br in o and o[br]["actions"] and o[br]["actions"] not in out:
                out.append(o[br]["actions"])
    return out


def solo_ok(tries):
    """A try the tree would take (won, 'safe', above the line + margin)."""
    return [t for t in tries if t[2] and t[3] and t[1] >= KNOBS["parasite_safe_hp_share"] + TREE["parasite_safe_margin"]]


def _solo_reading(sh, preset, pool, beam, seeds, out):
    """The risky option (TREE parasite off by default, step f): the cell
    searched with the solo Parasite allowed. The default search already
    tried the take at every node it reached (TREE parasite_probe) without
    taking it: if no try there is one the tree would accept, the search
    with the take allowed is the same search (every Parasite choice fails
    the same way), so it is not run again. Health kept = his Health left
    after the take on the risky path; parasite_at_25 = the cell at the
    plain 25% line, run only when the best take sits between the lines."""
    line, margin = KNOBS["parasite_safe_hp_share"], TREE["parasite_safe_margin"]
    brs = [out[br] for br in ("normal", "invaded") if br in out]
    won = [b["parasite_best_hp"] for b in brs if b["parasite_best_hp"] is not None]
    n_ok = sum(b.get("parasite_ok_tries", 0) for b in brs)
    out["solo_probe"] = {"tries": sum(b.get("parasite_n_tries", 0) for b in brs), "ok": n_ok,
                         "best_hp": max(won) if won else None}
    if not n_ok:
        out["solo_parasite"] = dict(_reading(out), same=True, hp_kept=None, uses=False)
        out["parasite_flip_margin"] = max(won) - line if won else None
        if won and line <= max(won) < line + margin:
            old = (TREE["parasite"], TREE["parasite_safe_margin"])
            TREE["parasite"], TREE["parasite_safe_margin"] = True, 0.0
            try:
                out["parasite_at_25"] = _reading(_run_both(sh, preset, pool, beam, None, seeds))
            finally:
                TREE["parasite"], TREE["parasite_safe_margin"] = old
        else:
            out["parasite_at_25"] = dict(_reading(out), same=True)
        return out
    old = TREE["parasite"]
    TREE["parasite"] = True
    try:
        so = _run_both(sh, preset, pool, beam, None, seeds)
    finally:
        TREE["parasite"] = old
    brs = [so[br] for br in ("normal", "invaded") if br in so]
    hps = [b["parasite_best_hp"] for b in brs if b["parasite_best_hp"] is not None] + won
    rd = _reading(so)
    rd.update(uses=uses_parasite(rd["actions"]), same=rd["actions"] == out["normal"]["actions"],
              hp_kept=parasite_hp_on(sh, preset, pool, so["normal"]["actions"]), value=so["normal"]["value"],
              detail=so["normal"]["detail"], runner_up=so["normal"]["runner_up"],
              horizons=so["normal"]["horizons"], first_back=so["normal"]["detail"]["first_back_t"],
              normal_gain=so["normal"]["gain"])   # "gain" stays the EV (as the cell's); the picks use normal_gain (f review 3)
    out["solo_parasite"] = rd
    out["parasite_flip_margin"] = max(hps) - line if hps else None
    if hps and line <= max(hps) < line + margin:
        old = (TREE["parasite"], TREE["parasite_safe_margin"])
        TREE["parasite"], TREE["parasite_safe_margin"] = True, 0.0
        try:
            out["parasite_at_25"] = _reading(_run_both(sh, preset, pool, beam, None, seeds))
        finally:
            TREE["parasite"], TREE["parasite_safe_margin"] = old
    else:
        out["parasite_at_25"] = dict(rd, same=True)
    return out


def parasite_hp_on(sh, preset, pool, acts, invaded=None):
    """The Health share he keeps after the Parasite on this policy (None: no
    take on it), replayed with the solo take allowed."""
    if not uses_parasite(acts):
        return None
    old = TREE["parasite"]
    TREE["parasite"] = True
    try:
        n = replay(sh, preset, pool, acts, invaded)
    finally:
        TREE["parasite"] = old
    if n is None:
        return None
    hp = [ev["hp"] for ev in n.raw["events"] if ev["kind"] == "parasite"]
    return hp[0] if hp else None


def run_combo(sh, preset, pool, beam=None, log=None, seeds=None, readings=True):
    """Both branches (invaded at the start or not) and their expected value.
    readings, TREE parasite on (e2b): also the cell without the Parasite
    branch ("no_parasite") and with it at the plain 25% line
    ("parasite_at_25", margin 0), each run only when it can differ; plus the
    margin at which the Parasite flips.
    readings, TREE parasite off (step f default): the risky option
    ("solo_parasite": the solo take allowed, its Vim and the Health he
    keeps), searched only when a probe along his best path finds a take the
    tree would accept; "no_parasite" is the default itself."""
    out = _run_both(sh, preset, pool, beam, log, seeds)
    if not readings:
        return out
    t0 = time.time()
    if not TREE["parasite"]:
        out["no_parasite"] = dict(_reading(out), same=True)
        _solo_reading(sh, preset, pool, beam, seeds, out)
        out["seconds"] += time.time() - t0
        return out
    brs = [out[br] for br in ("normal", "invaded") if br in out]
    uses = any(uses_parasite(b["actions"]) for b in brs)
    hps = [b["parasite_best_hp"] for b in brs if b["parasite_best_hp"] is not None]
    line = KNOBS["parasite_safe_hp_share"]
    margin = TREE["parasite_safe_margin"]
    # the Parasite is allowed for every margin below this (his best Health left after a won take, minus 25%)
    out["parasite_flip_margin"] = max(hps) - line if hps else None
    if uses:
        old = TREE["parasite"]
        TREE["parasite"] = False
        try:
            out["no_parasite"] = _reading(_run_both(sh, preset, pool, beam, None, seeds))
        finally:
            TREE["parasite"] = old
    else:
        out["no_parasite"] = dict(_reading(out), same=True)
    if margin > 0 and hps and line <= max(hps) < line + margin:
        old = TREE["parasite_safe_margin"]
        TREE["parasite_safe_margin"] = 0.0
        try:
            out["parasite_at_25"] = _reading(_run_both(sh, preset, pool, beam, None, seeds))
        finally:
            TREE["parasite_safe_margin"] = old
    else:
        out["parasite_at_25"] = dict(_reading(out), same=True)
    out["seconds"] += time.time() - t0
    return out


def _reading(o):
    """The short form of one reading of a cell."""
    return {"ev": o["ev"], "ev_fixed": o["ev_fixed"], "gain": o["gain"], "gain_at": o["gain_at"],
            "actions": o["normal"]["actions"], "decisions": o["normal"]["decisions"],
            "invaded_actions": o["invaded"]["actions"] if "invaded" in o else None, "same": False}


def _run_both(sh, preset, pool, beam=None, log=None, seeds=None):
    mv = map_values(preset)
    p_inv = mv["invade_chance"]
    out = {"jungler": sh, "preset": preset, "pool": pool, "p_invade": p_inv}
    t0 = time.time()
    normal = search(sh, preset, pool, beam=beam, log=log, seeds=seeds)
    out["normal"] = summarize(normal)
    out["normal"]["horizons"] = horizon_gains(sh, preset, pool, out["normal"]["actions"])
    if p_inv > 0:
        inv = {"camp": invade_camp(), "done_s": mv["invade_done_s"]}
        res = search(sh, preset, pool, invaded=inv, beam=beam, log=log, seeds=seeds)
        out["invaded"] = summarize(res)
        out["invaded"]["camp"] = inv["camp"]
        out["invaded"]["horizons"] = horizon_gains(sh, preset, pool, out["invaded"]["actions"], inv)
    ev = (1 - p_inv) * out["normal"]["value"] + p_inv * out.get("invaded", out["normal"])["value"]
    fx = (1 - p_inv) * out["normal"]["fixed"] + p_inv * out.get("invaded", out["normal"])["fixed"]
    out.update(ev=ev, ev_fixed=fx, gain=ev - fx)
    hz = {}
    for h in out["normal"]["horizons"]:
        b = [out[br]["horizons"][h] for br in ("normal", "invaded") if br in out]
        if any(x["gain"] is None for x in b):
            hz[h] = None
            continue
        w = [1 - p_inv, p_inv] if len(b) == 2 else [1.0]
        hz[h] = sum(wi * x["gain"] for wi, x in zip(w, b))
    out["gain_at"] = hz
    out["seconds"] = time.time() - t0
    return out


def print_combo(o):
    print(f"\n## {o['jungler']} | {o['preset']} | {o['pool']}: {o['ev']:.0f} Vim vs fixed route {o['ev_fixed']:.0f} "
          f"(+{o['gain']:.0f}); invaded at the start {o['p_invade']:.0%}")
    ga = o.get("gain_at") or {}
    if ga:
        print("  gain at " + ", ".join(f"{mmss(float(h))} {g:+.0f}" if g is not None else f"{mmss(float(h))} -"
                                       for h, g in ga.items()) + " (pro-rated)")
    sp = o.get("solo_parasite")
    if sp is not None:
        if sp["same"]:
            pr = o.get("solo_probe") or {}
            bh = "-" if pr.get("best_hp") is None else f"{pr['best_hp']:.1%}"
            print(f"  risky option (solo Parasite): same as the default ({pr.get('tries', 0)} takes tried in the "
                  f"search, {pr.get('ok', 0)} the tree would take; best Health left after a won take {bh})")
        else:
            acts = [a for a in sp["actions"] if a != "next"]
            print(f"  risky option (solo Parasite): {sp['ev']:.0f} ({sp['gain']:+.0f} over fixed, "
                  f"{sp['ev'] - o['ev']:+.0f} over the default); Health kept {sp['hp_kept'] or 0:.1%}; {acts}")
    for name, what in (("no_parasite", "without the Parasite"), ("parasite_at_25", "Parasite at the plain 25% line")):
        rd = o.get(name)
        if name == "no_parasite" and sp is not None:
            continue
        if rd is not None:
            acts = [a for a in rd["actions"] if a != "next"]
            txt = "same" if rd["same"] else "%.0f (%+.0f) %s" % (rd["ev"], rd["gain"], acts)
            print(f"  {what}: {txt}")
    if o.get("parasite_flip_margin") is not None:
        print(f"  Parasite: best Health left after a won take {o['parasite_flip_margin'] + KNOBS['parasite_safe_hp_share']:.1%}"
              f" (allowed for a margin under {o['parasite_flip_margin']:+.3f}; knob {TREE['parasite_safe_margin']:.2f})")
    for br in ("normal", "invaded"):
        if br not in o:
            continue
        b = o[br]
        extra = f" ({b['camp']} taken by the enemy at the start)" if br == "invaded" else ""
        d = b["detail"]
        print(f"  {br}{extra}: {b['value']:.0f} vs {b['fixed']:.0f} (+{b['gain']:.0f}); farm {d['farm']:.0f}, "
              f"ganks {d['ganks']:+.0f}, Parasite team {d['team_parasite']:.0f}, steals -{d['steals']:.0f}")
        for line in b["decisions"]:
            print(f"    - {line}")
        for g in d.get("gank_list", []):
            print(f"    gank {g['lane'].split('-')[1]} from {g['from']} at {mmss(g['t'])} L{g['level']}: "
                  f"{g['vim']:+.0f} Vim (called off {g['called_off']:.0%}, enemy knew {g['known']:.0%})"
                  f"{' [the default end gank]' if g['default'] else ''}")
        ru = b.get("runner_up")
        if ru:
            acts = [a for a in ru["actions"] if a != "next"] or ["the fixed route"]
            print(f"    runner-up {ru['value']:.0f} ({ru['gap']:.0f} behind{', a TIE' if ru['tie'] else ''}): {acts}")
        hz = b.get("horizons") or {}
        if hz:
            print("    gain at " + ", ".join(f"{mmss(float(h))} {x['gain']:+.0f}" if x["gain"] is not None else
                                           f"{mmss(float(h))} -" for h, x in hz.items()) + " (pro-rated)")
        for kd in b["key"]:
            print(f"    * {kd['say']} at {mmss(kd['t'])} (L{kd['level']}) beats '{kd['alt_say']}' by {kd['regret']:.0f}")


def table(junglers=SHAPERS, presets=PRESETS, pools=POOLS, beam=None, path=RESULTS, seed_rows=None):
    """Every cell. seed_rows: an earlier table; each jungler's best policies
    there seed every cell of his (the second pass of --table --polish)."""
    rows = []
    for sh in junglers:
        sd = seeds_from(seed_rows, sh)
        for pr in presets:
            for pool in pools:
                o = run_combo(sh, pr, pool, beam=beam, seeds=sd)
                o["seeded"] = len(sd)
                print_combo(o)
                print(f"  ({o['seconds']:.0f} s)", flush=True)
                rows.append(o)
    if path:
        with open(path, "w", encoding="utf-8", newline="") as f:
            json.dump(rows, f, indent=1, default=float)
    return rows


def print_table(rows):
    print("\n| jungler | preset | pool | tree | fixed | gain | 7:30 / 8:30 | runner-up gap | first decisions |")
    print("|---|---|---|---|---|---|---|---|---|")
    for o in rows:
        acts = [a for a in o["normal"]["actions"] if a != "next"]
        ru = o["normal"].get("runner_up")
        gap = "-" if not ru else (f"{ru['gap']:.0f} TIE" if ru["tie"] else f"{ru['gap']:.0f}")
        ga = o.get("gain_at") or {}
        hz = " / ".join("-" if ga.get(h) is None else f"{ga[h]:+.0f}" for h in ("450", "510"))
        print(f"| {o['jungler']} | {o['preset']} | {o['pool']} | {o['ev']:.0f} | {o['ev_fixed']:.0f} | "
              f"{o['gain']:+.0f} | {hz} | {gap} | {', '.join(acts[:4])} |")


# ------------------------------------------------------------------ the two open questions
WHAT_IF = {}          # in force: {"first_ward_s": {preset: seconds}} (part of the gank cache key)


class what_if:
    """Run with our laners' join rate (knob v3_our_laners_join) and / or a
    preset's first-ward time changed (vision.up patched in this process:
    the gank values mix vision in the main process; nothing on disk
    changes). Restores both on exit."""

    def __init__(self, join=None, first_ward_s=None, preset="human"):
        self.join, self.fw, self.preset = join, first_ward_s, preset

    def __enter__(self):
        import vision
        self.old_join = KNOBS["v3_our_laners_join"]
        self.old_up = vision.up
        if self.join is not None:
            KNOBS["v3_our_laners_join"] = self.join
        if self.fw is not None:
            fw, pr, orig = float(self.fw), self.preset, vision.up

            def up(t, preset):
                if preset != pr:
                    return orig(t, preset)
                pv = vision.preset_values(preset)
                if t < fw:
                    return 0.0
                if t < fw + vision.ward("duration_s"):
                    return 1.0
                return float(pv["cooldown_use"])

            vision.up = up
            WHAT_IF["first_ward_s"] = {pr: fw}
        return self

    def __exit__(self, *a):
        import vision
        KNOBS["v3_our_laners_join"] = self.old_join
        vision.up = self.old_up
        WHAT_IF.pop("first_ward_s", None)


SENS = {"join": (0.0, 0.3, 0.6), "first_ward_s": (60.0, 90.0, 180.0)}


def sensitivity(junglers=SHAPERS, pools=POOLS, base=None, log=print):
    """The best policy (normal branch, human preset) at each value of the two
    open questions. base: the table's rows for the default values (else run);
    its best policies seed the searches, and the default cell's best policy
    is replayed at each value ('kept': what it is worth there)."""
    out = []
    for sh in junglers:
        sd = seeds_from(base, sh)
        for pool in pools:
            row = {"jungler": sh, "pool": pool}
            d0 = next((o for o in base or [] if o["jungler"] == sh and o["preset"] == "human"
                       and o["pool"] == pool), None)
            keep_acts = d0["normal"]["actions"] if d0 else None
            for what, vals in SENS.items():
                for v in vals:
                    default = (what == "join" and v == KNOBS["v3_our_laners_join"]) or \
                        (what == "first_ward_s" and v == 90.0)
                    if default and base is not None:
                        b = next(o for o in base if o["jungler"] == sh and o["preset"] == "human"
                                 and o["pool"] == pool)["normal"]
                        kept = b["value"]
                    else:
                        kw = {"join": v} if what == "join" else {"first_ward_s": v}
                        with what_if(**kw):
                            b = summarize(search(sh, "human", pool, seeds=sd))
                            kn = replay(sh, "human", pool, keep_acts) if keep_acts is not None else None
                            kept = kn.value if kn is not None else None
                    row[f"{what}={v:g}"] = {"value": b["value"], "fixed": b["fixed"], "gain": b["gain"],
                                            "actions": b["actions"], "decisions": b["decisions"],
                                            "ganks": b["detail"]["gank_list"], "kept": kept,
                                            "same": b["actions"] == keep_acts}
                    if log:
                        acts = [a for a in b["actions"] if a != "next"]
                        log(f"{sh} {pool} {what}={v:g}: {b['value']:.0f} (fixed {b['fixed']:.0f}; the default's "
                            f"best policy here {kept if kept is None else round(kept)}) {acts}")
            out.append(row)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--sens", action="store_true")
    ap.add_argument("--polish", action="store_true", help="seed every cell with the jungler's best policies from --seed-from (default: the results file)")
    ap.add_argument("--seed-from")
    ap.add_argument("--jungler", nargs="*")
    ap.add_argument("--preset", nargs="*")
    ap.add_argument("--pool", nargs="*")
    ap.add_argument("--beam", type=int)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    import parallel
    try:
        js = tuple(a.jungler) if a.jungler else SHAPERS
        ps = tuple(a.preset) if a.preset else PRESETS
        pl = tuple(a.pool) if a.pool else POOLS
        if a.sens:
            base = json.load(open(RESULTS, encoding="utf-8")) if os.path.exists(RESULTS) else None
            rows = sensitivity(js, pl, base)
            path = a.out or RESULTS.replace(".json", "_sens.json")
            with open(path, "w", encoding="utf-8", newline="") as f:
                json.dump(rows, f, indent=1, default=float)
            return
        path = a.out if a.out else (RESULTS if a.table else None)
        seed_rows = None
        if a.polish:
            seed_rows = json.load(open(a.seed_from or RESULTS, encoding="utf-8"))
        rows = table(js, ps, pl, beam=a.beam, path=path, seed_rows=seed_rows)
        print_table(rows)
    finally:
        parallel.shutdown()


if __name__ == "__main__":
    main()
