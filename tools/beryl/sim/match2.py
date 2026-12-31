from hits import *
import math
PH=[(0,720,"0-12 lane"),(720,1200,"12-20"),(1200,1772,"20-29:32"),(1772,2078,"29:32-end, 5 legendaries")]
SL=co.OrderedDict();S=co.defaultdict(dict);K=[]
P={}
for l in open(R,encoding="latin1"):
    a=l.rstrip("\n").split("\t")
    if a[0]=="P":P[int(a[1])]=(a[6].replace(".Noun",""),int(a[2]))
    elif a[0]=="S":S[int(a[1])][int(a[2])]=(a[3]!="D",float(a[4]),float(a[5]),float(a[7]),float(a[8]),int(a[11]),float(a[13]))
    elif a[0]=="E" and a[2]=="kill":K.append((int(a[1])/1000,int(a[3]),int(a[4]),[int(x) for x in a[5].split(",") if x not in("-","")]))
ids=sorted({h[1] for h in H if h[2].replace(".Noun","") in{p[0] for p in P.values()}}|{h[3] for h in H if h[4].replace(".Noun","") in{p[0] for p in P.values()}})
obj={}
for i in ids:
    n={h[2] for h in H if h[1]==i}|{h[4] for h in H if h[3]==i}
    if len(n)==1:obj[i]=n.pop().replace(".Noun","")
# object ids go down by one from slot 0 = ..77012E
slot={}
for i,n in obj.items():
    k=int(i[:4],16)-0x7C77
    if 0<=k<10 and P[k][0]==n:slot[i]=k
print("slots",{v:P[v][0] for v in sorted(slot.values())})
T=sorted(S);last=T[-1]/1000
def at(s):return S[T[min(len(T)-1,bisect.bisect_left(T,s*1000))]]
HH=[(tm(h[0]),slot.get(h[1]),slot.get(h[3]),AB.get(h[5],"items/spells"),h[7],h[8],h[9]) for h in H]
print("\nDAMAGE TO SHAPERS")
for lo,hi,nm in PH:
    d=co.Counter();tk=co.Counter();src=co.Counter()
    for t,v,k,ab,x,a,b in HH:
        if lo<=t<hi and v is not None:
            tk[v]+=x
            if k is not None:
                d[k]+=x
                if k==0:src[ab]+=x
    mn=(min(hi,last)-lo)/60;vm=at((lo+min(hi,last))/2);tv=sum(vm[i][6] for i in range(5));
    k0=[(sum(1 for e in K if lo<=e[0]<hi and e[2]==0)),(sum(1 for e in K if lo<=e[0]<hi and e[1]==0)),(sum(1 for e in K if lo<=e[0]<hi and 0 in e[3])),sum(1 for e in K if lo<=e[0]<hi and 0<=e[2]<5)]
    print("%-26s K/D/A %d/%d/%d of %d team kills | hers %.0f/min = %.0f%% of team (vim share %.0f%%) | from: %s | takes %.0f/min = %.0f%% of team"%(nm,*k0,d[0]/mn,100*d[0]/max(1,sum(d[i] for i in range(5))),100*vm[0][6]/tv,", ".join("%s %.0f%%"%(a,100*b/max(1,d[0])) for a,b in src.most_common()),tk[0]/mn,100*tk[0]/max(1,sum(tk[i] for i in range(5)))))
    print("     all, damage per min / taken per min / vim:",", ".join("%s%s %.0f/%.0f/%.0f"%("" if P[i][1]==1 else "x ",P[i][0][:10],d[i]/mn,tk[i]/mn,vm[i][6]) for i in range(10)))
print("\nSTUNS (every Shatter hit on a shaper)")
E=[(t,v) for t,v,k,ab,x,a,b in HH if k==0 and ab=="E_Explode" and v is not None]
by=co.defaultdict(list)
for t,v in E:by[v].append(t)
def union(ts,d):
    s=0;end=-9
    for t in ts:s+=max(0,t+d-max(t,end));end=max(end,t+d)
    return s
for lo,hi,nm in PH:
    n=[(v,[t for t in ts if lo<=t<hi]) for v,ts in by.items()];tot=sum(len(x) for _,x in n);mn=(min(hi,last)-lo)/60
    print("%-26s hits %d (%.1f/min), enemy-seconds stunned %.1f at 0.5, %.1f at 0.25"%(nm,tot,tot/mn,sum(union(x,.5) for _,x in n),sum(union(x,.25) for _,x in n)))
ch=[]
for v,ts in by.items():
    i=0
    while i<len(ts):
        j=i
        while j+1<len(ts) and ts[j+1]-ts[j]<=1.5:j+=1
        ch.append((ts[i],v,ts[i:j+1]));i=j+1
print("in a row (1.5 s or less between):",dict(sorted(co.Counter(len(c[2]) for c in ch).items())))
gaps=[b-a for ts in by.values() for a,b in zip(ts,ts[1:]) if b-a<=1.5];print("gaps:",co.Counter("%.1f"%(int(g*5)/5) for g in gaps))
kt={(e[1]):0 for e in K}
for t,v,ts in sorted(ch,key=lambda c:-len(c[2]))[:14]:
    sp=ts[-1]-ts[0];a=at(t);dead=min((e[0]-t for e in K if e[1]==v and e[0]>=t),default=999)
    print("%d:%02d %-18s x%d over %.1f s: stunned %.1f of %.1f s (%.0f%%) | at 0.25: %.1f s (%.0f%%) | gaps %s | vim hers %.0f his %.0f | dies %s"%(*divmod(int(t),60),P[v][0],len(ts),sp,union(ts,.5),sp+.5,100*union(ts,.5)/(sp+.5),union(ts,.25),100*union(ts,.25)/(sp+.25),["%.1f"%(b-a) for a,b in zip(ts,ts[1:])],a[0][6],a[v][6],"%.1f s after"%dead if dead<12 else "no"))
print("\nHER DEATHS",["%d:%02d by %s"%(*divmod(int(e[0]),60),P[e[2]][0] if e[2]>=0 else"?") for e in K if e[1]==0])
Qh=[(t,v) for t,v,k,ab,x,a,b in HH if k==0 and ab=="Q_Pillar" and v is not None]
print("pillar landings that hit a shaper: %d; basics on shapers %d"%(len(Qh),sum(1 for h in HH if h[2]==0 and h[3]=="Basic" and h[1] is not None)))
