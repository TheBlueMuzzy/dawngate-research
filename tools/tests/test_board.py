"""
Board tests. Run from the repo folder:  python -m pytest tools/tests -q

(a) Muzzy's in-game board (images/loadout/muzzy/triangles_in_situ.png,
    redrawn in images/loadout/check_triangles_rebuilt.png) rebuilds exactly
    from the stone data, is legal and has no overlaps:
      top half  - three little triangles across the top (red, blue, green
                  sockets; the middle one points up), a 2-socket big
                  triangle on the left (green), a 1-socket big triangle on
                  the right (Fervor, red), and the empty upside-down
                  triangle between them
      bottom-left 2 x 2 - two big triangles split on the "\\" diagonal
                  (upper-right one red, lower-left one blue)
      bottom-right 2 x 2 - empty
(b) Every shape's area = the quarters it covers / 4, in every turn and spot.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import board  # noqa: E402
import gamedata  # noqa: E402

SF = gamedata.stones_final()
SHAPES = SF["shapes"]
STONES = {s["id"]: s for s in SF["stones"]}


def variant(stone_id, colour):
    st = STONES[stone_id]
    for i, v in enumerate(st["variants"]):
        if v["socket_colour"] in (colour, "fixed", None):
            return i, v
    raise KeyError(colour)


def put(stone_id, colour, rotation, dx, dy):
    """Place a stone the way the game stores it: a turn and a spot."""
    st = STONES[stone_id]
    vi, var = variant(stone_id, colour)
    outline = SHAPES[st["shape"]]["outline"]
    socks = [(s["x"], s["y"]) for s in var["sockets"]]
    res = board.place(outline, socks, rotation, dx, dy)
    assert res is not None, f"{stone_id} pokes off the board"
    b_out, b_sock = res
    return board.Placement(
        key=f"{stone_id}:{colour}", stone_id=stone_id, variant=vi, rotation=rotation,
        offset=(dx, dy), outline=b_out,
        sockets=[(x, y, s["colour"]) for (x, y), s in zip(b_sock, var["sockets"])],
        mask=board.cover_mask(b_out), stats=dict(var["stats"]))


def muzzy_board():
    return [
        put("health_triangle", "red", 0, 0, 0),     # top-left little triangle
        put("health_triangle", "blue", 2, 1, 0),    # middle one, pointing up
        put("health_triangle", "green", 0, 2, 0),   # top-right little triangle
        put("power_triangle", "green", 1, 0, 0),    # big, left, 2 green sockets
        put("fervor", "red", 0, 2, 0),              # big, right, 1 red socket
        put("stamina", "red", 3, 0, 2),             # bottom-left, upper-right half
        put("stamina", "blue", 1, 0, 2),            # bottom-left, lower-left half
    ]


def same_polygon(a, b):
    return set(map(tuple, a)) == set(map(tuple, b))


def test_muzzy_board_rebuilds_exactly():
    pieces = muzzy_board()
    # each piece lands where the screenshot shows it
    expected_outlines = [
        [(0, 0), (2, 0), (1, 1)],
        [(1, 1), (2, 0), (3, 1)],
        [(2, 0), (4, 0), (3, 1)],
        [(0, 0), (2, 2), (0, 2)],
        [(4, 0), (4, 2), (2, 2)],
        [(0, 2), (2, 2), (2, 4)],
        [(0, 2), (2, 4), (0, 4)],
    ]
    for p, want in zip(pieces, expected_outlines):
        assert same_polygon(p.outline, want), (p.key, p.outline, want)
    # socket colours match the screenshot (left to right, top to bottom)
    colours = [[c for (_, _, c) in p.sockets] for p in pieces]
    assert colours == [["red"], ["blue"], ["green"], ["green", "green"], ["red"],
                       ["red", "red"], ["blue", "blue"]]


def test_muzzy_board_is_legal_no_overlap():
    pieces = muzzy_board()
    owned = {sid: s["owned_in_screenshot"] for sid, s in STONES.items()}
    assert board.page_is_legal(pieces, owned)
    used = 0
    for p in pieces:
        assert used & p.mask == 0, f"{p.key} overlaps"
        used |= p.mask
    # covered = everything except the middle hole and the bottom-right 2 x 2
    hole = board.cover_mask([(1, 1), (3, 1), (2, 2)])
    bottom_right = board.cover_mask([(2, 2), (4, 2), (4, 4), (2, 4)])
    full = (1 << 64) - 1
    assert used == full & ~hole & ~bottom_right
    assert board.mask_count(used) == 64 - 4 - 16


def test_overlap_is_caught():
    a = put("power_triangle", "green", 1, 0, 0)
    b = put("power_square", "green", 0, 0, 1)    # cell (0,1) is inside a
    assert not board.page_is_legal([a, b])


def test_off_board_is_refused():
    st = STONES["vigor"]
    assert board.place(SHAPES[st["shape"]]["outline"], [], 0, 3, 0) is None


def test_every_shape_area_equals_quarters():
    for name, sh in SHAPES.items():
        area = board.polygon_area(sh["outline"])
        assert abs(area - sh["area"]) < 1e-9, name
        for rot, off, b_out, socks, mask in board.all_placements_of(sh["outline"], []):
            assert board.mask_count(mask) / 4 == area, (name, rot, off)


def test_every_passive_area_equals_quarters():
    for pid, ps in gamedata.passive_stones().items():
        outline = ps["shape"]["outline"]
        area = board.polygon_area(outline)
        assert abs(area - ps["shape"]["area_cells"]) < 1e-9, pid
        for rot, off, b_out, socks, mask in board.all_placements_of(outline, []):
            assert board.mask_count(mask) / 4 == area, (pid, rot, off)


def test_turning_never_flips():
    # wedge A turned any way never covers the same quarters as wedge B
    a = {m for *_, m in board.all_placements_of(SHAPES["wedge_a"]["outline"], [])}
    b = {m for *_, m in board.all_placements_of(SHAPES["wedge_b"]["outline"], [])}
    assert not (a & b)
