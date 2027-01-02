"""Beryl's first jungle clear against Muzzy's six junglers, on the repo's own sim (tools/sim.py).
Run: python tools/beryl/sim/jungle.py            (the table; about a minute)
Numbers = her .lua scripts, 2027-01-01. em / qm = how many times the damage Shatter / the landing does to monsters.

What counts in the jungle: Q's landing, Shatter, her fists, and her own auras on herself. NOT Bedrock and not what the auras
do to enemies: both only see Shapers. Once W is learned a pillar's aura counts twice for her: the pillar's and the one she
carries (one of each kind), which stays 3 s after the pillar is gone.
"""
import os, sys, itertools
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import sim, desecrator as ds, search2 as s2, three_loadouts as tl
from knobs import KNOBS

rk = lambda a, r: a[max(1, r) - 1]


class Beryl(sim.Engine):
    HAS_UNDERDOG = False
    BASE_STATS = ds.BS                                   # the tanks' block, the same as hers (mod.json stats, Basic.lua)
    QD, QP, ED, EP = [30, 45, 60, 75, 90], .15, [40, 55, 75, 90, 110], .2
    REF, HELD, LIFE = [10, 9, 8, 7, 6], [2, 2, 3, 4, 5], [5, 8, 10, 12, 15]
    HEAL, HEALP, AS = [5, 8, 12, 17, 23], .07, [.08, .11, .14, .17, .20]
    GAP, CAST, FALL, STUN, STAYS, CARRY = 1.5, .25, .25, .35, 1.5, 3.0

    def __init__(s, setup, **k):
        s.pol = dict(em=2.0, qm=1.0, mode="hold", react=0.0, auras=True, stance=.75, qd=None, ed=None, ref=None)
        s.pol.update(setup.get("pol", {}))
        s.held = None; s.qr = 0; s.refill = None; s.next_q = 0.0
        s.pill = []                                      # [lands, ends, aura, landed]
        s.left = {"heal": [], "attack": []}              # auras still felt after their pillar is gone: until when
        s.carry = {"heal": -1.0, "attack": -1.0}
        s.healed_aura = 0.0
        super().__init__(setup, **k)

    def auras(s, kind):
        t = s.t
        if not s.pol["auras"]: return 0                  # what-if: how much do they add
        n = sum(1 for p in s.pill if p[3] and p[2] == kind) + sum(1 for x in s.left[kind] if x > t)
        return n + (1 if s.ranks["W"] and s.carry[kind] > t else 0)

    def stats(s):
        st = super().stats()
        if not hasattr(s, "pill"): return st
        w = s.ranks["W"]
        a, h = s.auras("attack"), s.auras("heal")
        if a:
            st.attack_interval = max(KNOBS["fastest_attack_s"], 1 / (1 / st.attack_interval + a * rk(s.AS, w) / s.BASE_STATS["base_attack_time_seconds"]))
        s._aura_heal = h * (rk(s.HEAL, w) + s.HEALP * st.power)
        st.regen5 += 5 * s._aura_heal
        return st

    def gone(s, p):                                      # a pillar ended: its aura is felt a little longer
        if p[3] and p[2] in s.left: s.left[p[2]].append(s.t + s.STAYS)

    def tick(s, dt, st):
        r, t = s.ranks["Q"], s.t
        if r:
            most = rk(s.HELD, r)
            if s.held is None: s.held = most
            elif r != s.qr: s.held += most - rk(s.HELD, s.qr)
            s.qr = r
            if s.held >= most: s.refill = None
            elif s.refill is None: s.refill = t + rk(s.pol["ref"] or s.REF, r) / (1 + .5 * st.haste / 100)
            elif t >= s.refill: s.held += 1; s.refill = None
        for p in [p for p in s.pill if p[1] <= t]: s.gone(p); s.pill.remove(p)
        for k in s.left: s.left[k] = [x for x in s.left[k] if x > t]
        if s.ranks["W"]:
            for p in s.pill:
                if p[3] and p[2] in s.carry: s.carry[p[2]] = t + s.CARRY
        if s.hp < st.max_hp: s.healed_aura += getattr(s, "_aura_heal", 0) * dt
        super().tick(dt, st)

    def pick_aura(s):
        if not s.ranks["W"]: return "speed"
        x = s.pol["stance"]
        return x if isinstance(x, str) else ("heal" if s.hp_frac() < x else "attack")

    def shatter(s, p, st):
        s.used_ability("E", st); s.cast_lock = s.t       # no wind-up, she keeps hitting
        s.gone(p); s.pill.remove(p)
        for e in s.alive_enemies():
            s.ability_hit(e, (rk(s.pol["ed"] or s.ED, s.ranks["E"]) + s.EP * st.power) * s.pol["em"], "phys", st, aoe=True)
            e.next_swing = max(e.next_swing, s.t + s.STUN)

    def choose_and_act(s, st, r_policy=None, window_end=None):
        t, r = s.t, s.ranks
        for p in s.pill:
            if not p[3] and t >= p[0]:
                p[3] = True
                for e in s.alive_enemies():
                    s.ability_hit(e, (rk(s.pol["qd"] or s.QD, r["Q"]) + s.QP * st.power) * s.pol["qm"], "phys", st, aoe=True)
        foes = s.alive_enemies()
        if not foes or t < s.cast_lock: return False
        most = rk(s.HELD, r["Q"])
        landed = [p for p in s.pill if p[3] and t >= p[0] + s.pol["react"]]   # react: seconds from landing to her press
        if r["E"] and landed:
            p = min(landed, key=lambda p: p[1])
            hit = (rk(s.pol["ed"] or s.ED, r["E"]) + s.EP * st.power) * s.pol["em"] * .8
            full = len(s.pill) >= most and s.held and t >= s.next_q          # room for the next one
            ends = all(e.hp <= hit * len(landed) for e in foes)              # the pillars standing finish the camp
            if s.pol["mode"] == "pop" or p[1] - t < .2 or full or ends: s.shatter(p, st); return True
        if r["Q"] and s.held and t >= s.next_q and len(s.pill) < most:
            s.used_ability("Q", st); s.held -= 1; s.next_q = t + s.GAP
            s.pill.append([t + s.CAST + s.FALL, t + s.CAST + s.FALL + rk(s.LIFE, r["Q"]), s.pick_aura(), False])
            s.cast_lock = t + s.CAST
            return True
        if t >= s.attack_ready:
            s.basic_attack(min([e for e in foes if e.aggro] or foes, key=lambda e: e.hp), st); return True
        return False


