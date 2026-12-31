"""The version that fits Muzzy's target (target.py), with wins of 64 and burst per combo."""
import sys
from shape import *
QF, EF, EC = (110,185,260,335,410), (100,170,240,310,380), (8,7.25,6.5,5.75,5)
F = [("middle, new Q E", AR, dict(Q=QF, E=EF)), ("middle, new Q E, E cd 8-5", AR, dict(Q=QF, E=EF, ECD=EC)), ("small, new Q E", M1, dict(Q=QF, E=EF)), ("now", None, {})]
for _, _, k in F: tag(**k)
def wins(p, m, t):
    return " ".join(f"{sum(x['win'] for x in p.map(race, [('branson', SETS[k], W, n, h, ph, f, m, 1.0, t) for k in SETS for h in HS for ph in PS], chunksize=8))}" for n, f in CC)
if __name__ == "__main__":
    with ProcessPoolExecutor(9) as p:
        for lab, m, k in F[int(sys.argv[1])::2]: print(f"{lab:26} {row(p, 'branson', m, tag(**k))} | wins of 64: {wins(p, m, tag(**k))}", flush=True)
        if sys.argv[1] == "1":
            for s in PEERS: print(s, "wins of 64:", *[sum(x["win"] for x in p.map(race, [(s, SETS[k], W, n, h, ph, f, None, 1.0, "") for k in SETS for h in HS for ph in PS], chunksize=8)) for n, f in CC], flush=True)
