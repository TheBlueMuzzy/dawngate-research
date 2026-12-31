"""Is Branson out of line? The same race for the other bruisers and for other ways to play him, at rising enemy strength."""
from stats_race import *
TK = ["Glory","Subjugation","Hope","Faith","Equilibrium","Decay"]; BRU = ["Vengeance","Decay","Subjugation","Judgement","Ambition","Hope"]
if __name__ == "__main__":
    with ProcessPoolExecutor(20) as p:
        def line(sh, it, pas, tag=""):
            o = []
            for n, f, k in ((1,1,1),(3,1,1),(3,2,1),(6,2,1),(6,2,1.7),(6,3,1),(6,3,1.35)):
                R = list(p.map(race, [(sh, it, pas, n, h, ph, f, None, k, tag) for h in HS for ph in PS])); o.append(f"{sum(x['win'] for x in R):2} {sum(x['T'] for x in R)/16:3.0f}s {sum(x['dps'] for x in R)/16:4.0f}")
            return " | ".join(o)
        print("wins of 16, seconds, his dps | 1it v1 | 3it v1 | 3it v2 | 6it v2 | 6it v2 x1.7 | 6it v3 | 6it v3 x1.35")
        for t in ("", "burst", "low", "qhold", "aim1", "best"): print(f"branson UN {t:8} {line('branson', UN, W, t)}")
        for t in ("", "burst", "best"): print(f"branson NW {t:8} {line('branson', NW, W, t)}")
        for nm, it, pas in (("tank items", TK, W), ("bruiser items", BRU, RV)):
            for sh in ("branson", "beryl", "basko", "petrus", "salous", "desecrator"): print(f"{nm:14} {sh:11} {line(sh, it, pas, 'burst' if sh == 'branson' and pas == RV else '')}")
