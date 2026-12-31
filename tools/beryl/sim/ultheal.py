# what a shaper takes and gets back around each of her ults: python ultheal.py <matchrec> <dgsim.log>
# healed = change of Health + all damage dealt to them in the window. Her Heal pillars in that ult come from her casts (regen.py's way)
import re,sys,bisect,collections as co,math
rx=re.compile(r"^ *(\d+) \[ *\d+\] damage: (\w+) (\S+) <- (\w+) (\S+) ability (\w+) .*?dealt ([\d.]+); hp ([\d.]+) -> ([\d.]+)");mt=re.compile(r"^ *(\d+) \[ *\d+\] stats match: running, match ([\d.]+) s")
S=co.defaultdict(dict);noun={};team={};R=[];rk=co.Counter()
for l in open(sys.argv[1],encoding="latin1"):
    a=l.rstrip("\n").split("\t")
    if a[0]=="P":noun[int(a[1])]=a[6][:-5];team[int(a[1])]=int(a[2])
    elif a[0]=="S":S[int(a[2])][int(a[1])/1000]=(a[3]!="D",float(a[4]),float(a[5]),float(a[7]),float(a[8]))
    elif a[0]=="C" and a[2]=="0" and a[5]=="rankup":rk[int(a[7])]+=1
    elif a[0]=="C" and a[2]=="0" and a[5]=="ability" and a[7]=="6" and rk[6] and a[10]!="-" and (not R or int(a[1])/1000-R[-1]>60):R.append(int(a[1])/1000)
H=[];M=[]
for l in open(sys.argv[2],encoding="latin1"):
    if "damage: " in l:
        m=rx.match(l)
        if m:H.append((int(m[1]),m[2],m[3][:-5],m[5][:-5],float(m[7]),float(m[8]),float(m[9])))
    elif "stats match" in l:
        m=mt.match(l)
        if m:M.append((int(m[1]),float(m[2])))
X=[m[0] for m in M]
def tm(ms):
    i=min(max(bisect.bisect_left(X,ms),1),len(X)-1);a,b=M[i-1],M[i];return a[1]+(b[1]-a[1])*(ms-a[0])/max(1,b[0]-a[0])
def at(p,t):
    T=K[p];i=min(bisect.bisect_left(T,t),len(T)-1);return S[p][T[i]]
K={p:sorted(S[p]) for p in S}
hits=[(tm(h[0]),)+h[1:] for h in H if h[2]=="beryl"]
best=None  # the record's clock against the log's: her Health in both must agree
for off in [x/10 for x in range(-600,601)]:
    e=0
    for h in hits[::max(1,len(hits)//60)]:
        z=at(0,h[0]+off+.1);e+=min(300,abs(z[3]-h[6]))
    if best is None or e<best[0]:best=(e,off)
off=best[1];print("clock offset",off,"mean miss %.0f Health"%(best[0]/len(hits[::max(1,len(hits)//60)])))
who=co.defaultdict(co.Counter)
for h in H:who[h[2]][h[1]]+=1
D=co.defaultdict(list)
for h in H:D[h[2]].append((tm(h[0])+off,h[3],h[4]))
twice={n for n,c in co.Counter(noun.values()).items() if c>1}
for r in R:
    print("R at %d:%02d"%divmod(int(r),60))
    for p in sorted(S):
        if team[p]!=1 or noun[p] in twice:continue
        a,b=at(p,r+.75),at(p,r+6.75);me=at(0,r+.75)
        near=math.hypot(a[1]-me[1],a[2]-me[2])
        if not a[0] or near>25:continue
        w=[x for x in D[noun[p]] if r+.75<x[0]<=r+6.75];sh={x[1] for x in w if x[1] in noun.values()};d=sum(x[2] for x in w)
        print("   %-18s Health %4.0f -> %4.0f of %4.0f %s| took %3.0f a second from %d shapers | healed %3.0f a second"%(noun[p],a[3],b[3],b[4],"" if b[0] else "DEAD ",d/6,len(sh),(b[3]-a[3]+d)/6))
# all her fights after 20 min: seconds with an enemy shaper's hit in the last 3 s
f=co.Counter();T=[t for t in K[0] if t>1200];hs=[x[0] for x in D["beryl"] if x[1] in noun.values()]
for t in T[::5]:
    z=S[0].get(t);y=at(0,t+1)
    if not z[0] or not y[0]:continue
    i=bisect.bisect_right(hs,t+1);k="fight" if i and hs[i-1]>t-3 else "calm";d=sum(x[2] for x in D["beryl"] if t<x[0]<=t+1)
    f[k]+=1;f[k+"d"]+=d;f[k+"h"]+=max(0,y[3]-z[3]+d) if z[3]<z[4]-5 else 0;f[k+"n"]+=z[3]<z[4]-5
for k in("fight","calm"):print(k,"%d s after 20 min | took %.0f a second | healed %.0f a second while hurt (%d s)"%(f[k],f[k+"d"]/max(1,f[k]),f[k+"h"]/max(1,f[k+"n"]),f[k+"n"]))
