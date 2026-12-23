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
     the game's own 18 spots. The first laner takes the spot with the best
     mean chance to notice him over his gank paths (+ buff_weight per buff
     camp of his in sight, per path); the second laner the best spot for
     what the first one misses, at least 29 m away.
  4. ON COOLDOWN. A laner's ward is up with chance up(t): 0 before
     first_ward_s, 1 for the first 180 s, then cooldown_use (the ward lasts
     180 s and its cooldown is 180 s, so "on cooldown" = always up).
  5. HIS WALK. He can't see wards (invisible after 3 s) but knows the smart
     spots: he walks around their sight when that adds at most detour_max_s;
     of the ways in within that budget he takes the least seen one.
  6. P(seen) = 1 - (1 - P(wards)) x (1 - flask_chance), with
     P(wards) = 1 - product over the lane's wards of (1 - up x noticed).
     Nissa's pet is added on top by enemy_pools (as in e1b).

Entry points (step e2b):
  p_seen(lane, camp, t, preset, speed_mps)      a gank from `camp` at time t
  p_knows_camp(camp, t, preset)                 the enemy sees him at a camp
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
CACHE = os.path.join(gamedata.ROOT, "results", "vision_plan.json")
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


def lane_line(lane, own_half_only=False):
    """The lane as two straight pieces: our (Mortal) outer Binding -> the lane
    middle -> their (Spirit) outer Binding. own_half_only: only the Spirit
    piece (a defensive laner stays on its own tower's side)."""
    side = lane.split("-", 1)[1]
    pl = _places()
    mid = pl[lane]
    ours = pl[f"binding-mortal-outer-{side}"]
    theirs = pl[f"binding-spirit-outer-{side}"]
    return [mid, theirs] if own_half_only else [ours, mid, theirs]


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
    for k in ("gank_exposed_m", "use_terrain_paths", "include_money_pigs"):
        h.update(f"{k}={KNOBS[k]!r}".encode("utf-8"))
    with open(terrain.IMAGE, "rb") as fh:
        h.update(fh.read())
    with open(os.path.join(gamedata.ROOT, "tools", "vision.py"), "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def _candidates(lane, pv):
    """Walkable spots every grid_m the laner can reach to ward from the lane,
    plus the game's own spots within that reach: [(col, row, name or None)]."""
    g = _grid()
    h, w = g.shape
    step = max(1, int(round(model("grid_m") / terrain.m_per_px())))
    reach = pv["walk_off_lane_m"] + ward("cast_range_m")
    line = lane_line(lane, pv["own_half_only"])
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


def _plan_lane(lane, preset):
    """Pick the two laners' spots for one lane and work out his ways in."""
    pv = preset_values(preset)
    pl = _places()
    lane_xy = pl[lane]
    camps = lane_camps(lane)
    allc = own_camps()
    paths = {c: _path(allc[c], lane_xy) for c in camps}
    buffs = own_buffs()
    buff_px = np.array([terrain.snap(*xy) for xy in buffs.values()], dtype=float)
    cands = _candidates(lane, pv)
    sight = ward("sight_m")
    n = len(camps)
    # what each candidate sees: metres of each path, and which buffs
    seen = np.zeros((len(cands), n))
    bseen = np.zeros((len(cands), len(buffs)), dtype=bool)
    prepped = [_warnable(paths[c][0], lane_xy) for c in camps]
    for i, (c, r, _) in enumerate(cands):
        for j, (p, step, far) in enumerate(prepped):
            vis = visible((c, r), p, sight)
            seen[i, j] = float((step * (vis & far)).sum())
        bseen[i] = visible((c, r), buff_px, sight)
    # the chance the laner notices him on each path, with a ward up (at the
    # roster's average speed: the laner doesn't know who is coming)
    note = notice(seen, preset, ref_speed_mps())
    bw = pv["buff_weight"]
    spacing_px = ward("spacing_m") / terrain.m_per_px()
    line = lane_line(lane, False)

    def off_lane(i):
        x, y = terrain.to_world(cands[i][0], cands[i][1])
        return min(float(_seg_dist(np.array([x]), np.array([y]), line[k], line[k + 1])[0])
                   for k in range(len(line) - 1))

    picks = []
    miss = np.ones(n)                         # chance each path is still unnoticed
    got_b = np.zeros(len(buffs), dtype=bool)
    for _ in range(2):                        # two laners, one ward each
        best, bkey = None, None
        for i in range(len(cands)):
            if any(math.hypot(cands[i][0] - cands[k][0], cands[i][1] - cands[k][1]) < spacing_px for k in picks):
                continue
            gain = float((miss * note[i]).sum())          # paths newly noticed (expected)
            new_b = (bseen[i] & ~got_b).sum()
            score = (gain + bw * new_b) / max(1, n)
            # ties: the game's own spot, then nearer the lane (safer to place)
            key = (round(score, 9), 1 if cands[i][2] else 0, -round(off_lane(i), 6))
            if bkey is None or key > bkey:
                best, bkey = i, key
        picks.append(best)
        miss *= 1.0 - note[best]
        got_b |= bseen[best]
    wards = []
    for i in picks:
        c, r, name = cands[i]
        x, y = terrain.to_world(c, r)
        gs, gd = _nearest_game_spot(c, r)
        wards.append({"px": [c, r], "xy": [round(x, 2), round(y, 2)], "game_spot": name,
                      "nearest_game_spot": gs, "nearest_game_spot_m": round(gd, 1),
                      "off_lane_m": round(off_lane(i), 1),
                      "paths_seen": [camps[j] for j in range(n) if seen[i, j] > 0],
                      "notice": {camps[j]: round(float(note[i, j]), 3) for j in range(n)},
                      "seen_m": {camps[j]: round(float(seen[i, j]), 1) for j in range(n)},
                      "buffs_seen": [b for b, s in zip(buffs, bseen[i]) if s]})
    # his ways in: the short path, and around each set of wards' sight
    masks = [sight_mask(w_["px"], sight) for w_ in wards]
    lc, lr = terrain.to_px(*lane_xy)
    g = _grid()
    h, w = g.shape
    cc, rr = np.meshgrid(np.arange(w), np.arange(h))
    near_lane = np.hypot(cc - lc, rr - lr) * terrain.m_per_px() <= model("warn_from_m")
    ways = {}
    for c in camps:
        px, m = paths[c]
        ways[c] = [{"avoid": [], "metres": round(m, 2),
                    "seen_m": [round(seen_m(w_["px"], px, lane_xy), 2) for w_ in wards]}]
    for k in range(1, len(wards) + 1):
        for sub in itertools.combinations(range(len(wards)), k):
            block = np.zeros_like(g)
            for s in sub:
                block |= masks[s]
            block &= ~near_lane                  # inside the laner's own sight: no warning anyway
            g2 = g & ~block
            graph = terrain.graph_from(g2)
            for c in camps:
                px, m = _path(allc[c], lane_xy, graph)
                if px is None:
                    ways[c].append({"avoid": list(sub), "metres": None, "seen_m": None})
                    continue
                ways[c].append({"avoid": list(sub), "metres": round(m, 2),
                                "seen_m": [round(seen_m(w_["px"], px, lane_xy), 2) for w_ in wards]})
    return {"lane": lane, "preset": preset, "camps": camps, "wards": wards, "ways": ways,
            "n_candidates": len(cands),
            "buffs": list(buffs)}


def build(force=False):
    """Every lane x preset plan, cached in results/vision_plan.json (keyed by
    data/vision.json, the knobs it reads, the terrain map and this file)."""
    global _PLAN
    key = _key()
    if _PLAN is not None and _PLAN.get("key") == key and not force:
        return _PLAN
    if os.path.exists(CACHE) and not force:
        with open(CACHE, encoding="utf-8") as fh:
            p = json.load(fh)
        if p.get("key") == key:
            _PLAN = p
            return p
    p = {"what": "tools/vision.py plans (enemy ward spots + his ways in); rebuilt when the key changes",
         "key": key, "plans": {}}
    for pr in PRESETS:
        for lane in LANES:
            p["plans"][f"{pr}|{lane}"] = _plan_lane(lane, pr)
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, "w", encoding="utf-8", newline="") as fh:
        json.dump(p, fh, indent=1)
    _PLAN = p
    return p


