from kits import *
import kits, time
from concurrent.futures import ProcessPoolExecutor
W, H, RV = ("warden",), ("hoplite",), ("ravager",)
PT = [(1,9,660,3500,2,1.0),(3,13,1140,9000,2,1.2),(6,18,1980,17500,2,1.7),(6,18,1980,17500,3,1.35)]
# chase items the sim lacks: slows by hit type, Duress
_od = sim.Engine.on_damage
def od(s, tgt, dmg, kind, tag, st):
    _od(s, tgt, dmg, kind, tag, st); it = s.setup.get("items", []); t = s.t
    if "Inevitability" in it:
        p = .45 if tag == "basic" else .15
        if not (tgt.slow_until > t and tgt.slow_pct > p): tgt.slow_until, tgt.slow_pct = t + 1, p
    if "Duress" in it and t >= getattr(tgt, "dfree", -1) and t >= getattr(tgt, "dnext", -1):
        tgt.dnext = t + .75; tgt.dn = (getattr(tgt, "dn", 0) if t < getattr(tgt, "dend", -1) else 0) + 1; tgt.dend = t + 4
        if tgt.dn >= 3: tgt.dn = 0; tgt.rooted_until = max(tgt.rooted_until, t + 1.5); tgt.dfree = t + 6; s.roots = getattr(s, "roots", 0) + 1
sim.Engine.on_damage = od
def one(j):
    sh, nm, it, pas, pol, (n, lv, t, v, f, k) = j
    r = stand(setup(sh, items=it[:n], passive=pas, pol=pol), lv, t, v, k=k, foes=f, cap=60, dt=.05); r.pop("e"); return r
def chase(j):
    """Contact at 3 m; an equal-level enemy with items (can't die) runs for 8 s at 400. Share of the time he is in reach, damage, s of root/stun."""
    sh, it, pas, pol, lv, vim = j; KNOBS["dt"] = .05
    e = sim.make_engine(dict(setup(sh, items=it, passive=pas, pol=dict(pol, r_hp=-1, aim=1)), kills0=60), level=lv, t=1500)
    if sh == "branson": e.charge = 50.0
    f = lg.make_enemy(lv, vim); f.immortal = f.credited = True; f.move = 400; f.attack = 0; hp = f.max_hp
    e.enemies = [f]; e.gap = 100.0; e.enemy_shapers_near = 1; e.in_combat = True; e._last_max_hp = e.stats().max_hp; e.hp = e._last_max_hp; e.start_fight([f]); e.gap = 100.0
    s0 = e.t; near = 0; gone = 0
    while e.t < s0 + 8:
        e.step(.05, r_policy="opener"); f.hp = f.max_hp * .5; t = e.t; st = e.stats()
        if t - s0 > .4 and max(f.stunned_until, f.rooted_until) <= t:
            sp = f.move * (1 - (f.slow_pct if f.slow_until > t else 0)); sp = max(0, sp - e.relentless(t)); e.gap += sp * .05
        if e.gap > bk.ATTACK_RANGE and t >= e.cast_lock: e.gap = max(bk.ATTACK_RANGE, e.gap - (st.move + e.relentless(t)) * .05)
        near += e.gap <= bk.ATTACK_RANGE + 1; gone = max(gone, e.gap)
    return near / 160, e.dmg_dealt / hp, e.gap / 34, getattr(e, "roots", 0), e.dmg_dealt
