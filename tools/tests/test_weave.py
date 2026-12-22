"""
Basic-attack weave (burst check 2026-12-22). Run: python -m pytest tools/tests -q

The old Petrus play vs a shaper was abilities first (R > W > Q > E spin);
in a burst kill the target died in the spin before any basic attack, so
Conquest's Aftermath (armed by an ability, used by the next basic) never
fired. Knob petrus_weave: "off" / "aftermath" / "always"; sim2's judges try
every mode in weave_modes and keep the best per judge.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import search2 as s2  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402

ORDER = "QWEQWRQWEQWRQWEQWR"


def petrus(items=()):
    return {"shaper": "petrus", "page": {}, "passive": None, "items": list(items),
            "consumables": [], "order": ORDER}


def shaper_target():
    return sim.Enemy("Target", 100000, 50, 50, attack=0, interval=1e9, is_shaper=True)


def one_choice(items, weave):
    """W is ready and Aftermath may be armed: what does he do first?"""
    old = KNOBS["petrus_weave"]
    KNOBS["petrus_weave"] = weave
    try:
        eng = sim.make_engine(petrus(items), level=16, t=1200.0)
        tgt = shaper_target()
        eng.enemies = [tgt]
        st = eng.stats()
        eng.cast_R(tgt, st)                  # an ability: arms Aftermath (if owned)
        eng.t = eng.cast_lock
        eng.attack_ready = eng.t
        casts_before = dict(eng.casts)
        eng.choose_and_act(eng.stats())
        return eng, dict(eng.casts) != casts_before
    finally:
        KNOBS["petrus_weave"] = old


def test_aftermath_weave_lands_the_armed_basic_first():
    eng, cast = one_choice(["Conquest"], "aftermath")
    assert not cast                                         # a basic, not W
    assert eng.aftermath_until < 0                          # Aftermath used up
    assert abs(eng.cast_lock - (eng.t + KNOBS["petrus_basic_windup_s"])) < 1e-9


def test_off_keeps_the_old_ability_first_order():
    eng, cast = one_choice(["Conquest"], "off")
    assert cast and eng.casts.get("W") == 1
    assert eng.aftermath_until >= eng.t                     # still armed


def test_aftermath_weave_does_nothing_without_conquest():
    eng, cast = one_choice(["Destruction"], "aftermath")
    assert cast and eng.casts.get("W") == 1


def test_always_weaves_for_any_build():
    eng, cast = one_choice(["Destruction"], "always")
    assert not cast


def test_weave_modes_skip_aftermath_without_conquest():
    old = KNOBS["weave_modes"]
    KNOBS["weave_modes"] = ["off", "aftermath", "always"]
    try:
        assert s2.weave_modes(petrus(["Destruction"])) == ["off", "always"]
        assert s2.weave_modes(petrus(["Conquest"])) == ["off", "aftermath", "always"]
    finally:
        KNOBS["weave_modes"] = old
    assert s2.weave_modes(petrus(["Conquest"])) == [KNOBS["petrus_weave"]]
