"""Basko: Subjugation 3rd instead of Betrayal (Muzzy 2026-12-21: "I think
equilibrium 3rd feels better than Betrayal for surviveability." then "sorry,
i meant subjugation."). Subjugation is already in the full build, so this
is a buy-order change: Subjugation 3rd, Betrayal moves to 6th (same 6 items;
the full judge ignores order). Equilibrium 3rd is also scored (first reading). Core
(level 11) and full (level 16) judged like basko_cooldown (yardstick = the
game's suggested build). Writes the site's Basko core + full (PICK).

    python tools/basko_third.py   -> results/basko_third.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

USE = "Subjugation"   # Muzzy's call (his games)


def main():
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    full_now = json.load(open(os.path.join(ib.RESULTS, "basko_last_slot.json"), encoding="utf-8"))["pick"]
    setup = dict(ib.setups()["basko"], max_order=BC["max_order"])
    raw = json.load(open(os.path.join(ib.gamedata.ROOT, "data", "suggested_builds.json"), encoding="utf-8"))["shapers"]["basko"]
    _, builds = ib.tl.suggested()
    swap = lambda b: [("Equilibrium" if x == "Betrayal" else x) for x in b]  # noqa: E731

    def subj3(b):   # Subjugation 3rd, Betrayal takes Subjugation's old place
        b = [x for x in b if x != "Subjugation"]
        i = b.index("Betrayal")
        return b[:i] + ["Subjugation"] + b[i + 1:] + (["Betrayal"] if len(b) == 5 else [])
    core_j = ib.PhaseJudge(setup, "core", ib.make_checks(setup, KNOBS["duel_checks"][1], raw["core"][:3]))
    full_j = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], builds["basko"]["full"]))
    res = {"note": __doc__.strip()}
    for name, judge, b in (("core", core_j, BC["core"]), ("full", full_j, full_now)):
        a, e, sj = judge.score([b, swap(b), subj3(b)])
        res[name] = {"betrayal": a, "equilibrium": e, "subjugation": sj, "gap": round(sj["score"] - a["score"], 4)}
        for lab, r in (("Betrayal", a), ("Equilibrium", e), ("Subjugation", sj)):
            print(f"{name} {lab:11s} {r['score']:+.3f}  phase {r['phase_score']:.3f}  duel {r['duel']:+.3f}  "
                  f"clear {r['clear_s']:.1f} s  Health left {r['hp_left']:.0f}  ({' > '.join(r['items'])})")
    pick = {"Equilibrium": swap, "Subjugation": subj3}.get(USE, lambda b: b)
    res["pick"] = {"core": pick(BC["core"]), "full": pick(full_now)}
    # Muzzy (2026-12-21): "the next item should be rebirth to give the defenses some health to rely on."
    # Same 6 items (the full score ignores order), Rebirth 4th, then the damage items.
    if USE == "Subjugation":
        order = ["Justice", "Ambition", "Subjugation", "Rebirth", "Finesse", "Betrayal"]
        assert sorted(order) == sorted(res["pick"]["full"]), res["pick"]["full"]
        res["pick"]["full"] = order
    json.dump(res, open(os.path.join(ib.RESULTS, "basko_third.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
