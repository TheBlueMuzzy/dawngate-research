"""
Walking distances that go around the walls, not through them.

Source: images/map_dawngate_terrain_lanepushinggames.png, a top-down
terrain map (720 x 720 px). Grey = ground you can walk on, black = walls
and the outside of the map. Its corners line up with the map data's world
box (data/opendawngate_map-data.json "world": about -262.7 to +262.7 m),
checked on the four Spirit Wells (each lands within 2 px of its white dot).

How a distance is found:
  1. Every pixel brighter than WALKABLE_GREY is walkable (one pixel is
     about 0.73 m).
  2. A point that lands on a wall pixel (the fountain sits just outside
     the drawn base) is moved to the nearest walkable pixel.
  3. Shortest path over the pixel grid, moving to any of the 8 neighbours
     (straight step = 1 px, diagonal = 1.414 px), using scipy's Dijkstra.

Results are saved in results/terrain_paths.json, so the slow part runs once
and every worker process just reads the table.

What it can't know: tall grass is not on this map (or in any repo file, or
in the map data file), so the grass share stays a knob (KNOBS
"grass_fraction_of_travel").
"""
import json
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE = os.path.join(ROOT, "images", "map_dawngate_terrain_lanepushinggames.png")
CACHE = os.path.join(ROOT, "results", "terrain_paths.json")
MAPDATA = os.path.join(ROOT, "data", "opendawngate_map-data.json")

WORLD = (-262.717, -262.642, 262.717, 262.642)   # x0, y0, x1, y1 in metres
WALKABLE_GREY = 45                                # walls are 10-40, ground 51+

_grid = None
_graph = None
_table = None


def _load_grid():
    global _grid
    if _grid is None:
        from PIL import Image
        a = np.asarray(Image.open(IMAGE).convert("RGB")).astype(float)
        _grid = a.mean(axis=2) >= WALKABLE_GREY
    return _grid


def size():
    g = _load_grid()
    return g.shape[1], g.shape[0]


def m_per_px():
    w, _ = size()
    return (WORLD[2] - WORLD[0]) / w


def to_px(x, y):
    """World metres -> (column, row). North (y up) is the top of the image."""
    w, h = size()
    col = (x - WORLD[0]) / (WORLD[2] - WORLD[0]) * w
    row = (WORLD[3] - y) / (WORLD[3] - WORLD[1]) * h
    return int(round(col)), int(round(row))


def to_world(col, row):
    w, h = size()
    x = WORLD[0] + col / w * (WORLD[2] - WORLD[0])
    y = WORLD[3] - row / h * (WORLD[3] - WORLD[1])
    return x, y


def snap(x, y):
    """Nearest walkable pixel to a world point."""
    g = _load_grid()
    col, row = to_px(x, y)
    h, w = g.shape
    col, row = min(max(col, 0), w - 1), min(max(row, 0), h - 1)
    if g[row, col]:
        return col, row
    rows, cols = np.nonzero(g)
    k = np.argmin((rows - row) ** 2 + (cols - col) ** 2)
    return int(cols[k]), int(rows[k])


def _build_graph():
    """Sparse graph: one node per walkable pixel, edges to 8 neighbours."""
    global _graph
    if _graph is not None:
        return _graph
    _graph = graph_from(_load_grid())
    return _graph


