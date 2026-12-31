"""Branson and Beryl on top of the repo's sim engine (scratch only). Numbers = their live .lua scripts, 2026-12-30."""
import os, sys, math, copy
sys.dont_write_bytecode = True
R = "C:/Users/joebr/Documents/dev/research/dawngate"
sys.path[:0] = [os.environ["PYLIBS"], R + "/tools"]
import sim, basko as bk, desecrator as ds, search2 as s2, late_game as lg, items as itm, gamedata
from knobs import KNOBS, enemy_damage_split
P = {"h": 0.7, "q": "tap", "w": "taunt", "r": "hold", "r_hp": 0.5, "aim": 0.8, "allies": 2, "cover": 0.8, "mode": "battery", "stance": "heal"}
rk = lambda a, r: a[max(1, r) - 1]

class Kit(sim.Engine):
    HAS_UNDERDOG = False
    def __init__(s, *a, **k):
        s.pol = dict(P, **a[0].get("pol", {})); s.acc = 0.0; s.camp = False; s.healed = 0.0
        s.init(); super().__init__(*a, **k)
    def init(s): pass
    def aimed(s):                                   # misses, spread evenly
        s.acc += 1.0 if not any(e.is_shaper for e in s.alive_enemies()) else s.pol["aim"]
        if s.acc >= 1 - 1e-9: s.acc -= 1; return True
        return False
    def hit(s, tgt, raw, kind, tag, **kw):          # % shred from the kit, both resistances
        x = tgt.stacks("kshred", s.t)
        if not x: return super().hit(tgt, raw, kind, tag, **kw)
        a, m = tgt.armor, tgt.mr
        tgt.armor, tgt.mr = a * (1 - x), m * (1 - x)
        try: return super().hit(tgt, raw, kind, tag, **kw)
        finally: tgt.armor, tgt.mr = a, m
    def in_fight(s): return any(e.is_shaper for e in s.enemies)

