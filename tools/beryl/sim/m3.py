import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from match2 import *
f=lambda t:"%d:%02d"%divmod(int(t),60)
# even or ahead: her vim against the enemy average
def ratio(t):a=at(t);return a[0][6]/(sum(a[i][6] for i in range(5,10))/5)
print("her vim / enemy average:",{m:round(ratio(m*60),2) for m in(3,5,8,10,12,15,17,20,25,30,34)})
G=co.defaultdict(lambda:co.Counter())
g=lambda t:"even (up to 1.15x)" if ratio(t)<=1.15 else "ahead"
for x in range(int(last)):G[g(x)]["s"]+=1
for t,v,k,ab,x,a,b in HH:
    if v is None:continue
    if k is not None and k<5:G[g(t)]["team"]+=x
    if k==0:G[g(t)]["mine"]+=x;G[g(t)][ab]+=x
    if v==0:G[g(t)]["took"]+=x
for t,v,k,a in K:G[g(t)]["K"]+=k==0;G[g(t)]["D"]+=v==0;G[g(t)]["A"]+=0 in a
for t,v in E:G[g(t)]["stuns"]+=1
for k,c in G.items():m=c["s"]/60;print("%-20s %.1f min K/D/A %d/%d/%d, damage %.0f/min (%.0f%% of team; basics %.0f%%), took %.0f/min, stuns %.1f/min"%(k,m,c["K"],c["D"],c["A"],c["mine"]/m,100*c["mine"]/c["team"],100*c["Basic"]/c["mine"],c["took"]/m,c["stuns"]/m))
print("vim past 1.15x first at",f(next(x for x in range(60,int(last)) if ratio(x)>1.15 and ratio(x+60)>1.15)))
for gp in(1.5,2.5,4):
    c=co.Counter();
    for ts in by.values():
        i=0
        while i<len(ts):
            j=i
            while j+1<len(ts) and ts[j+1]-ts[j]<=gp:j+=1
            c[j-i+1]+=1;i=j+1
    print("chains, gap up to %.1f s:"%gp,dict(sorted(c.items())))
W=[]
for v,ts in by.items():
    for t in ts:
        for w in(5,8):W.append((union([x for x in ts if t<=x<t+w],.5)/w,w,t,v,sum(t<=x<t+w for x in ts)))
for w in(5,8):print("most stunned %d s on one enemy:"%w,[(f(t),P[v][0][:9],n,"%.0f%%"%(100*s)) for s,_,t,v,n in sorted([z for z in W if z[1]==w],reverse=True)[:5]])
al=sorted(t for t,_ in E);ev=[]
for t in al:
    if not ev or t-ev[-1][0]>.08:ev.append([t,1])
    else:ev[-1][1]+=1
print("Shatters that hit a shaper: %d; enemies each: %s"%(len(ev),dict(co.Counter(n for _,n in ev))))
et=[e[0] for e in ev];print("busiest 10 s:",sorted(((sum(t<=x<t+10 for x in et),f(t)) for t in et),reverse=True)[:4])
allE=sorted({round(h[0],1) for h in HH if h[2]==0 and h[3]=="E_Explode"});print("Shatter moments that hit anything",len(allE))
# how long after being stunned did victims die
kd=[(e[0],e[1]) for e in K if e[1]>4];print("enemy deaths %d, stunned by her in the 5 s before: %d; stunned 2+ times: %d"%(len(kd),sum(any(d-5<=t<=d for t in by[v]) for d,v in kd),sum(sum(d-5<=t<=d for t in by[v])>1 for d,v in kd)))
# Q landings
q=sorted({round(h[0],1) for h in HH if h[2]==0 and h[3]=="Q_Pillar" and h[1] is not None});print("pillar landings that hit a shaper",len(q))
# her health when fights: damage taken by type of victim armour
print("rankups E at", [f(int(l.split("\t")[1])/1000) for l in open(R,encoding="latin1") if l.startswith("C") and "\trankup\t" in l and l.split("\t")[2]=="0" and l.split("\t")[7]=="5"], "Q", [f(int(l.split("\t")[1])/1000) for l in open(R,encoding="latin1") if l.startswith("C") and "\trankup\t" in l and l.split("\t")[2]=="0" and l.split("\t")[7]=="3"], "W", [f(int(l.split("\t")[1])/1000) for l in open(R,encoding="latin1") if l.startswith("C") and "\trankup\t" in l and l.split("\t")[2]=="0" and l.split("\t")[7]=="4"])
b=[h for h in HH if h[2]==0 and h[3]=="Basic" and h[1] is not None];print("basic hit on shaper avg by phase",[(nm,round(sum(h[4] for h in b if lo<=h[0]<hi)/max(1,sum(lo<=h[0]<hi for h in b)))) for lo,hi,nm in PH])
