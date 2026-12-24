"""Which item should each alt (Faith / Stability) replace in the new Petrus tabs?
Judged with the goal's own judges and knobs, in a magic-heavy game (60% magic, even enemy, normal timing).
Only slots 4-6 may be sold (the core 3 stays)."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # run: python tools/alt_sells.py
sys.path.insert(0, os.path.join(ROOT, "tools"))
import search2 as s2  # noqa: E402
from knobs import KNOBS  # noqa: E402

# = tools/guide_data.py _tabs (2026-12-24 guide update, Muzzy's yes: Armor first back Hunger + Might,
# Burst first back Aggression and Divinity 4th; results/ENGINE_RERUN.md)
TABS = {
    "petrus_armor": (["Decay", "Vengeance", "Ambition", "Subjugation", "Adamance", "Defiance"], ["Hunger", "Might"]),
    "petrus_scaling": (["Strife", "Subjugation", "Judgement", "Decay", "Faith", "Rampancy"], ["Might", "Life"]),
    "petrus_burst": (["Destruction", "Judgement", "Rage", "Divinity", "Potency", "Conquest"], ["Power", "Aggression"]),
}


def main():
    goals = s2.load_goals()
    goals = goals.get("goals", goals)
    scen = [{"mix": 0.6, "enemy": 1.0, "timing": 1.0}]
    out = {}
    for key, (order, fb) in TABS.items():
        g = goals[key]
        saved = {k: KNOBS.get(k) for k in (g.get("knobs") or {})}
        KNOBS.update(g.get("knobs") or {})
        setup = s2.shaper_setup("petrus")
        curves = s2.make_curves(setup, fb)
        alts = [a for a in ("Faith", "Stability") if a not in order]
        cands = [order]
        for a in alts:
            for i in (3, 4, 5):
                o = list(order)
                o[i] = a
                cands.append(o)
        rows = {tuple(r["order"]): r["score"]
                for r in s2.judge_builds(g, setup, curves, cands, scenarios=scen, goal_key=key)}
        base = rows[tuple(order)]
        res = {"base": round(base, 4)}
        for a in alts:
            opts = {order[i]: round(rows[tuple(order[:i] + [a] + order[i + 1:])] - base, 4) for i in (3, 4, 5)}
            res[a] = {"sell": max(opts, key=opts.get), "vs_base": opts}
        out[key] = res
        print(key, json.dumps(res), flush=True)
        KNOBS.update(saved)
    with open(os.path.join(ROOT, "results", "alt_sells.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
