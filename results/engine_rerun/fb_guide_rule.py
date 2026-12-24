"""Live Petrus Armor / Burst first backs under the GUIDE's rule (tools/guide_data.py guard and
tools/first_back_in_build.py: parts of the core OR full build), same judge as petrus_tabs / petrus_burst
(weights gank 1). Also the live first back's own score (allowed = only its items)."""
import json, os, sys
sys.path.insert(0, r"C:/Users/Muzzy/Documents/dev/research/dawngate/tools")
import item_builds as ib, items as itm, parallel
from knobs import KNOBS, haste_text

FULL = {"armor": ["Decay", "Vengeance", "Ambition", "Subjugation", "Adamance", "Defiance"],
        "burst": ["Destruction", "Judgement", "Rage", "Potency", "Conquest", "Divinity"]}
LIVE_FB = {"armor": ["Might"], "burst": ["Power", "Time"]}


def main():
    KNOBS["weights"] = {"clear": 0.0, "hp": 0.0, "gank": 1.0}
    setup = dict(ib.setups()["petrus"])
    _, builds = ib.tl.suggested()
    out = {"haste": haste_text()}
    for k, full in FULL.items():
        allowed = set()
        for n in full:
            allowed |= set(itm.components(n))
        fb = ib.first_back("petrus", setup, builds["petrus"]["core"][0], allowed=allowed)
        own = ib.first_back("petrus", setup, builds["petrus"]["core"][0], allowed=set(LIVE_FB[k]))
        live_row = next((r for r in own["top5"] if sorted(r["buys"]) == sorted(LIVE_FB[k])), None)
        out[k] = {"allowed": sorted(allowed), "best": fb["best"], "top5": fb["top5"], "options": fb["options"],
                  "live_fb_row": live_row, "own_top5": own["top5"]}
        print(k, "guide-rule best", fb["best"]["buys"], fb["best"]["score"],
              "| top5", [(r["buys"], r["score"]) for r in fb["top5"]],
              "| live", LIVE_FB[k], live_row and live_row["score"], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fb_guide_rule.json"), "w"),
              indent=1, default=str)
    parallel.shutdown()


if __name__ == "__main__":
    main()
