# Muzzy's own Viridian build (match of 2026-12-25) against the guide's, every judge, 27 situations. ~2 min: python tools/viridian_kill_vs_guide.py
import os,sys,json,time
from unittest.mock import MagicMock
if os.environ.get("PYLIBS"): sys.path.insert(0,os.environ["PYLIBS"])  # a folder with scipy, pillow and matplotlib, when Python has none
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import search2 as s2, basic_builds as bb
H=["Conquest","Ambition","Divinity","Passion","Dominance","Potency"]
G=["Conquest","Ambition","Creation","Subjugation","Betrayal","Equilibrium"]
C={"guide":G,"his":H,"2014 suggested":["Conquest","Passion","Divinity","Rage","Adamance","Subjugation"],
"his, Betrayal for Dominance":H[:4]+["Betrayal","Potency"],
"his, Equilibrium for Dominance":H[:4]+["Equilibrium","Potency"],
"his, Equilibrium for Potency":H[:5]+["Equilibrium"],
"his, Creation for Divinity":["Conquest","Ambition","Creation","Passion","Dominance","Potency"],
"his, Potency 3rd":["Conquest","Ambition","Potency","Passion","Divinity","Dominance"],
"guide, Divinity for Creation":["Conquest","Ambition","Divinity","Subjugation","Betrayal","Equilibrium"],
"guide, Passion for Subjugation":["Conquest","Ambition","Creation","Passion","Betrayal","Equilibrium"]}
NEED=("duel","gank","kill","reach")
if __name__=="__main__":
    t0=time.time();setup=s2.shaper_setup("viridian");curves=bb.tree_curves("viridian")[0];scen=s2.scenarios_grid();w=np.array(s2.scen_weights(scen))
    jobs,ix=[],[]
    for n,o in C.items():
        for si,sc in enumerate(scen):
            cps,j=s2.build_jobs(setup,o,curves,"viridian_basic",NEED,sc,s2.STEPS);ix.append((n,si,cps,len(jobs)));jobs+=j
    print("jobs",len(jobs),"scenarios",len(scen),"tie",s2.TIE,flush=True)
    res=s2.pmap(s2.eval_job,jobs);k=len(s2.STEPS);T={}
    for n,si,cps,a in ix:
        T.setdefault(n,{})[si]=[({q:float(np.mean([x[q] for x in res[a+i*k:a+(i+1)*k]])) for q in NEED},cp["weight"],cp["t"]) for i,cp in enumerate(cps)]
    def sc(n,si,weights,sel=slice(None)): r=T[n][si][sel];return sum(x[1]*s2.combine(x[0],weights) for x in r)/sum(x[1] for x in r)
    J={"basic":{"duel":1,"gank":1,"reach":.25},"duel":{"duel":1},"gank":{"gank":1},"kill":{"kill":1},"basic+kill":{"duel":1,"gank":1,"kill":1,"reach":.25}}
    for j,wt in J.items():
        print("\n==",j);g=np.array([sc("guide",i,wt) for i in range(len(scen))])
        for n in C:
            v=np.array([sc(n,i,wt) for i in range(len(scen))]);print(f"  {n:32s} mean {v@w:+.3f} worst {v.min():+.3f} vs guide {(v-g)@w:+.3f} better in {int((v>g).sum())}/{len(scen)}")
    print("\n== his minus guide (basic) by enemy strength / damage")
    for key in ("enemy","label","timing"):
        for val in dict.fromkeys(s[key] for s in scen):
            ii=[i for i,s in enumerate(scen) if s[key]==val];print("  ",key,val,*[f"{j} {np.mean([sc('his',i,wt)-sc('guide',i,wt) for i in ii]):+.3f}" for j,wt in J.items()])
    print("\n== per buy, average of all situations: guide | his")
    for b in range(6):
        f=lambda n:" ".join(f"{q} {np.mean([T[n][i][b][0][q] for i in range(len(scen))]):+.2f}" for q in NEED);print(b+1,round(T["guide"][0][b][2]/60,1),"min",f("guide"),"|",round(T["his"][0][b][2]/60,1),"min",f("his"))
    print(round(time.time()-t0),"s")