def plan(lane, preset):
    return build()["plans"][f"{preset}|{lane}"]


# ------------------------------------------------------------------ over time
def up(t, preset):
    """Chance one laner's ward is up at game time t (s)."""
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
    """A gank on `lane` from `camp` at game time t (s): the chance the lane
    sees it coming (wards + Flask; Nissa's pet is added by enemy_pools).
    speed_mps: his walking speed (m/s): how long a ward shows him, and the
    price of a detour (None: the roster's average speed and no detours).
    Returns p (wards + flask), p_wards, p_flask, up, detour_s, avoid (which
    of plan()'s wards he walks around), metres, way_seen_m.
    His walk: of the ways in that add at most detour_max_s, the one the
    lane is least likely to notice (ties: the shorter)."""
    pv = preset_values(preset)
    if pv is None:
        return {"p": 0.0, "p_wards": 0.0, "p_flask": 0.0, "up": 0.0, "detour_s": 0.0, "avoid": [],
                "metres": None, "way_seen_m": None}
    pl = plan(lane, preset)
    u = up(t, preset)
    v = ref_speed_mps() if speed_mps is None else speed_mps
    ways = pl["ways"].get(camp)
    if ways is None:
        # a camp not on this lane's side: the short walk, measured now
        allc = own_camps()
        px, m = _path(allc[camp], _places()[lane])
        ways = [{"avoid": [], "metres": round(m, 2),
                 "seen_m": [round(seen_m(w_["px"], px, _places()[lane]), 2) for w_ in pl["wards"]]}]
    base = ways[0]["metres"]
    best = None
    for wy in ways:
        if wy["metres"] is None:
            continue
        extra_s = 0.0 if speed_mps is None else (wy["metres"] - base) / speed_mps
        if wy is not ways[0] and (speed_mps is None or extra_s > detour_max_s() + 1e-9):
            continue
        pw = _p_wards(wy["seen_m"], u, preset, v)
        key = (round(pw, 12), extra_s)
        if best is None or key < best[0]:
            best = (key, wy, pw, extra_s)
    _, wy, pw, extra_s = best
    pf = float(pv["flask_chance"])
    return {"p": 1.0 - (1.0 - pw) * (1.0 - pf), "p_wards": pw, "p_flask": pf, "up": u,
            "detour_s": extra_s, "avoid": wy["avoid"], "metres": wy["metres"], "way_seen_m": wy["seen_m"]}


