"""Muzzy (2026-12-20): "go fulllll onhit/haste/sustain, so that she attack
crazy fast and heal through damage". The search's best full build has
about the same Haste as the traditional one, so this scores more-Haste
builds with the same full-phase judge (level 16, 25:00 + level-16 duel).

    python tools/freia_haste_check.py   -> results/freia_haste_check.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

R = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))
ITEMS = {i["name"]: i for i in json.load(open(os.path.join(ib.gamedata.ROOT, "data", "items.json"), encoding="utf-8"))}
BUILDS = {
    "sim's best (strict pool)": R["pick"]["full"],
    "traditional (game)": ["Adamance", "Ambition", "Ruin", "Betrayal", "Finesse", "Rebirth"],
    "Haste + sustain": ["Ambition", "Voracity", "Creation", "Fate", "Resonance", "Zeal"],
    "Haste + sustain, keep Finesse": ["Ambition", "Voracity", "Creation", "Fate", "Resonance", "Finesse"],
    "most Haste": ["Fate", "Resonance", "Zeal", "Insight", "Ruin", "Ambition"],
}


def totals(b):
    s = {}
    for n in b:
        for k, v in ITEMS[n]["stats"].items():
            s[k] = s.get(k, 0) + v
    return {"Haste": s.get("Haste", 0), "Lifedrain": s.get("Lifedrain (%)", 0), "Power": s.get("Power", 0),
            "Health": s.get("Health", 0)}


def attacks_per_s(haste, level=16):
    # sim formula (basko.compute_stats): base time / level growth, then Haste (1 attack speed a point for Freia)
    grow = 1 + 0.025 * (level - 1)
    return 1 / (1.4 / grow * 100 / (100 + haste))


def main():
    pick = R["pick"]
    setup = dict(ib.tl.bases()["basko"], shaper="freia", order=pick["order"], route=pick["route"],
                 page={"Power": 10.3}, passive=("duelist",))
    trad = BUILDS["traditional (game)"]
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], trad))
    rows = judge.score(list(BUILDS.values()))
    out = []
    for (name, b), r in zip(BUILDS.items(), rows):
        t = totals(b)
        out.append({"name": name, "items": b, **t, "attacks_per_s_16": round(attacks_per_s(t["Haste"]), 2),
                    "score": r["score"], "phase": r["phase_score"], "duel16": r["duel"]})
        print(f"{name:32s} score {r['score']:+.3f} (phase {r['phase_score']:.3f}, duel16 {r['duel']:+.3f})  "
              f"Haste {t['Haste']:3d}  {out[-1]['attacks_per_s_16']:.2f}/s before Fury  LD {t['Lifedrain']}%  "
              f"Power {t['Power']}  {' > '.join(b)}", flush=True)
    json.dump(out, open(os.path.join(ib.RESULTS, "freia_haste_check.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
