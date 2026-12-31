"""Candidate stat blocks for Branson: wins and seconds alive, by how well he swaps. The last lines are the others for scale."""
import sys
from tough import *
CAND = [("now", None), ("A 515+60 19+1.5 33+0", Block((515,60),(19,1.5),(33,0))), ("B 560+52 22+1.2 33+0", Block((560,52),(22,1.2),(33,0))), ("C 600+45 25+0.8 33+0", Block((600,45),(25,.8),(33,0))),
        ("D 540+45 20+0.5 33+0", Block((540,45),(20,.5),(33,0))), ("E 515+77 19+0.5 33+0", Block((515,77),(19,.5),(33,0))), ("F 600+40 25+0 33+0", Block((600,40),(25,0),(33,0)))]
def show(p, lab, sh, it, m):
    o = []
    for n, f in ((1,1),(3,1),(3,2),(6,1),(6,2)):
        J = [(sh, it, W, n, h, ph, f, m, 1.0, "") for h in HS for ph in PS]; A = list(p.map(race, J)); T = [x["T"] for x in p.map(tough, J)]
        o.append(f"{sum(x['win'] for x in A):2} {sum(T)/16:3.0f}s ({sum(T[:4])/4:3.0f}-{sum(T[12:])/4:3.0f})")
    print(f"{lab:32} " + " | ".join(o), flush=True)
if __name__ == "__main__":
    with ProcessPoolExecutor(10) as p:
        nm, it = dict(UN=("Unkillable", UN), NW=("New player", NW))[sys.argv[1]]
        print(nm, "wins of 16, seconds alive (40%-70%) | 1it v1 | 3it v1 | 3it v2 | 6it v1 | 6it v2")
        for lab, m in CAND: show(p, lab, "branson", it, m)
