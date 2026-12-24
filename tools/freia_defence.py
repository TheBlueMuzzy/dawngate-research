"""Freia's defence row (Muzzy, 2026-12-21): "assassins like freia ... would
only get them if they are needed. good defensive items for this high haste
freia build are like: rebirth (though it's not def, really), momentum
(against high CC teams) or Stability, equilibrium, betrayal. she already
uses Ambition for a small bit of armor."

For each defensive item: which of the 3 non-core items to sell for it (the
swap that keeps the best score), judged like the full build (level 16,
25:00: clear + gank + level-16 duel vs an enemy that hits half physical,
half magic; even and tank enemy). Betrayal is already in the full build.

NOT in the sim: anti-CC (Tenacity on Momentum and Stability, Momentum's
Unshakable shield, Stability's Swift Recovery): the sim's enemies never
stun. So for a high-CC team these two are worth more than their score here.

    python tools/freia_defence.py   -> results/freia_defence.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freia_item_test as t  # noqa: E402
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

DEFENCE = {
    "Equilibrium": "heavy physical damage (basic-attack carries): Armor 80, and its hits cut the enemy's attack speed 30%",
    "Stability": "heavy magic damage or lots of stuns: Health, Magic Resist, shorter disables",
    "Momentum": "lots of stuns and roots (high-CC teams): blocks one disable every 30 s, shorter disables",
    "Rebirth": "you keep getting burst down: heals 30% of max Health when you drop low (120 s)",
    # back in the full build since 2026-12-24 (5th slot), so it gets no swap row then
    "Betrayal": "heavy magic damage and you want to keep your damage: Magic Resist + Power, and it steals the enemy's Magic Resist",
}
ALREADY = {}


def main():
    R = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))["pick"]
    # The guide's full build (2026-12-24 update, Muzzy's yes: slots 5-6 Betrayal / Resonance) = the item
    # test's best on the engine Haste formula (results/freia_item_test.json rows[0]; results/ENGINE_RERUN.md).
    # Was freia_last_slot.json "pick" (Zeal / Rebirth).
    full = json.load(open(os.path.join(ib.RESULTS, "freia_item_test.json"), encoding="utf-8"))["rows"][0]["items"]
    core, rest = full[:3], full[3:]
    setup = dict(ib.tl.bases()["basko"], shaper="freia", order=R["order"], route=R["route"],
                 page={"Power": 10.3}, passive=("duelist",), max_order="QWE")   # = guide_data MAX_ORDER
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], t.TRADITIONAL))
    # an item already in the full build (Rebirth since 2026-12-21) has no swap row
    swap = {d: w for d, w in DEFENCE.items() if d not in full}
    ALREADY.update({d: "already in the full build" for d in DEFENCE if d in full})
    builds = [full] + [core + [d if x == out else x for x in rest] for d in swap for out in rest]
    rows = judge.score(builds)
    base = rows[0]
    res = {"full": full, "full_score": base["score"], "items": {}}
    print(f"full build {' > '.join(full)}: {base['score']:+.3f} (duel16 {base['duel']:+.3f})")
    k = 1
    for d, when in swap.items():
        swaps = []
        for out in rest:
            r = rows[k]
            k += 1
            swaps.append({"sell": out, "score": r["score"], "duel16": r["duel"], "cost": r["score"] - base["score"]})
        best = max(swaps, key=lambda s: s["score"])
        res["items"][d] = {"when": when, "sell": best["sell"], "cost": round(best["cost"], 4), "swaps": swaps}
        print(f"  {d:12s} sell {best['sell']:9s} score {best['score']:+.3f} (cost {best['cost']:+.3f}, "
              f"duel16 {best['duel16']:+.3f})  [{', '.join(f'{s['sell']} {s['score']:+.3f}' for s in swaps)}]")
    res["already"] = ALREADY
    json.dump(res, open(os.path.join(ib.RESULTS, "freia_defence.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
