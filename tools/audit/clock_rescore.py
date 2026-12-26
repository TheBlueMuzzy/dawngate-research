import os,sys,json,time
sys.dont_write_bytecode=True
sys.path.insert(0,os.environ["PYLIBS"]); R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,R+"/tools")
import numpy as np
import playstyle_rework as pr, specialty_search as sp, search2 as s2, basic_builds as bb
from freia_rhythm import RHYTHM
from knobs import KNOBS
HUMAN=[(0.,0.),(300.,1586.),(600.,3623.),(900.,6136.),(1200.,8428.),(1500.,10585.),(1800.,12570.)]
DUR=json.load(open(R+"/data/human_clock.json",encoding="utf8"))["match_minutes"]          # match lengths in minutes
def alive(t): return np.mean([d*60>=t for d in DUR])
def weights(ts):                                                 # seconds each state is really played, over real match lengths
    out=[]
    for i,t in enumerate(ts):
        z=ts[i+1] if i+1<len(ts) else 3600
        out.append(np.mean([max(0,min(d*60,z)-t) for d in DUR]))
    return out
if __name__=="__main__":
    sp.quiet(4); coach=json.load(open(R+"/tools/live_coach/playstyles.json",encoding="utf8")); res={}
    for which in (sys.argv[1].split(",") if len(sys.argv)>1 else pr.STYLES):
        t0=time.time(); (judge,rule,seeds,page),(sh,style)=pr.STYLES[which],which.split(":")
        setup,curves=s2.shaper_setup(sh),bb.tree_curves(sh)[0]
        if page: setup=dict(setup,page=dict(page[0]),passive=page[1])
        sp.job,KNOBS["rework_judge"]=pr.job,sorted(judge); KNOBS["fight_rhythm"],KNOBS["enemy_item_armor_mult"]=RHYTHM,0.4
        f=json.load(open(f"{R}/results/rework_{sh}_{style}.json",encoding="utf8"))["finalists"]
        orders={tuple(v["order"]):n for n,v in f.items()}; now=next((tuple(s["full"]) for s in coach[sh] if s["id"]==style),None)
        if now: orders[now]="COACH"
        hc=dict(curves,vim=HUMAN); row={}
        for name,c in (("sim",curves),("human",hc)):
            T=sp.play({},setup,c,list(orders),[sp.CENTRE],sp.FINE)
            sc={}
            for o in orders:
                b=T[o][0]; w=[x[1] for x in b] if name=="sim" else weights([x[2] for x in b])
                sc[o]=(sum(ww*s2.combine(x[0],judge) for ww,x in zip(w,b))/sum(w), [round(x[2]/60,1) for x in b],[round(q/sum(w),2) for q in w])
            row[name]=sc
        rk=lambda n:sorted(orders,key=lambda o:-row[n][o][0])
        a,b=rk("sim"),rk("human"); rho=np.corrcoef([a.index(o) for o in orders],[b.index(o) for o in orders])[0,1]
        print(f"{which} n{len(orders)} rank agreement {rho:.2f} ({time.time()-t0:.0f} s)")
        for n,l in (("sim",a),("human",b)):
            o=l[0]; print(f"   best on {n} curve: {' > '.join(o)} [{orders[o]}] {row[n][o][0]:+.3f}")
        if now: print(f"   COACH: sim rank {a.index(now)+1} (gap {row['sim'][a[0]][0]-row['sim'][now][0]:.3f}), human rank {b.index(now)+1} (gap {row['human'][b[0]][0]-row['human'][now][0]:.3f}) buys sim {row['sim'][now][1]} human {row['human'][now][1]} weights sim {row['sim'][now][2]} human {row['human'][now][2]}",flush=True)
    sp.parallel.shutdown()