class Branson(Kit):
    BASE_STATS = dict(bk.BS, cdr_pct_per_haste_point=0.5, attack_speed_per_haste_point=0.5)
    Q, QP, QF, QCD = [75,115,155,195,235], .6, .2, [14,13,12,11,10]
    E, EP, EF, ECD = [70,105,140,175,210], .65, .6, [11,10,9,8,7]
    def init(s):
        s.charge = 0.0; s.spin = None; s.bul = None; s.twirl = None; s.taunt_at = 0.0; s.ults = 0; s.taunts = 0.0; s.ucount = 0
    def temp(s):
        t = super().temp(); c = s.charge / 100
        t["haste_flat"] = t.get("haste_flat", 0) + math.floor(c * (10 + 20 * (s.level - 1) / 19))
        if hasattr(s, "hp"): t["regen_flat"] = t.get("regen_flat", 0) + .06 * s._last_max_hp * max(0, 1 - s.hp_frac()) * c if hasattr(s, "_last_max_hp") else 0
        return t
    def stats(s):
        st = super().stats(); old = st.armor
        s.pool = st.armor - st.base_armor + st.mr - st.base_mr
        st.armor = st.base_armor + (s.pool / 2 if s.spin else s.pool)
        st.mr = st.base_mr + (s.pool / 2 if s.spin else 0)
        if "hoplite" in s.passives: st.power += .1 * (st.armor - old); st.attack_dmg += .1 * (st.armor - old)
        return st
    def _in(s, raw_fn, raw, st, shaper):
        """raw_fn(part, armor/mr value): the share h meets the held shield, the rest meets the bare side."""
        h = s.pol["h"] if shaper else 1.0
        if not s.spin:
            s.charge = min(100, s.charge + (1 if shaper else .4) * (s.pol.get("cm", 3) if s.bul else 1) * h * raw / (.027 * st.max_hp))
        b = 1 - (rk([.5,.55,.6,.65,.7], s.ranks["W"]) + .1 * s.charge / 100) if s.bul else 1
        if s.spin: raw_fn(1.0, s.pool / 2)
        else:
            raw_fn(h * b, s.pool)
            if h < 1: raw_fn(1 - h, 0)
    def take_hit(s, e, st):
        a, p = e.attack, e.power
        def f(part, res):
            if part <= 0: return
            x = copy.copy(st); x.armor = st.base_armor + res; e.attack, e.power = a * part, p * part
            sim.Engine.take_hit(s, e, x)
        try: s._in(f, a + p, st, e.is_shaper)
        finally: e.attack, e.power = a, p
    def take_magic(s, raw, st):
        def f(part, res):
            if part <= 0: return
            x = copy.copy(st); x.mr = st.base_mr + res
            sim.Engine.take_magic(s, raw * part, x)
        s._in(f, raw, st, True)
    def up(s, m): return 1 + m * s.charge / 100
    def smack(s, dmg, ratio, times, st, aim=True):
        for e in s.alive_enemies():
            if not aim or s.aimed(): s.ability_hit(e, (dmg + ratio * st.power) * times, "magic", st, aoe=True)
    def cd(s, c, st): return bk.ability_cooldown(c, st)
    def choose_and_act(s, st, r_policy=None, window_end=None):
        t, k, r = s.t, s.pol, s.ranks
        if s.spin:
            x = s.spin
            while x["next"] <= t + 1e-9 and s.charge > 0:
                x["next"] += .5; c = min(12.5, s.charge)
                b = s.hp; s.heal(c * rk([.4,.5333,.6667], r["R"]) / 100 * st.max_hp); s.healed += s.hp - b
                for i, e in enumerate(list(s.alive_enemies())):
                    for kind in ("phys", "magic"): s.ability_hit(e, rk([5,7.5,10], r["R"]) + .025 * st.power, kind, st, aoe=True)
                    x["n"] += i == 0
                    e.debuff["kshred"] = (min(.25, x["n"] * .25 / 8), t + 3)
                s.charge -= c
            if s.charge <= 0: s.spin = None; s.cast_lock = t + .25
            return True
        if s.bul:
            if t >= s.bul: s.bul = None; s.taunt_at = t + (6 if s.pol.get("oldw") else s.cd(rk([8,7,6,5,4], r["W"]), st)) + s.pol.get("wd", 0)   # wd = seconds he waits longer; W of 2026-12-30 evening
            else: return True
        if s.twirl:
            x = s.twirl
            if x["next"] <= t + 1e-9 and x["n"] < 6:
                x["n"] += 1; x["next"] += .5; s.smack(rk(s.Q, r["Q"]), s.QP, .8 / 6 * s.up(s.QF), st)
            if x["n"] >= 6 or not s.alive_enemies():
                s.smack(rk(s.Q, r["Q"]), s.QP, (1 - .8 * x["n"] / 6) * s.up(s.QF), st)
                s.twirl = None; s.ready["Q"] = t + 1.0 + s.cd(rk(s.QCD, r["Q"]), st); s.cast_lock = t + .3
            return True
        if t < s.cast_lock: return False
        foes = s.alive_enemies()
        if not foes: return False
        shaper = foes[0].is_shaper
        if r["R"] and s.charge >= 100 and (s.hp_frac() <= k["r_hp"] or k["r"] == "burst"):
            s.used_ability("R", st); s.ucount += 1
            if k["r"] == "hold": s.spin = {"next": t, "n": 0}; return True
            for e in foes:
                for kind in ("phys", "magic"): s.ability_hit(e, rk([1.1,1.65,2.2], r["R"]) * s.charge + .3 * st.power, kind, st, aoe=True)
            s.charge = 0; s.cast_lock = t + .3; return True
        if shaper and r["W"] and (s.gap is None or s.gap <= 272) and ((k["w"] == "taunt" and t >= s.taunt_at) or k["w"] == "always"):
            long = rk([1.4,1.6,1.8,2,2.2], r["W"]) + (0 if s.pol.get("oldw") else .8) * s.charge / 100; s.bul = t + long
            if t >= s.taunt_at: s.taunts += long * len(foes)
            if s.gap is not None: foes[0].stunned_until = max(foes[0].stunned_until, t + long)
            s.cast_lock = t; return True
        area = s.tactic == "all_in" or len(foes) == 1 or all(e.aggro for e in foes)
        g = s.gap
        if g is not None and g > bk.ATTACK_RANGE:              # gank: Q lands on them, pull, then the rest
            if r["Q"] and t >= s.ready["Q"] and g <= 900:
                s.used_ability("Q", st); s.smack(rk(s.Q, r["Q"]), s.QP, s.up(s.QF), st)
                s.ready["Q"] = t + 1 + s.cd(rk(s.QCD, r["Q"]), st); s.cast_lock = t + .8
                if s.acc < .999 or True: s.gap = bk.ATTACK_RANGE if s.aimed() else g
                for e in foes: e.stunned_until = max(e.stunned_until, t + .9)
                return True
            if r["E"] and t >= s.ready["E"] and g <= 320:
                s.used_ability("E", st); s.smack(rk(s.E, r["E"]), s.EP, s.up(s.EF), st); s.ready["E"] = t + s.cd(rk(s.ECD, r["E"]), st); s.cast_lock = t + .25; return True
            return False
        if area and r["E"] and t >= s.ready["E"]:
            s.used_ability("E", st); s.smack(rk(s.E, r["E"]), s.EP, s.up(s.EF), st)
            s.ready["E"] = t + s.cd(rk(s.ECD, r["E"]), st); s.cast_lock = t + .3; return True
        if area and r["Q"] and t >= s.ready["Q"]:
            s.used_ability("Q", st)
            if k["q"] == "hold": s.twirl = {"next": t + .5, "n": 0}; return True
            s.smack(rk(s.Q, r["Q"]), s.QP, s.up(s.QF), st); s.ready["Q"] = t + 1 + s.cd(rk(s.QCD, r["Q"]), st); s.cast_lock = t + .3; return True
        if t >= s.attack_ready: s.basic_attack(min([e for e in foes if e.aggro] or foes, key=lambda e: e.hp), st); return True
        return False

