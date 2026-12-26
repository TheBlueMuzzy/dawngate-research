# Longer fights: how much enemy damage he can take and still kill (1.0 = plain stats for the same Vim), by the enemy's Health
import sys,os,json,math
sys.path.insert(0,os.environ["PYLIBS"]); sys.path.insert(0,"tools")
import numpy as np, specialty_search as sp, search2 as s2, basic_builds as bb, late_game as lg
from knobs import KNOBS
HP=(1,2,3,4)
HY={"freia":{"D C Amb Vor":("Destruction","Conquest","Ambition","Voracity","Judgement","Valor"),"Amb C Vor J":("Ambition","Conquest","Voracity","Judgement","Finesse","Justice"),
 "Amb J C Vor":("Ambition","Judgement","Conquest","Voracity","Ruin","Finesse")},"salous":{"C J Amb Veng":("Conquest","Judgement","Ambition","Vengeance","Voracity","Ruin")}}
def one(setup,j,dt):
    KNOBS["dt"],KNOBS["enemy_magic_share"]=dt,j[5]; ref,ctx=j[1],j[2]; out=[]
    for hp in HP:
        c={"level":ctx["level"],"game_time_s":ctx["t"],"creature_kills":ctx["kills"],"enemy_vim":ctx["enemy_vim"],"hp_mult":float(hp)}
        c["dmg_mult"]=s2._calib(ref,c); x=sp.race(j[0],c,dt); r=lg.run_duel(j[0],c,"opener" if c["level"]>=6 else None); out.append((x,r["ttk"]))
    return out
if __name__=="__main__":
    sh=sys.argv[1]; sp.quiet(6); setup,curves=s2.shaper_setup(sh),bb.tree_curves(sh)[0]
    d=json.load(open(f"results/specialty_{sh}.json",encoding="utf8"))["finalists"]; B={n:tuple(f["order"]) for n,f in d.items()}|HY[sh]
    for a in (0.4,1.0):
        KNOBS["enemy_item_armor_mult"]=a; J=[];ix=[]
        for n,o in B.items():
            cps,js=s2.build_jobs(setup,list(o),curves,"long",sp.NEED,sp.CENTRE,(.025,))
            J+=[(setup,j,.025) for j in js]; ix.append((n,o,[c["weight"] for c in cps]))
        R=s2.pmap(one,J); rows=[]
        for q,(n,o,w) in enumerate(ix):
            r=R[q*6:q*6+6]; rows.append((n,o,[math.exp(np.average([math.log(x[h][0]) for x in r],weights=w)) for h in range(4)],[np.average([x[h][1] for x in r],weights=w) for h in range(4)]))
        print(f"\n{sh} armor x{a}: damage multiple survived with enemy Health x1 x2 x3 x4 | seconds")
        for n,o,x,t in sorted(rows,key=lambda r:-r[2][2]): print(f"  {n:12s}"," ".join(f"{v:.2f}" for v in x),"|"," ".join(f"{v:4.1f}" for v in t),">".join(o))
    sp.parallel.shutdown()
