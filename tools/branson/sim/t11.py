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
        for n in (1, 2, 3, 4, 5, 6):
            for (nm, _), R in zip(B, grid(p, [b[1] for b in B], n)):
                print(f"{n} it {nm:23} avg live {A(R,'live'):5.1f} d10 {A(R,'ten'):5.0f} total {A(R,'dmg'):6.0f}" + ("" if n not in (3, 6) else "  live " + " || ".join(f"h{h}: " + " ".join(f"{R[4*i+q]['live']:.0f}" for q in range(4)) for i, h in enumerate(HS))))
        print("old W / new W, full build, h .6, 50% phys:"); 
        for nm, it in B: o, w = p.map(r2, [(it, 6, .6, .5, 2, {"oldw": 1}), (it, 6, .6, .5, 2, {})]); print(f"  {nm:23} {o['live']:.1f} s {o['ults']} ults -> {w['live']:.1f} s {w['ults']} ults")
        print("Order's 20% on all / half / none of the physical:", [round(sum(x['live'] for x in p.map(ro, [(FR, 6, h, ph, 2, {}, v) for h in HS for ph in PS])) / 16, 1) for v in (.2, .1, 0)])
        O = [list(q) for q in itertools.permutations(FR) if q.index("Subjugation") < 4 and q.index("Hope") < 5]
        O = O[::3]; J = [(o, n, h, .5, 2, {}) for o in O for n in (1, 2, 3, 4) for h in (.5, .7)]; R = list(p.map(r2, J, chunksize=16))
        T = sorted(((sum(min(x['live'], 60) for x in R[8*i:8*i+8]) / 8, sum(x['ten'] for x in R[8*i:8*i+8]) / 8, O[i]) for i in range(len(O))), key=lambda x: -x[0])
        q = list(p.map(r2, [(FR, n, h, .5, 2, {}) for n in (1, 2, 3, 4) for h in (.5, .7)])); print("ORDER, items 1-4: his", round(sum(min(x['live'],60) for x in q)/8, 1), round(sum(x['ten'] for x in q)/8), "best:"); [print("  ", round(a, 1), round(b), " > ".join(c)) for a, b, c in T[:5]]
        L = [("base", FR)] + [(f"{o} -> {c}", [c if x == o else x for x in FR]) for o in FR for c in ("Glory","Decay","Adamance","Vengeance","Vibrance","Rebirth","Ambition","Conquest","Fluidity","Defiance")]
        T = [(A(R, 'live'), A(R, 'ten'), A(R, 'dmg'), l[0]) for l, R in zip(L, grid(p, [l[1] for l in L], 6))]
        print("SWAPS base", [round(x) for x in T[0][:3]]); [print(f"   {a:.1f} s d10 {b:.0f} total {c:.0f}  {l}") for a, b, c, l in sorted(T[1:], key=lambda x: -x[0])[:7]]; print("   by d10 (at most 10% less life)"); [print(f"   {a:.1f} s d10 {b:.0f} total {c:.0f}  {l}") for a, b, c, l in sorted([x for x in T[1:] if x[0] > .9 * T[0][0]], key=lambda x: -x[1])[:7]]
    print(round(time.time() - t0), "s")
