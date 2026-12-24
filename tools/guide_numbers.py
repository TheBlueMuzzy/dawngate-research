"""Numbers shown in the guide's Petrus tab notes, re-taken on the engine Haste
formula (the sim's default) for the tabs as the guide shows them now
(2026-12-24 guide update: Burst buys Divinity 4th).

- Health / Armor / Magic Resist / Power at 25:00: petrus_round3.Ctx.stats25
  (level 16, t = 25:00, Might / Strife stacks at 250 kills), the same helper
  that made petrus_burst.json's "stats25".
- Burst kill times: petrus_burst.Burst (the ground-truth kill-time judge of
  results/ground_truth_rerun.md and results/engine_rerun/gt_rescore.py):
  level 11 with the first 3 items, level 16 with all 6.

    python tools/guide_numbers.py   -> results/engine_rerun/guide_numbers.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
import petrus_burst as pb  # noqa: E402
import petrus_round3 as r3  # noqa: E402
from knobs import haste_text  # noqa: E402

# = tools/guide_data.py _tabs (full builds in buy order)
TABS = {
    "armor": ["Decay", "Vengeance", "Ambition", "Subjugation", "Adamance", "Defiance"],
    "scaling": ["Strife", "Subjugation", "Judgement", "Decay", "Faith", "Rampancy"],
    "burst": ["Destruction", "Judgement", "Rage", "Divinity", "Potency", "Conquest"],
}


def main():
    ctx = r3.Ctx()
    out = {"note": __doc__.strip(), "haste": haste_text(), "tabs": {}}
    for k, order in TABS.items():
        out["tabs"][k] = {"order": order, "stats25": ctx.stats25(order)}
    kill = pb.Burst(ctx).score([TABS["burst"]])[0]
    out["tabs"]["burst"]["kill"] = {k: kill[k] for k in ("ttk11", "ttk16", "margin16")}
    for k, v in out["tabs"].items():
        print(k, v, flush=True)
    path = os.path.join(ib.RESULTS, "engine_rerun", "guide_numbers.json")
    json.dump(out, open(path, "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
