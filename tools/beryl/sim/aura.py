import sys,math,collections as co
RK=lambda a,r:a[max(1,min(5,r))-1]
LIFE,HELD,REF,HEAL=[5,8,10,12,15],[2,2,3,4,5],[10,9,8,7,6],[2,4,7,11,16]
def go(f):
    S=co.defaultdict(list);C=[];P={}
    for l in open(f,encoding="latin1"):
        a=l.rstrip("\n").split("\t")
        if a[0]=="P":P[int(a[1])]=int(a[2])
        elif a[0]=="S":S[int(a[1])].append((int(a[2]),a[3]!="D",float(a[4]),float(a[5]),float(a[7]),float(a[8]),int(a[11])))
        elif a[0]=="C" and a[2]=="0" and a[5] in("ability","rankup"):C.append((int(a[1])/1000,a[5],int(a[7]),a[10],a[11]))
    T=sorted(S);rank={3:1,4:0,5:0,6:0};pil=[];held=2.;last=-9;lw=-9;lq=0;ev=iter(C);nx=next(ev,None);st=0;N=co.defaultdict(co.Counter);first={};seen={};presses=0;kind=co.Counter()
    for t in T:
        s=t/1000;held=min(RK(HELD,rank[3]),held+(s-lq)/RK(REF,rank[3])*1.15);lq=s;R=S[t];me=next((x for x in R if x[0]==0),None)
        while nx and nx[0]<=s:
            c,typ,b,x,y=nx;nx=next(ev,None)
            if typ=="rankup":rank[b]=rank.get(b,0)+1;first.setdefault(b,(c,me[6] if me else 0));continue
            if not me or not me[1]:continue
            if b==4 and rank[4] and c-lw>.12:st=(st+1)%3;lw=c;presses+=1;continue
            if x=="-":continue
            x,y=float(x),float(y)
            if b==3 and c-last>=.95 and held>=.9:
                last=c;held-=1;pil.append([x,y,c+.5,c+.5+RK(LIFE,rank[3]),st]);kind[st]+=1
                if len(pil)>RK(HELD,rank[3]):pil.pop(0)
            elif b==5 and pil:
                p=min(pil,key=lambda p:math.hypot(p[0]-x,p[1]-y))
                if math.hypot(p[0]-x,p[1]-y)<=5 and c>=p[2]:pil.remove(p)
            elif b==6:
                for i,p in enumerate(pil):
                    a=2*math.pi*i/len(pil);r=8.8 if len(pil)>1 else 0;p[0],p[1]=x+r*math.cos(a),y+r*math.sin(a)
        pil=[p for p in pil if p[3]>s]
        if not me or not me[1]:seen={};continue
        for p in pil:
            if s>=p[2] and math.hypot(me[2]-p[0],me[3]-p[1])<=10:seen[p[4]]=s
        if not rank[4]:continue
        on=[k for k,v in seen.items() if s-v<=3];h=RK(HEAL,rank[4]);miss=lambda z:max(0,z[5]-z[4])
        near=any(z[1] and P[z[0]]==2 and math.hypot(z[2]-me[2],z[3]-me[3])<=15 for z in R)
        fr=[z for z in R if z[1] and P[z[0]]==1 and z[0]!=0 and math.hypot(z[2]-me[2],z[3]-me[3])<=9]
        for k in ["all"]+(["enemy near"] if near else []):
            n=N[k];n["n"]+=1;n["st%d"%st]+=1;n["on"]+=bool(on);n["k%d"%len(on)]+=1
            if st==1:n["self"]+=min(h*.2,miss(me));n["ally"]+=sum(min(h*.2,miss(z)) for z in fr)
            if 1 in on:n["nself"]+=min(h*.2,miss(me));n["nally"]+=sum(min(h*.2,miss(z)) for z in fr)
    mn=T[-1]/60000;print("==",f[-19:-4],"%.0f min | first Q/W/E/R at level"%mn,{k:v[1] for k,v in first.items()},"| W presses %d (%.1f a min) | pillars dropped Speed/Heal/Attack %s"%(presses,presses/mn,[kind[i] for i in(0,1,2)]))
    for k,n in N.items():
        q=n["n"];m=q/300;print("  %-11s %4.0f s | personal aura now: Speed %.0f%% Heal %.0f%% Attack %.0f%% | NEW rule: on %.0f%% of the time, 2+ kinds %.0f%%, 3 kinds %.0f%% | Health it could heal a minute: now her %.0f, allies %.0f; new her %.0f, allies %.0f"%(k,q/5,100*n["st0"]/q,100*n["st1"]/q,100*n["st2"]/q,100*n["on"]/q,100*(n["k2"]+n["k3"])/q,100*n["k3"]/q,n["self"]/m,n["ally"]/m,n["nself"]/m,n["nally"]/m))
for f in sys.argv[1:]:go(f)
