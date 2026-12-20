"""
The 4 x 4 loadout board and where stones can go.

How the board is cut up
  * 16 cells, row by row (cell = row * 4 + column).
  * Each cell is cut by both diagonals into 4 little triangles ("quarters"):
    top, right, bottom, left. 16 x 4 = 64 quarters.
  * Quarter number = cell * 4 + side, side 0=top 1=right 2=bottom 3=left.

Which quarters a stone covers
  * Every stone edge runs along a cell side or a cell diagonal, and every
    corner sits on a whole grid point. So a quarter is either fully inside a
    stone or fully outside it.
  * We test the centre point (centroid) of each quarter against the stone's
    outline. The centroid never lies on an edge, so the test is exact.

Turning
  * Stones turn in quarter turns clockwise, never flip. With y pointing
    down, one clockwise quarter turn sends a point (x, y) to (-y, x).
"""
from dataclasses import dataclass, field

SIZE = 4
SIDES = ("top", "right", "bottom", "left")


def quarter_centroid(cell_x, cell_y, side):
    """Centre point of one quarter triangle, in cell units."""
    cx, cy = cell_x + 0.5, cell_y + 0.5
    if side == 0:   # top: corners (x,y) (x+1,y) centre
        return (cx, cell_y + 1 / 6)
    if side == 1:   # right
        return (cell_x + 5 / 6, cy)
    if side == 2:   # bottom
        return (cx, cell_y + 5 / 6)
    return (cell_x + 1 / 6, cy)  # left


def quarter_index(cell_x, cell_y, side):
    return (cell_y * SIZE + cell_x) * 4 + side


ALL_QUARTERS = [(x, y, s) for y in range(SIZE) for x in range(SIZE) for s in range(4)]


def point_in_polygon(px, py, poly):
    """Classic ray-casting test (count edge crossings to the right)."""
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            x_cross = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if x_cross > px:
                inside = not inside
    return inside


def polygon_area(poly):
    """Shoelace formula, in cells."""
    a = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def rotate_points(points, turns):
    """Turn points clockwise by `turns` quarter turns: (x, y) -> (-y, x)."""
    pts = [tuple(p) for p in points]
    for _ in range(turns % 4):
        pts = [(-y, x) for (x, y) in pts]
    return pts


def normalise(outline, sockets):
    """Shift so the outline's bounding box starts at (0, 0)."""
    minx = min(p[0] for p in outline)
    miny = min(p[1] for p in outline)
    out = [(x - minx, y - miny) for (x, y) in outline]
    socks = [(x - minx, y - miny) for (x, y) in sockets]
    return out, socks


def cover_mask(outline):
    """Bit mask (64 bits) of the quarters whose centroid is inside `outline`.
    `outline` is already in board coordinates."""
    mask = 0
    for (x, y, s) in ALL_QUARTERS:
        px, py = quarter_centroid(x, y, s)
        if point_in_polygon(px, py, outline):
            mask |= 1 << quarter_index(x, y, s)
    return mask


def inside_board(outline):
    return all(0 <= x <= SIZE and 0 <= y <= SIZE for (x, y) in outline)


@dataclass
class Placement:
    """One stone variant, turned and moved to one spot on the board."""
    key: str              # stone id + variant label, e.g. "power_square:red"
    stone_id: str
    variant: int          # index into the stone's variants list
    rotation: int         # quarter turns clockwise, 0-3
    offset: tuple         # (column, row) of the turned shape's top-left box corner
    outline: list         # polygon corners on the board
    sockets: list         # list of (x, y, colour) on the board
    mask: int             # quarters covered
    stats: dict = field(default_factory=dict)
    passive: str = None   # passive stone id, or None for a stat stone


def place(outline, sockets, rotation, dx, dy):
    """Turn a shape and move it. Returns (outline, socket points) on the board,
    or None if it pokes off the board."""
    pts = [tuple(p) for p in outline]
    sp = [(s[0], s[1]) for s in sockets]
    r_out = rotate_points(pts, rotation)
    r_sock = rotate_points(sp, rotation)
    # shift by the same amount so sockets stay with the outline
    minx = min(p[0] for p in r_out)
    miny = min(p[1] for p in r_out)
    b_out = [(x - minx + dx, y - miny + dy) for (x, y) in r_out]
    b_sock = [(x - minx + dx, y - miny + dy) for (x, y) in r_sock]
    if not inside_board(b_out):
        return None
    return b_out, b_sock


def all_placements_of(outline, sockets_with_colour):
    """Every legal (rotation, offset) of one shape. Positions that cover the
    exact same quarters are kept once (e.g. a square turned 90 degrees)."""
    seen = set()
    out = []
    sock_xy = [(s["x"], s["y"]) for s in sockets_with_colour]
    colours = [s["colour"] for s in sockets_with_colour]
    for rot in range(4):
        r_out = rotate_points(outline, rot)
        w = max(p[0] for p in r_out) - min(p[0] for p in r_out)
        h = max(p[1] for p in r_out) - min(p[1] for p in r_out)
        for dy in range(0, SIZE - int(h) + 1):
            for dx in range(0, SIZE - int(w) + 1):
                res = place(outline, sock_xy, rot, dx, dy)
                if res is None:
                    continue
                b_out, b_sock = res
                mask = cover_mask(b_out)
                if mask == 0 or mask in seen:
                    continue
                seen.add(mask)
                socks = [(x, y, c) for (x, y), c in zip(b_sock, colours)]
                out.append((rot, (dx, dy), b_out, socks, mask))
    return out


def build_placements(stones_json, passives_json):
    """Every placement of every stat-stone variant and every passive stone."""
    shapes = stones_json["shapes"]
    result = []
    for st in stones_json["stones"]:
        outline = shapes[st["shape"]]["outline"]
        for vi, var in enumerate(st["variants"]):
            label = var["socket_colour"]
            if label in (None, "fixed"):
                label = "fixed"
            for rot, off, b_out, socks, mask in all_placements_of(outline, var["sockets"]):
                result.append(Placement(
                    key=f"{st['id']}:{label}", stone_id=st["id"], variant=vi,
                    rotation=rot, offset=off, outline=b_out, sockets=socks,
                    mask=mask, stats=dict(var["stats"])))
    for pid, ps in passives_json.items():
        shp = ps["shape"]
        for rot, off, b_out, socks, mask in all_placements_of(shp["outline"], shp["sockets"]):
            result.append(Placement(
                key=f"{pid}:passive", stone_id=pid, variant=0, rotation=rot,
                offset=off, outline=b_out, sockets=socks, mask=mask,
                stats={}, passive=pid))
    return result


def page_is_legal(placements, owned=None):
    """True if every stone is on the board and no two overlap, and (if given)
    no stone is used more times than owned. A page may hold several passive
    stones as long as they fit, but each passive only once (each is owned
    once; Muzzy checked in the game, 2026-12-19)."""
    used = 0
    counts = {}
    for p in placements:
        if not inside_board(p.outline):
            return False
        if used & p.mask:
            return False
        used |= p.mask
        counts[p.stone_id] = counts.get(p.stone_id, 0) + 1
    if any(counts[p.stone_id] > 1 for p in placements if p.passive):
        return False
    if owned:
        for sid, n in counts.items():
            if sid in owned and n > owned[sid]:
                return False
    return True


def mask_count(mask):
    return bin(mask).count("1")
