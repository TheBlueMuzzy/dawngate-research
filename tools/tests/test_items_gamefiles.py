"""Item passives checked against the game's own server scripts (2026-12-22,
.scratch/dg_scripts/audit_items.md). Each test pins one rule the sim had wrong."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import items as itm  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402

SETUP = {"page": {}, "passive": None, "items": [], "consumables": [],
         "order": "QEWQQ", "shaper": "basko"}


def engine(*items, level=10):
    eng = sim.make_engine(dict(SETUP, items=list(items)), level=level)
    eng._last_max_hp = eng.stats().max_hp       # set by step() in a real fight
    return eng


def creature(hp=100000.0):
    return sim.Enemy("Big", hp, 0, 0, attack=0, interval=1e9)


def shaper(hp=100000.0):
    return sim.Enemy("Shaper", hp, 0, 0, attack=0, interval=1e9, is_shaper=True)


def test_voracity_reaches_5_pct_lifedrain():
    """Rising Hunger: 5 stacks = 35 Power and 5% Lifedrain (tooltip said 4%)."""
    eng = engine("Voracity")
    eng.enemies = [creature()]
    for _ in range(5):
        eng.basic_attack(eng.enemies[0], eng.stats())
    assert eng.temp()["lifedrain_flat"] == 5


def test_vanguard_counts_each_item_and_a_third_on_dots():
    one = itm.profile(["Form"])["fx"]["vanguard"]
    two = itm.profile(["Form", "Adamance"])["fx"]["vanguard"]
    assert abs(one - 0.10) < 1e-9 and abs(two - 0.20) < 1e-9
    plain = engine()
    pc = creature()
    plain.enemies = [pc]
    base = plain.ability_hit(pc, 100, "true", plain.stats())
    eng = engine("Form")
    st = eng.stats()
    a, b = creature(), creature()
    eng.enemies = [a, b]
    hit = eng.ability_hit(a, 100, "true", st)
    tick = eng.ability_hit(b, 100, "true", st, dot=True)
    assert hit > base + 5
    assert abs((tick - base) - (hit - base) / 3) < 1e-6


def test_ruin_caps_only_the_2_pct_part():
    """Giant Killer vs a creature: 20 + min(225, 2% max Health) = up to 245."""
    eng = engine("Ruin")
    big = creature(50000)
    eng.enemies = [big]
    eng.on_hit(big, eng.stats())
    plain = engine()
    ref = creature(50000)
    plain.enemies = [ref]
    plain.hit(ref, 245, "phys", "item")            # same multipliers, 245 raw
    assert abs((50000 - big.hp) - (50000 - ref.hp)) < 1e-6   # old sim: capped at 225


def test_zeal_also_cuts_r():
    eng = engine("Zeal")
    eng.ready["R"] = eng.t + 10
    tgt = shaper()
    eng.enemies = [tgt]
    eng.basic_attack(tgt, eng.stats())
    assert abs(eng.ready["R"] - (eng.t + 9.5)) < 1e-9


def test_fate_shards_fire_on_hit_items():
    """Collateral Damage shards are basic attacks: Precision/Ruin proc on each."""
    plain = engine("Fate")
    withruin = engine("Fate", "Ruin")
    for eng in (plain, withruin):
        eng.enemies = [creature(), creature(), creature()]
        eng.basic_attack(eng.enemies[0], eng.stats())
    side_plain = 100000 - plain.enemies[1].hp
    side_ruin = 100000 - withruin.enemies[1].hp
    assert side_ruin > side_plain + 200        # Giant Killer landed on the shard


def test_will_thief_procs_on_physical_and_gives_us_mr():
    eng = engine("Betrayal")
    tgt = shaper()
    eng.enemies = [tgt]
    mr0 = eng.stats().mr
    eng.basic_attack(tgt, eng.stats())       # a physical hit
    assert tgt.stacks("will_thief", eng.t) == 1
    assert abs(eng.stats().mr - (mr0 + 3)) < 1e-9


def test_faith_shield_soaks_magic_then_recharges():
    eng = engine("Faith")
    st = eng.stats()
    hp0 = eng.hp
    eng.take_magic(300 * (100 + st.mr) / 100, st)   # 300 after MR
    assert abs(eng.hp - hp0) < 1e-6                 # all in the 375 shield
    eng.take_magic(300 * (100 + st.mr) / 100, st)
    assert abs((hp0 - eng.hp) - 225) < 1e-6         # 75 left in it
    eng.t += 6                                      # two charges = +50
    hp1 = eng.hp
    eng.take_magic(100 * (100 + st.mr) / 100, st)
    assert abs((hp1 - eng.hp) - 50) < 1e-6


def test_will_cuts_magic_10_pct_max_10():
    eng = engine("Will")
    st = eng.stats()
    hp0 = eng.hp
    eng.take_magic(50 * (100 + st.mr) / 100, st)
    assert abs((hp0 - eng.hp) - 45) < 1e-6
    hp1 = eng.hp
    eng.take_magic(500 * (100 + st.mr) / 100, st)
    assert abs((hp1 - eng.hp) - 490) < 1e-6


def test_hope_adds_mr_and_extends_per_hit():
    eng = engine("Hope")
    st = eng.stats()
    mr0 = st.mr
    eng.hp = st.max_hp * 0.6
    eng.take_damage(st.max_hp * 0.2, st)            # under 50%: Avatar on
    assert eng.stats().mr > mr0 + 1
    end = eng.avatar_until
    tgt = shaper()
    eng.enemies = [tgt]
    for _ in range(5):
        eng.basic_attack(tgt, eng.stats())
    assert abs(eng.avatar_until - (end + 3)) < 1e-9   # +1 s a hit, at most 3


def test_impulse_reach_is_450():
    assert KNOBS["zealous_charge_range"] == 450.0
