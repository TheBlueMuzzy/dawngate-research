import sys
sys.path.insert(0,"C:/Users/joebr/Documents/dev/research/dawngate/tools/beryl/sim")
from parts import *
B=["Devotion","Furor","Influence"]; D=["Subjugation","Hope"]
C=["Hostility","Pestilence","Glory","Vengeance","Inevitability","Adamance","Decay","Judgement","Betrayal","Preservation"]
if __name__=="__main__":
    with ProcessPoolExecutor(3) as p:
        J={}
        for c in C:
            for lab,W,n,f in(("4 items",B+[c],4,2),("6 items",B+[D[0],c,D[1]],6,2)):
                for tg,k in(("team",G[0][1]),("alone",G[4][1])):
                    J[c,lab,tg]=[p.submit(one,("beryl",W,W,n,.5,ph,f,None,1.0,repr(k))) for ph in PS]
        print("%-14s"%"","  ".join("%-22s"%(a+" "+b) for a in("4 items","6 items") for b in("team","alone")),"(alive s, damage/s, total)")
        for c in C:
            o=[]
            for a in("4 items","6 items"):
                for b in("team","alone"):
                    try:
                        R=[x.result() for x in J[c,a,b]];T=sum(x["T"] for x in R)/len(R);d=sum(x["T"]*x["dps"] for x in R)/len(R)
                        o.append("%-22s"%("%.0fs %.0f/s %.0f"%(T,d/T,d)))
                    except Exception as e:o.append("%-22s"%repr(e)[:22])
            print("%-14s"%c,"  ".join(o),flush=True)
