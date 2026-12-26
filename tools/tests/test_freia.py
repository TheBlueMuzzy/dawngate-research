"""
Freia kit tests. Run from the repo folder:  python -m pytest tools/tests -q

  - the shaper factory picks Freia, with her own base stats
  - Rage: starts at 0, fills to 50, +5 per basic attack, drains out of combat
  - recasts only with 50 Rage and inside the window
  - Q recast = the bleed's rest + the extra hit
  - Mounting Fury: max 6 stacks, gone after 3 s; Wrath (R) doubles its Haste
  - Wrath's bonus grows with the target's missing Health
  - E slows, E recast stuns; on-hit items work on her basic attacks
  - a full first clear runs and she lives (Warden page, the guide's page)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import freia as fr  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402


def setup(order="QWEQQ", items=()):
    return {"page": {}, "passive": None, "items": list(items), "consumables": [], "order": order,
            "shaper": "freia"}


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


def only(eng, *slots):
    """Block every ability but `slots` (first casts) and basic attacks."""
    for a in "QWER":
        if a not in slots:
            eng.ready[a] = 1e9
    eng.attack_ready = 1e9


def test_factory_picks_freia_with_her_stats():
    eng = sim.make_engine(setup())
    assert type(eng) is sim.FreiaEngine
    assert not eng.HAS_UNDERDOG
    st = eng.stats()
    assert st.max_hp == 540 and st.armor == 19 and st.attack_dmg == 61
    assert abs(st.attack_interval - 1.4) < 1e-9 and st.move == 400


def test_rage_start_regen_attack_and_decay():
    eng = sim.make_engine(setup())
    assert eng.rage == 50                              # 0:00 (game files: the passive sets 50)
    eng.rage = 0
    eng.wait(10.0)
    assert abs(eng.rage - 10.0 * KNOBS["freia_rage_regen_per_s"]) < 1e-6   # fills at the knob's rate
    eng.wait(60.0)
    assert eng.rage == fr.RAGE_SPLIT                   # fills to 50, no further
    c = creature()
    eng.enemies = [c]
    eng.in_combat = True
    eng.basic_attack(c, eng.stats())
    assert eng.rage == 55
    eng.in_combat = False
    eng.wait(0.5)
    assert abs(eng.rage - (55 - 0.5 * KNOBS["freia_rage_decay_per_s"])) < 1e-9
    eng.wait(10.0)
    assert eng.rage == fr.RAGE_SPLIT                   # drains down to 50 only
    # a later engine (gank / duel) starts at 50
    assert sim.make_engine(setup(), level=5).rage == fr.RAGE_SPLIT


def test_recast_needs_50_rage_and_the_window():
    eng = sim.make_engine(setup(order="QWEQQ"), level=1)
    c = creature()
    eng.enemies = [c]
    eng.in_combat = True
    eng.rage = 40
    eng.cast_Q1(c, eng.stats())
    assert not eng.recast_open("Q")                    # 40 Rage: no
    eng.rage = 50
    assert eng.recast_open("Q")
    assert fr.recast_window("Q") == 3.0                # game files: Q 3, W 4, E 3
    eng.t += fr.recast_window("Q") + 0.01
    assert not eng.recast_open("Q")                    # window over
    # the AI spends it when both hold
    eng2 = sim.make_engine(setup(order="QWEQQ"), level=1)
    eng2.enemies = [creature()]
    eng2.in_combat = True
    eng2.rage = 50
    only(eng2, "Q")
    run(eng2, 1.0)
    assert eng2.casts["Q"] == 2
    assert eng2.rage < 5                               # 50 spent (refills slowly below 50)


def test_first_cast_waits_while_its_recast_is_open():
    # During the recast window the button IS the recast: a cooldown cut (Zeal's
    # Fast Forward) must not let a new first cast replace it (2026-12-21: Zeal
    # scored worse WITH its passive, .587 vs .655, because Q1 kept eating the recast).
    eng = sim.make_engine(setup(order="QWEQQ"), level=1)
    c = creature()
    eng.enemies = [c]
    eng.in_combat = True
    eng.rage = 40                                      # no recast yet
    only(eng, "Q")
    eng.ready["Q"] = 0.0
    run(eng, 0.1)
    assert eng.casts["Q"] == 1
    eng.ready["Q"] = eng.t                             # cut to "ready" inside the window
    run(eng, 0.5)
    assert eng.casts["Q"] == 1                         # no new Q1 while the window is open
    eng.rage = 50
    run(eng, 0.05)
    assert eng.casts["Q"] == 2 and eng.recast_until["Q"] < 0   # the recast went off


def test_q_recast_is_rest_of_bleed_plus_extra():
    eng = sim.make_engine(setup(order="QWEQQ"), level=1)
    tgt = shaper()
    eng.enemies = [tgt]
    eng.in_combat = True
    eng.rage = 0                                       # no recast yet
    only(eng, "Q")
    eng.tick = lambda dt, st: None                     # keep Rage at 0
    run(eng, 2.2)                                      # cast at 0, ticks at 1.0 and 2.0 (game files: 1 s)
    assert eng.casts["Q"] == 1
    n = round(fr.Q_BLEED_S / KNOBS["freia_q_tick_s"])
    per = fr.Q_BLEED[0] / n                            # Armor 0, no Power, shaper: no Hunter bonus
    ticks = n - eng.gouges[0][2]                       # ticks landed so far
    assert ticks == 2
    dealt = tgt.max_hp - tgt.hp
    assert abs(dealt - ticks * per) < 1e-6
    eng.rage = 50
    eng.cast_Q2(eng.stats())
    expected = fr.Q_BLEED[0] + fr.Q_EXTRA[0]           # whole bleed + extra, in total
    assert abs((tgt.max_hp - tgt.hp) - expected) < 1e-6
    assert eng.gouges == []                            # the bleed is used up
    run(eng, 3.0)
    assert abs((tgt.max_hp - tgt.hp) - expected) < 1e-6


def test_fury_caps_at_6_and_expires_after_3s():
    eng = sim.make_engine(setup(), level=1)
    base = eng.stats().haste
    c = creature()
    eng.enemies = [c]
    for _ in range(8):
        eng.basic_attack(c, eng.stats())
    assert eng.fury_stacks() == fr.FURY_MAX
    per = fr.fury_haste_per_stack(1)
    assert abs(per - 5.32) < 1e-9                      # game files: 5 + 0.32 x level
    assert abs(eng.stats().haste - (base + 6 * per)) < 1e-9
    eng.t += fr.FURY_S - 0.01
    assert eng.fury_stacks() == 6
    eng.t += 0.02
    assert eng.fury_stacks() == 0 and eng.stats().haste == base
    # 2 stacks a hit on a shaper
    s = shaper()
    eng.basic_attack(s, eng.stats())
    assert eng.fury_stacks() == 2


def test_wrath_doubles_fury_haste():
    eng = sim.make_engine(setup(), level=6)
    s = shaper()
    eng.enemies = [s]
    base = eng.stats().haste
    eng.basic_attack(s, eng.stats())                   # 2 stacks
    one = eng.stats().haste - base
    eng.cast_R(s, eng.stats())
    assert abs((eng.stats().haste - base) - 2 * one) < 1e-9
    eng.basic_attack(s, eng.stats())                   # stacks refreshed...
    eng.t += 1.0
    eng.wrath_until = eng.t - 0.01                     # ...Wrath just ended
    assert abs((eng.stats().haste - base) - 2 * one) < 1e-9   # 4 stacks x single


def test_fury_does_not_run_out_during_wrath():
    """Game files: while R lasts the stacks don't expire; 3 s after it ends."""
    eng = sim.make_engine(setup(), level=6)
    s = shaper()
    eng.enemies = [s]
    eng.basic_attack(s, eng.stats())                   # 2 stacks
    eng.cast_R(s, eng.stats())
    eng.t += fr.R_DURATION - 0.5
    assert eng.fury_stacks() == 2                      # long past the usual 3 s
    eng.t += 0.5 + fr.FURY_S - 0.01
    assert eng.fury_stacks() == 2
    eng.t += 0.02
    assert eng.fury_stacks() == 0


