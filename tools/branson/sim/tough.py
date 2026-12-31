"""Toughness only: seconds alive against enemies who never die, same items for everyone, and Branson with weaker stat blocks."""
from stats_race import *
import stats_race as sr, inspect
src = inspect.getsource(sr.race).replace("f.immortal = False", "f.immortal = True").replace("            for f in F:", "            for f in F: f.hp = f.max_hp * .6" + chr(10) + "            for f in F:").replace("def race(", "def tough(")
exec(src, globals())
if __name__ == "__main__":
    C = [(1,1),(3,1),(3,2),(6,2),(6,3)]
    TK = ["Glory","Subjugation","Hope","Faith","Equilibrium","Decay"]
    PICK = [BL[i] for i in (0, 1, 3, 4, 7, 9, 10)]
    with ProcessPoolExecutor(20) as p:
        def line(sh, it, mod=None):
            o = []
            for n, f in C:
                R = list(p.map(tough, [(sh, it, W, n, h, ph, f, mod, 1.0, "") for h in HS for ph in PS])); T = [x["T"] for x in R]
                by = [sum(T[4*i:4*i+4]) / 4 for i in range(4)]
                o.append(f"{sum(T)/16:4.0f} ({by[0]:3.0f}-{by[3]:3.0f}) dps {sum(x['dps'] for x in R)/16:4.0f}")
            return " | ".join(o)
        print("seconds alive, average (40% on the held shield - 70%), max 120 | 1it v1 | 3it v1 | 3it v2 | 6it v2 | 6it v3")
        for nm, it in (("UN", UN), ("NW", NW), ("TK", TK)):
            for sh in ("branson", "beryl", "basko", "petrus", "salous", "desecrator"): print(f"{nm} {sh:10} {line(sh, it)}", flush=True)
        for nm, it in (("UN", UN), ("NW", NW)):
            for lab, m in PICK[1:]: print(f"{nm} {lab:22} {line('branson', it, m)}", flush=True)
