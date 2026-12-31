from t8 import *
import kits, time, inspect
SPLIT0 = kits.enemy_damage_split
W, H, RV = ("warden",), ("hoplite",), ("ravager",)
FR = ["Hope","Order","Faith","Inevitability","Subjugation","Betrayal"]
B = [("FRIEND", FR), ("NEW off (Imp,Ven,Subj)", ["Hope","Inevitability","Ambition","Subjugation","Vengeance","Impulse"]), ("NEW def (Subj,Reb,Ven)", ["Hope","Inevitability","Ambition","Subjugation","Rebirth","Vengeance"]),
     ("MINE Unkillable", ["Defiance","Hope","Subjugation","Vibrance","Rebirth","Faith"])]
PT = {1:(9,660,3500,1.0),2:(11,900,6200,1.1),3:(13,1140,9000,1.2),4:(15,1420,12000,1.35),5:(16,1700,15000,1.5),6:(18,1980,17500,1.7)}
def r1(j):
    it, pas, n, h, ph, foes, o = j; lv, t, v, k = PT[n]
    kits.enemy_damage_split = (lambda: (ph, 1 - ph)) if ph is not None else SPLIT0
    if o: itm.PASSIVE_EFFECTS if False else None
    k = k * (1.35 / 1.7 if foes == 3 else 1)
    r = stand(setup("branson", items=it[:n], passive=pas, pol={"h": h}), lv, t, v, k=k, foes=foes, cap=90, dt=.05); r.pop("e"); return r
def cha(p, it, pas):
    o = []
    for used in (True, False):
        R = list(p.map(ch, [("branson", it, pas, {}, *s) for s in SW if s[0] == used])); o.append((sum(r[0] for r in R)/len(R)*100, sum(r[1] for r in R)/len(R)))
    return o
if __name__ == "__main__":
    t0 = time.time(); print("default split phys/magic", SPLIT0())
    with ProcessPoolExecutor(18) as p:
        print("BY ITEM COUNT, 70% on held, normal mix, 2 enemies (live / dmg 10 s / total)")
        for pas in (W, RV):
            for nm, it in B:
                R = list(p.map(r1, [(it, pas, n, .7, None, 2, 0) for n in range(1, 7)]))
                print(f" {pas[0]:7} {nm:23} {sum(itm.full_cost(x) for x in it)} " + " | ".join(f"{x['live']:4.1f} {x['ten']:4.0f} {x['dmg']:5.0f}" for x in R) + f"  sheet {R[-1]['sheet']} ults {R[-1]['ults']}")
        print("FULL BUILD, Warden: live/total dmg by share on held shield (h) and physical share")
        for n in (3, 6):
            for nm, it in B:
                J = [(it, W, n, h, ph, 2, 0) for h in (.5, .6, .7, .8) for ph in (.3, .5, .7, .9)]; R = list(p.map(r1, J)); a3 = list(p.map(r1, [(it, W, n, h, None, 3, 0) for h in (.5,.7)]))
                print(f" {n} it {nm:23} " + " || ".join(f"h{h}: " + " ".join(f"{R[4*i+q]['live']:.0f}" for q in range(4)) for i, h in enumerate((.5,.6,.7,.8))) + f" || avg live {sum(x['live'] for x in R)/16:.1f} total dmg {sum(x['dmg'] for x in R)/16:.0f} d10 {sum(x['ten'] for x in R)/16:.0f} | 3 foes {a3[0]['live']:.0f}, {a3[1]['live']:.0f}")
        print("CHASE (hook+taunt used | ready): % in reach, dmg")
        for nm, it in B: a, b = cha(p, it, W); print(f"  {nm:23} {a[0]:.0f}% {a[1]:.0f} | {b[0]:.0f}% {b[1]:.0f}")
        print("ONE SWAP in FRIEND (avg over h .5-.8 x phys .3-.9)")
        C = ["Vengeance","Defiance","Vibrance","Rebirth","Glory","Adamance","Equilibrium","Rampancy","Conquest","Fluidity","Ambition","Valor","Decay","Creation"]
        L = [(None, None, FR)] + [(o, c, [c if x == o else x for x in FR]) for o in FR for c in C]
        J = [(l[2], W, 6, h, ph, 2, 0) for l in L for h in (.5, .6, .7) for ph in (.3, .5, .7, .9)]; R = list(p.map(r1, J, chunksize=8)); m = 12
        T = [(sum(x['live'] for x in R[m*i:m*i+m])/m, sum(x['dmg'] for x in R[m*i:m*i+m])/m, sum(x['ten'] for x in R[m*i:m*i+m])/m, L[i][0], L[i][1]) for i in range(len(L))]
        print("  base", [round(x, 1) for x in T[0][:3]]); 
        for x in sorted(T[1:], key=lambda x: -x[0])[:9]: print(f"   live: {x[3]} -> {x[4]}: {x[0]:.1f} s, total {x[1]:.0f}, d10 {x[2]:.0f}")
        for x in sorted(T[1:], key=lambda x: -x[1])[:9]: print(f"   total: {x[3]} -> {x[4]}: {x[0]:.1f} s, total {x[1]:.0f}, d10 {x[2]:.0f}")
        for o in FR: q = max((x for x in T[1:] if x[3] == o), key=lambda x: x[0]*x[2]); print(f"   best for {o}: {q[4]} {q[0]:.1f} s total {q[1]:.0f} d10 {q[2]:.0f}")
    print(round(time.time() - t0), "s")
