"""
Sim 2.0 step (e2a): the enemy laners' wards, and what they see of our jungler.

Muzzy (2026-12-22): "wards were used on cooldown, and placed in smart spots
that saw the most and/or gave the most information about an incoming gank,
OR about which buff they were at."

  data/vision.json   ward mechanics (game files), the game's own ward spots,
                     how each behaviour preset wards, the jungler's detour rule
  notes/sim2/STEP_E2A.md

The model, in short:
  1. GANK PATHS. For each lane, his walks into it: from every camp of his own
     side whose nearest lane it is, the shortest walk around the walls to the
     lane middle (terrain.py's map).
  2. WHAT A WARD SEES. A circle of 29 m; walls block it (a straight line to
     the point must stay on walkable ground). Only what lies farther than the
     laner's own sight (knob gank_exposed_m, 35.3 m) from the lane middle
     counts as a warning: closer than that the laner would see him anyway.
     A ward only warns if the laner looks: shown for s seconds (metres seen /
     his speed), he is noticed with 1 - exp(-notice_rate_per_s x s).
  3. SMART SPOTS. Candidate spots every grid_m on walkable ground the laner
     can reach (walk_off_lane_m off the lane + the ward's 15.8 m throw), plus
     the game's own 18 spots. The two laners pick their spots TOGETHER, as
     a pair at least 29 m apart: the pair that best catches his least-seen
     way in from each of his camps, averaged over the camps (+ buff_weight
     per buff camp of his the pair sees). Picking one spot at a time left a
     free way round the first ward (_plan_lane).
  4. ON COOLDOWN. A laner's ward is up with chance up(t): 0 before
     first_ward_s, 1 for the first 180 s, then cooldown_use (the ward lasts
     180 s and its cooldown is 180 s, so "on cooldown" = always up).
  5. HIS WALK. He can't see wards (invisible after 3 s) but knows the smart
     spots: he walks around their sight when that adds at most detour_max_s;
     of the ways in within that budget he takes the least seen one.
  6. P(seen) = 1 - (1 - P(wards)) x (1 - flask_chance x flask_brush_share),
     with P(wards) = 1 - product over the lane's wards of (1 - up x noticed).
     The Flask is NOT an early warning: its eye only senses him within 36 m,
     about the laner's own sight (35.3 m). What it adds is seeing through
     the gank brush and fog: a gank the wards missed is still spotted in the
     brush and called off (e2a review A4). flask_brush_share (knob) = the
     share of his last 36 m that is brush or fog; no grass map, so 1.0.
     Nissa's pet is added on top by enemy_pools (as in e1b).

Entry points (step e2b). UNITS: every t here is game time in SECONDS;
enemy_pools.gank_value(minute=) is in MINUTES.
  p_seen(lane, camp, t, preset, speed_mps)      a gank from `camp` at t (s), speed in m/s
  p_knows_camp(camp, t, preset)                 the enemy sees him at a camp at t (s)
  seconds_for_level(level)                      game time (s) of a gank at a level
                                                (minute_for_level: the old name, same thing)
  plan(lane, preset)                            the ward spots and why
  python tools/vision.py                        the report (spots, P by minute)
"""
import hashlib
import itertools
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))

import gamedata                 # noqa: E402
import terrain                  # noqa: E402
from knobs import KNOBS         # noqa: E402

LANES = ("lane-top", "lane-bottom")
PRESETS = ("human", "passive", "aggressive")
ENTRY_POINTS = 16              # ways into a lane: through 16 points around the laner
CACHE = os.path.join(gamedata.ROOT, "results", "vision_plan.json")          # tracked: written by --build only
WORK_CACHE = os.path.join(gamedata.ROOT, "results", "_cache", "vision_plan.json")   # untracked: what-ifs
UNITS_PER_M = 34.0              # game units per metre (map data "unit")

_DATA = None
_PLAN = None


# ------------------------------------------------------------------ data
def data():
    global _DATA
    if _DATA is None:
        with open(os.path.join(gamedata.ROOT, "data", "vision.json"), encoding="utf-8") as fh:
            _DATA = json.load(fh)
    return _DATA


def _v(x):
    return x["value"] if isinstance(x, dict) and "value" in x else x


