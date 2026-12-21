"""Petrus tabs, detail (2026-12-21): for each tab's pick (results/petrus_tabs.json)
  - stats at 25:00 (Health, Armor, MR, Power, Haste) with buy-time stacks
  - duel kill time (ttk) at level 11 and 16: what Burst is for, the score can't see it
  - Alt final (Muzzy): Faith = the MR item ("good for a roaming shaper because it
    gives the shield time to tick up"), Stability = vs high-CC teams. Which item
    each one replaces best (the sell that loses least on the full judge).
Burst order: Potency put in the core (a tie with the search's order, .007 behind,
and it IS the nuke item), Muzzy: "potency is more for nuke build".

    python tools/petrus_tabs_detail.py -> results/petrus_tabs_detail.json + .log
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import item_builds as ib  # noqa: E402
import late_game as lg  # noqa: E402
import parallel  # noqa: E402
import petrus_identity as pid  # noqa: E402
import petrus_tabs as pt  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402
from parallel import pmap  # noqa: E402

BURST_ORDER = ["Potency", "Destruction", "Decay", "Strife", "Judgement", "Justice"]
ALTS = ["Faith", "Stability"]


def ttk_job(setup, check, dt):
    KNOBS["dt"] = dt
    r = lg.run_duel(setup, check, "opener")
    return r["ttk"], r["won"]


def main():
    KNOBS["weights"] = {"clear": 0.0, "hp": 0.0, "gank": 1.0}
    T = json.load(open(os.path.join(ib.RESULTS, "petrus_tabs.json"), encoding="utf-8"))
    P = json.load(open(os.path.join(ib.RESULTS, "petrus_identity.json"), encoding="utf-8"))
    curves = ([tuple(p) for p in P["vim_curve"]], [tuple(p) for p in P["kill_curve"]], 300)
    setup = dict(ib.setups()["petrus"])
    _, builds = ib.tl.suggested()
    sugg = builds["petrus"]
    full_j = pt.Judge(setup, "full", KNOBS["duel_checks"][2], sugg["full"], curves)
    picks = {k: v["pick"]["order"] for k, v in T["tabs"].items()}
    picks["burst"] = BURST_ORDER
    out, lines = {}, []
    for key, order in picks.items():
        req = T["tabs"][key]["required"]
        row = {"order": order}
        # stats at 25:00
        s, bought = pid.buy_setup(setup, order, *curves)
        eng = sim.make_engine(dict(s, items=order, consumables=[], kills0=250), level=16, t=1500)
        st = eng.stats()
        row["stats_25"] = {k: round(getattr(st, k)) for k in ("max_hp", "armor", "mr", "power", "haste")}
        # kill time vs the even enemy (no tank), level 11 (core = first 3) and 16
        for lv, idx, own in ((11, 1, order[:3]), (16, 2, order)):
            chk = ib.make_checks(setup, KNOBS["duel_checks"][idx], sugg["core" if lv == 11 else "full"])[0]
            ss = dict(full_j.setups(order, own), kills0=KNOBS["duel_checks"][idx]["creature_kills"])
            r = pmap(ttk_job, [(ss, chk, dt) for dt in ib.STEPS])
            row[f"ttk_{lv}"] = round(float(np.mean([x[0] for x in r])), 2)
        base = full_j.score([(order, order)])[0]
        row["full"] = base
        # alt swaps
        row["alt"] = {}
        for a in ALTS:
            if a in order:
                continue
            tries = [order[:i] + [a] + order[i + 1:] for i, n in enumerate(order) if n not in req]
            res = full_j.score([(o, o) for o in tries])
            j = max(range(len(res)), key=lambda k: res[k]["score"])
            sold = [n for n in order if n not in tries[j]][0]
            row["alt"][a] = {"sell": sold, "score": res[j]["score"], "duel": res[j]["duel"],
                             "all": {[n for n in order if n not in o][0]: r["score"] for o, r in zip(tries, res)}}
        out[key] = row
        line = (f"{key:8s} {order}  full {base['score']:+.3f} duel16 {base['duel']:+.3f}  "
                f"ttk11 {row['ttk_11']} s ttk16 {row['ttk_16']} s  stats25 {row['stats_25']}  "
                + "  ".join(f"{a}: sell {v['sell']} {v['score']:+.3f}" for a, v in row["alt"].items()))
        print(line, flush=True)
        lines.append(line)
    json.dump(out, open(os.path.join(ib.RESULTS, "petrus_tabs_detail.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(ib.RESULTS, "petrus_tabs_detail.log"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
