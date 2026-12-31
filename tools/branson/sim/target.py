"""Muzzy's target: between Desecrator and Petrus in damage dealt : damage taken per fight, alive longer, hitting a bit less hard.
Two enemies (or one) who never die, until he falls; average of the four item sets. taken = Health lost after defenses."""
import sys, inspect
from place import *
_h, _m = sim.Engine.take_hit, sim.Engine.take_magic
def wrap(f):
    def g(s, *a, **k):
        b = s.hp; r = f(s, *a, **k); s.lost = getattr(s, "lost", 0) + max(0, b - s.hp); return r
    return g
sim.Engine.take_hit, sim.Engine.take_magic = wrap(_h), wrap(_m)
_s = kits.Branson.smack
def smack(s, dmg, ratio, times, st, aim=True): return _s(s, dmg * s.pol.get("db", 1), ratio * s.pol.get("dr", 1), times, st, aim)
kits.Branson.smack = smack
import tough as tg
exec(tg.src.replace("def tough(", "def fight(").replace("T=T,", "T=T, lost=getattr(e, 'lost', 0),"), globals())
def tag(**k): n = repr(sorted(k.items())); EXTRA[n] = k; return n
M1, AR, E5 = Block(ar=(19,2.6), mr=(33,.5)), Block(ar=(19,1.5), mr=(33,0)), Block(ar=(19,.5), mr=(33,0))
CANDS = [("now", None, {}), ("small cut", M1, {}), ("middle cut", AR, {}),
  ("small, QE base x1.3", M1, dict(db=1.3)), ("middle, QE base x1.3", AR, dict(db=1.3)), ("middle, QE base x1.6", AR, dict(db=1.6)), ("middle, QE all x1.3", AR, dict(db=1.3, dr=1.3)), ("middle, QE all x1.6", AR, dict(db=1.6, dr=1.6)),
  ("middle, base x2", AR, dict(db=2)), ("deep, QE base x1.6", E5, dict(db=1.6)), ("deep, QE all x1.6", E5, dict(db=1.6, dr=1.6)), ("deep, base x2", E5, dict(db=2)), ("W x2, QE base x1.6", None, dict(cm=2, db=1.6)), ("small W x2, base x1.6", M1, dict(cm=2, db=1.6))]
for _, _, k in CANDS: tag(**k)
CC = [(1,1),(3,1),(3,2),(6,1),(6,2)]
def row(p, sh, m=None, t=""):
    o = []
    for n, f in CC:
        R = list(p.map(fight, [(sh, SETS[k], W, n, h, ph, f, m, 1.0, t) for k in SETS for h in HS for ph in PS], chunksize=8)); N = len(R)
        T, D, L = sum(x["T"] for x in R)/N, sum(x["T"]*x["dps"] for x in R)/N, sum(x["lost"] for x in R)/N
        o.append(f"{T:3.0f}s {D/T:4.0f} {D:6.0f} {L:6.0f} {D/L:4.2f}")
    return " | ".join(o)
if __name__ == "__main__":
    i = int(sys.argv[1])
    with ProcessPoolExecutor(10) as p:
        if i == 0:
            print("alive, dps, dealt, taken, dealt per 1 taken | 1it v1 | 3it v1 | 3it v2 | 6it v1 | 6it v2")
            for s in PEERS: print(f"{s:24} {row(p, s)}", flush=True)
        for lab, m, k in (CANDS[:4] if i == 0 else CANDS[4:]): print(f"{lab:24} {row(p, 'branson', m, tag(**k))}", flush=True)
