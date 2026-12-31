from t10 import *
import itertools
def r2(j):
    it, n, h, ph, foes, pol = j; lv, t, v, k = PT[n]
    kits.enemy_damage_split = lambda: (2 * ph, 2 * (1 - ph))
    if foes == 3: k *= 1.35 / 1.7
    r = stand(setup("branson", items=it[:n], passive=W, pol=dict(pol, h=h)), lv, t, v, k=k, foes=foes, cap=90, dt=.05); r.pop("e"); return r
def ro(j):
    itm.FX["Toughness III"] = ("basic_dr2", j[-1]); return r2(j[:-1])
HS, PS = (.4, .5, .6, .7), (.3, .5, .7, .9)
def grid(p, its, n, pol={}):
    J = [(it, n, h, ph, 2, pol) for it in its for h in HS for ph in PS]; R = list(p.map(r2, J, chunksize=4)); return [R[16*i:16*i+16] for i in range(len(its))]
A = lambda R, k: sum(x[k] for x in R) / len(R)
if __name__ == "__main__":
    t0 = time.time()
    with ProcessPoolExecutor(18) as p:
        O = [list(q) for q in itertools.permutations(FR) if q.index("Subjugation") < 4 and q.index("Hope") < 5]
        O = O[::3]; J = [(o, n, h, .5, 2, {}) for o in O for n in (1, 2, 3, 4) for h in (.5, .7)]; R = list(p.map(r2, J, chunksize=16))
        T = sorted(((sum(min(x['live'], 60) for x in R[8*i:8*i+8]) / 8, sum(x['ten'] for x in R[8*i:8*i+8]) / 8, O[i]) for i in range(len(O))), key=lambda x: -x[0])
        G2=[("Hope > Subj > Faith > Order > Inev > Betr",["Hope","Subjugation","Faith","Order","Inevitability","Betrayal"]),("Subj > Hope > Faith > Order > Inev > Betr",["Subjugation","Hope","Faith","Order","Inevitability","Betrayal"]),("NEW, Subj first",["Subjugation","Inevitability","Hope","Ambition","Rebirth","Vengeance"]),("NEW, Hope Inev Subj",["Hope","Inevitability","Subjugation","Rebirth","Vengeance","Ambition"])]
        for l,it in G2:
            print("  by items", l, [f"{A(R[0],chr(108)+chr(105)+chr(118)+chr(101)):.0f}s/{A(R[0],chr(116)+chr(101)+chr(110)):.0f}" for R in [grid(p,[it],n) for n in range(1,7)]])
        q = list(p.map(r2, [(FR, n, h, .5, 2, {}) for n in (1, 2, 3, 4) for h in (.5, .7)])); print("ORDER, items 1-4: his", round(sum(min(x['live'],60) for x in q)/8, 1), round(sum(x['ten'] for x in q)/8), "best:"); [print("  ", round(a, 1), round(b), " > ".join(c)) for a, b, c in T[:5]]
        L = [("base", FR)] + [(f"{o} -> {c}", [c if x == o else x for x in FR]) for o in FR for c in ("Impulse","Glory","Decay","Adamance","Vengeance","Vibrance","Rebirth","Ambition","Conquest","Fluidity","Defiance")]
        T = [(A(R, 'live'), A(R, 'ten'), A(R, 'dmg'), l[0]) for l, R in zip(L, grid(p, [l[1] for l in L], 6))]
        print("SWAPS base", [round(x) for x in T[0][:3]]); [print(f"   {a:.1f} s d10 {b:.0f} total {c:.0f}  {l}") for a, b, c, l in sorted(T[1:], key=lambda x: -x[0])[:7]]; print("   by d10 (at most 10% less life)"); [print(f"   {a:.1f} s d10 {b:.0f} total {c:.0f}  {l}") for a, b, c, l in sorted([x for x in T[1:] if x[0] > .9 * T[0][0]], key=lambda x: -x[1])[:7]]
    print(round(time.time() - t0), "s")
