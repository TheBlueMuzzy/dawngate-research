# how much damage a shaper takes when enemies focus them, late in recorded matches: python focus.py <dgsim.log> [...]
# per victim, windows of 6 s (R's length is given with -w): damage a second by enemy SHAPERS, by how many of them hit in it
import re,sys,bisect,collections as co,statistics as st
rx=re.compile(r"^ *(\d+) \[ *\d+\] damage: (\w+) (\S+) <- (\w+) (\S+) ability (\w+) .*?dealt ([\d.]+); hp ([\d.]+) -> ([\d.]+)");mt=re.compile(r"^ *(\d+) \[ *\d+\] stats match: running, match ([\d.]+) s")
SH=set("beryl branson highhuntress desecrator merchant_princess merchantprincess survivor creature tidalqueen guardian otter sculptor shadowassassin skycaptain enforcer golem kom".split())
W=6.0;allw=co.defaultdict(list);deaths=[]
for f in sys.argv[1:]:
    H=[];M=[];names=co.Counter()
    for l in open(f,encoding="latin1"):
        if "damage: " in l:
            m=rx.match(l)
            if m:H.append((int(m[1]),m[2],m[3][:-5],m[4],m[5][:-5],float(m[7]),float(m[8]),float(m[9])));names[m[3][:-5]]+=1
        elif "stats match" in l:
            m=mt.match(l)
            if m:M.append((int(m[1]),float(m[2])))
    X=[m[0] for m in M]
    def tm(ms):
        i=min(max(bisect.bisect_left(X,ms),1),len(X)-1);a,b=M[i-1],M[i];return a[1]+(b[1]-a[1])*(ms-a[0])/max(1,b[0]-a[0])
    ids=co.Counter((h[3],h[4]) for h in H);sh={i for (i,n),c in ids.items() if n in SH}
    V=co.defaultdict(list);D=[]
    for h in H:
        if h[1] in sh and h[3] in sh and h[1]!=h[3]:
            t=tm(h[0]);V[h[1],h[2]].append((t,h[3],h[5]))
            if h[7]<=0:D.append((t,h[1],h[2]))
    print(f[-28:],len(H),"hits","last %.0f s"%M[-1][1],"shapers",sorted({n for i,n in ids if i in sh}),"others",[n for n,_ in names.most_common(4)])
    for (i,n),L in V.items():
        a=0;end=-1
        for k,(t,_,_) in enumerate(L):  # windows that start at a hit, never overlapping
            if t<1200 or t<end:continue
            w=[x for x in L[k:k+400] if x[0]<t+W];who=len({x[1] for x in w});allw[who].append((sum(x[2] for x in w)/W,n,round(t)));end=t+W
    for t,i,n in D:
        if t>1200:
            w=[x for x in V[i,n] if t-W<x[0]<=t+.01];deaths.append((sum(x[2] for x in w)/W,len({x[1] for x in w}),n,round(t)))
q=lambda v,p:sorted(v)[min(len(v)-1,int(len(v)*p))]
for k in sorted(allw):
    v=[x[0] for x in allw[k]];print("after 20 min, %d enemies hitting: %3d windows of %ds | damage a second: middle %.0f, top quarter %.0f, top tenth %.0f, most %.0f"%(k,len(v),W,st.median(v),q(v,.75),q(v,.9),max(v)))
v=[d[0] for d in deaths]
if v:print("the %d deaths to shapers after 20 min, damage a second in their last %ds: middle %.0f, top quarter %.0f, most %.0f"%(len(v),W,st.median(v),q(v,.75),max(v)))
b=[d for d in deaths if d[2]=="beryl"];print("beryl deaths:",[(round(a),k,"%d:%02d"%divmod(t,60)) for a,k,_,t in b])
bw=[x for k in allw for x in allw[k] if x[1]=="beryl"];print("beryl's hardest windows:",[(round(a),"%d:%02d"%divmod(t,60)) for a,_,t in sorted(bw,reverse=True)[:8]])