def test_cooldown_starts_after_the_recast_or_window():
    """Game files: Q/W/E pay their cooldown when the recast is used or the
    window ends, not at the first cast."""
    eng = sim.make_engine(setup(order="QWEQQ"), level=1)
    c = creature()
    eng.enemies = [c]
    eng.rage = 0
    st = eng.stats()
    cd = fr.ability_cooldown(fr.cd_value(fr.Q_CD, 1), st)
    eng.cast_Q1(c, st)
    assert abs(eng.ready["Q"] - (eng.t + fr.recast_window("Q") + cd)) < 1e-9
    eng.t += 1.0
    eng.rage = 50
    eng.cast_Q2(eng.stats())
    assert abs(eng.ready["Q"] - (eng.t + cd)) < 1e-9


def test_wrath_bonus_scales_with_missing_health():
    eng = sim.make_engine(setup(), level=6)
    assert fr.r_bonus(1, 0, 0.0) == 0
    assert abs(fr.r_bonus(1, 0, 0.5) - 0.5 * 175) < 1e-9
    assert abs(fr.r_bonus(1, 0, 1.0) - 175) < 1e-9
    full = shaper(1000)
    half = shaper(1000)
    half.hp = 500
    eng.enemies = [full, half]
    eng.wrath_until = eng.t + 8
    st = eng.stats()
    eng.basic_attack(full, st)
    d_full = 1000 - full.hp
    eng.basic_attack(half, st)
    d_half = 500 - half.hp
    assert abs((d_half - d_full) - 0.5 * fr.R_BONUS[0]) < 1e-6


