from kits import *
import t7, time
from t7 import one, PT, W, H, RV
from concurrent.futures import ProcessPoolExecutor
def ch(j):
    sh, it, pas, pol, used, gap, move, chg = j; KNOBS["dt"] = .05
    e = sim.make_engine(dict(setup(sh, items=it, passive=pas, pol=dict(pol, r_hp=-1, aim=.8)), kills0=60), level=16, t=1500)
    if sh == "branson": e.charge = chg
    f = lg.make_enemy(16, 13000); f.immortal = f.credited = True; f.move = move; f.attack = 0
    e.enemies = [f]; e.enemy_shapers_near = 1; e.in_combat = True; e._last_max_hp = e.stats().max_hp; e.hp = e._last_max_hp; e.start_fight([f]); e.gap = gap
    if used: e.ready["Q"] = e.t + 99; e.taunt_at = e.t + 99
    s0 = e.t; near = 0
    while e.t < s0 + 6:
        e.step(.05, r_policy="opener"); f.hp = f.max_hp * .5; t = e.t; st = e.stats()
        if max(f.stunned_until, f.rooted_until) <= t:
            e.gap += max(0, f.move * (1 - (f.slow_pct if f.slow_until > t else 0)) - e.relentless(t)) * .05
        if e.gap > bk.ATTACK_RANGE and t >= e.cast_lock: e.gap = max(bk.ATTACK_RANGE, e.gap - (st.move + e.relentless(t)) * .05)
        near += e.gap <= bk.ATTACK_RANGE + 34
    return near / 120, e.dmg_dealt, e.dmg_dealt / f.max_hp
SW = [(u, g, m, c) for u in (True, False) for g in (100, 130, 200) for m in (385, 405, 425) for c in (20, 60, 90)]
base = ["Subjugation", "Rampancy", "Vengeance"]
CH = [(x, base + y) for x, y in (("nothing", []), ("Inevitability", ["Inevitability"]), ("Pursuit", ["Pursuit"]), ("Duress", ["Duress"]), ("Fluidity", ["Fluidity"]), ("Conquest", ["Conquest"]), ("Zeal", ["Zeal"]), ("Inev+Pursuit", ["Inevitability","Pursuit"]), ("Inev+Duress", ["Inevitability","Duress"]), ("Pursuit+Duress", ["Pursuit","Duress"]), ("Inev+Zeal", ["Inevitability","Zeal"]), ("Inev+Conquest", ["Inevitability","Conquest"]))]
FULL = [("branson","NoEsc",["Rampancy","Inevitability","Vengeance","Subjugation","Duress","Hope"]),("branson","NoEsc Conq",["Inevitability","Vengeance","Subjugation","Rampancy","Conquest","Hope"]),("branson","NoEsc Sub1",["Subjugation","Inevitability","Vengeance","Rampancy","Duress","Ambition"]),("branson","NoEsc Decay",["Inevitability","Vengeance","Subjugation","Decay","Conquest","Rampancy"])]
REF = [("basko",["Preservation","Strife","Hope","Conquest","Subjugation","Potency"],W),("petrus",["Decay","Judgement","Ambition","Adamance","Subjugation","Defiance"],RV),("desecrator",["Defiance","Rebirth","Order","Creation","Hope","Equilibrium"],W)]
def q(j):
    it, mo, pas, pt = j; n, lv, t, v, f, k = pt
    r = stand(setup("beryl", items=it[:n], passive=pas, max_order=mo, pol={"stance":"attack"}), lv, t, v, k=k, foes=f, cap=60, dt=.05)
    st = r["e"].stats(); r["iv"] = r["e"].casts; r.pop("e"); return r
QK = [["Vengeance","Fate","Glory","Betrayal","Subjugation","Hope"],["Vengeance","Fate","Subjugation","Finesse","Glory","Hope"],["Vengeance","Subjugation","Fate","Finesse","Betrayal","Rampancy"],["Glory","Vengeance","Fate","Subjugation","Finesse","Hope"],["Vengeance","Fate","Subjugation","Ruin","Rampancy","Hope"]]
if __name__ == "__main__":
    with ProcessPoolExecutor(20) as p:
        def avg(sh, it, pas, used):
            R = list(p.map(ch, [(sh, it, pas, {}, *s) for s in SW if s[0] == used])); n = len(R); return [sum(r[i] for r in R) / n for i in range(3)]
        print("STICKING on Subjugation+Rampancy+Vengeance, 27 chases each: hook+taunt already used | ready")
        for nm, it in CH:
            a, b = avg("branson", it, RV, True), avg("branson", it, RV, False); print(f"  {nm:15} used: in reach {a[0]*100:3.0f}% dmg {a[1]:5.0f} | ready: {b[0]*100:3.0f}% dmg {b[1]:5.0f} ({b[2]*100:.0f}% of him)")
        for sh, nm, it in FULL:
            a, b = avg(sh, it, RV, True), avg(sh, it, RV, False); r = list(p.map(one, [(sh, nm, it, RV, {}, x) for x in PT]))
            print(f"  FULL {nm:11} {' > '.join(it)} {sum(itm.full_cost(n) for n in it)} used {a[0]*100:.0f}% {a[1]:.0f} | ready {b[0]*100:.0f}% {b[1]:.0f} ({b[2]*100:.0f}%) | " + " | ".join(f"live {x['live']:.1f} d10 {x['ten']:.0f}" for x in r))
        for sh, it, pas in REF: b = avg(sh, it, pas, False); print(f"  REF {sh:10} ready {b[0]*100:.0f}% {b[1]:.0f} ({b[2]*100:.0f}%)")
        print("QUAKE")
        J = [(it, mo, RV, pt) for it in QK for mo in ("QEW","WQE","QWE") for pt in PT]; R = list(p.map(q, J))
        for i in range(0, len(J), 4): print(f"  {J[i][1]} {' > '.join(J[i][0])} {sum(itm.full_cost(n) for n in J[i][0])} | " + " | ".join(f"live {x['live']:4.1f} d10 {x['ten']:5.0f}" for x in R[i:i+4]) + f" up {R[i+2]['ps']:.1f}")
    # Conductor on paper: a level 18 ranged carry in Beryl's rings
    g, hs, pw, ad = .025 * 17, .5 * 60 / 100, 150, 60 + 2.6 * 17
    for up in (2, 3, 4): 
        rate = (1 + g + hs + .20 * up) / (1 + g + hs); print(f"carry, {up} Attack pillars: attacks x{rate:.2f}, with Harmony 20 + Hostility 15 Power and Furor: basic damage x{rate * 1.125 * (ad + pw + 35) / (ad + pw):.2f}")