def ward(key):
    """A ward number (cooldown_s, duration_s, sight_m, cast_range_m, spacing_m)."""
    return _v(data()["ward"][key])


def preset_values(preset):
    """The ward values of a behaviour preset (flat dict), None for 'e1'."""
    if preset in (None, "e1"):
        return None
    p = data()["presets"][preset]
    return {k: _v(v) for k, v in p.items() if k != "what"}


def model(key):
    v = _v(data()["model"][key])
    if key == "warn_from_m":
        return float(KNOBS["gank_exposed_m"])      # the laner's own sight (see data/vision.json)
    return v


def detour_max_s():
    return float(_v(data()["jungler"]["detour_max_s"]))


# ------------------------------------------------------------------ map
def _places():
    with open(terrain.MAPDATA, encoding="utf-8") as fh:
        raw = json.load(fh)
    return {p["id"]: (p["x"], p["y"]) for p in raw["places"]}


def lane_line(lane, own_half_only=False, walk_off_m=None):
    """Where the enemy laners stand, as straight pieces: our (Mortal) outer
    Binding -> the lane middle -> their (Spirit) outer Binding.
    own_half_only: only the Spirit piece (a defensive laner stays on its own
    tower's side). walk_off_m: our end is cut back so that a laner walking
    that far off the line never enters our Binding's range (knob
    gank_tower_range_units, 28 m): no laner WALKS into our tower's range
    to ward. It may still throw a ward into it (the throw is 15.8 m): the
    human bottom ward lands 20.1 m from our outer tower. Legal in game.
    None = the whole piece (to measure how far a spot is off the lane)."""
    side = lane.split("-", 1)[1]
    pl = _places()
    mid = pl[lane]
    ours = pl[f"binding-mortal-outer-{side}"]
    theirs = pl[f"binding-spirit-outer-{side}"]
    if own_half_only:
        return [mid, theirs]
    if walk_off_m is not None:
        keep_off = KNOBS["gank_tower_range_units"] / UNITS_PER_M + walk_off_m
        d = math.dist(ours, mid)
        f = min(1.0, keep_off / d)
        ours = (ours[0] + (mid[0] - ours[0]) * f, ours[1] + (mid[1] - ours[1]) * f)
    return [ours, mid, theirs]


def _seg_dist(px, py, a, b):
    """Distance (arrays) from points to the segment a-b."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / L2, 0.0, 1.0)
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy))


def own_camps():
    """His side's camps (as the sim clears them): {place id: (x, y)}."""
    import sim
    return {c["place"]: c["pos"] for c in sim.side_camps()}


def check_own_camp(camp):
    """Gank paths start only at his own side's camps (sim.side_camps). An
    enemy-side camp (a counter-jungle gank, step e2b) raises a clear
    ValueError instead of a KeyError deep in sim.camps_for (e2a review B1)."""
    camps = own_camps()
    if camp not in camps:
        raise ValueError(f"{camp!r} is not one of his own side's camps ({', '.join(sorted(camps))}): "
                         "vision and gank_value(from_camp=) take own-side camps only; "
                         "counter-jungle ganks come in step e2b")
    return camps[camp]


def own_buffs():
    return {k: v for k, v in own_camps().items() if k.startswith("buff-")}


def lane_camps(lane):
    """His camps whose nearest lane (walking) is `lane`: his ways into it."""
    import sim
    return sorted(k for k in own_camps() if sim.nearest_lane(k)[0] == lane)


# ------------------------------------------------------------------ sight
def _grid():
    return terrain._load_grid()