def test_fear_stops_swings():
    eng = sim.make_engine(setup(), level=6)
    s = shaper()
    s.next_swing = 0.2
    eng.enemies = [s]
    eng.cast_R(s, eng.stats())
    assert s.next_swing == eng.t + fr.R_FEAR_S


def test_e_slows_and_recast_stuns():
    eng = sim.make_engine(setup(order="EQWEE"), level=1)
    tgt = shaper()
    eng.enemies = [tgt]
    eng.cast_E1(tgt, eng.stats())
    assert tgt.slow_pct == fr.E_SLOW and tgt.slow_until == eng.t + fr.E_SLOW_S
    eng.rage = 50
    assert eng.recast_open("E")
    first = tgt.max_hp - tgt.hp
    hp = tgt.hp
    eng.cast_E2(eng.stats())
    assert tgt.stunned_until == eng.t + fr.E_STUN
    assert abs((hp - tgt.hp) - first) < 1e-6           # game files: the recast hits again


def test_on_hit_items_on_her_basic_attacks():
    # Abolition has Precision (+20 physical on hit), Finesse Exploit Weakness
    for item, key in (("Abolition", "precision"), ("Finesse", "exploit_weakness")):
        eng = sim.make_engine(setup(items=[item]), level=1)
        assert eng.fx.get(key)
        tgt = shaper()
        eng.basic_attack(tgt, eng.stats())
        assert eng.dealt_by.get("item", 0) > 0          # the on-hit landed
    eng = sim.make_engine(setup(items=["Finesse"]), level=1)
    tgt = shaper()
    eng.basic_attack(tgt, eng.stats())
    assert tgt.stacks("exploit", eng.t) == 1


def test_gank_slow_hook_slows_the_runner():
    """E's slow (and the E recast's stun) enter the gank chase through
    Enemy.slow_pct / stunned_until: with them the target runs less far."""
    slowed = sim.run_gank(setup(order="EWQEE"), 3, 380.0)
    old = (fr.E_SLOW, fr.E_STUN)
    try:
        fr.E_SLOW, fr.E_STUN = 0.0, 0.0
        free = sim.run_gank(setup(order="EWQEE"), 3, 380.0)
    finally:
        fr.E_SLOW, fr.E_STUN = old
    assert slowed["run_units"] < free["run_units"] or slowed["pct"] > free["pct"]


def test_full_first_clear_warden_page():
    import three_loadouts as tl
    base = tl.bases()["basko"]
    _, page = tl.HIS["warden"]
    r = sim.run_clear(dict(base, shaper="freia", page=page, passive=("warden",), order="QWEQQ"))
    assert not r["died"] and r["camps_done"] == 10 + KNOBS["pigs_after_clear"]   # + his own pigs
    assert r["hp_left"] > 0
    assert r["casts"]["Q"] > 10 and r["casts"]["W"] > 5 and r["casts"]["E"] > 5


def test_impulse_dash_closes_the_gap_before_w():
    """Impulse's Zealous Charge: out of melee range in a chase, she dashes in
    (W kept for later); 20 s before it works again."""
    import basko as bk
    eng = sim.make_engine(setup(items=("Impulse",)), level=11)
    target = shaper()
    eng.enemies = [target]
    eng.in_combat = True
    eng.gap = 400.0   # game files: Impulse reach 450
    w_ready = eng.ready["W"]
    assert eng.choose_and_act(eng.stats())
    assert eng.gap <= bk.ATTACK_RANGE
    assert eng.ready["W"] == w_ready              # W not spent
    eng.gap = 400.0
    eng.choose_and_act(eng.stats())               # dash on cooldown: W leaps instead
    assert eng.ready["W"] > w_ready
    # without the item, W is the gap closer
    plain = sim.make_engine(setup(), level=11)
    plain.enemies, plain.in_combat, plain.gap = [shaper()], True, 400.0
    plain.choose_and_act(plain.stats())
    assert plain.ready["W"] > plain.t


def test_pursuit_speeds_her_up_and_slows_the_target_for_two_seconds():
    eng = sim.make_engine(setup(items=("Pursuit",)), level=11)
    target = shaper()
    eng.enemies = [target]
    assert eng.relentless(eng.t) == 0
    eng.on_damage(target, 50.0, "phys", "basic", eng.stats())
    assert eng.relentless(eng.t + 1.9) == 50 and eng.relentless(eng.t + 2.1) == 0
    plain = sim.make_engine(setup(), level=11)
    plain.enemies = [target]
    plain.on_damage(target, 50.0, "phys", "basic", plain.stats())
    assert plain.relentless(plain.t) == 0