sim.SHAPER_ENGINES["beryl"] = Beryl
PEERS = ("basko", "petrus", "salous", "freia", "desecrator", "viridian")
ORDERS = (("QEWQQ", "QEW"), ("QEWEE", "EQW"), ("QWEQQ", "QEW"), ("QEQWQ", "QEW"), ("QEWWW", "WQE"))
PAGES = ("warden", "ravager")
STANCES = ("attack", "heal", .6, .85)


def setup(order=ORDERS[0], page="warden", **pol):
    b = dict(s2.shaper_setup("desecrator"))
    b.update(shaper="beryl", order=order[0], max_order=order[1], page=dict(tl.HIS[page][1]), passive=(page,), pol=pol)
    return b


def clear(su):
    """Ten camps. Fights in s, when the last camp is dead, lowest Health and Health left (below 0 = he would have died)."""
    r = sim.run_clear(su, keep_engine=True)
    log = [x for x in r["log"] if not x["camp"].startswith("boar")]
    return dict(fights=sum(x["end"] - x["start"] for x in log), end=log[-1]["end"], low=min(x["hp"] for x in log), left=log[-1]["hp"],
                first=log[0]["end"] - log[0]["start"], third=log[2]["end"], maxhp=r["max_hp"], camps=[round(x["end"] - x["start"]) for x in log],
                hps=[round(x["hp"]) for x in log], aura=getattr(r["engine"], "healed_aura", 0), dealt={k: round(v) for k, v in r["dealt_by"].items()})


def _job(a):
    key, su = a
    return key, clear(su)


def score(r):            # fast, but alive: every Health point below 150 at any camp costs
    return r["end"] + max(0, 150 - r["low"]) * .15


def best(rows):
    return min(rows, key=lambda kr: score(kr[1]))


def line(name, r, more=""):
    m = int(r["end"])
    print("%-34s fights %4.0f s | done %d:%02d | lowest %5.0f | left %5.0f of %4.0f %s" % (name, r["fights"], m // 60, m % 60, r["low"], r["left"], r["maxhp"], more), flush=True)


if __name__ == "__main__":
    KINDS = [("before today: E x1, Q x1", dict(em=1., qm=1.)), ("now: E x2, Q x1", dict(em=2., qm=1.)), ("E x2, Q x2", dict(em=2., qm=2.)),
             ("E x3, Q x1", dict(em=3., qm=1.)), ("E x3, Q x2", dict(em=3., qm=2.)), ("E x2.5, Q x2.5", dict(em=2.5, qm=2.5)), ("E x3, Q x3", dict(em=3., qm=3.))]
    jobs = [(("peer", p), s2.shaper_setup(p)) for p in PEERS]
    for (n, k), o, pg, m, x in itertools.product(KINDS, ORDERS, PAGES, ("pop", "hold"), STANCES):
        jobs.append(((n, o[0], pg, m, x), setup(o, pg, mode=m, stance=x, **k)))
    with ProcessPoolExecutor(8) as p:
        out = list(p.map(_job, jobs, chunksize=4))
    print(len(jobs), "clears. Ten camps, no leash, no recall; the same start, route and rules for everybody")
    for k, r in out[:len(PEERS)]: line(k[1], r, r["camps"])
    print("\nBERYL played by a person: presses E 0.4 s after the landing, his Ravager page")
    for n, k in KINDS:
        print(n)
        for w, o, x in (("only Q and E", ("QEQEQ", "QEW"), dict(mode="pop")), ("W at 3 on Heal, shatters at once", ORDERS[0], dict(mode="pop", stance="heal")),
                        ("W at 3 on Attack, at once", ORDERS[0], dict(mode="pop", stance="attack")), ("W at 3 on Heal, lets them stand", ORDERS[0], dict(mode="hold", stance="heal")),
                        ("W at 3 on Attack, stand", ORDERS[0], dict(mode="hold", stance="attack"))):
            line("  " + w, clear(setup(o, "ravager", react=.4, **k, **x)))
    print("\nBERYL, the best of every order, page and aura, no reaction time")
    for n, _ in KINDS:
        rows = [(k, r) for k, r in out[len(PEERS):] if k[0] == n]
        k, r = best(rows); line("BERYL " + n, r, "%s %s" % (r["camps"], k[1:]))
        for m in ("pop", "hold"):
            k, r = best([x for x in rows if x[0][3] == m]); line("    best with " + m, r, str(k[1:]))
