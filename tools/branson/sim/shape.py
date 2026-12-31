"""Smoother ways to the target of target.py: Q and E damage by rank, E's cooldown, on the middle cut."""
import sys
from target import *
_i = kits.Branson.init
def init(s):
    _i(s)
    for k in ("Q", "E", "ECD", "QCD"):
        if k in s.pol and isinstance(s.pol[k], (list, tuple)): setattr(s, k, list(s.pol[k]))
kits.Branson.init = init
Q1, E1 = (130,180,230,280,330), (120,165,210,255,300); Q2, E2 = (150,205,260,315,370), (140,190,240,290,340); E3 = (120,160,200,240,280)
S = [("Q130-330 E120-300", AR, dict(Q=Q1, E=E1)), ("Q150-370 E140-340", AR, dict(Q=Q2, E=E2)), ("Q1 E1, E cd 8-5", AR, dict(Q=Q1, E=E1, ECD=(8,7.25,6.5,5.75,5))),
     ("Q now, E1, E cd 7-4", AR, dict(E=E1, ECD=(7,6.25,5.5,4.75,4))), ("Q now, E now, E cd 6-3", AR, dict(ECD=(6,5.25,4.5,3.75,3))), ("Q now, E3, E cd 6-4", AR, dict(E=E3, ECD=(6,5.5,5,4.5,4))),
     ("small, Q1 E1", M1, dict(Q=Q1, E=E1)), ("small, Q1 E1, E cd 8-5", M1, dict(Q=Q1, E=E1, ECD=(8,7.25,6.5,5.75,5)))]
for _, _, k in S: tag(**k)
if __name__ == "__main__":
    with ProcessPoolExecutor(9) as p:
        for lab, m, k in S[int(sys.argv[1])::2]: print(f"{lab:24} {row(p, 'branson', m, tag(**k))}", flush=True)
