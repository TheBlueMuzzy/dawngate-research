"""The finalists of charge50.py: Q's cooldown as it is, only E faster; with wins of 128."""
import sys
from charge50 import *
E7 = dict(ECD=(7,6.25,5.5,4.75,4))
G2 = [("rule, small, E 7-4", M1, {**RULE, **E7}), ("rule, now stats, E 7-4", None, {**RULE, **E7}), ("rule, middle, E 7-4", AR, {**RULE, **E7}), ("now", None, {})]
for _, _, k in G2:
    for w in (0, 2): tag(**k, wd=w)
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as p:
        for lab, m, k in G2[int(sys.argv[1])::2]:
            o = []
            for n, f in CC:
                J = [("branson", SETS[q], W, n, h, ph, f, m, 1.0, tag(**k, wd=w)) for w in (0, 2) for q in SETS for h in HS for ph in PS]
                R = list(p.map(fight2, J, chunksize=8)); N = len(R); T, D = sum(x["T"] for x in R)/N, sum(x["T"]*x["dps"] for x in R)/N
                o.append(f"{T:3.0f}s {D/T:4.0f} {D:6.0f} w{sum(x['win'] for x in p.map(race, J, chunksize=8)):3}")
            print(f"{lab:24} " + " | ".join(o), flush=True)
