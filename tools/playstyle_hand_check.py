# Hand-made builds that follow his words more closely than the search winners, on the same tests (needs PYLIBS). python tools/playstyle_hand_check.py
import os,sys
R=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.environ["PYLIBS"]); sys.path.insert(0,R)
import numpy as np, playstyle_rework as pr
sp,s2,bb,K=pr.sp,pr.s2,pr.bb,pr.KNOBS
D,G,V,F,E,Ra="Decay","Glory","Vengeance","Faith","Equilibrium","Rampancy"
HAND={
"salous:dot-tank":[(G,"Defiance",D,"Hope","Oppression",V),(G,D,F,E,V,Ra),(D,G,F,E,V,Ra),(G,D,F,V,E,Ra),(G,D,F,"Hope",V,E)],
"basko:dot-tank":[(G,D,"Hope","Rebirth","Defiance",V),(G,D,F,E,V,Ra),(D,G,F,E,V,Ra),(G,D,F,"Hope",V,E),(G,D,"Passion","Valor",V,Ra)],
"desecrator:dot":[(G,"Defiance",D,"Hope",V,"Oppression"),(G,"Defiance",D,F,V,E),(G,"Defiance",D,V,E,Ra),(G,"Defiance",D,"Hope",V,E)],
"viridian:burst":[("Destruction","Conquest","Judgement","Passion","Potency","Dominance"),("Destruction","Conquest","Judgement","Dominance","Potency","Ambition"),("Destruction","Conquest","Judgement","Dominance","Potency","Passion"),("Destruction","Conquest","Judgement","Ambition","Potency","Dominance"),("Destruction","Judgement","Dominance","Pain","Potency","Ambition"),("Destruction","Conquest","Dominance","Judgement","Ambition","Passion"),("Destruction","Conquest","Judgement","Passion","Dominance","Ambition")],
}
if __name__=="__main__":
    for n in sorted({x for v in HAND.values() for o in v for x in o}|{"Preservation","Strife","Subjugation","Rebirth"}):
        print(n,{q:pr.stat(n,q) for q in ("Power","Haste","Mastery","Armor","Health","Lifedrain_pct") if pr.stat(n,q)}, [p["name"]+("*" if p.get("type")=="stacking" else "") for p in pr.itm.item(n)["passives"]])
    scen=s2.scenarios_grid(); w=np.array(s2.scen_weights(scen))
    for which,orders in HAND.items():
        sp.quiet(9)
        judge,rule,_,_=pr.STYLES[which]; sh=which.split(":")[0]
        setup,curves=s2.shaper_setup(sh),bb.tree_curves(sh)[0]
        sp.job=pr.job; K["rework_judge"]=sorted(judge); K["fight_rhythm"]=pr.RHYTHM
        print("##",which,list(judge)); cache={}; res={o:[] for o in orders}
        for a in sp.ARMOR:
            K["enemy_item_armor_mult"]=a
            T=sp.play(cache,setup,curves,orders,scen,sp.FINE)
            for o in orders: res[o].append([float(np.array([sp.score(b,j) for b in T[o]])@w) for j in [judge]+[{q:1} for q in judge]])
        for o in orders: print(" ".join(f"{r[0]:+.3f}" for r in res[o]),"|"," ".join(f"{x:+.2f}" for x in res[o][1][1:]),"| haste",round(pr.total(o,"Haste")),"legal",pr.legal(o),"rule",bool(rule(o)),"|"," > ".join(o),flush=True)
        sp.parallel.shutdown(); sp.parallel._POOL=None
