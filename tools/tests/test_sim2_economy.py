"""
Sim 2.0 step (a), 2026-12-23: economy + cooldown rules from the game files
(notes/sim2/REPORT.md, map_vim.md, kits.md). Run: python -m pytest tools/tests -q

  - Spirit Wells: ~142 vim by 5:00, then 54 a minute (2 wells x 18 workers x 1.5)
  - the clear ends with his own Money Pigs (not the enemy's), at most once
  - Basko: one empowered Q per W/E/R cast; E cooldown paid at the recast / window end
  - Salous: Q cooldown paid after the last lunge / window end
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import basko as bk  # noqa: E402
import salous as sl  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS, passive_vim, well_vim  # noqa: E402


def creature(hp=100000):
    c = sim.Enemy("Big", hp, 0, 0, attack=0, interval=1e9)
    c.aggro = True
    return c


def run(eng, seconds, dt=0.05):
    end = eng.t + seconds
    while eng.t < end - 1e-9:
        eng.step(dt)


def engine(shaper, order="QWEQQ", level=1):
    return sim.make_engine({"page": {}, "passive": None, "items": [], "consumables": [],
                            "order": order, "shaper": shaper}, level=level)


# ---------------------------------------------------------------- Spirit Wells
def test_well_income_by_5_min_and_after():
    assert abs(well_vim(300) - 141.75) < 1e-6           # report: "~142 by 5:00"
    assert well_vim(0) == 0 and well_vim(15) == 0       # first worker arrives at 0:15
    per_min_full = well_vim(660) - well_vim(600)
    assert abs(per_min_full - 54.0) < 1e-6              # 2 wells x 18 x 1.5


def test_passive_vim_adds_the_wells():
    assert abs(passive_vim(300) - (400 + 141.75)) < 1e-6   # 100/min from 1:00 + wells


def test_wells_off_gives_the_old_income():
    old = KNOBS["spirit_wells"]
    KNOBS["spirit_wells"] = 0
    try:
        assert passive_vim(300) == 400
    finally:
        KNOBS["spirit_wells"] = old


# ---------------------------------------------------------------- Money Pigs
def test_clear_ends_with_own_pigs_once():
    r = sim.run_clear({"page": {}, "passive": None, "items": ["Resilience"], "consumables": [],
                       "order": "QEWQQ"})
    places = [row["camp"] for row in r["log"]]
    assert places[-1] == "boar-nw"                       # own side (nearer the Mortal fountain)
    assert places.count("boar-nw") == 1 and "boar-se" not in places
    assert r["log"][-1]["start"] >= 210                  # pigs spawn at 3:30


def test_pigs_off_gives_the_old_clear():
    old = KNOBS["pigs_after_clear"]
    KNOBS["pigs_after_clear"] = False
    try:
        r = sim.run_clear({"page": {}, "passive": None, "items": ["Resilience"], "consumables": [],
                           "order": "QEWQQ"})
        assert all("boar" not in row["camp"] for row in r["log"])
    finally:
        KNOBS["pigs_after_clear"] = old


# ---------------------------------------------------------------- Basko
def test_basko_one_empowered_q_per_cast():
    eng = engine("basko")
    eng.enemies = [creature()]
    eng.in_combat = True
    st = eng.stats()
    eng.cast_W(st)
    eng.t += 0.3
    assert eng.q_empowered()
    eng.cast_Q(eng.enemies[0], st)
    eng.t += 0.3
    assert not eng.q_empowered()          # the W's amp is used up, though still within 3 s
    eng.cast_E1(st)
    eng.t += 0.3
    assert eng.q_empowered()              # a new W/E/R cast gives a new one


def test_basko_e_cooldown_after_recast():
    eng = engine("basko", order="EQWQQ")
    eng.enemies = [creature()]
    eng.in_combat = True
    st = eng.stats()
    cd = bk.ability_cooldown(bk.E_CD, st)
    t0 = eng.t
    eng.cast_E1(st)
    assert abs(eng.ready["E"] - (t0 + KNOBS["e_recast_window_s"] + cd)) < 1e-9   # unused window
    eng.t = t0 + 2.0
    eng.cast_E2(st)
    assert abs(eng.ready["E"] - (t0 + 2.0 + cd)) < 1e-9                         # paid at the recast


# ---------------------------------------------------------------- Salous
def test_salous_q_cooldown_after_last_lunge():
    eng = engine("salous")
    camp = [creature(), creature(), creature()]
    eng.enemies = camp
    eng.in_combat = True
    st = eng.stats()
    cd = bk.ability_cooldown(sl.cd_value(sl.Q_CD, 1), st)
    t0 = eng.t
    eng.cast_Q1(camp[0], st, aoe_ok=True)
    assert abs(eng.ready["Q"] - (t0 + sl.Q_MARK_S + cd)) < 1e-9     # window still open
    eng.t = t0 + 0.5
    eng.cast_Q2(camp[0], st)
    eng.cast_Q2(camp[1], st)
    assert eng.ready["Q"] > eng.t + cd                              # one mark left
    eng.cast_Q2(camp[2], st)
    assert abs(eng.ready["Q"] - (eng.t + cd)) < 1e-9                # last lunge pays it
