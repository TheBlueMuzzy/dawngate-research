"""
Starting items: every 500-Vim first buy, for all 6 junglers (asked by Muzzy, 2026-12-25).
First clear + his own pigs, both clear tactics, 3 time steps; Salous also with 5 other
ability orders, with his W's Haste switched off, and with two W/Q assumptions changed.
Health below 0 = he would have died (the sim lets the clear run on).

    python tools/starting_items.py <tools folder> <raw json out>  > results/starting_items.txt
"""
import os,sys,time,json,types
from unittest.mock import MagicMock
import importlib.util
# Drawing / solver libraries this test never calls: stand-ins only where they are not installed.
for m in ("scipy","scipy.optimize","scipy.ndimage","scipy.spatial","matplotlib","matplotlib.pyplot","matplotlib.patches","matplotlib.colors","matplotlib.lines","matplotlib.path","matplotlib.collections","matplotlib.patheffects","PIL","PIL.Image"):
    if isinstance(sys.modules.get(m.split(".")[0]), MagicMock) or importlib.util.find_spec(m.split(".")[0]) is None:
        sys.modules.setdefault(m, MagicMock())
sys.path.insert(0,sys.argv[1] if len(sys.argv)>1 else "")
import search2,sim,salous
from knobs import KNOBS
from concurrent.futures import ProcessPoolExecutor
V="Vitality Potion"
ST={"Resilience+3":("Resilience",3),"Life+3":("Life",3),"Power+3":("Power",3),"Hunger+1":("Hunger",1),"Time+2":("Time",2),"nothing+3":(None,3)}
# every shaper with a build: a new one joins this test by itself
SHAPERS=list(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data","suggested_builds.json"),encoding="utf-8"))["shapers"])
BASEW=list(salous.W_HASTE)
def one(j):
    sh,st,tac,dt,order,wh,kn=j
    KNOBS["dt"]=dt
    old={k:KNOBS[k] for k in kn}; KNOBS.update(kn)
    salous.W_HASTE[:]=BASEW if wh else [0]*5
    try:
        it,n=ST[st]; s=dict(search2.shaper_setup(sh),items=[it] if it else [],consumables=[V]*n,tactic=tac)
        if order: s["order"]=order
        r=sim.run_clear(s)
        o={k:r[k] for k in("clear_time","camps_time","hp_left","lowest_hp","max_hp","level","potions_left","dmg_taken","casts","died","vim")}
        o["fight"]=sum(x["end"]-x["start"] for x in r["log"])
        if not kn and wh:
            hp=max(.05,min(1,r["hp_left"]/r["max_hp"])); ap=sim.gank_approach(s,r["level"])
            for tag,h in(("full",None),("real",hp)):
                g=[(w,sim.run_gank(s,r["level"],v,None,approach=ap,start_health=h)) for v,w in sim.target_speeds()]
                for k in("pct","lost_pct","net"): o[f"g_{tag}_{k}"]=sum(w*x[k] for w,x in g)
        return j,o
    finally: KNOBS.update(old)
if __name__=="__main__":
    t=time.time(); D=(.05,.025,.0125); T=("all_in","one_by_one"); J=[]
    for sh in SHAPERS:
        J+=[(sh,s,tac,d,None,1,{}) for s in ST for tac in T for d in D]
    for o in("WQEWW","WEWQW","QWEWW","WQWEQ","QWEQQ"): J+=[("salous",s,tac,d,o,1,{}) for s in ST for tac in T for d in D]
    J+=[("salous",s,tac,d,None,0,{}) for s in ST for tac in T for d in D]
    for kn in({"salous_w_seal_break_s":1.0},{"salous_q_camp_hits":2}): J+=[("salous",s,tac,d,None,1,kn) for s in ST for tac in T for d in D]
    print(search2.shaper_setup("salous"),"dt",KNOBS["dt"],"W haste",BASEW,"W cd",salous.W_CD)
    with ProcessPoolExecutor(12) as p: R=list(p.map(one,J,chunksize=2))
    json.dump(R,open(sys.argv[2],"w"))
    G={}
    for j,o in R: G.setdefault((j[0],j[4] or "guide",j[5],str(j[6]),j[2],j[1]),[]).append(o)
    last=None
    for (sh,od,wh,kn,tac,st),v in G.items():
        h=(sh,od,wh,kn,tac)
        if h!=last: print("\n",*h); last=h
        m=lambda k:sum(x[k] for x in v)/len(v)
        rg=lambda k:f"{min(x[k] for x in v):.0f}..{max(x[k] for x in v):.0f}"
        e="" if "g_real_net" not in v[0] else f" gank full {m('g_full_pct'):.2f}/{m('g_full_lost_pct'):.2f} real net {m('g_real_net'):.3f}"
        print(f"{st:13} clear {m('clear_time'):6.1f} ({rg('clear_time')}) fight {m('fight'):6.1f} hp {m('hp_left'):5.0f} ({rg('hp_left')}) low {m('lowest_hp'):5.0f} ({rg('lowest_hp')}) max {m('max_hp'):.0f} L{v[0]['level']} taken {m('dmg_taken'):5.0f} pot {m('potions_left'):.1f} W {v[0]['casts'].get('W')}{e}")
    print("secs",round(time.time()-t))