class Beryl(Kit):
    BASE_STATS = ds.BS
    QD, ED = [30,45,60,75,90], [40,55,75,90,110]
    REF, HELD, LIFE = [10,9,8,7,6], [2,2,3,4,5], [5,8,10,12,15]
    HEAL, AS, SPD = [2,4,7,11,16], [.08,.11,.14,.17,.20], [.07,.09,.11,.13,.15]
    def init(s): s.held = None; s.refill = None; s.pill = []; s.next_q = 0; s.r_until = -1; s.made = 0; s.stuns = 0.0; s.gave = 0.0; s.peak = 0.0; s.qr = 0
    def own(s):
        if s.pol["stance"] != "smart": return s.pol["stance"]
        return "heal" if s.hp_frac() < .75 else "attack"
    def n(s, a): return sum(1 for p in s.pill if p[2] == a and p[0] <= s.t) * (1.3 if s.t < s.r_until else 1)
    def temp(s):
        t = super().temp(); w = s.ranks["W"]; s._as = 0
        up = sum(1 for p in s.pill if p[0] <= s.t)
        if s.in_fight():
            b = up * s.pol["cover"] * (len(s.alive_enemies()) + s.pol["allies"]) * (3 + 3 * (s.level - 1) / 19)
            t["armor_flat"] = t.get("armor_flat", 0) + b; t["mr_flat"] = t.get("mr_flat", 0) + b
        if hasattr(s, "hp") and (w or s.pill):
            own = s.own() if w else None; sw = max(1, w)
            heal = s.n("heal") + (own == "heal"); s._as = (s.n("attack") + (own == "attack")) * rk(s.AS, sw)
            s._heals = heal
            t["regen_flat"] = t.get("regen_flat", 0) + 5 * heal * rk(s.HEAL, sw)
            if not s.in_combat and w: t["move_pct"] = t.get("move_pct", 0) + 100 * rk(s.SPD, w)
        return t
    def stats(s):
        st = super().stats(); s.bonus_res = st.armor
        if getattr(s, "_as", 0):
            st.attack_interval = max(KNOBS["fastest_attack_s"], 1 / (1 / st.attack_interval + s._as / s.BASE_STATS["base_attack_time_seconds"]))
        if getattr(s, "_heals", 0): st.regen5 += 5 * .05 * st.power * s._heals
        s.peak = max(s.peak, st.armor)
        return st
    def tick(s, dt, st):
        r = s.ranks["Q"]
        if r:
            most = rk(s.HELD, r)
            if s.held is None: s.held = most
            elif r != s.qr: s.held += most - rk(s.HELD, s.qr)
            s.qr = r
            if s.held >= most: s.refill = None
            elif s.refill is None: s.refill = s.t + rk(s.REF, r) / (1 + .5 * st.haste / 100)
            elif s.t >= s.refill: s.held += 1; s.refill = None
        s.pill = [p for p in s.pill if p[1] > s.t]
        if s.in_fight(): s.ps = getattr(s, "ps", 0) + dt * sum(1 for p in s.pill if p[0] <= s.t)
        n = s.n("attack") + (s.own() == "attack" and s.ranks["W"] > 0)
        if s.in_fight():
            w = max(1, s.ranks["W"])
            for e in s.alive_enemies():
                if n: e.debuff["atk_slow"] = (min(.6, n * s.pol["cover"] * rk([.07,.09,.11,.13,.15], w)), s.t + .3)
                if s.n("heal") or (s.own() == "heal" and s.ranks["W"]):
                    x = e.stacks("kshred", s.t); k = s.n("heal") * s.pol["cover"] + 1
                    e.debuff["kshred"] = (min(rk([.08,.11,.14,.17,.2], w), x + k * rk([.015,.0175,.02,.0225,.025], w) * dt), s.t + 4)
            s.gave += dt * (s.n("heal") * s.pol["cover"] + (s.own() == "heal")) * (rk(s.HEAL, w) + .05 * st.power)      # to EACH ally in reach
        super().tick(dt, st)
    def blow(s, p, st):
        s.used_ability("E", st); s.cast_lock = s.t; s.pill.remove(p); r = s.ranks["E"]
        for e in s.alive_enemies():
            if s.aimed():
                s.ability_hit(e, rk(s.ED, r) + .2 * st.power, "phys", st, aoe=True)
                e.stunned_until = max(e.stunned_until, s.t + .75); s.stuns += .75
                if not e.is_shaper: e.next_swing = max(e.next_swing, s.t + .75)
    def choose_and_act(s, st, r_policy=None, window_end=None):
        t, r, k = s.t, s.ranks, s.pol
        for p in list(s.pill):
            if not p[3] and t >= p[0]:
                p[3] = True
                for e in s.alive_enemies():
                    if s.aimed(): s.ability_hit(e, rk(s.QD, r["Q"]) + .15 * st.power, "phys", st, aoe=True)
        foes = s.alive_enemies()
        if not foes or t < s.cast_lock: return False
        area = s.tactic == "all_in" or len(foes) == 1 or all(e.aggro for e in foes)
        landed = [p for p in s.pill if p[3]]
        if s.gap is not None:
            n = len(landed)
            if n: foes[0].slow_until, foes[0].slow_pct = t + .3, min(.6, n * rk([.12,.14,.16,.18,.2], max(1, r["W"])))
            if s.gap > 700: return False
        if foes[0].is_shaper and r["R"] and t >= s.ready["R"] and len(landed) >= min(3, rk(s.HELD, r["Q"])):
            s.used_ability("R", st); s.ready["R"] = t + bk.ability_cooldown(rk([130,120,110], r["R"]), st); s.r_until = t + 6.75
            for e in foes: s.ability_hit(e, rk([150,250,350], r["R"]) + .7 * st.power, "phys", st, aoe=True)
            for p in s.pill: p[1] = t + .75 + rk(s.LIFE, r["Q"])
            s.cast_lock = t + .3; return True
        if r["E"] and landed and area:
            p = min(landed, key=lambda p: p[1])
            full = len(s.pill) >= rk(s.HELD, r["Q"]) and s.held and t >= s.next_q
            if k["mode"] == "bomber" or not foes[0].is_shaper or p[1] - t < .3 or full: s.blow(p, st); return True
        if r["Q"] and s.held and t >= s.next_q and area and len(s.pill) < rk(s.HELD, r["Q"]):
            s.used_ability("Q", st); s.held -= 1; s.made += 1; s.next_q = t + 1.5 / (1 + .5 * st.haste / 100)
            aura = s.own() if r["W"] else "speed"
            s.pill.append([t + .5, t + .5 + rk(s.LIFE, r["Q"]), aura, False]); s.cast_lock = t + .25; return True
        if (s.gap is None or s.gap <= bk.ATTACK_RANGE) and t >= s.attack_ready:
            s.basic_attack(min([e for e in foes if e.aggro] or foes, key=lambda e: e.hp), st); return True
        return False