def graph_from(g):
    """The 8-neighbour graph of any walkable grid (bool array, True =
    walkable). Step e2a uses it with a ward's sight taken out, to find a
    way around it (tools/vision.py)."""
    from scipy.sparse import coo_matrix
    h, w = g.shape
    idx = np.arange(h * w).reshape(h, w)
    rows, cols, wts = [], [], []

    def shifted(arr, dr, dc):
        """arr[r + dr, c + dc] lined up with arr[r, c] (cropped to fit)."""
        r0, r1 = max(0, dr), h + min(0, dr)
        c0, c1 = max(0, dc), w + min(0, dc)
        return arr[r0:r1, c0:c1]

    def base(arr, dr, dc):
        r0, r1 = max(0, -dr), h - max(0, dr)
        c0, c1 = max(0, -dc), w - max(0, dc)
        return arr[r0:r1, c0:c1]

    for dr, dc, cost in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2))):
        a, b = base(g, dr, dc), shifted(g, dr, dc)
        ia, ib = base(idx, dr, dc), shifted(idx, dr, dc)
        both = a & b
        rows.append(ia[both])
        cols.append(ib[both])
        wts.append(np.full(both.sum(), cost))
    r = np.concatenate(rows)
    c = np.concatenate(cols)
    wt = np.concatenate(wts)
    return coo_matrix((np.concatenate([wt, wt]), (np.concatenate([r, c]), np.concatenate([c, r]))),
                      shape=(h * w, h * w)).tocsr()


def _field(col, row):
    """Distance in pixels from one pixel to every pixel (inf = unreachable)."""
    from scipy.sparse.csgraph import dijkstra
    w, h = size()
    return dijkstra(_build_graph(), indices=row * w + col, return_predecessors=True)


def path_px(a, b):
    """The shortest walkable path from world point a to b, as pixels."""
    sa, sb = snap(*a), snap(*b)
    w, _ = size()
    dist, pred = _field(*sa)
    node = sb[1] * w + sb[0]
    out = []
    while node >= 0:
        out.append((node % w, node // w))
        if node == sa[1] * w + sa[0]:
            break
        node = pred[node]
    return out[::-1], dist[sb[1] * w + sb[0]] * m_per_px()


# ------------------------------------------------------------- the table
def named_points():
    """Every place the sim walks between: fountain, all camps, lane middles."""
    with open(MAPDATA, encoding="utf-8") as f:
        md = json.load(f)
    pts = {}
    for p in md["places"]:
        if p["kind"] in ("camp", "fountain", "lane"):
            pts[p["id"]] = (p["x"], p["y"])
    return pts


def build_table(force=False):
    """Terrain distance (metres) between every pair of named points, plus
    the straight-line distance for comparison. Saved to results/."""
    global _table
    if os.path.exists(CACHE) and not force:
        with open(CACHE, encoding="utf-8") as f:
            _table = json.load(f)
        return _table
    pts = named_points()
    names = sorted(pts)
    w, _ = size()
    snapped = {n: snap(*pts[n]) for n in names}
    from scipy.sparse.csgraph import dijkstra
    src = [snapped[n][1] * w + snapped[n][0] for n in names]
    D = dijkstra(_build_graph(), indices=src) * m_per_px()
    table = {"what": "terrain walking distance in metres (around walls), from "
                     "images/map_dawngate_terrain_lanepushinggames.png; straight = straight line",
             "points": {n: pts[n] for n in names},
             "terrain": {}, "straight": {}}
    for i, a in enumerate(names):
        table["terrain"][a] = {}
        table["straight"][a] = {}
        for b in names:
            tb = snapped[b][1] * w + snapped[b][0]
            table["terrain"][a][b] = round(float(D[i, tb]), 2)
            table["straight"][a][b] = round(math.dist(pts[a], pts[b]), 2)
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, "w", encoding="utf-8", newline="") as f:
        json.dump(table, f, indent=1)
    _table = table
    return table


def table():
    global _table
    if _table is None:
        build_table()
    return _table


def walk_m(a_name, b_name):
    """Terrain distance between two named points."""
    return table()["terrain"][a_name][b_name]


def lane_middles():
    return [n for n in table()["points"] if n.startswith("lane-")]


if __name__ == "__main__":
    t = build_table(force=True)
    for a in ("fountain-mortal", "buff-fish-s", "ugger-wnw", "fungus-w"):
        for b in ("lane-top", "lane-bottom", "fish-s"):
            print(f"{a:16} -> {b:12} terrain {t['terrain'][a][b]:6.1f} m, straight {t['straight'][a][b]:6.1f} m")
