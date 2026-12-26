"""Buff camps: which creature first? Patches a copy of tools/sim.py in memory only."""
import sys,os,time,types,re
from unittest.mock import MagicMock
for m in ("scipy","scipy.optimize","scipy.ndimage","scipy.spatial","matplotlib","matplotlib.pyplot","matplotlib.patches","matplotlib.colors","matplotlib.lines","matplotlib.path","matplotlib.collections","matplotlib.patheffects","PIL","PIL.Image"): sys.modules.setdefault(m,MagicMock())
T=sys.argv[1]; sys.path.insert(0,T)
MODE=["sim"]
def pick(self,angry,foes,default):
    mode=MODE[0]
    if mode=="sim" or self.gap is not None or getattr(self,"fight_camp_type",None)!="buff" or any(e.is_shaper for e in foes): return default
    big=max(foes,key=lambda e:e.max_hp); small=[e for e in foes if e.max_hp<800]
    if mode=="small_hold" and not small and getattr(self,"_vh",False):
        self._vh=False; self._force=True; self.vanquish(foes,"buff"); self._force=False
        if not big.alive: return big
    if not small or big.max_hp<800: return min(foes,key=lambda e:e.hp)
    if mode=="big": return big
    if mode=="weave" and big.hp>0.35*big.max_hp: return big
    return min(small,key=lambda e:e.hp)
src=open(os.path.join(T,"sim.py"),encoding="utf-8").read()
src,n1=re.subn(r"^( +)(tgt = min\(angry or foes, key=lambda e: e\.hp\).*)$",r"\1\2\n\1tgt = _pick(self, angry, foes, tgt)",src,flags=re.M)
src,n2=re.subn(r"^( +)(tgt = min\(fresh or pool, key=lambda e: e\.hp\))$",r"\1\2\n\1tgt = _pick(self, angry, foes, tgt)",src,flags=re.M)
a="            tgt = big\n        else:\n            tgt = min(angry or foes, key=lambda e: e.hp)\n            tgt = _pick(self, angry, foes, tgt)\n"
assert src.count(a)==1; src=src.replace(a,"            tgt = big\n        else:\n            tgt = min(angry or foes, key=lambda e: e.hp)\n        tgt = _pick(self, angry, foes, tgt)\n")
b='        if not KNOBS["vanquish"] or self.t < self.vanq_ready:\n            return 0.0\n'
assert src.count(b)==1 and n1==5 and n2==1,(n1,n2)
src=src.replace(b,b+'        if _MODE[0] == "small_hold" and camp_type == "buff" and not getattr(self, "_force", False):\n            self._vh = True\n            return 0.0\n')
sim=types.ModuleType("sim"); sim.__file__=os.path.join(T,"sim.py"); sim._pick=pick; sim._MODE=MODE; sys.modules["sim"]=sim
exec(compile(src,sim.__file__,"exec"),sim.__dict__)
import search2
from knobs import KNOBS
from concurrent.futures import ProcessPoolExecutor
MODES=("sim","small","small_hold","weave","big")
def one(j):
    sh,mode,tac,dt=j; MODE[0]=mode; KNOBS["dt"]=dt
    s=dict(search2.shaper_setup(sh),tactic=tac,items=["Power" if sh=="viridian" else "Resilience"],consumables=["Vitality Potion"]*3)
    r=sim.run_clear(s); L=r["log"]
    bf=sum(x["end"]-x["start"] for x in L if x["camp"].startswith("buff"))
    return j,(r["clear_time"],bf,r["hp_left"],r["lowest_hp"],r["dmg_taken"],r["potions_left"],r["level"])
if __name__=="__main__":
    t=time.time(); print("petrus target knob",KNOBS.get("petrus_basic_target"))
    J=[(sh,m,tac,d) for sh in ("basko","petrus","salous","freia","desecrator","viridian") for tac in("all_in","one_by_one") for m in MODES for d in(.05,.025,.0125)]
    with ProcessPoolExecutor(12) as p: R=list(p.map(one,J,chunksize=2))
    G={}
    for (sh,m,tac,d),v in R: G.setdefault((sh,tac,m),[]).append(v)
    for (sh,tac,m),v in G.items():
        k=lambda i:sum(x[i] for x in v)/3; g=lambda i:f"{min(x[i] for x in v):.0f}..{max(x[i] for x in v):.0f}"
        if m=="sim": print("\n"+sh,tac)
        print(f"  {m:10} clear {k(0):6.1f} ({g(0)}) buffcamps {k(1):5.1f}s hp {k(2):5.0f} ({g(2)}) low {k(3):5.0f} ({g(3)}) taken {k(4):5.0f} pots left {k(5):.1f} L{v[0][6]}")
    print("secs",round(time.time()-t))
