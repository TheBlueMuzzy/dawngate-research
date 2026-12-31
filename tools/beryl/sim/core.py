import sys
sys.path.insert(0,"C:/Users/joebr/Documents/dev/research/dawngate/tools/beryl/sim")
from parts import *
D=["Adamance","Subjugation","Hope"]
C={"today: Devotion Furor Influence":["Devotion","Furor","Influence"]}
for it in("Vengeance","Glory"):
    C[it+" for Influence"]=["Devotion","Furor",it];C[it+" for Furor"]=["Devotion",it,"Influence"];C[it+" for Devotion"]=["Furor",it,"Influence"]
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        J={(c,n,t):[p.submit(one,("beryl",(W+D),(W+D),n,.5,ph,2,None,1.0,repr(k))) for ph in PS] for c,W in C.items() for n in(3,6) for t,k in(("team",G[0][1]),("alone",G[4][1]))}
        for c in C:
            o=[]
            for n in(3,6):
                for t in("team","alone"):
                    R=[x.result() for x in J[c,n,t]];T=sum(x["T"] for x in R)/len(R);d=sum(x["T"]*x["dps"] for x in R)/len(R);o.append("%d items %s: %.0fs %.0f/s = %.0f"%(n,t,T,d/T,d))
            print("%-34s"%c," | ".join(o),flush=True)
