"""Muzzy's rule: Q and E = an average area ability at 50 charge, less at 0, more at 100. Average of 16 shipped bruiser and tank area abilities: 67 to 225 by rank, +56% of Power.
Two habits averaged: W the moment it is back, and 2 s later (irons out the sim's lockstep). Same columns as target.py, + his charge when Q or E lands."""
import sys
from target import *
_i, _sm = kits.Branson.init, kits.Branson.smack
def init(s):
    _i(s); s.cs = []
    for k, v in s.pol.items():
        if k in ("Q", "E", "ECD", "QCD", "QP", "EP", "QF", "EF"): setattr(s, k, list(v) if isinstance(v, tuple) else v)
def smack2(s, *a, **k): s.cs.append(s.charge); return _sm(s, *a, **k)
kits.Branson.init, kits.Branson.smack = init, smack2
exec(tg.src.replace("def tough(", "def fight2(").replace("T=T,", "T=T, lost=getattr(e, 'lost', 0), ch=sum(getattr(e, 'cs', [])) / max(1, len(getattr(e, 'cs', []))),"), globals())
RULE = dict(Q=(55,90,120,155,185), QP=.45, QF=.45, E=(50,85,115,145,175), EP=.45, EF=.6)
SW = dict(Q=(45,75,100,125,150), QP=.4, QF=1.0, E=(45,75,100,125,150), EP=.4, EF=1.0)
F1, F2 = dict(QCD=(11,10,9,8,7), ECD=(8,7.25,6.5,5.75,5)), dict(QCD=(9,8,7,6,5), ECD=(7,6.25,5.5,4.75,4))
G = [("now", None, {}), ("last pick", AR, dict(Q=(110,185,260,335,410), E=(100,170,240,310,380), ECD=F1["ECD"])), ("rule, now stats", None, RULE), ("rule, small, cd1", M1, {**RULE, **F1}), ("rule, middle, cd1", AR, {**RULE, **F1}),
     ("rule, small, cd2", M1, {**RULE, **F2}), ("rule, middle, cd2", AR, {**RULE, **F2}), ("swing x2, small, cd1", M1, {**SW, **F1}), ("swing x2, small, cd2", M1, {**SW, **F2}), ("swing x2, middle, cd2", AR, {**SW, **F2})]
for _, _, k in G:
    for w in (0, 2): tag(**k, wd=w)
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as p:
        for lab, m, k in G[int(sys.argv[1])::2]:
            o = []
            for n, f in CC:
                R = list(p.map(fight2, [("branson", SETS[q], W, n, h, ph, f, m, 1.0, tag(**k, wd=w)) for w in (0, 2) for q in SETS for h in HS for ph in PS], chunksize=8)); N = len(R)
                T, D = sum(x["T"] for x in R)/N, sum(x["T"]*x["dps"] for x in R)/N
                o.append(f"{T:3.0f}s {D/T:4.0f} {D:6.0f} ch{sum(x['ch'] for x in R)/N:3.0f}")
            print(f"{lab:22} " + " | ".join(o), flush=True)
