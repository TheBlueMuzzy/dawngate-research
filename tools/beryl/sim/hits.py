import re,sys,json,bisect,collections as co,pickle,os
D="C:/Games/Beryl-Dev/game/Dawngate-Data/logs/hosts/2/";R=D+"matchrec_2_20261231-053329.txt"
C=json.load(open("C:/Games/Beryl-Dev/game/Dawngate-Data/data/content.json",encoding="utf8"))
def fnv(s,a=False):
    h=0x811C9DC5
    for c in s.lower().encode():
        if a:h^=c;h=h*0x01000193&0xffffffff
        else:h=h*0x01000193&0xffffffff;h^=c
    return "%08X"%h
N={}
for i in C["matchItems"]:
    for s in(i["name"],i["name"]+".Item"):
        for a in(0,1):N[fnv(s,a)]=i["name"]
AB={}
for s in"ability_Beryl_Basic ability_Beryl_Q_Pillar ability_Beryl_E_Explode ability_Beryl_R_Slam ability_Beryl_W_Aura modifier_Beryl_Passive modifier_Beryl_Q_Pillar".split():
    for a in(0,1):AB[fnv(s,a)]=s.replace("ability_Beryl_","")
rx=re.compile(r"^ *(\d+) \[ *\d+\] damage: (\w+) (\S+) <- (\w+) (\S+) ability (\w+) .*?-> initial ([\d.]+).*?dealt ([\d.]+); hp ([\d.]+) -> ([\d.]+)")
mt=re.compile(r"^ *(\d+) \[ *\d+\] stats match: running, match ([\d.]+) s")
def load():
    if os.path.exists("hits.pkl"):return pickle.load(open("hits.pkl","rb"))
    H=[];M=[]
    for l in open(D+"dgsim.log",encoding="latin1"):
        if "damage: " in l:
            m=rx.match(l)
            if m:H.append((int(m[1]),)+m.group(2,3,4,5,6)+tuple(map(float,m.group(7,8,9,10))))
        elif "stats match" in l:
            m=mt.match(l)
            if m:M.append((int(m[1]),float(m[2])))
    pickle.dump((H,M),open("hits.pkl","wb"));return H,M
H,M=load();X=[m[0] for m in M]
def tm(ms):
    i=min(max(bisect.bisect_left(X,ms),1),len(X)-1);a,b=M[i-1],M[i]
    return a[1]+(b[1]-a[1])*(ms-a[0])/max(1,b[0]-a[0])
if __name__=="__main__":
    print(len(H),"hits;",M[0],M[-1])
    print("items:",[("%d:%02d"%divmod(int(a[1])//1000,60),N.get(a[6],a[6]),a[8+0],a[9]) for a in(l.rstrip("\n").split("\t") for l in open(R,encoding="latin1") if l.startswith("E")) if a[2]=="item" and a[3]=="0" and a[5]=="purchase"])
    c=co.defaultdict(lambda:[0,0,set()])
    for h in H:
        if h[4]=="beryl.Noun":x=c[AB.get(h[5],h[5])];x[0]+=1;x[1]+=h[7];x[2].add(round(h[6]))
    for k,v in sorted(c.items(),key=lambda z:-z[1][1]):print(k,v[0],round(v[1]),"initial",sorted(v[2])[:4],"..",sorted(v[2])[-3:])
    print(co.Counter((h[1],h[2]) for h in H if h[2] in("beryl.Noun","desecrator.Noun","survivor.Noun","guardian.Noun","highhuntress.Noun","merchant_princess.Noun","creature.Noun","warden.Noun","artificer.Noun")))