def visible(spot_px, targets_px, radius_m):
    """Which target pixels a ward at spot_px sees: within radius_m and the
    straight line to it stays on walkable ground (walls block sight).
    spot_px (col, row); targets_px array (N, 2) of (col, row)."""
    g = _grid()
    t = np.asarray(targets_px, dtype=float).reshape(-1, 2)
    if len(t) == 0:
        return np.zeros(0, dtype=bool)
    s = np.asarray(spot_px, dtype=float)
    d = np.hypot(t[:, 0] - s[0], t[:, 1] - s[1])
    rad = radius_m / terrain.m_per_px()
    ok = d <= rad
    if not ok.any():
        return ok
    k = int(math.ceil(rad)) + 1                     # one sample per pixel of the longest line
    f = np.linspace(0.0, 1.0, k + 1)
    tt = t[ok]
    cols = np.rint(s[0] + (tt[:, 0:1] - s[0]) * f[None, :]).astype(int)
    rows = np.rint(s[1] + (tt[:, 1:2] - s[1]) * f[None, :]).astype(int)
    h, w = g.shape
    cols = np.clip(cols, 0, w - 1)
    rows = np.clip(rows, 0, h - 1)
    clear = g[rows, cols].all(axis=1)
    out = np.zeros(len(t), dtype=bool)
    out[np.nonzero(ok)[0]] = clear
    return out


def sight_mask(spot_px, radius_m):
    """Every pixel a ward at spot_px sees (bool grid)."""
    g = _grid()
    h, w = g.shape
    rad = radius_m / terrain.m_per_px()
    c0, c1 = max(0, int(spot_px[0] - rad) - 1), min(w - 1, int(spot_px[0] + rad) + 1)
    r0, r1 = max(0, int(spot_px[1] - rad) - 1), min(h - 1, int(spot_px[1] + rad) + 1)
    cc, rr = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
    pts = np.stack([cc.ravel(), rr.ravel()], axis=1)
    vis = visible(spot_px, pts, radius_m)
    m = np.zeros_like(g)
    m[pts[vis, 1], pts[vis, 0]] = True
    return m