def p_knows_camp(camp, t, preset):
    """The chance the enemy laners' wards (both lanes) see him at his camp
    `camp` at game time t: the info they get for a counter-jungle or a
    collapse (step e2b). Returns p and the wards that see it."""
    pv = preset_values(preset)
    if pv is None:
        return {"p": 0.0, "by": []}
    xy = own_camps()[camp]
    cpx = np.array([terrain.snap(*xy)], dtype=float)
    u = up(t, preset)
    q, by = 1.0, []
    for lane in LANES:
        for k, w_ in enumerate(plan(lane, preset)["wards"]):
            if visible(w_["px"], cpx, ward("sight_m"))[0]:
                q *= 1.0 - u
                by.append((lane, k))
    return {"p": 1.0 - q, "by": by}


def minute_for_level(level):
    """Game time (s) of a gank at this level when no time is given: knob
    vision_time_by_level (the junglers' mean first reach of the level)."""
    tb = {int(k): float(v) for k, v in KNOBS["vision_time_by_level"].items()}
    if level in tb:
        return tb[level]
    ks = sorted(tb)
    if level < ks[0]:
        return tb[ks[0]]
    return tb[ks[-1]] + (level - ks[-1]) * KNOBS["vision_time_per_level_after_s"]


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
            print(f"  {lane}: {p['n_candidates']} candidate spots; his camps on this lane: {', '.join(p['camps'])}")
            for k, w_ in enumerate(p["wards"]):
                gs = w_["game_spot"] or f"near {w_['nearest_game_spot']} ({w_['nearest_game_spot_m']} m)"
                nt = ", ".join(f"{c} {v:.0%}" for c, v in w_["notice"].items() if v > 0)
                print(f"    ward {k + 1} at {tuple(w_['xy'])} [{gs}], {w_['off_lane_m']} m off lane; notices "
                      f"{nt or '-'}; sees buffs {', '.join(w_['buffs_seen']) or '-'}")
            for c in p["camps"]:
                ws = p["ways"][c]
                s = "; ".join(f"avoid {wy['avoid'] or '-'}: " + ("no way" if wy["metres"] is None else
                              f"{wy['metres']:.0f} m seen {wy['seen_m']}") for wy in ws)
                print(f"    from {c}: {s}")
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
    print("\n== P(enemy wards see him at his buff), by minute")
    for pr in PRESETS:
        for b in own_buffs():
            print(f"  {pr:10s} {b:16s} " + " ".join(f"{m}:{p_knows_camp(b, m * 60, pr)['p']:.2f}"
                                                   for m in (2, 3, 4, 6, 8)))


if __name__ == "__main__":
    if "--build" in sys.argv:
        build(force=True)
    report()
