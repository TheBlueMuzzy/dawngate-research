"""Basko 6th slot (Muzzy 2026-12-21: "I don't think finesse is the right call.
I think momentum is better there. or maybe somethign with HP, power, and haste
if there is a thing?"). Only Justice has all three (already in the build), so
the Health + Power legendaries are scored too, next to Momentum and Finesse.
Same full judge as basko_his_build. Momentum's anti-CC (Tenacity, Unshakable)
is NOT in the sim (its enemies never stun).

    python tools/basko_sixth.py   -> results/basko_sixth.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

FIVE = ["Justice", "Ambition", "Subjugation", "Rebirth", "Conquest"]
CANDS = ["Finesse", "Momentum", "Vengeance", "Judgement", "Strife", "Decay", "Oppression", "Inevitability",
         "Pestilence", "Hostility", "Retribution"]


def main():
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    setup = dict(ib.setups()["basko"], max_order=BC["max_order"])
    _, builds = ib.tl.suggested()
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], builds["basko"]["full"]))
    rows = sorted(zip(CANDS, judge.score([FIVE + [c] for c in CANDS])), key=lambda x: -x[1]["score"])
    out = []
    for c, r in rows:
        out.append({"item": c, **r})
        print(f"  {c:13s} {r['score']:+.3f}  duel16 {r['duel']:+.3f}  clear {r['clear_s']:.1f} s  Health left {r['hp_left']:.0f}")
    json.dump({"note": __doc__.strip(), "rows": out}, open(os.path.join(ib.RESULTS, "basko_sixth.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
