"""Muzzy's game with Freia (2026-12-21): "i didn't get finesse this game, and
instead went for rebirth, and it worked out well. I also went zeal 3rd item
and it was better than creation that early."

Checks both against the sim:
  core (3 items, judged like item_builds' core triple): Creation vs Zeal 3rd
  full (6 items, judged like freia_last_slot): Finesse vs Rebirth, with Zeal
  bought 3rd and Creation moved to the full build.

    python tools/freia_his_game.py   -> results/freia_his_game.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402
from freia_item_test import TRADITIONAL  # noqa: E402

CORES = {
    "site now (Creation 3rd)": ["Voracity", "Ambition", "Creation"],
    "his game (Zeal 3rd)": ["Voracity", "Ambition", "Zeal"],
}
FULLS = {
    "site now": ["Voracity", "Ambition", "Creation", "Zeal", "Justice", "Finesse"],
    "Rebirth for Finesse": ["Voracity", "Ambition", "Creation", "Zeal", "Justice", "Rebirth"],
    "Rebirth for Justice": ["Voracity", "Ambition", "Creation", "Zeal", "Finesse", "Rebirth"],
    # Muzzy (2026-12-21): "judgement 4, zeal 5 i think is smarter and less greedy"
    "Judgement for Justice": ["Voracity", "Ambition", "Creation", "Judgement", "Zeal", "Rebirth"],
}


def main():
    R = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))["pick"]
    setup = dict(ib.tl.bases()["basko"], shaper="freia", order=R["order"], route=R["route"],
                 page={"Power": 10.3}, passive=("duelist",), max_order="QWE")   # = guide_data MAX_ORDER
    out = {"note": __doc__.strip(), "core": {}, "full": {}}
    core = ib.PhaseJudge(setup, "core", ib.make_checks(setup, KNOBS["duel_checks"][1], TRADITIONAL[:3]))
    for (name, b), r in zip(CORES.items(), core.score(list(CORES.values()))):
        out["core"][name] = {"items": b, "score": r["score"], "duel": r["duel"], "phase": r["phase_score"]}
        print(f"core {name:26s} {r['score']:+.3f} (duel {r['duel']:+.3f}, clear/gank {r['phase_score']:.3f})", flush=True)
    full = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], TRADITIONAL))
    for (name, b), r in zip(FULLS.items(), full.score(list(FULLS.values()))):
        out["full"][name] = {"items": b, "score": r["score"], "duel": r["duel"], "phase": r["phase_score"]}
        print(f"full {name:26s} {r['score']:+.3f} (duel {r['duel']:+.3f}, clear/gank {r['phase_score']:.3f})", flush=True)
    json.dump(out, open(os.path.join(ib.RESULTS, "freia_his_game.json"), "w", encoding="utf-8", newline=""), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
