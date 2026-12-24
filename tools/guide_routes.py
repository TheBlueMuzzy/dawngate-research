"""Routes for the guide's new shapers (2026-12-24): the sim's best opening =
the first-clear tree's human / 2014-humans cell (results/first_clear_tree.json,
the cell the build picks read), replayed by first_clear_tree.policy_curves to
get the camps in the order he takes them, the first back's time and the Vim he
carries into it. Also replays the live four's cells, to show how their tree
opening differs from their guide route (they keep theirs).

tools/guide_data.py reads the result (it can't run the replay itself: the
replay uses a process pool, and guide_data is a plain script).

    python tools/guide_routes.py   -> results/guide_routes.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import first_clear_tree as ft  # noqa: E402
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
import search2 as s2  # noqa: E402

SHAPERS = ("desecrator", "viridian", "basko", "petrus", "salous", "freia")


def main():
    out = {"note": __doc__.strip(), "shapers": {}}
    for sh in SHAPERS:
        pol = ft.picks_policy(sh)
        c = ft.policy_curves(s2.shaper_setup(sh), [], sh, pol["actions"])
        out["shapers"][sh] = {"cell": pol["cell"], "actions": pol["actions"], "chosen": pol.get("chosen"),
                              "value_8min": pol["value"], "route": c["policy"]["route"],
                              "ganks": c["policy"]["ganks"], "first_back_s": c["fb_t"],
                              "vim_at_first_back": c["vim_at_fb"]}
        print(sh, out["shapers"][sh]["route"], "back", c["fb_t"], flush=True)
    json.dump(out, open(os.path.join(ib.RESULTS, "guide_routes.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
