"""Wins of 16 for the milder blocks of place.py and for the other five, same items."""
from place import *
if __name__ == "__main__":
    with ProcessPoolExecutor(18) as p:
        def w(sh, m):
            o = []
            for k in SETS:
                r = []
                for n, f in ((1,1),(3,1),(3,2),(6,2)):
                    R = list(p.map(race, [(sh, SETS[k], W, n, h, ph, f, m, 1.0, "") for h in HS for ph in PS])); r.append(sum(x["win"] for x in R))
                o.append("/".join(f"{x:2}" for x in r) + f" (6v2 by swap {' '.join(str(sum(x['win'] for x in R[4*i:4*i+4])) for i in range(4))})")
            return " | ".join(o)
        print("1it v1 / 3it v1 / 3it v2 / 6it v2 |", " | ".join(SETS))
        for lab, m in B[:3] + B[5:7]: print(f"{lab:20} {w('branson', m)}", flush=True)
        for s in PEERS: print(f"{s:20} {w(s, None)}", flush=True)
