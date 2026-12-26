"""
Sim 2.0 (c): Desecrator and Viridian kits. Every number is traced to
notes/sim2/kits.md (section 3 Desecrator, section 4 Viridian; base stats in
its table). Run from the repo folder:  python -m pytest tools/tests -q
"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import desecrator as ds  # noqa: E402
import search2 as s2  # noqa: E402
import sim  # noqa: E402
import viridian as vr  # noqa: E402
from knobs import KNOBS  # noqa: E402

H = sim.HUNTER_DMG      # +10% vs creatures (Hunter), on every hit


def setup(sh, order, page=None):
    return {"page": page or {}, "passive": None, "items": [], "consumables": [], "order": order, "shaper": sh}


def creature(hp=100000, armor=0, mr=0, attack=0, interval=1e9):
    c = sim.Enemy("Big", hp, armor, mr, attack=attack, interval=interval)
    c.aggro = True
    return c


def shaper(hp=100000):
    return sim.Enemy("Shaper", hp, 0, 0, attack=0, interval=1e9, is_shaper=True)


def run(eng, seconds, dt=0.05):
    end = eng.t + seconds
    while eng.t < end - 1e-9:
        eng.step(dt)


def lost(e):
    return e.max_hp - e.hp


def only(eng, *slots):
    """Block every ability but `slots` (and basics)."""
    for a in ("Q", "W", "E", "R"):
        if a not in slots:
            eng.ready[a] = 1e9


# ================================================================ Desecrator
def test_desecrator_factory_and_base_stats():
    # kits.md table: Health 530 +78, Armor 20 +3.1, MR 33 +1, basic 61 +2.85
    eng = sim.make_engine(setup("desecrator", "QEWQQ"))
    assert type(eng) is sim.DesecratorEngine and not eng.HAS_UNDERDOG
    st = eng.stats()
    assert (st.max_hp, st.armor, st.mr, st.attack_dmg) == (530, 20, 33, 61)
    assert st.attack_interval == pytest.approx(1.5)
    assert st.cdr_coef == 0.5                         # Haste coefficient 0.5 (not 0.6)
    st5 = sim.make_engine(setup("desecrator", "QEWQQ"), level=5).stats()
    assert st5.max_hp == pytest.approx(530 + 4 * 78)
    assert st5.armor == pytest.approx(20 + 4 * 3.1)


def test_desecrator_q_damage_rank_1_and_5_is_magic():
    # Q first grave 90/140/190/240/290 + 80% Power, magic; small graves 55..215 + 40%
    eng = sim.make_engine(setup("desecrator", "QEWQQ"))
    c = creature(armor=500, mr=0)                     # Armor must not matter: magic
    eng.enemies = [c]
    only(eng, "Q")
    eng.attack_ready = 1e9
    run(eng, 0.1)
    assert lost(c) == pytest.approx(90 * H)
    eng = sim.make_engine(setup("desecrator", "QEWQQ"))
    eng.ranks = {"Q": 5, "W": 0, "E": 0, "R": 0}
    c = creature()
    eng.enemies = [c]
    eng.attack_ready = 1e9
    run(eng, 0.1)
    assert lost(c) == pytest.approx(290 * H)
    assert ds.q_damage(1, 0, big=False) == 55 and ds.q_damage(5, 100, big=False) == 215 + 40


def test_desecrator_magic_uses_mr():
    eng = sim.make_engine(setup("desecrator", "QEWQQ"))
    c = creature(armor=0, mr=50)
    eng.enemies = [c]
    only(eng, "Q")
    eng.attack_ready = 1e9
    run(eng, 0.1)
    assert lost(c) == pytest.approx(90 * 100 / 150 * H)


def test_desecrator_q_knocks_up_every_creature():
    eng = sim.make_engine(setup("desecrator", "QEWQQ"))
    camp = [creature(attack=10, interval=1.0) for _ in range(3)]
    for c in camp:
        c.next_swing = 0.0
    eng.enemies = camp
    only(eng, "Q")
    eng.attack_ready = 1e9
    eng.step(0.05)
    assert all(lost(c) == pytest.approx(90 * H) for c in camp)       # big number on all (knob None)
    assert all(c.next_swing >= 0.75 - 1e-9 for c in camp)            # 0.75 s knock-up


def _desecrator_q_ready():
    eng = sim.make_engine(setup("desecrator", "QEWQQ", page={"Haste": 40}))
    eng.enemies = [creature()]
    only(eng, "Q")
    eng.attack_ready = 1e9
    eng.step(0.05)
    return eng.ready["Q"]


def test_desecrator_q_cooldown_with_haste():
    # the engine's formula (g review): 13 s / (1 + 0.5 x 40 / 100) = 10.83 s,
    # paid 0.1 s into the cast (kits.md)
    assert _desecrator_q_ready() == pytest.approx(0.1 + 13 / (1 + 0.5 * 40 / 100))


def test_desecrator_q_cooldown_with_haste_old_model(old_haste):
    # the step b-g flat % model: 13 s x (1 - 0.5 x 40 / 100) = 10.4 s
    assert _desecrator_q_ready() == pytest.approx(0.1 + 13 * (1 - 0.5 * 40 / 100))


def test_desecrator_q_one_by_one_hits_the_angry_creature():
    # review 2026-12-22: with one target allowed, the angry creature is hit, the calm one stays calm
    eng = sim.make_engine(setup("desecrator", "QEWQQ"))
    calm, angry = creature(), creature()
    calm.aggro = False
    eng.enemies = [calm, angry]
    eng.cast_Q(eng.stats(), aoe_ok=False)
    assert lost(angry) > 0 and lost(calm) == 0 and not calm.aggro


def test_desecrator_r_casts_three_clouds_in_14_s():
    # kits.md: up to 3 casts within 14 s; clouds last 8 s and don't stack
    eng = sim.make_engine(setup("desecrator", "QEWQQ"))
    eng.ranks = {"Q": 0, "W": 0, "E": 0, "R": 1}
    eng.enemies = [shaper()]
    eng.attack_ready = 1e9
    casts = []
    real = eng.cast_R
    eng.cast_R = lambda tgt, st: (casts.append(eng.t), real(tgt, st))
    end = eng.t + 20
    while eng.t < end - 1e-9:
        eng.step(0.05, r_policy="opener")
    assert len(casts) == 3
    assert casts[-1] - casts[0] <= 14.0
    assert casts[1] - casts[0] >= 8 - 1.05 - 1e-6 - 0.1     # no stacking until the window forces it


def test_desecrator_mindrot_doubled_vs_creatures_once_per_5s():
    # passive: 12 + 3 x level + 50% Power magic; x2 vs non-shapers; 5 s per target
    assert ds.passive_damage(1, 0, True) == 15 and ds.passive_damage(1, 0, False) == 30
    assert ds.passive_damage(4, 0, False) == 48                       # kits.md: 48 at level 4
    assert ds.passive_damage(1, 100, False) == 2 * ds.passive_damage(1, 100, True)
    eng = sim.make_engine(setup("desecrator", "QEWQQ"))
    c = creature()
    eng.enemies = [c]
    only(eng)
    eng.step(0.05)                                    # first basic: 61 + 30 proc
    assert lost(c) == pytest.approx((61 + 30) * H)
    run(eng, 1.5)                                     # second basic 1.5 s later: no proc
    assert lost(c) == pytest.approx((2 * 61 + 30) * H)
    s = shaper()
    eng2 = sim.make_engine(setup("desecrator", "QEWQQ"))
    eng2.enemies = [s]
    only(eng2)
    eng2.step(0.05)
    assert lost(s) == pytest.approx(61 + 15)          # shapers: no Hunter bonus, single proc


def test_desecrator_e_lands_after_one_second():
    eng = sim.make_engine(setup("desecrator", "EQWQQ"))
    c = creature()
    eng.enemies = [c]
    only(eng, "E")
    eng.attack_ready = 1e9
    run(eng, 0.9)
    assert lost(c) == 0
    run(eng, 0.2)
    assert lost(c) == pytest.approx(75 * H)           # E rank 1: 75 + 70% Power


def test_desecrator_w_slows_creature_swings():
    # W rank 1: attack speed -15% for 2 s -> a 1.0 s swing takes 1/0.85 s
    eng = sim.make_engine(setup("desecrator", "WQEQQ"))
    c = creature(attack=10, interval=1.0)
    c.next_swing = 1e9
    eng.enemies = [c]
    only(eng, "W")
    eng.attack_ready = 1e9
    eng.step(0.05)
    assert c.stacks("atk_slow", eng.t) == pytest.approx(0.15)
    c.next_swing = eng.t
    eng.step(0.05)
    assert c.next_swing - (eng.t - 0.05) == pytest.approx(1 / 0.85)


def test_desecrator_r_capped_per_tick_vs_creatures():
    # 3/5/7% max Health + 0.016% x Power a tick, capped 125/200/275 vs non-players
    assert ds.r_tick(1, 0, 100000, shaper=False) == 125
    assert ds.r_tick(3, 0, 100000, shaper=False) == 275
    assert ds.r_tick(1, 100, 2000, shaper=True) == pytest.approx(2000 * (0.03 + 0.016))


# ================================================================ Viridian
def test_viridian_factory_and_base_stats():
    # kits.md table: Health 530 +78, Armor 19.5 +3.3, basic 59 +2.6, 1.5 s, Haste 0.6
    eng = sim.make_engine(setup("viridian", "QEWEE"))
    assert type(eng) is sim.ViridianEngine and not eng.HAS_UNDERDOG
    st = eng.stats()
    assert (st.max_hp, st.armor, st.mr, st.attack_dmg) == (530, 19.5, 33, 59)
    assert st.attack_interval == pytest.approx(1.5)
    assert st.cdr_coef == 0.6
    assert eng.rage == 0 and eng.knives == 2          # Rage 0 at spawn; 2 knives (knob, UNSURE)


def test_viridian_knife_damage_rank_1_and_5_rage_and_amp():
    # Q 55/90/125/160/195 + 55% Power; +10 Rage; target +5..15% damage from him
    eng = sim.make_engine(setup("viridian", "QEWEE"))
    c = creature()
    eng.enemies = [c]
    eng.in_combat = True                              # no out-of-combat Rage drain
    only(eng, "Q")
    eng.attack_ready = 1e9
    eng.step(0.05)
    assert lost(c) == pytest.approx(55 * H)
    assert eng.rage == 10 and eng.knives == 1
    assert c.stacks("knife_amp", eng.t) == 1 and c.knife_amp_pct == 0.05
    assert vr.knife_damage(5, 0) == 195 and vr.Q_AMP[4] == 0.15


def test_viridian_knife_amp_raises_his_basic():
    eng = sim.make_engine(setup("viridian", "QEWEE"))
    c = creature()
    eng.enemies = [c]
    eng.in_combat = True                              # no out-of-combat Rage drain
    only(eng, "Q")
    eng.step(0.05)                                    # knife (basic waits >= 0.25 s)
    after_knife = lost(c)
    eng.q_lock_until = 1e9                            # no 2nd knife
    run(eng, 0.5)                                     # one basic
    assert lost(c) - after_knife == pytest.approx(59 * 1.05 * H)
    assert eng.rage == 20


def test_viridian_knife_regen_uses_haste():
    # a new knife every 6 s after the cooldown cut; the engine's formula (g review):
    # 6 / (1 + 0.6 x 50 / 100) = 4.62 s (the old flat % gave 6 x 0.7 = 4.2 s)
    eng = sim.make_engine(setup("viridian", "QEWEE", page={"Haste": 50}))
    eng.enemies = [creature(), creature()]
    only(eng, "Q")
    eng.attack_ready = 1e9
    run(eng, 1.0)                                     # both knives out (0.75 s lockout)
    assert eng.knives == 0
    assert eng.knife_next == pytest.approx(0.0 + 6 / 1.3, abs=0.06)


def test_viridian_w_recast_after_basic_and_cooldown_from_recast():
    # W: next basic +40 + 60% Power, that hit unlocks the recast; cooldown at the recast
    eng = sim.make_engine(setup("viridian", "WQEWW"))
    c = creature()
    eng.enemies = [c]
    only(eng, "W")
    eng.step(0.05)                                    # W1
    assert eng.casts["W"] == 1 and not eng.w_recast_ok
    run(eng, 0.5)                                     # 0.4 s dash, then the empowered basic
    assert lost(c) == pytest.approx((59 + 40) * H)
    run(eng, 0.1)                                     # W2 straight away
    assert eng.casts["W"] == 2
    t_w2 = eng.last_ability
    assert eng.ready["W"] == pytest.approx(t_w2 + 13)  # rank 1 cooldown 13 from the recast


def test_viridian_w_bonus_crits_with_the_basic():
    # his match of 2026-12-25 (35 crits): a crit doubles basic + Surge bonus together.
    # The sim plays the average: 20 Mastery = 20% crits = x1.2 on both parts.
    eng = sim.make_engine(setup("viridian", "WQEWW", page={"Mastery": 20}))
    c = creature()
    eng.enemies = [c]
    only(eng, "W")
    eng.step(0.05)                                    # W1
    run(eng, 0.5)                                     # the empowered basic
    assert lost(c) == pytest.approx((59 + 40) * 1.2 * H)


def test_viridian_rage_drain_heals_out_of_combat():
    # -4 Rage/s out of combat; each point heals 0.72 + 0.12 x (level - 1) + 1% Power
    eng = sim.make_engine(setup("viridian", "QEWEE"))
    eng._last_max_hp = eng.stats().max_hp
    eng.hp = 100.0
    eng.rage = 100.0
    eng.in_combat = False
    regen = eng.stats().regen5 / 5.0
    eng.wait(25.0)
    assert eng.rage == pytest.approx(0.0, abs=1e-6)
    assert eng.hp - 100.0 == pytest.approx(100 * 0.72 + 25.0 * regen)
    assert vr.heal_per_rage(5, 100) == pytest.approx(0.72 + 0.48 + 1.0)


def test_viridian_e_spends_rage_heals_and_returns_knife():
    # E rank 1: 55 + 75% Power + up to 65 by Rage (straight line, UNSURE)
    eng = sim.make_engine(setup("viridian", "EQWEE"))
    c = creature()
    eng.enemies = [c]
    eng._last_max_hp = eng.stats().max_hp
    eng.hp = 200.0
    eng.rage = 100.0
    c.debuff["knife"] = (1, 99.0)
    eng.knives = 1
    eng.cast_E(c, eng.stats())
    assert lost(c) == pytest.approx((55 + 65) * H)
    assert eng.rage == 0 and eng.knives == 2 and not c.stacks("knife", eng.t)
    assert eng.hp == pytest.approx(200 + 100 * 0.72)  # knob viridian_e_spend_heals (UNSURE)
    assert vr.e_damage(5, 0, 50) == pytest.approx(175 + 265 / 2)


# ================================================================ full clears
@pytest.mark.parametrize("sh", ["desecrator", "viridian"])
def test_first_clear_runs_and_ends_alive(sh):
    s = s2.shaper_setup(sh)
    r = sim.run_clear(s)
    route = s["route"]
    assert not r["died"] and r["hp_left"] > 0
    assert [x["camp"] for x in r["log"][:len(route)]] == route
    assert len(r["log"]) == len(route) + (1 if KNOBS["pigs_after_clear"] else 0)
    assert all(x["end"] > x["start"] for x in r["log"])
