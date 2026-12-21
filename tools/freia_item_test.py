"""Muzzy's item ideas for Freia (2026-12-21). He likes the core (Voracity,
Ambition, Creation). On the last 3:
  "fate is situational - it's used when I need to split push. resonance
  doesn't feel as good as something like Impulse - that extra dash on attack
  feels good to stick to enemies running away. or zeal, so my attacks reduce
  the cd of my other abilities, specifically my dash or slow. or justice,
  that increases my haste by 20% and gives a little health. or ruin, which
  does % max hp dmg which is good agianst tanks. ... you should test them."

Every mix of 3 from CANDIDATES after the core, judged like the full build
(level 16, 25:00: clear + gank chase + level-16 duel, even and tank enemy,
3 time steps); the duel enemy is set so the game's build ends it even.
Impulse's dash is modelled in Freia's gank chase (knob zealous_charge_range).

    python tools/freia_item_test.py   -> results/freia_item_test.json
"""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

CORE = ["Voracity", "Ambition", "Creation"]
CANDIDATES = ["Impulse", "Zeal", "Justice", "Ruin", "Finesse", "Betrayal", "Fate", "Resonance"]
TRADITIONAL = ["Adamance", "Ambition", "Ruin", "Betrayal", "Finesse", "Rebirth"]
ITEMS = {i["name"]: i for i in json.load(open(os.path.join(ib.gamedata.ROOT, "data", "items.json"), encoding="utf-8"))}


def haste(b):
    return sum(ITEMS[n]["stats"].get("Haste", 0) for n in b)


def main():
    R = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))
    pick = R["pick"]
    setup = dict(ib.tl.bases()["basko"], shaper="freia", order=pick["order"], route=pick["route"],
                 page={"Power": 10.3}, passive=("duelist",))
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], TRADITIONAL))
    builds = [CORE + list(c) for c in itertools.combinations(CANDIDATES, 3)]
    builds.append(TRADITIONAL)
    rows = judge.score(builds)
    out = []
    for b, r in zip(builds, rows):
        out.append({"items": b, "haste": haste(b), "score": r["score"], "phase": r["phase_score"],
                    "duel16": r["duel"], "clear_s": r.get("clear_s"), "hp_left": r.get("hp_left")})
    out.sort(key=lambda x: -x["score"])
    best = out[0]["score"]
    # how often each candidate is in the builds that tie the best (gap < 0.04)
    top = [x for x in out if best - x["score"] < ib.TIE and x["items"] != TRADITIONAL]
    share = {c: sum(c in x["items"] for x in top) for c in CANDIDATES}
    for x in out[:15] + [x for x in out if x["items"] == TRADITIONAL]:
        print(f"{x['score']:+.3f} (phase {x['phase']:.3f}, duel16 {x['duel16']:+.3f}) Haste {x['haste']:3d}  "
              f"{' > '.join(x['items'][3:]) if x['items'] != TRADITIONAL else 'TRADITIONAL'}", flush=True)
    print(f"{len(top)} builds tie the best; how often each item is in them: {share}")
    json.dump({"note": __doc__.strip(), "rows": out, "tie_with_best": len(top), "share_in_ties": share},
              open(os.path.join(ib.RESULTS, "freia_item_test.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
