# The fight -> farm -> fight loop in tools/specialty_search.py.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pytest
import late_game as lg, search2 as s2, sim, specialty_search as sp
from knobs import KNOBS

CHECK = {"level": 9, "game_time_s": 740, "creature_kills": 60, "enemy_vim": 6000, "dmg_mult": 1.0}
CTX = {"level": 9, "t": 740}


@pytest.fixture(autouse=True)
def knobs():
    old = dict(KNOBS); KNOBS["dt"] = 0.05
    yield
    KNOBS.clear(); KNOBS.update(old)


def freia(*items):
    return dict(s2.shaper_setup("freia"), items=list(items), consumables=[], kills0=60)


def test_full_health_is_the_old_duel_and_a_hurt_start_ends_lower():
    f = freia("Ambition", "Strife")
    a, b, c = lg.run_duel(f, CHECK, "opener"), lg.run_duel(f, dict(CHECK, start_hp=1.0), "opener"), lg.run_duel(f, dict(CHECK, start_hp=0.5), "opener")
    assert a["margin"] == pytest.approx(b["margin"]) and c["margin"] < b["margin"] - 0.2


def test_lifedrain_cannot_bring_him_back_from_the_dead():
    assert sp.margin({"margin": 0.3, "lowest": -0.1}) < 0
    assert sp.margin({"margin": 0.3, "lowest": 0.1}) == 0.3


def test_two_fights_are_harder_than_one_and_camps_help():
    f = freia("Ambition", "Strife"); fight = sp.fighter(f, CHECK, 0.05); fill = sp.refill(f, CTX, 0.05)
    one, walk, camps = sp.solve(fight), sp.loop(fight, fill[0]), sp.loop(fight, fill[3])
    assert walk < one and walk < camps <= one * 1.03


def test_lifedrain_heals_more_on_the_way_than_none():
    a, b = sp.refill(freia("Ambition"), CTX, 0.05), sp.refill(freia("Destruction"), CTX, 0.05)
    assert a[1](0.35) > b[1](0.35) + 0.05


def test_the_straight_line_between_the_two_starts_is_close():
    f = freia("Destruction", "Conquest"); fill, make, camps = sp.refill(f, CTX, 0.05), sim.make_engine, sim.camps_for
    def hurt(*a, **k):
        e = make(*a, **k); e.hp = 0.35 * e.stats().max_hp
        return e
    sim.make_engine, sim.camps_for, KNOBS["pigs_after_clear"] = hurt, lambda s: camps(s)[:3], False
    try:
        r = sim.run_clear(dict(f, tactic="all_in"), start_level=9, start_time=740)
    finally:
        sim.make_engine, sim.camps_for = make, camps
    for n in (1, 3):
        assert fill[n](0.35) == pytest.approx(max(fill[0](0.35), r["log"][n - 1]["hp"] / r["max_hp"]), abs=0.06)      # a camp that costs Health is skipped


def test_after_18_minutes_he_does_not_farm_between_fights():
    assert set(sp.refill(freia("Ambition"), {"level": 14, "t": 1200}, 0.05)) == {0}


def test_fight_rhythm_off_changes_nothing_and_on_makes_the_kill_take_longer():
    f = freia("Ambition", "Voracity", "Creation")
    off = lg.run_duel(f, CHECK, "opener")
    KNOBS["fight_rhythm"] = {"in_s": 1.9, "out_s": 0.0, "out_damage": 0.65}
    never_out = lg.run_duel(f, CHECK, "opener")
    KNOBS["fight_rhythm"] = {"in_s": 1.9, "out_s": 1.5, "out_damage": 0.65}
    on = lg.run_duel(f, CHECK, "opener")
    assert never_out["ttk"] == pytest.approx(off["ttk"]) and never_out["margin"] == pytest.approx(off["margin"])
    assert off["ttk"] > 1.9 and off["ttk"] < on["ttk"] < off["ttk"] * 2.5
    assert on["taken"] > off["taken"]          # a longer fight against the same enemy hurts more
