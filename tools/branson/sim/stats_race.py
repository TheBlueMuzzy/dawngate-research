"""The race of race.py for any shaper, and Branson with weaker stat blocks. bs = changed members of his base stats."""
from t10 import *
UN = ["Hope","Subjugation","Faith","Order","Inevitability","Betrayal"]; NW = ["Hope","Inevitability","Ambition","Subjugation","Vengeance","Rebirth"]
HS, PS = (.4, .5, .6, .7), (.3, .5, .7, .9)
EXTRA = {"burst": {"r": "burst"}, "low": {"r_hp": .3}, "qhold": {"q": "hold"}, "aim1": {"aim": 1.0}, "best": {"aim": 1.0, "r": "burst"}}
def race(j):
    sh, it, pas, n, h, ph, foes, mod, k, tag = (tuple(j) + ("",))[:10]; lv, t, v, _ = PT[n]; KNOBS["dt"] = .05; cls = sim.SHAPER_ENGINES[sh]; old = cls.BASE_STATS
    if mod: cls.BASE_STATS = mod(copy.deepcopy(old))
    try:
        su = dict(setup(sh, items=it[:n], passive=pas, pol=dict(EXTRA.get(tag, {}), h=h))) if sh in ("branson", "beryl") else setup(sh, items=it[:n], passive=pas)
        e = sim.make_engine(dict(su, kills0=60), level=lv, t=t)
        F = [lg.make_enemy(lv, v) for _ in range(foes)]; p0, m0 = 2 * ph, 2 * (1 - ph); a, p = F[0].attack * k, F[0].power * k; m = m0 * (a + p) / F[0].interval
        e.enemies, e.in_combat, e.grass_share, e.enemy_shapers_near = F, False, 0.0, foes
        e.out_of_combat_since = e.last_taken = e.t - 60; e.tick(0.0, e.stats()); e._last_max_hp = e.stats().max_hp; e.hp = top = e._last_max_hp; s0 = e.t
        for i, f in enumerate(F): f.immortal = False; f.credited = True; f.next_swing = s0 + i * f.interval / foes; f.attack, f.power = a * p0, p * p0
        e.start_fight(F)
        while e.hp > 0 and e.t < s0 + 120 and any(f.hp > 0 for f in F):
            e.step(.05, r_policy="opener")
            for f in F:
                if f.hp <= 0: continue
                if f.stunned_until > e.t: f.next_swing = max(f.next_swing, f.stunned_until)
                else: e.take_magic(m * .05, e.stats())
        T = e.t - s0
        return dict(T=T, win=not any(f.hp > 0 for f in F), dps=e.dmg_dealt / T, top=top, left=sum(max(0, f.hp) for f in F) / (foes * F[0].max_hp), ults=getattr(e, "ucount", 0))
    finally: cls.BASE_STATS = old

class Block:
    def __init__(s, hp=(515, 77), ar=(19, 3.4), mr=(33, 1), reg=(7.5, .65)): s.v = dict(health=hp, armor=ar, magic_resistance=mr, health_regen_per_5s=reg)
    def __call__(s, b):
        for k, (x, y) in s.v.items(): b[k] = {"base": x, "per_level": y}
        return b
BL = [("now (Basko's)", None), ("mage block", Block((450,67),(15,3.1),(33,0))), ("Dibs (softest shipped)", Block((440,65),(10,2.9),(33,0))),
      ("Health growth 77->60", Block(hp=(515,60))), ("Health growth 77->45", Block(hp=(515,45))), ("Health growth 77->30", Block(hp=(515,30))),
      ("Ar/MR growth 0", Block(ar=(19,0), mr=(33,0))), ("Ar 19+1.5 MR 25+0", Block(ar=(19,1.5), mr=(25,0))), ("no base Ar/MR at all", Block(ar=(0,0), mr=(0,0))),
      ("60 + Ar 1.5 MR 0", Block((515,60),(19,1.5),(33,0))), ("45 + Ar 1.5 MR 0", Block((515,45),(19,1.5),(33,0))), ("45 + Ar 0 MR 0", Block((515,45),(19,0),(33,0))), ("30 + Ar 0, MR 20+0", Block((515,30),(15,0),(20,0)))]
REF = [("basko",["Preservation","Strife","Hope","Conquest","Subjugation","Potency"],W),("petrus",["Decay","Judgement","Ambition","Adamance","Subjugation","Defiance"],RV),("salous",["Glory","Decay","Faith","Hope","Vengeance","Equilibrium"],W),("desecrator",["Defiance","Rebirth","Order","Creation","Hope","Equilibrium"],W),
       ("basko",UN,W),("petrus",UN,W),("salous",UN,W),("desecrator",UN,W),("basko",NW,W),("petrus",NW,W),("desecrator",NW,W)]
CASES = [(1,2),(3,2),(6,2),(1,1),(3,1),(6,1)]
def summary(p, sh, it, pas, mod):
    J = [(sh, it, pas, n, h, ph, f, mod, 1.0) for n, f in CASES for h in HS for ph in PS]; R = list(p.map(race, J, chunksize=8)); o = []
    for i in range(len(CASES)):
        r = R[16*i:16*i+16]; o.append(f"{sum(x['win'] for x in r):2}/16 {sum(x['T'] for x in r)/16:3.0f}s left {sum(x['left'] for x in r)/16:3.0%}")
    return " | ".join(o) + f" | HP {R[40]['top']:.0f} ults {sum(x['ults'] for x in R[32:48])/16:.1f}"
if __name__ == "__main__":
    import time; t0 = time.time()
    with ProcessPoolExecutor(20) as p:
        print("wins, fight length, enemy Health left | vs 2: 1, 3, 6 items | vs 1: 1, 3, 6 items")
        for sh, it, pas in REF: print(f"{sh:10} {it[0][:6]}..  {summary(p, sh, it, pas, None)}")
        for nm, it in (("Unkillable", UN), ("New player", NW)):
            print(nm)
            for lab, m in BL: print(f"  {lab:24} {summary(p, 'branson', it, W, m)}")
    print(round(time.time() - t0), "s")
