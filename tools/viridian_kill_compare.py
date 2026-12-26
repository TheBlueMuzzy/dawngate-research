# A few Viridian kill builds against each other at three enemy Armor levels, with kill times in seconds. About a minute.
# python tools/viridian_kill_compare.py   -> results/viridian_kill_compare.json
# Armor levels: 0 = a carry without Armor items, 0.4 = the enemies of his match on 2026-12-25, 1.0 = the sim's average enemy.
import os, sys, json, time
if os.environ.get("PYLIBS"): sys.path.insert(0, os.environ["PYLIBS"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import search2 as s2, basic_builds as bb, late_game as lg, gamedata
import viridian_kill_search as k
from knobs import KNOBS

BUILDS = {
    "his": k.HIS, "guide": k.GUIDE,
    "his, Destruction 2nd": ("Conquest", "Destruction", "Divinity", "Passion", "Dominance", "Potency"),
    "his, Destruction + Judgement": ("Conquest", "Destruction", "Judgement", "Divinity", "Dominance", "Potency"),
    "Conquest first": ("Conquest", "Destruction", "Judgement", "Rage", "Potency", "Dominance"),
    "Rage 4th": ("Destruction", "Conquest", "Judgement", "Rage", "Potency", "Dominance"),
    "Pain 4th": ("Destruction", "Conquest", "Judgement", "Pain", "Potency", "Dominance"),
    "Decay 4th": ("Destruction", "Conquest", "Judgement", "Decay", "Potency", "Dominance"),
    "Divinity 5th": ("Destruction", "Conquest", "Judgement", "Pain", "Divinity", "Dominance"),
}
ARMOR = (0.0, 0.4, 1.0)


def seconds(setup, cp, dt):
    """The even 1v1 after one buy: (seconds to kill, share of his Health left). R opens."""
    KNOBS["dt"] = dt
    r = lg.run_duel(dict(setup, items=cp["items"], consumables=[], kills0=cp["kills"], **cp["extra"]),
                    {"level": cp["level"], "game_time_s": cp["t"], "creature_kills": cp["kills"], "enemy_vim": cp["v_std"]}, "opener")
    return r["ttk"], r["hp_end"]


if __name__ == "__main__":
    t0 = time.time()
    setup, curves = s2.shaper_setup("viridian"), bb.tree_curves("viridian")[0]
    scen = s2.scenarios_grid(); w = np.array(s2.scen_weights(scen))
    out = {n: {"order": list(o)} for n, o in BUILDS.items()}
    for a in ARMOR:
        KNOBS["enemy_item_armor_mult"] = a
        T = k.play({}, setup, curves, list(BUILDS.values()), scen, k.FINE)
        jobs = [(setup, cp, dt) for o in BUILDS.values() for cp in s2.checkpoints(o, curves) for dt in (0.025, 0.0125)]
        S = iter(s2.pmap(seconds, jobs))
        his = np.array([k.score(x) for x in T[k.HIS]])
        print(f"\nenemy Armor from items x{a}: score, vs his, ahead in | minute of each buy: seconds to kill (R opens)")
        for n, o in BUILDS.items():
            v = np.array([k.score(x) for x in T[o]])
            sec = [np.mean([next(S)[0], next(S)[0]]) for _ in o]
            mins = [cp["t"] / 60 for cp in s2.checkpoints(o, curves)]
            duel = float(np.array([k.score(x, {"duel": 1}) for x in T[o]]) @ w)
            out[n][f"armor_{a:g}"] = {"score": float(v @ w), "vs_his": float((v - his) @ w), "ahead": int((v > his).sum()), "duel": duel, "minutes": mins, "seconds": [float(x) for x in sec]}
            print(f"  {n:29s} {v @ w:+.2f} {(v - his) @ w:+.2f} {int((v > his).sum()):2d}/27 duel {duel:+.2f} | " + "  ".join(f"{m:4.1f}: {x:3.1f}s" for m, x in zip(mins, sec)))
    json.dump(out, open(os.path.join(gamedata.ROOT, "results", "viridian_kill_compare.json"), "w", encoding="utf8", newline=chr(10)), indent=1)
    print(f"{time.time() - t0:.0f} s")
