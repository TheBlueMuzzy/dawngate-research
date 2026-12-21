"""Basko: Creation's slot (Muzzy 2026-12-21: "i don't think creation is a good
choice. it's not important enough to stay ahead of the curve of damage in
fights. I want to see another haste defense or haste health item in it's
place"). Full cooldown build with Creation swapped for each Haste + defence /
Haste + Health item, judged like the full build (level 16, 25:00: clear +
gank + level-16 duel; yardstick = the game's suggested build, as in
basko_cooldown). PICK = the item that goes on the site.

    python tools/basko_last_slot.py   -> results/basko_last_slot.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

CANDIDATES = ["Rebirth", "Vibrance", "Grace", "Influence", "Harmony", "Furor", "Zeal", "Fate",
              "Equilibrium", "Stability", "Momentum"]
# Muzzy's call (2026-12-21). Creation .038 best, but Vibrance/Rebirth/Influence/Zeal are inside the 0.04
# tie; Rebirth over Vibrance (-.028 vs -.024, a tie): more Haste (35 vs 25) + Ashborn's 30% heal when low.
PICK = "Rebirth"   # None = the best score


def main():
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    full = BC["full"]
    setup = dict(ib.setups()["basko"], max_order=BC["max_order"])
    _, builds = ib.tl.suggested()
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], builds["basko"]["full"]))
    tries = [full] + [[c if x == "Creation" else x for x in full] for c in CANDIDATES]
    rows = judge.score(tries)
    base = rows[0]
    print(f"with Creation: {base['score']:+.3f} (phase {base['phase_score']:.3f}, duel16 {base['duel']:+.3f}, "
          f"clear {base['clear_s']:.1f} s, Health left {base['hp_left']:.0f})")
    out = []
    for c, r in sorted(zip(CANDIDATES, rows[1:]), key=lambda x: -x[1]["score"]):
        out.append({"item": c, "items": r["items"], "score": r["score"], "phase": r["phase_score"], "duel16": r["duel"],
                    "clear_s": r["clear_s"], "hp_left": r["hp_left"], "vs_creation": round(r["score"] - base["score"], 4)})
        print(f"  {c:12s} {r['score']:+.3f} ({r['score'] - base['score']:+.3f})  phase {r['phase_score']:.3f}  "
              f"duel16 {r['duel']:+.3f}  clear {r['clear_s']:.1f} s  Health left {r['hp_left']:.0f}")
    pick = PICK or out[0]["item"]
    res = {"note": __doc__.strip(), "with_creation": base, "rows": out, "pick_item": pick,
           "pick": [pick if x == "Creation" else x for x in full]}
    json.dump(res, open(os.path.join(ib.RESULTS, "basko_last_slot.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
