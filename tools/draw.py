"""
Draws a loadout page on the 4 x 4 grid, in the style of
images/loadout/check_all_stones_every_colour.png: dark board, lavender
stones, coloured socket dots.

Each socket is drawn as a ring in the SOCKET's colour (a red/green/blue
ring for an "any" socket) with the SPARK placed in it as the dot inside.
A small label on the dot names the spark. The list on the right gives
every stone, its colour version, turn and spot, and the page totals.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Wedge  # noqa: E402

BG = "#1b1b1b"
GRID = "#3a3a3a"
STONE = "#7b7bc0"
STONE_EDGE = "#c8c8f0"
PASSIVE = "#9a86c8"
COL = {"red": "#d62728", "green": "#2ecc40", "blue": "#2f6fe0"}

SPARK_SHORT = {
    "Power": "P", "Power_pct": "P%", "Penetration": "Pen", "Mastery": "M",
    "Health": "HP", "Health_pct": "HP%", "HealthRegen_per5": "Rg", "Armor": "Ar",
    "Armor_pct": "Ar%", "MagicResist": "MR", "MagicResist_pct": "MR%",
    "Haste": "H", "Haste_pct": "H%", "CDR_pct": "CDR", "Vim_per5": "Vim",
}


def label_spot(p):
    """Centre of the covered quarter that is farthest from the sockets."""
    import board
    best, best_d = None, -1
    for (x, y, s) in board.ALL_QUARTERS:
        if not (p.mask >> board.quarter_index(x, y, s)) & 1:
            continue
        cx, cy = board.quarter_centroid(x, y, s)
        d = min(((cx - sx) ** 2 + (cy - sy) ** 2 for sx, sy, _ in p.sockets), default=9)
        if d > best_d:
            best, best_d = (cx, cy), d
    return best


def draw_page(page, title, path, lines=None):
    fig = plt.figure(figsize=(12.5, 6.4), facecolor=BG)
    ax = fig.add_axes([0.02, 0.06, 0.45, 0.86])
    ax.set_facecolor(BG)
    ax.set_xlim(-0.05, 4.05)
    ax.set_ylim(4.05, -0.05)
    ax.set_aspect("equal")
    ax.axis("off")
    # cells and the faint diagonals of the empty board (drawn underneath)
    for i in range(5):
        ax.plot([0, 4], [i, i], color=GRID, lw=1, zorder=0)
        ax.plot([i, i], [0, 4], color=GRID, lw=1, zorder=0)
    for y in range(4):
        for x in range(4):
            if (x + y) % 2 == 0:
                ax.plot([x, x + 1], [y, y + 1], color="#2a2a2a", lw=0.6, zorder=0)
            else:
                ax.plot([x + 1, x], [y, y + 1], color="#2a2a2a", lw=0.6, zorder=0)
    for n, (p, sparks) in enumerate(zip(page["placements"], page["sparks"]), start=1):
        ax.add_patch(Polygon(p.outline, closed=True, facecolor=PASSIVE if p.passive else STONE,
                             edgecolor=STONE_EDGE, lw=1.8, zorder=2))
        for (sx, sy, sc), spk in zip(p.sockets, sparks):
            if sc == "any":
                for k, c in enumerate(("red", "green", "blue")):
                    ax.add_patch(Wedge((sx, sy), 0.17, 90 + 120 * k, 210 + 120 * k,
                                       facecolor=COL[c], edgecolor="none", zorder=3))
            else:
                ax.add_patch(Circle((sx, sy), 0.17, facecolor=COL[sc], edgecolor="none", zorder=3))
            ax.add_patch(Circle((sx, sy), 0.095, facecolor=COL[spk["colour"]],
                                edgecolor="white", lw=0.9, zorder=4))
            ax.text(sx, sy + 0.005, SPARK_SHORT.get(spk["stat"], "?"), color="white",
                    fontsize=5.6, ha="center", va="center", fontweight="bold", zorder=5)
        # stone number: on the covered spot farthest from every socket
        nx, ny = label_spot(p)
        ax.text(nx, ny, str(n), color="#15153a", fontsize=10, ha="center", va="center",
                fontweight="bold", zorder=5)
    fig.text(0.02, 0.95, title, color="white", fontsize=13, fontweight="bold")
    # right-hand list
    tx = fig.add_axes([0.49, 0.02, 0.5, 0.9])
    tx.axis("off")
    txt = "\n".join(lines or [])
    tx.text(0, 1, txt, color="#e8e8e8", fontsize=8.4, va="top", ha="left", family="monospace")
    fig.savefig(path, dpi=130, facecolor=BG)
    plt.close(fig)
