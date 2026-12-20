"""Muzzy's Ravager variant (2 Health squares + Armor stone filling the gap) vs the
three_loadouts Ravager winner; also how much Lifedrain heals on each page."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import three_loadouts as tl, parallel
from compare_haste_armor import score
PAGES = [("winner Ravager", {"Armor": 3.0, "Health": 35.8, "Lifedrain_pct": 4.0, "Power": 4.8}, ("ravager",)),
         ("Muzzy variant", {"Armor": 5.8, "Health": 27.8, "Lifedrain_pct": 4.0, "Power": 4.0}, ("ravager",)),
         ("winner, no Draining", {"Armor": 3.0, "Health": 35.8, "Power": 4.8}, ("ravager",)),
         ("Warden winner", {"Health": 34.5, "Lifedrain_pct": 4.0, "Power": 4.4}, ("warden",)),
         ("Adventurer winner", {"Armor": 8.0, "Lifedrain_pct": 4.0, "Power": 4.8}, ("adventurer",))]
def main():
    B = tl.bases(); R = {sh: tl.make_refs(b) for sh, b in B.items()}
    builds = dict(json.load(open(os.path.join(tl.RESULTS, "muzzy_page_v2_and_late_game.json"), encoding="utf-8"))["builds"])
    builds["mid"] = list(builds["start"]) + [builds["core"][0]]
    ent = [(t, p) for _, t, p in PAGES]
    ml = tl.mid_late(B, ent, builds)
    for sh in tl.ORD:
        res = score([dict(B[sh], page=t, passive=p) for t, p in ent], R[sh])
        for (n, _, _), r, mid in zip(PAGES, res, ml[sh]["mid"]):
            m = r["mean"]
            print(f"{sh:7s} {n:22s} early {m['score']:.3f} mid8 {mid:+.3f} e+m {(m['score']+mid)/2:.3f} "
                  f"clear {m['clear_s']:.0f}s hpLeft {m['hp_left']:.0f} LDhealed {m['ld_healed']:.0f} "
                  f"dmgTaken {m['dmg_taken']:.0f}", flush=True)
    parallel.shutdown()
if __name__ == "__main__":
    main()
