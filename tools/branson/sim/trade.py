"""What keeps Branson alive, and trades of toughness for basic attack damage. Full build, average of four item sets, % of the five others' median (place.py)."""
import sys, statistics as st
from place import *
sr.EXTRA.update(noR={"r_hp": -1}, noW={"w": "none"}, noregen={"noregen": 1}, x2={"cm": 2}, x15={"cm": 1.5}, x1={"cm": 1}); EXTRA.update(sr.EXTRA)
_t = kits.Branson.temp
def temp(s):
    t = _t(s)
    if s.pol.get("noregen"): t["regen_flat"] = 0
    return t
kits.Branson.temp = temp
class Full(Block):
    def __init__(s, hp, ar, mr, atk): super().__init__(hp, ar, mr); s.v["basic_attack_damage"] = atk
H, H2 = (515, 77), (515, 65)
M1, AR = Block(ar=(19,2.6), mr=(33,.5)), Block(ar=(19,1.5), mr=(33,0))
T = dict(w1=[("W charge x2", None, "x2"), ("W charge x1.5", None, "x15"), ("W charge x1", None, "x1"), ("x2 + small cut", M1, "x2")],
  w2=[("x2 + Ar1.5 MR0", AR, "x2"), ("x1.5 + small cut", M1, "x15"), ("now, again", None, ""), ("Ar1.5 MR0, again", AR, "")],
  parts=[("now", None, ""), ("without the ult", None, "noR"), ("without holding W", None, "noW"), ("without charge regen", None, "noregen")],
  trade=[("m1 Ar2.6 MR.5", Block(ar=(19,2.6), mr=(33,.5)), ""), ("Ar1.5 MR0", Block(ar=(19,1.5), mr=(33,0)), ""), ("Ar1.5 MR0 atk+4", Full(H,(19,1.5),(33,0),(59,4)), ""), ("Ar1.5 MR0 atk+5.5", Full(H,(19,1.5),(33,0),(59,5.5)), ""),
         ("Ar.5 MR0 atk+4", Full(H,(19,.5),(33,0),(59,4)), ""), ("Ar.5 MR0 atk+5.5", Full(H,(19,.5),(33,0),(59,5.5)), ""), ("HP65 Ar1.5 MR0 atk+4", Full(H2,(19,1.5),(33,0),(59,4)), ""), ("HP65 Ar1.5 MR0 atk+5.5", Full(H2,(19,1.5),(33,0),(59,5.5)), "")])
CC = [(1,1),(3,2),(6,2)]
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as p:
        def go(f, sh, k, m, tag, c): return p.map(f, [(sh, SETS[k], W, c[0], h, ph, c[1], m, 1.0, tag) for h in HS for ph in PS])
        def v(sh, k, m, tag, c):
            R = list(go(tough, sh, k, m, tag, c)); return [sum(x["T"] for x in R)/16, sum(x["dps"] for x in R)/16, sum(x["T"]*x["dps"] for x in R)/16]
        pe = {(s, k, c): v(s, k, None, "", c) for s in PEERS for k in SETS for c in CC}; med = {(k, c): [st.median(pe[s, k, c][i] for s in PEERS) for i in range(3)] for k in SETS for c in CC}
        def show(lab, f, sh="", m=None, tag=""):
            o = []
            for c in CC:
                X = {k: f(k, c) for k in SETS}; o.append("/".join(f"{sum(100*X[k][i]/med[k, c][i] for k in SETS)/4:4.0f}" for i in range(3)) + f" ({sum(X[k][0] for k in SETS)/4:3.0f}s {sum(X[k][1] for k in SETS)/4:3.0f}dps)")
            if sh: o.append("wins 6it v2 " + "/".join(str(sum(x["win"] for x in go(race, sh, k, m, tag, (6,2)))) for k in SETS))
            print(f"{lab:24} " + " | ".join(o), flush=True)
        print("alive / dps / total % (seconds, dps) | 1it v1 | 3it v2 | 6it v2")
        if sys.argv[1] == "parts":
            for s in PEERS: show(s, lambda k, c: pe[s, k, c])
        for lab, m, tag in T[sys.argv[1]]:
            by = [sum(x["T"] for k in SETS for x in p.map(tough, [(sh, SETS[k], W, 6, h, ph, 2, m, 1.0, tag) for sh in ("branson",) for ph in PS])) / 16 for h in HS]; lab += " [" + " ".join(f"{b:.0f}" for b in by) + "s]"
            show(lab, lambda k, c: v("branson", k, m, tag, c), "branson", m, tag)
