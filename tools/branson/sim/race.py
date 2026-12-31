"""Branson against one or two even enemies who can die: their damage a second (raw and what gets through), his, his healing, who falls first."""
from t10 import *
UN = ["Hope","Subjugation","Faith","Order","Inevitability","Betrayal"]; NW = ["Hope","Inevitability","Ambition","Subjugation","Vengeance","Rebirth"]
HS, PS = (.4, .5, .6, .7), (.3, .5, .7, .9)
_in0 = kits.Branson._in
def _in(s, f, raw, st, shaper):
    a = s.hp; _in0(s, f, raw, st, shaper); s.raw_in = getattr(s, "raw_in", 0) + raw; s.took = getattr(s, "took", 0) + a - s.hp
kits.Branson._in = _in
def race(j):
    it, n, h, ph, foes, mortal, boost = j; lv, t, v, k = PT[n]; k = k if boost else 1.0; KNOBS["dt"] = .05
    e = sim.make_engine(dict(setup("branson", items=it[:n], passive=W, pol={"h": h}), kills0=60), level=lv, t=t)
    F = [lg.make_enemy(lv, v) for _ in range(foes)]; p0, m0 = 2 * ph, 2 * (1 - ph); a, p = F[0].attack * k, F[0].power * k; m = m0 * (a + p) / F[0].interval
    e.enemies, e.in_combat, e.grass_share, e.enemy_shapers_near = F, False, 0.0, foes
    e.out_of_combat_since = e.last_taken = e.t - 60; e.tick(0.0, e.stats()); e._last_max_hp = e.stats().max_hp; e.hp = top = e._last_max_hp; s0 = e.t
    for i, f in enumerate(F): f.immortal = not mortal; f.credited = True; f.next_swing = s0 + i * f.interval / foes; f.attack, f.power = a * p0, p * p0
    e.start_fight(F); first = None; both = 0; e.raw_in = e.took = 0; at = None
    while e.hp > 0 and e.t < s0 + 120 and any(f.hp > 0 for f in F):
        e.step(.05, r_policy="opener"); live = [f for f in F if f.hp > 0]
        for f in live:
            if not mortal: f.hp = f.max_hp * .6
            if f.stunned_until > e.t: f.next_swing = max(f.next_swing, f.stunned_until)
            else: e.take_magic(m * .05, e.stats())
        if len(live) < foes and first is None: first = e.t - s0; at = (e.raw_in, e.took, e.dmg_dealt)
    T = e.t - s0; q = at or (e.raw_in, e.took, e.dmg_dealt); tq = first or T
    return dict(T=T, win=not any(f.hp > 0 for f in F), first=first, left=max(0, e.hp) / top, raw=q[0] / tq, took=q[1] / tq, dps=q[2] / tq, tookall=e.took / T, dpsall=e.dmg_dealt / T, heal=(e.took - (top - max(0, e.hp))) / T, ehp=F[0].max_hp, frac=sum(max(0, f.hp) for f in F) / (foes * F[0].max_hp), top=top, one=2 * (a + p) / F[0].interval)
if __name__ == "__main__":
    with ProcessPoolExecutor(18) as p:
        for boost in (0, 1):
          print('ENEMIES', 'boosted (stress test)' if boost else 'at their normal strength')
          for foes in (2, 1):
              for n in (1, 3, 6):
                  for nm, it in (("Unkillable", UN), ("New player", NW)):
                      R = list(p.map(race, [(it, n, h, ph, foes, True, boost) for h in HS for ph in PS])); A = lambda k: sum(x[k] for x in R) / 16
                      byh = " ".join(f"{HS[i]:.0%}:{sum(x['win'] for x in R[4*i:4*i+4])}/4" for i in range(4))
                      kills = [x["first"] for x in R if x["first"]]
                      print(f"{foes} foes {n} it {nm:10} | each raw {A('one'):4.0f} all {A('one')*foes:5.0f} (landed {A('raw'):5.0f}) | until 1st kill: through {A('took'):4.0f} (each {A('took')/foes:4.0f}), his dps {A('dps'):4.0f} | whole: through {A('tookall'):4.0f} heal {A('heal'):4.0f} | his Health {A('top'):.0f}, each enemy {A('ehp'):.0f} | wins {sum(x['win'] for x in R)}/16 ({byh}) | first kill {len(kills)}/16 at {sum(kills)/max(1,len(kills)):.0f} s | fight {A('T'):.0f} s | enemies left {A('frac'):.0%}, his left {A('left'):.0%}")