B = [
 ("Unkillable", ["Defiance","Hope","Subjugation","Rebirth","Faith","Valor"], W, {"r_hp":.35}),
 ("Unkillable Vib", ["Defiance","Hope","Subjugation","Vibrance","Rebirth","Faith"], W, {"r_hp":.35}),
 ("Unkillable Emp", ["Defiance","Hope","Subjugation","Vibrance","Empathy","Rebirth"], W, {"r_hp":.35}),
 ("No Escape M", ["Rampancy","Inevitability","Vengeance","Subjugation","Pursuit","Duress"], RV, {}),
 ("No Escape I", ["Inevitability","Vengeance","Subjugation","Duress","Rampancy","Hope"], RV, {}),
 ("No Escape P", ["Pursuit","Vengeance","Subjugation","Duress","Rampancy","Hope"], RV, {}),
 ("No Escape C", ["Conquest","Inevitability","Subjugation","Vengeance","Rampancy","Ambition"], RV, {}),
 ("Shrapnel", ["Vengeance","Fate","Subjugation","Betrayal","Zeal","Hope"], RV, {}),
 ("Shrapnel2", ["Vengeance","Fate","Betrayal","Resonance","Ambition","Subjugation"], RV, {}),
 ("Shrapnel3", ["Fate","Vengeance","Subjugation","Ruin","Betrayal","Hope"], RV, {}),
 ("Avalanche", ["Adamance","Subjugation","Vengeance","Preservation","Hope","Oppression"], H, {}),
 ("Avalanche G", ["Adamance","Subjugation","Glory","Preservation","Hope","Oppression"], H, {}),
]
Y = [
 ("Demolition", ["Decay","Glory","Adamance","Subjugation","Judgement","Preservation"], H, {"mode":"bomber"}),
 ("Demolition Haste", ["Decay","Pursuit","Subjugation","Chaos","Glory","Judgement"], W, {"mode":"bomber"}),
 ("Demolition Dur", ["Decay","Glory","Subjugation","Duress","Pestilence","Adamance"], W, {"mode":"bomber"}),
 ("Conductor", ["Harmony","Furor","Subjugation","Influence","Hostility","Hope"], W, {"stance":"attack"}),
 ("Conductor P", ["Harmony","Furor","Pestilence","Hostility","Subjugation","Adamance"], W, {"stance":"attack"}),
 ("Quake", ["Vengeance","Fate","Glory","Betrayal","Subjugation","Hope"], RV, {"stance":"attack"}),
 ("Quake2", ["Vengeance","Fate","Betrayal","Resonance","Subjugation","Ruin"], RV, {"stance":"attack"}),
 ("Quake3", ["Vengeance","Fate","Subjugation","Glory","Ruin","Rampancy"], RV, {"stance":"attack"}),
 ("Quake Finesse", ["Vengeance","Fate","Finesse","Betrayal","Subjugation","Glory"], RV, {"stance":"attack"}),
]
REF = [("basko","HIS",["Preservation","Strife","Hope","Conquest","Subjugation","Potency"],W,{}),("petrus","HIS",["Decay","Judgement","Ambition","Adamance","Subjugation","Defiance"],RV,{}),("salous","HIS",["Glory","Decay","Faith","Hope","Vengeance","Equilibrium"],W,{}),("desecrator","HIS",["Defiance","Rebirth","Order","Creation","Hope","Equilibrium"],W,{})]
SAME = {"tank":(["Glory","Subjugation","Hope","Faith","Equilibrium","Decay"],W),"bruiser":(["Vengeance","Decay","Subjugation","Judgement","Ambition","Hope"],RV)}
def knob(j):
    lab, kw, rest = j; F = {}
    src = Branson.choose_and_act; it, pas = SAME["tank"]
    pool, cost, heal = kw.get("pool",1), kw.get("cost",1), kw.get("heal",1)
    o_h, o_s, o_i = Branson.heal, Branson.stats, Branson._in
    class B2(Branson):
        def heal(s, a): super().heal(a * (heal if s.spin else 1))
        def stats(s):
            st = super().stats()
            cut = (1 - pool) * s.pool; s.pool -= cut; st.armor -= cut * (.5 if s.spin else 1); st.mr -= cut * .5 if s.spin else 0; return st
        def _in(s, f, raw, st, sh):
            c = s.charge; super()._in(f, raw, st, sh)
            if s.charge > c and c < 100: s.charge = c + (s.charge - c) / cost
    sim.SHAPER_ENGINES["branson"] = B2; r = one(("branson","",it,pas,{"h":rest[1]},rest[0])); sim.SHAPER_ENGINES["branson"] = Branson; return r
if __name__ == "__main__":
    t0 = time.time()
    with ProcessPoolExecutor(20) as p:
        A = [("branson",)+b for b in B] + [("beryl",)+b for b in Y] + REF
        J = [a + (q,) for a in A for q in PT]; R = list(p.map(one, J)); C = list(p.map(chase, [(a[0], a[2][:n], a[3], a[4], lv, v) for a in A for n, lv, v in ((3,13,9000),(6,18,17500))]))
        for i, a in enumerate(A):
            r = R[4*i:4*i+4]; c = C[2*i:2*i+2]
            print(f"{a[0][:7]} {a[1]:16} {sum(itm.full_cost(n) for n in a[2])} | " + " | ".join(f"live {x['live']:4.1f} d10 {x['ten']:5.0f} all {x['dmg']:6.0f}" for x in r) + f" | up {r[2]['ps']:.1f} cc {r[2]['cc']:.0f} ults {r[2]['ults']} | CHASE " + " ; ".join(f"near {x[0]*100:3.0f}% dmg {x[4]:5.0f}={x[1]*100:3.0f}% end {x[2]:4.1f}m" for x in c) + f" {r[2]['sheet']}")
        print("\nSAME ITEMS, live/d10 at 1,3,6 items (2 enemies)")
        G = [(sh, k) for k in SAME for sh in ("basko","petrus","salous","desecrator","branson","branson50","beryl")]
        J = [((sh.replace("50",""), k, SAME[k][0], SAME[k][1], {"h":.5} if "50" in sh else {}, q)) for sh, k in G for q in PT[:3]]
        R = list(p.map(one, J))
        for i, (sh, k) in enumerate(G): print(f"  {k:8} {sh:10} " + " | ".join(f"live {x['live']:4.1f} d10 {x['ten']:5.0f} cc {x['cc']:.0f}" for x in R[3*i:3*i+3]))
        print("\nKNOBS (same tank items)")
        KN = [("as is",{}),("heal x.75",{"heal":.75}),("heal x.5",{"heal":.5}),("charge x1.33 harder",{"cost":1.33}),("charge x1.67 harder",{"cost":1.67}),("pool 75%",{"pool":.75}),("heal .75+cost1.33",{"heal":.75,"cost":1.33}),("heal .6+cost1.5",{"heal":.6,"cost":1.5})]
        J = [(l, kw, (q, h)) for l, kw in KN for q in PT[1:3] for h in (.7,.5)]; R = list(p.map(knob, J))
        for i, (l, _) in enumerate(KN): print(f"  {l:22} " + " | ".join(f"live {x['live']:4.1f} ults {x['ults']}" for x in R[4*i:4*i+4]) + "   (3 it held70, held50; 6 it held70, held50)")
    print(round(time.time() - t0), "s")