# ------------------------------------------------------------------ paths
def _path(a_xy, b_xy, graph=None):
    """Shortest walk a -> b as pixels + length (m); graph None = the full map."""
    if graph is None:
        px, metres = terrain.path_px(a_xy, b_xy)
        return px, metres
    from scipy.sparse.csgraph import dijkstra
    sa, sb = terrain.snap(*a_xy), terrain.snap(*b_xy)
    w, _ = terrain.size()
    dist, pred = dijkstra(graph, indices=sa[1] * w + sa[0], return_predecessors=True)
    end = sb[1] * w + sb[0]
    if not np.isfinite(dist[end]):
        return None, float("inf")
    out, node = [], end
    while node >= 0:
        out.append((node % w, node // w))
        if node == sa[1] * w + sa[0]:
            break
        node = pred[node]
    return out[::-1], float(dist[end]) * terrain.m_per_px()


def _warnable(px, lane_xy):
    """Path pixels farther than the laner's own sight from the lane middle,
    with each pixel's step length (m)."""
    p = np.asarray(px, dtype=float)
    step = np.zeros(len(p))
    step[1:] = np.hypot(np.diff(p[:, 0]), np.diff(p[:, 1])) * terrain.m_per_px()
    lc, lr = terrain.to_px(*lane_xy)
    far = np.hypot(p[:, 0] - lc, p[:, 1] - lr) * terrain.m_per_px() > model("warn_from_m")
    return p, step, far


def seen_m(spot_px, px, lane_xy):
    """Metres of a path's warnable part a ward at spot_px sees."""
    p, step, far = _warnable(px, lane_xy)
    vis = visible(spot_px, p, ward("sight_m"))
    return float((step * (vis & far)).sum())


# ------------------------------------------------------------------ the plan
def _key():
    h = hashlib.sha1()
    h.update(json.dumps(data(), sort_keys=True).encode("utf-8"))
    for k in ("gank_exposed_m", "use_terrain_paths", "include_money_pigs", "gank_tower_range_units"):
        h.update(f"{k}={KNOBS[k]!r}".encode("utf-8"))
    with open(terrain.IMAGE, "rb") as fh:
        h.update(fh.read())
    with open(os.path.join(gamedata.ROOT, "tools", "vision.py"), "rb") as fh:
        h.update(fh.read().replace(b"\r\n", b"\n"))     # same key in an LF or a CRLF checkout
    return h.hexdigest()


def _candidates(lane, pv):
    """Walkable spots every grid_m the laner can reach to ward from the lane,
    plus the game's own spots within that reach: [(col, row, name or None)]."""
    g = _grid()
    h, w = g.shape
    step = max(1, int(round(model("grid_m") / terrain.m_per_px())))
    reach = pv["walk_off_lane_m"] + ward("cast_range_m")
    line = lane_line(lane, pv["own_half_only"], pv["walk_off_lane_m"])
    cc, rr = np.meshgrid(np.arange(0, w, step), np.arange(0, h, step))
    cc, rr = cc.ravel(), rr.ravel()
    keep = g[rr, cc]
    cc, rr = cc[keep], rr[keep]
    xs = terrain.WORLD[0] + cc / w * (terrain.WORLD[2] - terrain.WORLD[0])
    ys = terrain.WORLD[3] - rr / h * (terrain.WORLD[3] - terrain.WORLD[1])
    d = np.min([_seg_dist(xs, ys, line[i], line[i + 1]) for i in range(len(line) - 1)], axis=0)
    near = d <= reach
    out = [(int(c), int(r), None) for c, r in zip(cc[near], rr[near])]
    for name, (x, y) in data()["game_spots"]["spots"].items():
        dd = min(float(_seg_dist(np.array([x]), np.array([y]), line[i], line[i + 1])[0])
                 for i in range(len(line) - 1))
        if dd <= reach:
            c, r = terrain.snap(x, y)
            out.append((c, r, name))
    return out


def _nearest_game_spot(c, r):
    best, bd = None, None
    for name, (x, y) in data()["game_spots"]["spots"].items():
        gc, gr = terrain.to_px(x, y)
        d = math.hypot(gc - c, gr - r) * terrain.m_per_px()
        if bd is None or d < bd:
            best, bd = name, d
    return best, bd


def _trace(pred, start, end, w):
    """Pixels from `start` back to `end` through a predecessor array whose
    tree is rooted at `end`'s source (start first)."""
    out, node = [], start
    while node >= 0:
        out.append((node % w, node // w))
        if node == end:
            break
        node = pred[node]
    return out


def _ways_in(lane, camps):
    """His ways into the lane from each camp: the shortest walk, and one
    through each of ENTRY_POINTS points on the edge of the laner's own
    sight (warn_from_m around the lane middle) - he can come in from any
    side. Each: {"via": entry index or None, "metres", "px"}."""
    from scipy.sparse.csgraph import dijkstra
    pl = _places()
    lane_xy = pl[lane]
    allc = own_camps()
    graph = terrain._build_graph()
    w, _ = terrain.size()
    mc, mr = terrain.snap(*lane_xy)
    mid = mr * w + mc
    dmid, pmid = dijkstra(graph, indices=mid, return_predecessors=True)
    r_e = model("warn_from_m") + terrain.m_per_px()       # just outside the laner's sight
    entries = []
    for k in range(ENTRY_POINTS):
        a = 2 * math.pi * k / ENTRY_POINTS
        c, r = terrain.snap(lane_xy[0] + r_e * math.cos(a), lane_xy[1] + r_e * math.sin(a))
        node = r * w + c
        if np.isfinite(dmid[node]) and node not in entries:
            entries.append(node)
    mpp = terrain.m_per_px()
    ways = {}
    for camp in camps:
        sc, sr = terrain.snap(*allc[camp])
        src = sr * w + sc
        dc, pc = dijkstra(graph, indices=src, return_predecessors=True)
        lst = [{"via": None, "metres": float(dc[mid]) * mpp, "px": _trace(pc, mid, src, w)[::-1]}]
        for k, e in enumerate(entries):
            if not np.isfinite(dc[e]):
                continue
            px = _trace(pc, e, src, w)[::-1] + _trace(pmid, e, mid, w)[1:]
            lst.append({"via": k, "metres": float(dc[e] + dmid[e]) * mpp, "px": px})
        ways[camp] = lst
    return ways, [(e % w, e // w) for e in entries]


def _plan_lane(lane, preset):
    """The two laners' ward spots for one lane, and his ways in.

    Every candidate spot is scored against every way in (_ways_in) that
    adds at most detour_max_s at the roster's average speed. He takes the
    way the lane is least likely to notice, so for a pair of spots the
    lane's catch from a camp = the LOWEST notice chance over that camp's
    ways. The two laners pick the pair of spots (at least spacing_m apart)
    with the best mean catch over his camps on this lane, + buff_weight per
    buff camp of his the pair sees (per camp of the lane). Ties: more of
    the game's own spots, then nearer the lane."""
    pv = preset_values(preset)
    pl = _places()
    lane_xy = pl[lane]
    camps = lane_camps(lane)
    ways, entries = _ways_in(lane, camps)
    v_ref = ref_speed_mps()
    budget_m = detour_max_s() * v_ref
    # the ways the laners plan for: within the detour budget of the shortest
    cols, owner = [], []
    for j, c in enumerate(camps):
        base = ways[c][0]["metres"]
        for wy in ways[c]:
            if wy["metres"] <= base + budget_m + 1e-9:
                cols.append(wy)
                owner.append(j)
    owner = np.array(owner)
    # every path pixel once; each way = weights (step length, warnable only)
    lc, lr = terrain.to_px(*lane_xy)
    mpp = terrain.m_per_px()
    uniq = {}
    for wy in cols:
        for p in wy["px"]:
            if p not in uniq:
                uniq[p] = len(uniq)
    U = np.array(list(uniq.keys()), dtype=float)
    far = np.hypot(U[:, 0] - lc, U[:, 1] - lr) * mpp > model("warn_from_m")
    A = np.zeros((len(U), len(cols)))
    for k, wy in enumerate(cols):
        px = wy["px"]
        idx = [uniq[p] for p in px]
        for q in range(1, len(px)):
            st = math.hypot(px[q][0] - px[q - 1][0], px[q][1] - px[q - 1][1]) * mpp
            A[idx[q], k] += st * (1.0 if far[idx[q]] else 0.0)
    buffs = own_buffs()
    buff_px = np.array([terrain.snap(*xy) for xy in buffs.values()], dtype=float)
    cands = _candidates(lane, pv)
    sight = ward("sight_m")
    C = len(cands)
    seen = np.zeros((C, len(cols)))
    bseen = np.zeros((C, len(buffs)), dtype=bool)
    for i, (c, r, _) in enumerate(cands):
        vis = visible((c, r), U, sight).astype(float)
        seen[i] = vis @ A
        bseen[i] = visible((c, r), buff_px, sight)
    note = notice(seen, preset, v_ref)                  # C x ways
    miss = 1.0 - note
    n = len(camps)
    bw = pv["buff_weight"]
    line = lane_line(lane, False)
    xy = np.array([terrain.to_world(c, r) for c, r, _ in cands])
    off = np.min([_seg_dist(xy[:, 0], xy[:, 1], line[k], line[k + 1]) for k in range(len(line) - 1)], axis=0)
    game = np.array([1 if c[2] else 0 for c in cands])
    P = np.array([[c, r] for c, r, _ in cands], dtype=float)
    spacing_px = ward("spacing_m") / mpp
    best, bkey = None, None
    for i in range(C):
        caught = 1.0 - miss[i][None, :] * miss               # C x ways: pair (i, j)
        per_camp = np.full((C, n), np.inf)
        for j in range(n):
            per_camp[:, j] = caught[:, owner == j].min(axis=1)
        score = per_camp.mean(axis=1) + bw * (bseen[i][None, :] | bseen).sum(axis=1) / max(1, n)
        ok = np.hypot(P[:, 0] - P[i, 0], P[:, 1] - P[i, 1]) >= spacing_px
        ok[: i + 1] = False                                   # each pair once (j > i)
        if not ok.any():
            continue
        sc = np.where(ok, np.round(score, 9), -np.inf)
        top = sc.max()
        cand_j = np.nonzero(sc == top)[0]
        # ties: more game spots, then nearer the lane (sum of both)
        kj = cand_j[np.lexsort((off[cand_j], -game[cand_j]))[0]]
        key = (top, game[i] + game[kj], -(off[i] + off[kj]))
        if bkey is None or key > bkey:
            best, bkey = (i, int(kj)), key
    wards = []
    for i in best:
        c, r, name = cands[i]
        x, y = terrain.to_world(c, r)
        gs, gd = _nearest_game_spot(c, r)
        wards.append({"px": [c, r], "xy": [round(x, 2), round(y, 2)], "game_spot": name,
                      "nearest_game_spot": gs, "nearest_game_spot_m": round(gd, 1),
                      "off_lane_m": round(float(off[i]), 1),
                      "buffs_seen": [b for b, s in zip(buffs, bseen[i]) if s]})
    # every way in (not only the planned ones), with what each ward sees of it
    out_ways = {}
    for c in camps:
        out_ways[c] = []
        for wy in ways[c]:
            out_ways[c].append({"via": wy["via"], "metres": round(wy["metres"], 2),
                                "seen_m": [round(seen_m(w_["px"], wy["px"], lane_xy), 2) for w_ in wards]})
    return {"lane": lane, "preset": preset, "camps": camps, "wards": wards, "ways": out_ways,
            "entries": [list(e) for e in entries], "n_candidates": C, "score": round(float(bkey[0]), 4),
            "buffs": list(buffs)}


def build(force=False):
    """Every lane x preset plan, keyed by data/vision.json, the knobs it
    reads, the terrain map and this file (line endings ignored).
    Looked up in results/vision_plan.json (tracked), then
    results/_cache/vision_plan.json (untracked). A rebuild is written to the
    untracked one, so a what-if never rewrites the tracked file; only
    force=True (`python tools/vision.py --build`) writes the tracked one."""
    global _PLAN
    key = _key()
    if _PLAN is not None and _PLAN.get("key") == key and not force:
        return _PLAN
    if not force:
        for path in (CACHE, WORK_CACHE):
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    p = json.load(fh)
                if p.get("key") == key:
                    _PLAN = p
                    return p
    p = {"what": "tools/vision.py plans (enemy ward spots + his ways in); rebuilt when the key changes",
         "key": key, "plans": {}}
    for pr in PRESETS:
        for lane in LANES:
            p["plans"][f"{pr}|{lane}"] = _plan_lane(lane, pr)
    out = CACHE if force else WORK_CACHE
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        json.dump(p, fh, indent=1)
    _PLAN = p
    return p


def plan(lane, preset):
    return build()["plans"][f"{preset}|{lane}"]


# ------------------------------------------------------------------ over time
def up(t, preset):
    """Chance one laner's ward is up at game time t (SECONDS)."""
    pv = preset_values(preset)
    if pv is None or t < pv["first_ward_s"]:
        return 0.0
    if t < pv["first_ward_s"] + ward("duration_s"):
        return 1.0
    return float(pv["cooldown_use"])


def ref_speed_mps():
    """The roster's average speed (m/s): how fast the laner expects a
    jungler to walk when it picks a spot (sim.partner_move)."""
    import sim
    return sim.partner_move() / UNITS_PER_M


def notice(seen_m_, preset, speed_mps):
    """The chance the laner notices him while a ward shows him for seen_m_
    metres (number or array) at speed_mps: 1 - exp(-notice_rate x seconds).
    A ward only helps if someone looks at it (minimap, screen)."""
    rate = float(preset_values(preset)["notice_rate_per_s"])
    return 1.0 - np.exp(-rate * np.asarray(seen_m_, dtype=float) / speed_mps)


def _p_wards(seen, u, preset, speed_mps):
    q = 1.0
    for s in seen:
        if s > 0:
            q *= 1.0 - u * float(notice(s, preset, speed_mps))
    return 1.0 - q


def p_seen(lane, camp, t, preset, speed_mps=None):
    """A gank on `lane` from `camp` at game time t (SECONDS): the chance the lane
    sees it coming (wards + Flask; Nissa's pet is added by enemy_pools).
    speed_mps: his walking speed (m/s): how long a ward shows him, and the
    price of a detour (None: the roster's average speed and no detours).
    Returns p (wards + flask), p_wards, p_flask, up, detour_s, via (the
    way in: None = the shortest, k = through entry point k of plan()),
    metres, way_seen_m (metres each planned ward sees of it).
    His walk: of the ways in that add at most detour_max_s, the one the
    lane is least likely to notice (ties: the shorter). He can't see the
    wards (invisible), but he knows the smart spots and that they are kept
    up."""
    pv = preset_values(preset)
    if pv is None:
        return {"p": 0.0, "p_wards": 0.0, "p_flask": 0.0, "up": 0.0, "detour_s": 0.0, "via": None,
                "metres": None, "way_seen_m": None}
    pl = plan(lane, preset)
    u = up(t, preset)
    v = ref_speed_mps() if speed_mps is None else speed_mps
    ways = pl["ways"].get(camp)
    if ways is None:
        # a camp not on this lane's side: its ways in, measured now
        check_own_camp(camp)
        lane_xy = _places()[lane]
        raw, _ = _ways_in(lane, [camp])
        ways = [{"via": wy["via"], "metres": round(wy["metres"], 2),
                 "seen_m": [round(seen_m(w_["px"], wy["px"], lane_xy), 2) for w_ in pl["wards"]]}
                for wy in raw[camp]]
    base = ways[0]["metres"]
    best = None
    for wy in ways:
        extra_s = 0.0 if speed_mps is None else max(0.0, wy["metres"] - base) / speed_mps
        if wy is not ways[0] and (speed_mps is None or extra_s > detour_max_s() + 1e-9):
            continue
        pw = _p_wards(wy["seen_m"], u, preset, v)
        key = (round(pw, 12), extra_s)
        if best is None or key < best[0]:
            best = (key, wy, pw, extra_s)
    _, wy, pw, extra_s = best
    # the Flask: sees him in the gank brush (within 36 m), so the gank is
    # called off - a late catch, not an early warning (e2a review A4)
    pf = float(pv["flask_chance"]) * float(KNOBS["flask_brush_share"])
    return {"p": 1.0 - (1.0 - pw) * (1.0 - pf), "p_wards": pw, "p_flask": pf, "up": u,
            "detour_s": extra_s, "via": wy["via"], "metres": wy["metres"], "way_seen_m": wy["seen_m"]}


def p_knows_camp(camp, t, preset):
    """The chance the enemy laners' wards (both lanes) see him at his camp
    `camp` at game time t (SECONDS): the info they get for a counter-jungle
    or a collapse (step e2b). Returns p and the wards that see it."""
    pv = preset_values(preset)
    if pv is None:
        return {"p": 0.0, "by": []}
    xy = check_own_camp(camp)
    cpx = np.array([terrain.snap(*xy)], dtype=float)
    u = up(t, preset)
    q, by = 1.0, []
    for lane in LANES:
        for k, w_ in enumerate(plan(lane, preset)["wards"]):
            if visible(w_["px"], cpx, ward("sight_m"))[0]:
                q *= 1.0 - u
                by.append((lane, k))
    return {"p": 1.0 - q, "by": by}


_LEVEL_TIMES = {}


def level_times(setup):
    """When this jungler first reaches each level (game time, SECONDS): the
    end of the camp that took him there, in his own first clear
    (sim.run_clear, recall on, no Money Pigs, as second_loop) and then his
    second loop (second_loop.run, to 11:40). {level: seconds}, level 2 up."""
    import second_loop
    import sim
    key = (json.dumps(setup, sort_keys=True, default=str), json.dumps(KNOBS, sort_keys=True, default=str))
    if key not in _LEVEL_TIMES:
        old = KNOBS["include_money_pigs"]
        KNOBS["include_money_pigs"] = False
        try:
            clear = sim.run_clear(dict(setup), recall=True)
        finally:
            KNOBS["include_money_pigs"] = old
        loop = second_loop.run(dict(setup), None, end_s=700.0)
        ev = [(row["end"], row["level"]) for row in clear["log"]] + \
             [(row["end"], row["level"]) for row in loop["log"] if "start" in row]
        out = {}
        for t, lv in ev:
            for L in range(2, lv + 1):
                out.setdefault(L, float(t))
        _LEVEL_TIMES[key] = out
    return _LEVEL_TIMES[key]


def seconds_for_level(level, setup=None):
    """Game time in SECONDS (not minutes) of a gank at this level when no
    time is given.
    setup given (a jungler): his own first reach of the level (level_times,
    e2a review A3: the junglers reach L4 between 3:04 and 3:48, so one mean
    time hid which of them meet the aggressive laners' first ward).
    No setup, or a level his clear + loop doesn't reach: knob
    vision_time_by_level (the junglers' mean), + vision_time_per_level_after_s
    a level above its last entry."""
    if setup is not None:
        own = level_times(setup)
        if level in own:
            return own[level]
    tb = {int(k): float(v) for k, v in KNOBS["vision_time_by_level"].items()}
    if level in tb:
        return tb[level]
    ks = sorted(tb)
    if level < ks[0]:
        return tb[ks[0]]
    return tb[ks[-1]] + (level - ks[-1]) * KNOBS["vision_time_per_level_after_s"]


def minute_for_level(level, setup=None):
    """The old name of seconds_for_level, kept so old calls work. It
    returns SECONDS despite its name (e2a review B3)."""
    return seconds_for_level(level, setup)


# ------------------------------------------------------------------ report
def report():
    import sim
    print("== Ward mechanics (data/vision.json): cooldown %ds, lasts %ds, sight %dm, throw %.1fm, invisible after %ds"
          % (ward("cooldown_s"), ward("duration_s"), ward("sight_m"), ward("cast_range_m"), ward("visible_for_s")))
    for pr in PRESETS:
        pv = preset_values(pr)
        print(f"\n######## {pr}: first ward {pv['first_ward_s']} s, up {pv['cooldown_use']:.0%} after the first,"
              f" notice {pv['notice_rate_per_s']}/s, walks {pv['walk_off_lane_m']} m off lane, buff weight {pv['buff_weight']}, flask {pv['flask_chance']:.0%}")
        for lane in LANES:
            p = plan(lane, pr)
            print(f"  {lane}: {p['n_candidates']} candidate spots, pair score {p['score']}; "
                  f"his camps on this lane: {', '.join(p['camps'])}")
            for k, w_ in enumerate(p["wards"]):
                gs = w_["game_spot"] or f"near {w_['nearest_game_spot']} ({w_['nearest_game_spot_m']} m)"
                print(f"    ward {k + 1} at {tuple(w_['xy'])} [{gs}], {w_['off_lane_m']} m off lane; "
                      f"sees buffs {', '.join(w_['buffs_seen']) or '-'}")
            for c in p["camps"]:
                a = p_seen(lane, c, 300, pr, ref_speed_mps())
                sh = p["ways"][c][0]
                print(f"    from {c}: shortest {sh['metres']:.0f} m seen {sh['seen_m']}; his pick "
                      f"{'shortest' if a['via'] is None else 'via ' + str(a['via'])} {a['metres']:.0f} m "
                      f"seen {a['way_seen_m']} -> P {a['p']:.2f} (ward up)")
    print("\n== P(seen) of a gank from the route's last camp, by minute (speed 11 m/s)")
    import search2
    for sh in ("basko", "salous"):
        geo = sim.lane_and_tower(search2.shaper_setup(sh))
        for pr in PRESETS:
            row = []
            for m in (1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10):
                r = p_seen(geo["lane"], geo["last_camp"], m * 60, pr, 11.0)
                row.append(f"{m:g}:{r['p']:.2f}" + (f"(+{r['detour_s']:.1f}s)" if r["detour_s"] else ""))
            print(f"  {sh:7s} {geo['last_camp']:13s} -> {geo['lane']:11s} {pr:10s} " + " ".join(row))
    print("\n== P(seen) from every camp of his into its lane, at 2:35 (L3) and 6:32 (L6), speed 11.25 m/s")
    for pr in PRESETS:
        for lane in LANES:
            for c in plan(lane, pr)["camps"]:
                a, b = p_seen(lane, c, 155, pr, 11.25), p_seen(lane, c, 392, pr, 11.25)
                da = f" (+{a['detour_s']:.1f}s)" if a["detour_s"] else ""
                db = f" (+{b['detour_s']:.1f}s)" if b["detour_s"] else ""
                print(f"  {pr:10s} {lane:11s} {c:15s} L3 {a['p']:.2f}{da}  L6 {b['p']:.2f}{db}")
    print("\n== P(enemy wards see him at his buff), by minute")
    for pr in PRESETS:
        for b in own_buffs():
            print(f"  {pr:10s} {b:16s} " + " ".join(f"{m}:{p_knows_camp(b, m * 60, pr)['p']:.2f}"
                                                   for m in (2, 3, 4, 6, 8)))


if __name__ == "__main__":
    if "--build" in sys.argv:
        build(force=True)
    report()
