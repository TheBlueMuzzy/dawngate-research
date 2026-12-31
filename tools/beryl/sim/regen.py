# how fast her Health rises, by how many Heal sources are on her (pillars from her casts + the one she carries)
import sys,math,collections as co,statistics as st
f=sys.argv[1];RK=lambda a,r:a[max(1,min(5,r))-1];LIFE,HELD=[5,8,10,12,15],[2,2,3,4,5]
S=co.defaultdict(dict);C=[];Pw=[];E=[]
for l in open(f,encoding="latin1"):
    a=l.rstrip("\n").split("\t")
    if a[0]=="S":S[int(a[1])][int(a[2])]=(a[3]!="D",float(a[4]),float(a[5]),float(a[7]),float(a[8]),int(a[11]))
    elif a[0]=="C" and a[2]=="0" and a[5] in("ability","rankup"):C.append((int(a[1])/1000,a[5],int(a[7]),a[10],a[11]))
    elif a[0]=="E" and len(a)>3 and a[2]=="item" and a[3]=="0":E.append((int(a[1])/1000,a[4:]))
T=sorted(S);end=T[-1]/1000;rank={3:1,4:0,5:0,6:0};pil=[];last=lw=-9;state=0;seen=-9;hist=co.deque();B=co.defaultdict(list);time=co.Counter();gain=co.Counter();ult=-99;tw=co.Counter();it=iter(C);nx=next(it,None);U=[]
for t in T:
    s=t/1000;me=S[t].get(0)
    while nx and nx[0]<=s:
        c,typ,b,x,y=nx;nx=next(it,None)
        if typ=="rankup":rank[b]=rank.get(b,0)+1;continue
        if not me or not me[0]:continue
        if b==4 and rank[4] and c-lw>.12:state=(state+1)%3;lw=c;continue
        if x=="-":continue
        x,y=float(x),float(y)
        if b==3 and c-last>=1.45:
            last=c;pil.append([x,y,c+.5,c+.5+RK(LIFE,rank[3]),state])
            if len(pil)>RK(HELD,rank[3]):pil.pop(0)
        elif b==5 and pil:
            p=min(pil,key=lambda p:math.hypot(p[0]-x,p[1]-y))
            if math.hypot(p[0]-x,p[1]-y)<=5:pil.remove(p)
        elif b==6 and pil and c-ult>20:
            ult=c;U.append((c,[p[4] for p in pil]))
            for i,p in enumerate(pil):
                a=2*math.pi*i/len(pil);r=8.8 if len(pil)>1 else 0;p[0],p[1]=x+r*math.cos(a),y+r*math.sin(a)
    pil=[p for p in pil if p[3]>s]
    if not me or not me[0]:hist.clear();continue
    n=sum(1 for p in pil if p[4]==1 and s>=p[2] and math.hypot(me[1]-p[0],me[2]-p[1])<=10)
    if n:seen=s
    n+=(s-seen<=3 and rank[4]>0)
    hist.append((s,me[3],n))
    while hist[0][0]<s-1.01:hist.popleft()
    k=(int(s//300),n);tw[k]+=.2
    if len(hist)>=6 and all(h[2]==n for h in hist) and me[3]<me[4]-1 and all(hist[i+1][1]>=hist[i][1]-.5 for i in range(len(hist)-1)):
        B[k].append((hist[-1][1]-hist[0][1])/(hist[-1][0]-hist[0][0]))
        gain[k]+=0
print("match %d:%02d"%divmod(int(end),60),"| max Health by 5 min:",[round(S[min(T,key=lambda t:abs(t/1000-m*300))].get(0,(0,)*6)[4]) for m in range(1,int(end//300)+1)])
for k in sorted(tw):
    v=B.get(k,[])
    if k[1] or v:print("%2d-%2d min, %d sources: %4.0f s | rises a second, median %s most %s (n %d)"%(k[0]*5,k[0]*5+5,k[1],tw[k],round(st.median(v)) if v else "-",round(sorted(v)[int(len(v)*.9)]) if v else "-",len(v)))
print("ults (pillars 0 Speed 1 Heal 2 Attack):",[("%d:%02d"%divmod(int(c),60),k) for c,k in U])
