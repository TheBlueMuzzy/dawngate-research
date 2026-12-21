"""Petrus: one build identity, with buy ORDER that matters (Muzzy, 2026-12-21).

Muzzy: the Sim's pick (Decay > Judgement > Prosperity > Glory > Strife >
Justice, core Decay > Potency > Prosperity) "feels like it's confused about
what it wants to be". Petrus is either a full tank with incidental / %
damage (Decay, Glory) or a nuke (Potency). He wants the tank one: Decay early
so it stacks, Glory next to farm fast, Strife and Prosperity early because
they charge up, Justice for cooldowns (he runs out of abilities and just
auto-attacks), a good MR item. Judgement only shines with a teammate.

What was missing in the sim: Prosperity counted as fully stacked from 10:00
whatever the buy time, and Strife's stacks counted every kill of the game.
Now (setup keys, old behaviour without them):
  bought_at["Prosperity"]  Endless Bounty = 1 stack a minute since then (max 10)
  soul_kills0              kills when Might was bought (Soul Collector, max 30)
  soul_master_kills0       kills when Strife was bought (Soul Master)
Buy times come from a vim curve: the second loop (first back, 10:00) for
Petrus with Life + Might, then a straight line to the full 6 items at 25:00
(the full phase's own assumption). Kills: second loop up to 10:00, then the
knobs' phase anchors (11:00 90, 15:00 150, 25:00 250) -- kept monotonic.

Judges (same as item_builds): core = first 3 at 11:00 + level-11 duel,
full = all 6 at 25:00 + level-16 duel. Score = (core + full) / 2.

    python tools/petrus_identity.py   -> results/petrus_identity.json + .log
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import item_builds as ib  # noqa: E402
import items as itm  # noqa: E402
import parallel  # noqa: E402
import second_loop as sl  # noqa: E402
from knobs import KNOBS  # noqa: E402

FIRST_BACK = ["Life", "Might"]
TANK = {
    "T1 Decay > Glory > Strife > Prosperity": ["Decay", "Glory", "Strife", "Prosperity", "Justice", "Faith"],
    "T2 Decay > Glory > Prosperity > Strife": ["Decay", "Glory", "Prosperity", "Strife", "Justice", "Faith"],
    "T3 Strife > Decay > Glory > Prosperity": ["Strife", "Decay", "Glory", "Prosperity", "Justice", "Faith"],
    "T4 Decay > Strife > Glory > Prosperity": ["Decay", "Strife", "Glory", "Prosperity", "Justice", "Faith"],
    "T5 Prosperity > Decay > Glory > Strife": ["Prosperity", "Decay", "Glory", "Strife", "Justice", "Faith"],
    "T6 Decay > Glory > Justice (cooldowns sooner)": ["Decay", "Glory", "Justice", "Strife", "Prosperity", "Faith"],
    "T7 Decay > Prosperity > Glory > Strife": ["Decay", "Prosperity", "Glory", "Strife", "Justice", "Faith"],
}
YARDSTICK = {
    "Site today (Sim's pick)": ["Decay", "Judgement", "Prosperity", "Glory", "Strife", "Justice"],
}
MR = ["Faith", "Stability"]          # Stability = MR + 20 Haste (cooldowns)


def curves(setup):
    """(vim spent curve, kill curve) as lists of (t, value) from the second loop."""
    r = sl.run(dict(setup), None, buys=FIRST_BACK, end_s=600)
    fb = next(x for x in r["log"] if x["what"] == "recall + shop")
    return r, fb


def interp(pts, x):
    xs, ys = zip(*pts)
    return float(np.interp(x, xs, ys))


def inv_interp(pts, y):
    xs, ys = zip(*pts)
    return float(np.interp(y, ys, xs))


def buy_setup(base, build, vim_pts, kill_pts, fb_t):
    """Setup keys for a build bought in this order."""
    bought, cum = {}, 0.0
    for n in build:
        cum += itm.full_cost(n)
        bought[n] = inv_interp(vim_pts, cum)
    s = dict(base, bought_at=bought, soul_kills0=interp(kill_pts, fb_t))
    if "Strife" in bought:
        s["soul_master_kills0"] = interp(kill_pts, bought["Strife"])
    return s, bought


def main():
    setup = dict(ib.setups()["petrus"])
    _, builds = ib.tl.suggested()
    sugg = builds["petrus"]
    r, fb = curves(setup)
    fb_t = fb["t"]
    v10 = r["vim_total"]
    k10 = r["kills"]
    builds_all = dict(TANK, **YARDSTICK)
    # MR swap on the tank builds: Stability in Faith's place
    for name, b in TANK.items():
        builds_all[name.split()[0] + "s " + " ".join(name.split()[1:]) + " (Stability)"] = b[:-1] + ["Stability"]
    full_cost = max(sum(itm.full_cost(n) for n in b) for b in builds_all.values())
    vim_pts = [(0, 0), (fb_t, 900 + 380), (600, v10 - KNOBS["starting_vim"]), (1500, full_cost)]
    kill_pts = [(0, 0), (600, k10), (max(660, 601), max(90, k10)), (900, max(150, k10 + 1)), (1500, 250)]
    lines = [f"first back at {fb_t // 60}:{fb_t % 60:02d}, vim by 10:00 {v10:.0f}, kills by 10:00 {k10}",
             f"vim curve {vim_pts}", f"kill curve {kill_pts}"]
    print(*lines, sep="\n")
    out = {"note": __doc__.strip(), "first_back": FIRST_BACK, "vim_curve": vim_pts, "kill_curve": kill_pts, "builds": {}}

    core_j = ib.PhaseJudge(setup, "core", ib.make_checks(setup, KNOBS["duel_checks"][1], sugg["core"]))
    full_j = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], sugg["full"]))
    names = list(builds_all)
    # PhaseJudge.score builds setups from its own self.setup: score per build with its buy setup
    rows = {}
    for name in names:
        b = builds_all[name]
        s, bought = buy_setup(setup, b, vim_pts, kill_pts, fb_t)
        core_j.setup = s
        full_j.setup = s
        c = core_j.score([b[:3]])[0]
        f = full_j.score([b])[0]
        pros = bought.get("Prosperity")
        rows[name] = {"items": b, "bought_at_min": {k: round(v / 60, 1) for k, v in bought.items()},
                      "prosperity_stacks_25": None if pros is None else max(0, min(10, int((1500 - pros) // 60))),
                      "core": c, "full": f, "score": round((c["score"] + f["score"]) / 2, 4)}
        line = (f"{name:58s} {rows[name]['score']:+.3f}  core {c['score']:+.3f} (duel11 {c['duel']:+.3f}, "
                f"clear {c['clear_s']:.0f} s)  full {f['score']:+.3f} (duel16 {f['duel']:+.3f}, clear {f['clear_s']:.0f} s, "
                f"HP left {f['hp_left']:.0f})  buys(min) {rows[name]['bought_at_min']}")
        print(line)
        lines.append(line)
    out["builds"] = rows
    best = max(rows, key=lambda n: rows[n]["score"])
    out["best"] = best
    lines.append(f"BEST {best} {rows[best]['score']:+.3f}")
    print(lines[-1])
    json.dump(out, open(os.path.join(ib.RESULTS, "petrus_identity.json"), "w", encoding="utf-8"), indent=1, default=str)
    open(os.path.join(ib.RESULTS, "petrus_identity.log"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