sim.SHAPER_ENGINES.update(branson=Branson, beryl=Beryl)

def setup(sh, **kw):
    b = dict(s2.shaper_setup(sh if sh not in ("branson", "beryl") else "desecrator"))
    if sh == "branson": b.update(shaper=sh, order="EQWEE", max_order="EWQ")
    if sh == "beryl": b.update(shaper=sh, order="QEWQQ", max_order="QEW")
    b.update(kw); return b

def stand(su, level, t, vim, k=1.0, foes=2, kills=60, cap=40.0, dt=.05):
    """Even enemies who can't die beat on him until he drops. live s, damage done (after resistances), first-10-s damage."""
    KNOBS["dt"] = dt
    e = sim.make_engine(dict(su, kills0=kills), level=level, t=t)
    F = [lg.make_enemy(level, vim) for _ in range(foes)]
    ph, mg = enemy_damage_split(); a, p = F[0].attack * k, F[0].power * k; mdps = mg * (a + p) / F[0].interval
    e.enemies, e.in_combat, e.grass_share, e.enemy_shapers_near = F, False, 0.0, foes
    e.out_of_combat_since = e.last_taken = e.t - 60; e.tick(0.0, e.stats()); e._last_max_hp = e.stats().max_hp; e.hp = e._last_max_hp
    s0 = e.stats(); start = e.t; cc = 0; ten = None
    for i, f in enumerate(F): f.immortal = f.credited = True; f.next_swing = start + i * f.interval / foes; f.attack, f.power = a * ph, p * ph
    e.start_fight(F)
    while e.hp > 0 and e.t < start + cap:
        e.step(dt, r_policy="opener")
        if ten is None and e.t >= start + 10: ten = e.dmg_dealt
        for f in F:
            f.hp = f.max_hp * .6
            if f.stunned_until > e.t: f.next_swing = max(f.next_swing, f.stunned_until); cc += dt
            else: e.take_magic(mdps * dt, e.stats())
    live = e.t - start
    return {"live": live, "dmg": e.dmg_dealt, "ten": ten if ten is not None else e.dmg_dealt, "dps": e.dmg_dealt / live, "cc": cc + getattr(e, "taunts", 0), "ults": getattr(e, "ucount", e.casts.get("R", 0)),
            "gave": getattr(e, "gave", 0), "made": getattr(e, "made", 0), "ps": getattr(e, "ps", 0) / live, "peak": getattr(e, "peak", 0), "healed": getattr(e, "healed", 0),
            "sheet": (round(s0.max_hp), round(s0.armor), round(s0.mr), round(s0.power), round(s0.haste)), "e": e}
