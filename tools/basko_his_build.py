"""Basko, Muzzy's build (2026-12-21): "i shouldn't buy power and command when
i first back because I only need 1 power item and it builds into command into
justice. instead, I should be hunger to build into ambition with command as
the primary buy in first back. so command > justice > ambition > subjugation >
rebirth > something that creates a burst after I do an ability" (= Conquest,
Aftermath). He named 5 legendaries; the 6th is searched (pool = basko_cooldown
POOL). First back Command + Hunger scored against Power + Command. Same
judges as basko_cooldown.

    python tools/basko_his_build.py   -> results/basko_his_build.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basko_cooldown as bc  # noqa: E402
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

HIS = ["Justice", "Ambition", "Subjugation", "Rebirth", "Conquest"]
FIRST_BACK = ["Command", "Hunger"]


def main():
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    setup = dict(ib.setups()["basko"], max_order=BC["max_order"])
    raw = json.load(open(os.path.join(ib.gamedata.ROOT, "data", "suggested_builds.json"), encoding="utf-8"))["shapers"]["basko"]
    _, builds = ib.tl.suggested()
    out = {"note": __doc__.strip()}
    fb = ib.first_back("basko", setup, raw["core"][0], allowed={"Command", "Hunger", "Power"})
    rows = {tuple(sorted(r["buys"])): r for r in fb["top5"]}
    out["first_back"] = fb
    print("first back top5:", [(r["buys"], r["score"]) for r in fb["top5"]])
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], builds["basko"]["full"]))
    cands = [n for n in bc.POOL if n not in HIS]
    tries = [["Justice", "Ambition", "Subjugation", "Rebirth", "Finesse", "Betrayal"]] + [HIS + [c] for c in cands]
    res = judge.score(tries)
    print(f"site today {res[0]['score']:+.3f} (duel16 {res[0]['duel']:+.3f}, clear {res[0]['clear_s']:.1f} s)")
    sixth = sorted(zip(cands, res[1:]), key=lambda x: -x[1]["score"])
    for c, r in sixth:
        print(f"  6th {c:12s} {r['score']:+.3f}  duel16 {r['duel']:+.3f}  clear {r['clear_s']:.1f} s  Health left {r['hp_left']:.0f}")
    out["site_today"] = res[0]
    out["sixth"] = [{"item": c, **r} for c, r in sixth]
    # Command alone at the first back: 1449 vim, Command 1200, Hunger 460 does not fit (Hunger next back).
    # 6th = the best-scoring one (Finesse .994 vs the site's previous build 1.010: a tie).
    # 6th = Momentum, Muzzy's call (2026-12-21: "i don't need more clear. i need mobility, cc reduction,
    # surviveability ... I'm an engager and clean up shaper at that point"). The sim can't see Tenacity /
    # Unshakable (its enemies never stun) and its late judge favours clear + short duels; Momentum .917 vs
    # Finesse .994 / Judgement 1.019 (tools/basko_sixth.py) is NOT a verdict on his role.
    out["pick"] = {"first_back": ["Command"], "core": HIS[:3], "full": HIS + ["Momentum"]}
    json.dump(out, open(os.path.join(ib.RESULTS, "basko_his_build.json"), "w", encoding="utf-8"), indent=1, default=str)
    parallel.shutdown()


if __name__ == "__main__":
    main()
