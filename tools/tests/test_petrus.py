"""
Petrus kit tests. Run from the repo folder:  python -m pytest tools/tests -q

  - the shaper factory defaults to Basko (old setups keep working)
  - Q's max-Health part is capped against creatures, not against shapers
  - casting another ability ends the E spin early
  - Underdog (Basko's passive) never switches on for Petrus
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import petrus as pt  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402


def setup(shaper=None, order="EQWEE"):
    s = {"page": {}, "passive": None, "items": [], "consumables": [], "order": order}
    if shaper:
        s["shaper"] = shaper
    return s


def big_creature(hp):
    return sim.Enemy("Big", hp, 0, 0, attack=0, interval=1e9)


def test_factory_default_is_basko():
    eng = sim.make_engine(setup())
    assert type(eng) is sim.Engine
    assert eng.HAS_UNDERDOG
    assert type(sim.make_engine(setup("basko"))) is sim.Engine
    assert type(sim.make_engine(setup("petrus"))) is sim.PetrusEngine


def test_petrus_base_stats_match_data():
    eng = sim.make_engine(setup("petrus"), level=1)
    st = eng.stats()
    assert st.max_hp == 515 and st.armor == 19 and st.attack_dmg == 59


def test_q_cap_vs_creatures_on_pct_part():
    # rank 1: 75 + 3% of 10,000 = 375 uncapped; capped part = 100 -> 175
    assert pt.q_damage(1, 0, 10000, vs_creature=False) == 75 + 300
    assert pt.q_damage(1, 0, 10000, vs_creature=True, cap_on="pct_part") == 75 + 100
    assert pt.q_damage(1, 0, 10000, vs_creature=True, cap_on="total") == 100
    # small creature: the cap doesn't bite
    assert abs(pt.q_damage(1, 0, 1000, vs_creature=True) - (75 + 30)) < 1e-9


def test_q_in_engine_uses_cap():
    eng = sim.make_engine(setup("petrus", order="QWEQQ"), level=1)
    c = big_creature(100000)
    eng.enemies = [c]
    eng.cast_Q(c, eng.stats())
    # Armor 0; Hunter bonus applies to creatures
    expected = (75 + 100) * sim.HUNTER_DMG
    assert abs((c.max_hp - c.hp) - expected) < 1e-6


def test_e_spin_ends_when_another_ability_is_cast():
    eng = sim.make_engine(setup("petrus", order="EWQEE"), level=2)
    c = big_creature(100000)
    eng.enemies = [c]
    st = eng.stats()
    eng.cast_E(st)
    assert eng.spinning()
    eng.t += 1.0
    eng.cast_W(eng.stats())
    assert not eng.spinning()
    # no more spin ticks after it ended
    hp = c.hp
    for _ in range(80):
        eng.spin_next_tick = min(eng.spin_next_tick, 1e9)
        if eng.spin_until + 1e-6 >= eng.t >= eng.spin_next_tick - 1e-9:
            eng.spin_tick(eng.stats())
        eng.t += 0.05
    assert c.hp == hp


def test_e_spin_full_damage_over_3_s():
    old = KNOBS["dt"]
    KNOBS["dt"] = 0.05
    try:
        eng = sim.make_engine(setup("petrus", order="EWQEE"), level=1)
        c = big_creature(100000)
        c.aggro = True
        eng.enemies = [c]
        eng.in_combat = True
        eng.cast_E(eng.stats())
        eng.ready["E"] = 1e9            # no second spin in this test
        eng.attack_ready = 1e9          # and no basic attacks
        end = eng.t + 3.5
        while eng.t < end:
            eng.step(0.05)
        assert abs((c.max_hp - c.hp) - 240 * sim.HUNTER_DMG) < 1e-6
    finally:
        KNOBS["dt"] = old


def test_no_underdog_for_petrus():
    eng = sim.make_engine(setup("petrus"), level=5)
    st = eng.stats()
    eng._last_max_hp = st.max_hp
    eng.take_damage(0.8 * st.max_hp, st)      # well below 50%
    assert eng.underdog_until < eng.t
    # Basko in the same spot does get it
    b = sim.make_engine(setup(), level=5)
    sb = b.stats()
    b._last_max_hp = sb.max_hp
    b.take_damage(0.8 * sb.max_hp, sb)
    assert b.underdog_until > b.t
