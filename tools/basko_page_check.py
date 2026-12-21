"""Basko: is the Warden page still the pick with his cooldown-engager items?
(Muzzy 2026-12-21: "did you run the numbers on this?" about the loadout card.)
The page was chosen with the game's suggested items. Same test as the 3
Loadouts / freia_pipeline.page_pick: early (first clear + gank, items don't
matter yet) + mid (level-8 duel), equal weight; late (level 11 + 16 duels)
reported too. Builds = the site's Basko Sim's pick (results/basko_his_build.json).

    python tools/basko_page_check.py   -> results/basko_page_check.json
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
import route_order as ro  # noqa: E402
import three_loadouts as tl  # noqa: E402
from compare_haste_armor import score  # noqa: E402

PAGES = list(ro.PAGES) + [("his Duelist page (all Power)", {"Power": 10.3}, ("duelist",))]


def main():
    HB = json.load(open(os.path.join(ib.RESULTS, "basko_his_build.json"), encoding="utf-8"))["pick"]
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    base = dict(ib.setups()["basko"], max_order=BC["max_order"])
    start = list(tl.suggested()[1]["basko"]["start"])
    builds = {"start": start, "mid": start + HB["first_back"], "core": HB["core"], "full": HB["full"]}
    R = tl.make_refs(base)
    early = [x["mean"]["score"] for x in score([dict(base, page=t, passive=p) for _, t, p in PAGES], R)]
    ml = tl.mid_late({"basko": base}, [(t, p) for _, t, p in PAGES], {"basko": builds})["basko"]
    rows = []
    for k, (name, t, p) in enumerate(PAGES):
        rows.append({"page": name, "passive": p[0], "early": round(early[k], 4), "mid8": round(ml["mid"][k], 4),
                     "late": round(ml["late"][k], 4), "early_mid": round((early[k] + ml["mid"][k]) / 2, 4)})
    rows.sort(key=lambda r: -r["early_mid"])
    for r in rows:
        print(f"  {r['passive']:10s} early+mid {r['early_mid']:.3f}  early {r['early']:.3f}  mid8 {r['mid8']:+.3f}  late {r['late']:+.3f}")
    json.dump({"note": __doc__.strip(), "builds": builds, "rows": rows},
              open(os.path.join(ib.RESULTS, "basko_page_check.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
