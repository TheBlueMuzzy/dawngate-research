"""Freia's last full-build slot (Muzzy 2026-12-21): "I think Betrayal isn't
right. I think we should swap it for ruin or something else with haste,
power, and/or health".

Keeps the core (Voracity, Ambition, Creation) + Justice + Finesse and tries
every legendary with Haste, Power or Health in the last slot, judged the same
way as tools/freia_item_test.py (level 16, 25:00: clear + gank chase +
level-16 duel, even and tank enemy, 3 time steps), on today's knobs
(Rage fill 1/s, max order Q>W>E).

    python tools/freia_last_slot.py   -> results/freia_last_slot.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402
from freia_item_test import ITEMS, TRADITIONAL, haste  # noqa: E402

BASE = ["Voracity", "Ambition", "Creation", "Justice", "Finesse"]
WANTED = ("Haste", "Power", "Health")
# Muzzy's pick (2026-12-21): "replace it with Zeal. I like the hp + haste and reduced cooldown
# approach." The sim scores Zeal lowest here (.587 vs Betrayal .693): his game-feel call.
# guide_data.py and freia_defence.py read the full build from "pick".
# Zeal builds from Clarity (first back), so it's finished first after the core (Muzzy: "you have me
# purchase clarity in first back, but then don't build out of it. so this will help").
# Then his game (2026-12-21): Rebirth instead of Finesse "worked out well"; the sim agrees
# (.670 vs .640, tools/freia_his_game.py).
# Then (Muzzy): "judgement 4, zeal 5 i think is smarter and less greedy" -- he meant JUSTICE
# ("i did mean justice"): Justice bought before Zeal. (Judgement scored .697 vs Justice .670.)
PICK = BASE[:3] + ["Justice", "Zeal", "Rebirth"]


def main():
    R = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))
    pick = R["pick"]
    setup = dict(ib.tl.bases()["basko"], shaper="freia", order=pick["order"], route=pick["route"],
                 page={"Power": 10.3}, passive=("duelist",), max_order="QWE")   # = guide_data MAX_ORDER
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], TRADITIONAL))
    legendary = [n for n, i in ITEMS.items() if "Legendary" in i.get("internal_name", "")]
    cands = [n for n in legendary if n not in BASE and any(k in ITEMS[n]["stats"] for k in WANTED)]
    builds = [BASE + [c] for c in cands]
    rows = judge.score(builds)
    out = [{"last": b[-1], "stats": ITEMS[b[-1]]["stats"], "haste": haste(b), "score": r["score"],
            "phase": r["phase_score"], "duel16": r["duel"]} for b, r in zip(builds, rows)]
    out.sort(key=lambda x: -x["score"])
    for x in out:
        print(f"{x['score']:+.3f} (duel16 {x['duel16']:+.3f}) Haste {x['haste']:3d}  {x['last']:14s} {x['stats']}", flush=True)
    json.dump({"note": __doc__.strip(), "base": BASE, "pick": PICK, "rows": out},
              open(os.path.join(ib.RESULTS, "freia_last_slot.json"), "w", encoding="utf-8", newline=""), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
