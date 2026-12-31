"""Where Branson stands among the other bruisers and tanks: seconds alive, damage a second, damage done before dying. Same items for all; 100 = the middle (median) of the five others."""
import sys, statistics as st
from tough import *
SETS = dict(UN=UN, NW=NW, TK=["Glory","Subjugation","Hope","Faith","Equilibrium","Decay"], BR=["Vengeance","Decay","Subjugation","Judgement","Ambition","Hope"])
C = [(1,1),(3,1),(3,2),(6,1),(6,2)]; PEERS = ("beryl", "basko", "petrus", "salous", "desecrator")
B = [("now", None), ("m1 Ar+2.6 MR+.5", Block(ar=(19,2.6), mr=(33,.5))), ("m2 Ar+2 MR+0", Block(ar=(19,2), mr=(33,0))), ("m3 Ar+1.2 MR+0", Block(ar=(19,1.2), mr=(33,0))), ("m4 HP+68 Ar+2 MR+0", Block((515,68), (19,2), (33,0))),
     ("A Ar+.5 MR+0", Block(ar=(19,.5), mr=(33,0))), ("B HP+60 Ar+1.5 MR+0", Block((515,60),(19,1.5),(33,0))), ("C 540+45 20+.5 MR+0", Block((540,45),(20,.5),(33,0)))]
def run(p, sh, it, m, n, f):
    R = list(p.map(tough, [(sh, it, W, n, h, ph, f, m, 1.0, "") for h in HS for ph in PS]))
    v = lambda r: (sum(x["T"] for x in r) / len(r), sum(x["dps"] for x in r) / len(r), sum(x["T"] * x["dps"] for x in r) / len(r))
    return v(R), [v(R[4*i:4*i+4])[2] for i in range(4)]
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as p:
        for k in sys.argv[1:]:
            it = SETS[k]; print("==", k, "alive / dps / damage before dying, % of the peers' median, [40 50 60 70% swaps] | 1it v1 | 3it v1 | 3it v2 | 6it v1 | 6it v2")
            pe = {c: {s: run(p, s, it, None, *c)[0] for s in PEERS} for c in C}; med = {c: [st.median(pe[c][s][i] for s in PEERS) for i in range(3)] for c in C}
            for s in PEERS: print(f"{s:20} " + " | ".join("/".join(f"{100*pe[c][s][i]/med[c][i]:3.0f}" for i in range(3)) for c in C))
            for lab, m in B:
                o = []
                for c in C:
                    v, h = run(p, "branson", it, m, *c); o.append("/".join(f"{100*v[i]/med[c][i]:3.0f}" for i in range(3)) + " [" + " ".join(f"{100*x/med[c][2]:.0f}" for x in h) + "]")
                print(f"{lab:20} " + " | ".join(o), flush=True)
