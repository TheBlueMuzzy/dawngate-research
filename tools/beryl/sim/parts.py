import sys
sys.path.insert(0,"C:/Users/joebr/Documents/dev/research/dawngate/tools/branson/sim")
from place import *
CON=["Harmony","Furor","Subjugation","Influence","Hostility","Hope"]
_b=kits.Beryl.blow
def blow(s,p,st):
    o=[(e,e.stunned_until,e.next_swing) for e in s.enemies]; _b(s,p,st)
    if s.pol.get("nostun"):
        for e,a,b in o: e.stunned_until,e.next_swing=a,b
kits.Beryl.blow=blow
_t=kits.Beryl.temp
def temp(s):
    t=_t(s)
    if s.pol.get("noheal"): t["regen_flat"]=0; s._heals=0
    return t
kits.Beryl.temp=temp
G=[("sim as before (2 allies, all in 80%)",{}),("no stun",dict(nostun=1)),("no healing on herself",dict(noheal=1)),("no passive",dict(allies=-9)),("as you really play: nobody else in the rings, enemies 40%",dict(allies=0,cover=.4)),("same, shatters at once",dict(allies=0,cover=.4,mode="bomber")),("full team fight: 4 allies in 60%",dict(allies=4,cover=.6))]
G[3]=("no passive",dict(nopass=1))
_t2=kits.Beryl.temp
def temp2(s):
    t=_t2(s)
    if s.pol.get("nopass") and s.in_fight():
        up=sum(1 for p in s.pill if p[0]<=s.t); b=up*s.pol["cover"]*(len(s.alive_enemies())+s.pol["allies"])*(3+3*(s.level-1)/19)
        t["armor_flat"]-=b; t["mr_flat"]-=b
    return t
kits.Beryl.temp=temp2
for _,k in G: EXTRA[repr(k)]=k; sr.EXTRA[repr(k)]=k
def one(j): return tough(j)
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p:
        def go(sh,it,n,f,tag=""):
            R=list(p.map(one,[(sh,it,W,n,h,ph,f,None,1.0,tag) for h in (.5,) for ph in PS])); T=sum(x["T"] for x in R)/len(R); return "%3.0fs %4.0f/s"%(T,sum(x["T"]*x["dps"] for x in R)/len(R)/T)
        print("Conductor items. alive, damage a second | 1 item v1 | 3 items v2 | 6 items v2")
        for nm,k in G: print("%-58s"%nm," | ".join(go("beryl",CON,n,f,repr(k)) for n,f in((1,1),(3,2),(6,2))),flush=True)
        for sh in("desecrator","petrus","basko"): print("%-58s"%(sh+", Conductor items")," | ".join(go(sh,CON,n,f) for n,f in((1,1),(3,2),(6,2))),flush=True)
        print("%-58s"%"desecrator, tank items"," | ".join(go("desecrator",SETS["TK"],n,f) for n,f in((1,1),(3,2),(6,2))),flush=True)
