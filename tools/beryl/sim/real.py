import sys,math,collections as co
RK=lambda a,r:a[max(1,min(5,r))-1]
LIFE,HELD,REF=[5,8,10,12,15],[2,2,3,4,5],[10,9,8,7,6]
def go(f):
    S=co.defaultdict(list);C=[];P={};K=[]
    for l in open(f,encoding="latin1"):
        a=l.rstrip("\n").split("\t")
        if a[0]=="P":P[int(a[2-1])]=(a[6],int(a[2]))
        elif a[0]=="S":S[int(a[1])].append((int(a[2]),a[3]!="D",float(a[4]),float(a[5]),float(a[7]),float(a[8]),int(a[11]),float(a[13]),a[14]))
        elif a[0]=="C" and a[2]=="0" and a[5] in("ability","rankup"):C.append((int(a[1])/1000,a[5],int(a[7]),a[10],a[11]))
        elif a[0]=="E" and a[2]=="kill":K.append(a)
    T=sorted(S);print("==",f[-19:-4],"min %.0f"%(T[-1]/60000),"| keys",co.Counter((c[1][0],c[2]) for c in C).most_common(8))
    vim={m:sorted(((x[7],P[x[0]][0][:9],P[x[0]][1]) for x in S[min(T,key=lambda t:abs(t-m*60000))]),reverse=True) for m in(8,15,25,int(T[-1]/60000)) if m*60000<=T[-1]}
    for m,v in vim.items():
        me=[i for i,x in enumerate(v) if x[1][:5] in("beryl","muzil")][0];print("  vim at",m,"min: hers %.0f (place %d of 10), her team %s, enemies %s"%(v[me][0],me+1,[int(x[0]) for x in v if x[2]==1],[int(x[0]) for x in v if x[2]==2]))
    k=sum(1 for a in K if a[4]=="0");d=sum(1 for a in K if a[3]=="0");s=sum(1 for a in K if "0" in a[5].split(","));print("  kills/deaths/assists",k,d,s,"of team kills",sum(1 for a in K if 0<=int(a[4])<5))
    rank={3:1,4:0,5:0,6:0};pil=[];held=2.0;last=-9;lq=0;ev=iter(C);nx=next(ev,None);W=co.defaultdict(lambda:co.Counter());st=co.defaultdict(list);pops=[];lands=[];own=0
    for t in T:
        s=t/1000;q=rank[3];held=min(RK(HELD,q),held+(t/1000-lq)/RK(REF,q)*1.15);lq=s
        R=S[t];me=next((x for x in R if x[0]==0),None)
        while nx and nx[0]<=s:
            c,typ,b,x,y=nx;nx=next(ev,None)
            if typ=="rankup":rank[b]=rank.get(b,0)+1;continue
            if x=="-" or not me or not me[1]:continue
            x,y=float(x),float(y)
            if b==3 and c-last>=.95 and held>=.9:
                last=c;held-=1;pil.append([x,y,c+.5,c+.5+RK(LIFE,rank[3]),0])
                if len(pil)>RK(HELD,rank[3]):pil.pop(0)
            elif b==5 and pil:
                p=min(pil,key=lambda p:math.hypot(p[0]-x,p[1]-y))
                if math.hypot(p[0]-x,p[1]-y)<=5 and c>=p[2]:
                    pil.remove(p);h=[z for z in R if z[1] and P[z[0]][1]==2 and math.hypot(z[2]-p[0],z[3]-p[1])<=7]
                    pops.append((c,p[3]-c,len(h),RK(LIFE,rank[3])))
                    for z in h:st[z[0]].append(c)
            elif b==6:
                for i,p in enumerate(pil):
                    a=2*math.pi*i/len(pil);r=8.8 if len(pil)>1 else 0;p[0],p[1]=x+r*math.cos(a),y+r*math.sin(a)
        for p in pil:
            if not p[4] and s>=p[2]:p[4]=1;lands.append((s,sum(1 for z in R if z[1] and P[z[0]][1]==2 and math.hypot(z[2]-p[0],z[3]-p[1])<=7)))
        pil=[p for p in pil if p[3]>s]
        if not me or not me[1]:continue
        al=[z for z in R if z[1] and z[0]!=0];en=[z for z in al if P[z[0]][1]==2];fr=[z for z in al if P[z[0]][1]==1]
        near=[z for z in en if math.hypot(z[2]-me[2],z[3]-me[3])<=15];ph="lane <12m" if s<720 else "after";fl=[ph+" all"]+([ph+" enemy near"] if near else [])+([ph+" 3+ enemies near"] if len(near)>2 else [])
        up=[p for p in pil if p[4]];ins=lambda z,p:math.hypot(z[2]-p[0],z[3]-p[1])<=10
        bed=sum(ins(z,p) for z in al for p in up);
        for k in fl:
            w=W[k];w["n"]+=1;w["pil"]+=len(up);w["bed"]+=bed;w["bedmax"]=max(w["bedmax"],bed);w["res"]+=bed*(3+3*(me[6]-1)/19);w["fr"]+=sum(ins(z,p) for z in fr for p in up);w["en"]+=sum(ins(z,p) for z in en for p in up);w["selfin"]+=sum(ins(me,p) for p in up);w["ownfr"]+=sum(math.hypot(z[2]-me[2],z[3]-me[3])<=9 for z in fr);w["ownen"]+=sum(math.hypot(z[2]-me[2],z[3]-me[3])<=9 for z in en);w["hp"]+=me[4]/me[5]
    for k,w in W.items():
        n=w["n"];print("  %-24s %4.0fs pillars up %.1f | resist from passive avg %3.0f, most shaper-pillar pairs %d | ally-in-ring %.1f, enemy-in-ring %.1f, herself %.1f | own aura: allies %.1f enemies %.1f | Health %.0f%%"%(k,n/5,w["pil"]/n,w["res"]/n,w["bedmax"],w["fr"]/n,w["en"]/n,w["selfin"]/n,w["ownfr"]/n,w["ownen"]/n,100*w["hp"]/n))
    for nm,lo,hi in(("lane",0,720),("after",720,1e9)):
        L=[x for x in lands if lo<=x[0]<hi];O=[x for x in pops if lo<=x[0]<hi];mn=(min(hi,T[-1]/1000)-lo)/60
        if L:print("  %-5s pillars %.1f a min, landing hits a shaper %.0f%% (%.1f each) | Shatters %.1f a min, hit %.0f%%, avg enemies %.1f, 2+ %.0f%% | life left when shattered %.0f%%, last second %.0f%%"%(nm,len(L)/mn,100*sum(x[1]>0 for x in L)/len(L),sum(x[1] for x in L)/len(L),len(O)/mn,100*sum(x[2]>0 for x in O)/max(1,len(O)),sum(x[2] for x in O)/max(1,len(O)),100*sum(x[2]>1 for x in O)/max(1,len(O)),100*sum(x[1]/x[3] for x in O)/max(1,len(O)),100*sum(x[1]<1 for x in O)/max(1,len(O))))
    ch=co.Counter()
    for z,ts in st.items():
        i=0
        while i<len(ts):
            j=i
            while j+1<len(ts) and ts[j+1]-ts[j]<=2:j+=1
            ch[j-i+1]+=1;i=j+1
    print("  stuns in a row on one enemy (gap 2 s or less):",dict(sorted(ch.items())),"stun seconds a minute, all enemies together: %.1f"%(.75*sum(len(v) for v in st.values())/(T[-1]/60000)))
for f in sys.argv[1:]:go(f)
