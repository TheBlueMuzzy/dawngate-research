"""Basko's "Alt final (only if needed)" row, like Freia's (Muzzy 2026-12-21:
"it's a Sim section like you did for Freia"). The cooldown build
(tools/basko_cooldown.py) already holds Betrayal (MR) and Subjugation
(Armor + MR); the swaps are Freia's defence list minus what he owns, all
keeping Haste. For each: which of the 3 non-core items to sell (the swap
that keeps the best score), judged like the full build (level 16, 25:00:
clear + gank + level-16 duel, even and tank enemy; yardstick = the game's
suggested build, as in basko_cooldown).

NOT in the sim: anti-CC (Tenacity, Unshakable, Swift Recovery): the sim's
enemies never stun, so Momentum and Stability are worth more than their
score against a high-CC team.

    python tools/basko_defence.py   -> results/basko_defence.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

DEFENCE = {
    "Equilibrium": "heavy physical damage (basic-attack carries): Armor 80, and its hits cut the enemy's attack speed 30%",
    "Stability": "heavy magic damage or lots of stuns: Health, Magic Resist, shorter disables",
    "Momentum": "lots of stuns and roots (high-CC teams): blocks one disable every 30 s, shorter disables",
    "Rebirth": "you keep getting burst down: heals 30% of max Health when you drop low (120 s)",
}


def main():
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    # full build = the cooldown build with Muzzy's last-slot swap (tools/basko_last_slot.py PICK)
    # then Muzzy's buy order (tools/basko_third.py: Subjugation 3rd, Betrayal 6th)
    full = json.load(open(os.path.join(ib.RESULTS, "basko_his_build.json"), encoding="utf-8"))["pick"]["full"]   # his build (basko_his_build.py)
    # Rebirth is never sold: it is the Health the defence items rely on (Muzzy 2026-12-21);
    # the swaps sell a damage item (Finesse / Betrayal). Selling Rebirth scored at most .03 higher (a tie).
    # Conquest is never sold either: Muzzy asked for it by name (2026-12-21). Selling it scored .01-.03 higher (a tie).
    core, rest = full[:3], [x for x in full[3:] if x not in ("Rebirth", "Conquest")]
    setup = dict(ib.setups()["basko"], max_order=BC["max_order"])   # = guide_data MAX_ORDER
    _, builds = ib.tl.suggested()
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], builds["basko"]["full"]))
    swap = {d: w for d, w in DEFENCE.items() if d not in full}
    tries = [full] + [[d if x == out else x for x in full] for d in swap for out in rest]
    rows = judge.score(tries)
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
        print(f"  {d:12s} sell {best['sell']:11s} score {best['score']:+.3f} (cost {best['cost']:+.3f})  "
              f"[{', '.join(f'{s['sell']} {s['score']:+.3f}' for s in swaps)}]")
    json.dump(res, open(os.path.join(ib.RESULTS, "basko_defence.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
