"""
Salous kit tests. Run from the repo folder:  python -m pytest tools/tests -q

  - the shaper factory picks Salous
  - Q: one lunge per marked enemy (3 in a big camp, 1 vs a lone shaper)
  - W: Haste goes into his stats, and is refreshed when all 3 seals break
  - Underdog (Basko's passive) never switches on for Salous
  - passive speed only after he damages an enemy SHAPER (not creatures)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import salous as sl  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402


def setup(order="QWEQQ"):
    return {"page": {}, "passive": None, "items": [], "consumables": [], "order": order,
            "shaper": "salous"}


def creature(hp=100000):
    c = sim.Enemy("Big", hp, 0, 0, attack=0, interval=1e9)
    c.aggro = True
    return c


def shaper(hp=100000):
    return sim.Enemy("Shaper", hp, 0, 0, attack=0, interval=1e9, is_shaper=True)


def run(eng, seconds, dt=0.05):
    end = eng.t + seconds
    while eng.t < end - 1e-9:
        eng.step(dt)


def test_factory_picks_salous():
    eng = sim.make_engine(setup())
    assert type(eng) is sim.SalousEngine
    assert not eng.HAS_UNDERDOG
    st = eng.stats()
    assert st.max_hp == 515 and st.armor == 19 and st.attack_dmg == 59


def test_q_one_lunge_per_marked_enemy():
    eng = sim.make_engine(setup(), level=1)
    camp = [creature(), creature(), creature(), creature()]
    eng.enemies = camp
    eng.in_combat = True
    eng.ready["W"] = eng.ready["E"] = 1e9      # Q only
    eng.attack_ready = 1e9
    run(eng, 3.0)
    # 1 shockwave + 3 lunges (the shockwave reaches 3 of the 4)
    assert eng.casts["Q"] == 1 + KNOBS["salous_q_camp_hits"] == 4
    hit = [c for c in camp if c.hp < c.max_hp]
    assert len(hit) == 3
    # the marks are used up: no more lunges
    run(eng, 2.0)
    assert eng.casts["Q"] == 4


def test_q_lunge_vs_lone_shaper():
    eng = sim.make_engine(setup(), level=1)
    tgt = shaper()
    eng.enemies = [tgt]
    eng.ready["W"] = eng.ready["E"] = 1e9
    eng.attack_ready = 1e9
    run(eng, 3.0)
    assert eng.casts["Q"] == 2
    expected = (30 + 70)          # Armor 0, no Power, shapers get no Hunter bonus
    assert abs((tgt.max_hp - tgt.hp) - expected) < 1e-6


def test_w_haste_applied_and_refreshed_when_all_seals_break():
    eng = sim.make_engine(setup(order="WQEWW"), level=1)
    c = creature()
    eng.enemies = [c]
    eng.in_combat = True
    base_haste = eng.stats().haste
    eng.ready["Q"] = eng.ready["E"] = 1e9
    eng.attack_ready = 1e9
    run(eng, 0.05)                         # W cast at t=0
    assert eng.casts["W"] == 1
    assert eng.stats().haste == base_haste + sl.W_HASTE[0]
    # seals break one per knob step; after the 3rd the Haste runs 4 s more
    brk = KNOBS["salous_w_seal_break_s"]
    run(eng, 3 * brk + 0.1)
    assert eng.seals_left == 0
    assert abs(eng.w_haste_until - (3 * brk + sl.W_DURATION)) < 0.06
    # 3 seals of 30 damage (Hunter bonus vs creatures)
    assert abs((c.max_hp - c.hp) - 3 * 30 * sim.HUNTER_DMG) < 1e-6
    run(eng, sl.W_DURATION - 1.0)          # past the first 4 s, still hasted
    assert eng.stats().haste == base_haste + sl.W_HASTE[0]
    run(eng, 1.0)                          # refreshed Haste over
    assert eng.stats().haste == base_haste


def test_w_seals_dont_break_out_of_reach():
    eng = sim.make_engine(setup(order="WQEWW"), level=1)
    tgt = shaper()
    eng.enemies = [tgt]
    eng.gap = 600.0                        # gank chase, beyond the 255 orbit
    eng.cast_W(eng.stats())
    eng.ready["Q"] = eng.ready["E"] = 1e9
    run(eng, 2.0)
    assert eng.seals_left == 3 and tgt.hp == tgt.max_hp


def test_no_underdog_for_salous():
    eng = sim.make_engine(setup(), level=5)
    st = eng.stats()
    eng._last_max_hp = st.max_hp
    eng.take_damage(0.8 * st.max_hp, st)
    assert eng.underdog_until < eng.t


def test_passive_speed_only_after_damaging_a_shaper():
    eng = sim.make_engine(setup(), level=1)
    base = eng.stats().move
    c = creature()
    eng.enemies = [c]
    eng.basic_attack(c, eng.stats())
    assert eng.stats().move == base        # creatures don't count
    tgt = shaper()
    eng.enemies = [tgt]
    eng.basic_attack(tgt, eng.stats())
    assert abs(eng.stats().move - __import__("basko").soft_cap_move(base * 1.08)) < 1e-9   # +8%, then the game's speed soft cap
    eng.t += sl.PASSIVE_WINDOW_S + 0.01
    assert eng.stats().move == base        # gone after 5 s


def test_e_roots_but_does_not_stop_attacks():
    eng = sim.make_engine(setup(order="EQWEE"), level=1)
    tgt = shaper()
    tgt.aggro = True                       # already fighting
    tgt.next_swing = 0.3
    eng.enemies = [tgt]
    eng.cast_E(tgt, eng.stats())
    assert tgt.rooted_until == eng.t + sl.E_ROOT     # a root, not a stun (e1 review fix 1)
    assert tgt.stunned_until < eng.t
    assert tgt.next_swing == 0.3
