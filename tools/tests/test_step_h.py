"""
Sim 2.0 step (h) tests: the enemy team archetypes (plain rules), the
reacting enemy items and the kit duel's calibration knob (unset = byte-
identical to before), the matchup duel, and the coach lookup.
    python -m pytest tools/tests/test_step_h.py -q
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, TOOLS)

import pytest  # noqa: E402

import basic_builds as bb  # noqa: E402
import coach_lookup as cl  # noqa: E402
import enemy_kits as ek  # noqa: E402
import late_game as lg  # noqa: E402
import matchup_builds as mb  # noqa: E402
import search2 as s2  # noqa: E402
from knobs import KNOBS  # noqa: E402

ROOT = os.path.dirname(TOOLS)


# ------------------------------------------------------------ archetype rules
def toy_tables():
    """Hand-made kit profiles + pool rows, the real rules file."""
    prof = lambda groups, magic: {"groups": groups, "magic_share": magic}
    return {
        "matchup_rules": mb.load_rules(),
        "threat": {"profiles": {"P": prof(["physical"], 0.0), "PB": prof(["physical", "burst"], 0.1),
                                "M": prof(["magic"], 0.8), "M6": prof([], 0.62), "C": prof(["cc_heavy"], 0.3),
                                "MC": prof(["magic", "cc_heavy", "burst"], 0.9), "N": prof(["physical"], 0.4)}},
        "pools": {"shapers": {"P": {"slot": "carry", "phys": 1.0}, "PB": {"slot": "carry", "phys": 1.0},
                              "M": {"slot": "mage", "phys": 0.1}, "M6": {"slot": "rsupport", "phys": 0.2},
                              "C": {"slot": "tank", "phys": 0.8}, "MC": {"slot": "rsupport", "phys": 0.1},
                              "N": {"slot": "bruiser", "phys": 0.6},
                              "J": {"slot": "jungle", "phys": 1.0}, "JM": {"slot": "jungle", "phys": 0.3}}},
    }


def test_dealer_rules_profile_first_then_the_pool_file():
    T = toy_tables()
    assert cl.is_dealer("P", "physical", T) and not cl.is_dealer("M", "physical", T)
    assert cl.is_dealer("M6", "magic", T)            # 62% measured magic: over the 60% line (group 70% not needed)
    assert not cl.is_dealer("N", "magic", T)         # 40%: under it
    assert cl.is_dealer("J", "physical", T)          # no profile: the pool file's 100% physical
    assert cl.is_dealer("JM", "magic", T) and not cl.is_dealer("JM", "physical", T)
    assert not cl.is_dealer("J", "burst", T)         # no profile: never burst / cc
    assert cl.is_dealer("C", "tank", T) and cl.is_dealer("N", "tank", T) and not cl.is_dealer("P", "tank", T)
    assert cl.is_dealer("Nobody", "physical", T) is None
    with pytest.raises(ValueError):
        cl.is_dealer("P", "sneaky", T)


def test_archetype_rules_on_hand_made_teams():
    T = toy_tables()
    c = cl.classify_comp(["P", "P", "PB", "J", "M"], T)          # 4 physical
    assert c["fits"] == ["physical_heavy"] and c["primary"] == "physical_heavy"
    c = cl.classify_comp(["P", "P", "PB", "M", "M"], T)          # only 3 physical, 2 magic
    assert c["primary"] == "balanced" and c["counts"]["physical"] == 3
    assert cl.classify_comp(["M", "M6", "JM", "P", "P"], T)["primary"] == "magic_heavy"   # 3 magic
    assert cl.classify_comp(["PB", "PB", "MC", "P", "M"], T)["primary"] == "burst_heavy"
    assert cl.classify_comp(["C", "MC", "MC", "P", "M"], T)["fits"] == ["magic_heavy", "cc_heavy"]   # burst 2: not a majority
    # a tanky team that is also physical-heavy: tanky comes first (data/matchup.json primary_order)
    c = cl.classify_comp(["C", "N", "P", "P", "J"], T)
    assert c["fits"] == ["tanky", "physical_heavy"] and c["primary"] == "tanky"
    assert cl.classify_comp(["P", "P", "P", "Ghost", "M"], T)["unknown"] == ["Ghost"]


def test_every_archetype_has_a_plain_rule_a_why_and_comps():
    rules = mb.load_rules()
    names = [a["name"] for a in rules["archetypes"]]
    assert names == list(mb.ARCHETYPES) and set(rules["primary_order"]) == set(names)
    for a in rules["archetypes"]:
        assert a["plain"] and a["why"]
    arch = mb.archetypes(rules=rules)
    comps = mb.sample(rules)
    assert len(comps) == 40
    for a, d in arch.items():
        assert len(d["comps"]) >= 7, a                   # each archetype has real comps behind it
        assert abs(sum(w for _, w in d["kits"]) - 1.0) < 1e-5 and len(d["kits"]) <= rules["duel_kits"]["top_n"]
    # balanced = exactly the comps that fit nothing else; every comp is somewhere
    for i, c in enumerate(comps):
        fits = cl.classify_comp(c["shapers"])["fits"]
        assert (i in arch["balanced"]["comps"]) == (fits == ["balanced"])
        assert any(i in d["comps"] for d in arch.values())
    assert arch["magic_heavy"]["phys"] < arch["balanced"]["phys"] < arch["physical_heavy"]["phys"]


def test_real_teams_classify_as_expected():
    # a bot team: 2 carries + Renzo + Desecrator + Freia
    c = cl.classify_comp(["Mikella", "Renzo", "Nissa", "Desecrator", "Freia"])
    assert c["fits"] == ["tanky", "cc_heavy", "physical_heavy"]
    assert cl.classify_comp(["Nissa", "Desecrator", "Faris", "Dibs", "Voluc"])["primary"] == "magic_heavy"
    assert cl.classify_comp(["Varion", "Renzo", "Faris", "Dibs", "Voluc"])["primary"] == "balanced"


# ------------------------------------------------------------ the reacting enemy + calibration knob
def test_reaction_follows_our_damage_type_and_role():
    wp, wm = mb.type_weights("basko")
    assert (wp, wm) == (1.0, 0.0)                      # 83% physical: full Armor reaction
    assert mb.type_weights("desecrator") == (0.0, 1.0) # 75% magic: full MR, no Armor
    p = mb.kit_peaks("basko", "physical_heavy", ["Renzo", "Vex", "Amarynth", "Freia"])
    assert p["Renzo"] == [1.6, 1.0] and p["Vex"] == [1.3, 1.0] and p["Amarynth"] == [1.2, 1.0] and p["Freia"] == [1.4, 1.0]
    assert mb.kit_peaks("desecrator", "tanky", ["Vex"])["Vex"] == [1.0, 2.0]   # tanky: x2 for everyone


def test_reaction_ramp_by_phase():
    mu = {"ramp": mb.load_rules()["reaction"]["ramp"], "peaks": {"K": [2.0, 1.5]}}
    assert s2.reaction_mults(mu, "K", 300) == (1.0, 1.0)      # nobody reacts before 9:00
    assert s2.reaction_mults(mu, "K", 540) == (1.0, 1.0)
    a, m = s2.reaction_mults(mu, "K", 1020)                   # halfway 9:00 -> 25:00
    assert a == pytest.approx(1.5) and m == pytest.approx(1.25)
    assert s2.reaction_mults(mu, "K", 1500) == (2.0, 1.5)
    assert s2.reaction_mults(mu, "K", 2400) == (2.0, 1.5)     # held at the peak after 25:00 (not run on)


def test_enemy_items_default_is_unchanged():
    base = lg.enemy_items(9000.0)
    old = (KNOBS["enemy_item_armor_mult"], KNOBS["enemy_item_mr_mult"])
    assert old == (1.0, 1.0)
    try:
        KNOBS["enemy_item_armor_mult"] = 2.0
        two = lg.enemy_items(9000.0)
    finally:
        KNOBS["enemy_item_armor_mult"], KNOBS["enemy_item_mr_mult"] = old
    assert two["Armor"] == pytest.approx(2 * base["Armor"]) and two["Power"] == base["Power"]
    assert lg.enemy_items(9000.0) == base


def _setup_check(sh="basko", lv=11, t=900.0):
    setup = dict(s2.shaper_setup(sh), items=["Conquest", "Strife"], consumables=[], kills0=40)
    return setup, {"level": lv, "game_time_s": t, "creature_kills": 40, "enemy_vim": 6000.0}


def test_kit_damage_multiplier_unset_or_one_is_byte_identical():
    setup, check = _setup_check()
    for kit in ("Vex", "Renzo", "Amarynth"):
        a = ek.run_kit_duel(setup, check, None, kit)
        b = ek.run_kit_duel(setup, dict(check, kit_dmg_mult=1.0), None, kit)
        assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)
        c = ek.run_kit_duel(setup, dict(check, kit_dmg_mult=2.0), None, kit)
        assert c["taken"] > a["taken"] and c["margin"] < a["margin"]    # a harder-hitting kit


def test_kit_damage_multiplier_scales_basics_and_abilities():
    setup, check = _setup_check()
    a = ek.run_kit_duel(setup, check, None, "Vex")             # Vex: basics + abilities
    b = ek.run_kit_duel(setup, dict(check, kit_dmg_mult=0.5), None, "Vex")
    assert b["margin"] > a["margin"]
    # the knob still refuses the average enemy's calibration on a kit
    with pytest.raises(ValueError):
        ek.run_kit_duel(setup, dict(check, dmg_mult=2.0), None, "Vex")


def _mu(kits, calib=1.0, peaks=(1.0, 1.0)):
    m = {"name": "toy", "kits": kits, "ramp": [[540, 0.0], [1500, 1.0]],
         "peaks": {k: list(peaks) for k, _ in kits}, "calib": {k: [[0.0, calib], [1.0, calib]] for k, _ in kits}}
    m["id"] = json.dumps(m, sort_keys=True)
    return m


def test_matchup_duel_is_the_weighted_kit_duel():
    setup, check = _setup_check()
    ctx = {"key": "t", "level": 11, "t": 900.0, "kills": 40.0, "enemy_vim": 6000.0, "enemy_f": 1.0}
    dt = KNOBS["dt"]
    one = s2.matchup_duel(setup, ctx, _mu([["Vex", 1.0]]))
    assert one == pytest.approx(lg.duel(setup, check, dt, enemy="Vex")["margin"])
    mix = s2.matchup_duel(setup, ctx, _mu([["Vex", 0.25], ["Renzo", 0.75]]))
    want = 0.25 * lg.duel(setup, check, dt, enemy="Vex")["margin"] + 0.75 * lg.duel(setup, check, dt, enemy="Renzo")["margin"]
    assert mix == pytest.approx(want)
    # enemy strength scales the kit's vim; the reaction and the knobs are put back after
    strong = s2.matchup_duel(setup, dict(ctx, enemy_f=1.3), _mu([["Vex", 1.0]]))
    assert strong == pytest.approx(lg.duel(setup, dict(check, enemy_vim=7800.0), dt, enemy="Vex")["margin"])
    s2.matchup_duel(setup, dict(ctx, t=1500.0), _mu([["Vex", 1.0]], peaks=(2.0, 1.0)))
    assert (KNOBS["enemy_item_armor_mult"], KNOBS["enemy_item_mr_mult"]) == (1.0, 1.0)


def test_reacting_armor_makes_rage_worth_more():
    """The point of the reaction (ENGINE_RERUN 'Rage vs an enemy that stacks
    Armor'): against x2 item Armor, Rage's pierce gains on plain Power."""
    ctx = {"key": "t", "level": 14, "t": 1500.0, "kills": 60.0, "enemy_vim": 11000.0, "enemy_f": 1.0}
    base = dict(s2.shaper_setup("petrus"), consumables=[], kills0=60)
    gain = {}
    for peaks in ((1.0, 1.0), (2.0, 1.0)):
        mu = _mu([["Renzo", 1.0]], calib=2.0, peaks=peaks)
        r = s2.matchup_duel(dict(base, items=["Judgement", "Conquest", "Rage"]), ctx, mu)
        o = s2.matchup_duel(dict(base, items=["Judgement", "Conquest", "Supremacy"]), ctx, mu)
        gain[peaks] = r - o
    assert gain[(2.0, 1.0)] > gain[(1.0, 1.0)]


def test_no_matchup_knob_reproduces_the_stored_basic_build():
    """Unset knob = step (g)'s judge, byte for byte: the basic build's centre
    numbers re-judged now equal the stored ones (results/basic_builds/)."""
    assert "matchup" not in KNOBS
    res = bb.load_results()["basko_basic"]
    goal = s2.load_goals()["basko_basic"]
    fin = res["climb"]["final"]
    with bb.anchors_set(res["anchors"]):
        rows = s2.judge_builds(goal, s2.shaper_setup("basko"), res["curves"], [tuple(fin["order"])], goal_key="basko_basic")
    assert round(rows[0]["score"], 4) == fin["centre_score"]
    for a, b in zip(rows[0]["per_buy"], fin["per_buy"]):
        assert a == b


def test_ref_cache_key_sees_the_matchup_and_the_resist_knobs():
    ref = dict(s2.shaper_setup("basko"), items=[], consumables=[], kills0=40)
    ctx = {"key": "keytest", "level": 11, "t": 900.0, "kills": 40.0, "enemy_vim": 6000.0, "enemy_f": 1.0}
    s2._REF.clear()
    try:
        KNOBS["matchup"] = _mu([["Vex", 1.0]], calib=1.0)
        a = s2._ref(ref, ctx, ("duel",))[1]["duel"]
        KNOBS["matchup"] = _mu([["Vex", 1.0]], calib=3.0)
        b = s2._ref(ref, ctx, ("duel",))[1]["duel"]
        assert b < a                          # a new knob is a new yardstick, not the cached one
        KNOBS.pop("matchup")
        c = s2._ref(ref, ctx, ("duel",))[1]["duel"]
        KNOBS["enemy_item_armor_mult"] = 3.0
        d = s2._ref(ref, ctx, ("duel",))[1]["duel"]
        assert c != d
    finally:
        KNOBS.pop("matchup", None)
        KNOBS["enemy_item_armor_mult"] = 1.0
        s2._REF.clear()


def test_calibration_finds_where_the_plain_stat_duel_turns_even():
    """The kit duel's margin is not smooth (a loss = minus the kit's Health
    left when he dies, so it can jump past 0), so 'even' is where the mean
    margin over the sim steps crosses 0: won a little below the multiplier,
    lost a little above it."""
    setup = s2.shaper_setup("basko")
    ctx = {"key": "c", "level": 11, "t": 900.0, "kills": 40.0, "enemy_vim": 6000.0, "enemy_f": 1.0}
    old_dt = KNOBS["dt"]
    try:
        k, flag = mb.calib_job(setup, setup.get("page") or {}, ctx, "Renzo", [1.6, 1.0], tuple(s2.STEPS))
        assert flag is None and k > 1.0                # the jungler beats an even kit: it must hit harder
        ref = dict(setup, items=[], consumables=[], kills0=40, page=s2.add_stats(setup.get("page") or {}, s2.bundle(6000.0)))

        def mean_margin(kk):
            ms = []
            for dt in s2.STEPS:
                KNOBS["dt"] = dt
                ms.append(s2.matchup_duel(ref, ctx, _mu([["Renzo", 1.0]], calib=kk, peaks=(1.6, 1.0))))
            return sum(ms) / len(ms)
        assert mean_margin(k * 0.97) > 0 > mean_margin(k * 1.03)
    finally:
        KNOBS.pop("matchup", None)
        KNOBS["dt"] = old_dt


def test_positions_move_one_item_and_keep_the_rest_in_order():
    goal = s2.load_goals()["petrus_basic"]
    b = ["Judgement", "Conquest", "Fluidity", "Ambition", "Rage", "Faith"]
    pos = dict(mb.positions(b, "Rage", goal))
    assert pos[5] == tuple(b) and pos[1] == ("Rage", "Judgement", "Conquest", "Fluidity", "Ambition", "Faith")
    assert pos[6] == ("Judgement", "Conquest", "Fluidity", "Ambition", "Faith", "Rage")
    assert "Rage" in mb.pierce_items() and "Judgement" in mb.pierce_items()


# ------------------------------------------------------------ the lookup
def toy_matchup():
    T = toy_tables()
    cell = lambda build, verdict, gain: {"build": build, "basic_build": ["A", "B"], "verdict": verdict, "gain": gain,
                                         "diff": [] if build == ["A", "B"] else [{"slot": 2, "basic": "B", "matchup": build[1]}]}
    T["matchup"] = {"shapers": {"x": {"physical_heavy": {"default": cell(["A", "B"], "TIE", 0.01),
                                                         "duel_heavy": cell(["A", "D"], "CHANGE", 0.06)},
                                      "magic_heavy": {"default": cell(["A", "F"], "CHANGE", 0.09),
                                                      "duel_heavy": cell(["A", "F"], "CHANGE", 0.12)},
                                      "balanced": {"default": cell(["A", "B"], "TIE", 0.0),
                                                   "duel_heavy": cell(["A", "B"], "TIE", 0.0)}}}}
    return T


def test_matchup_lookup_by_archetype_and_weights():
    T = toy_matchup()
    assert cl.matchup("x", "magic_heavy", tables=T)["build"] == ["A", "F"]
    r = cl.matchup("x", "physical_heavy", tables=T)
    assert r["verdict"] == "TIE" and r["build"] == r["basic_build"] and r["archetype"] == "physical_heavy"
    assert cl.matchup("x", "physical_heavy", weights="duel_heavy", tables=T)["build"] == ["A", "D"]
    with pytest.raises(KeyError):
        cl.matchup("x", "physical_heavy", weights="nope", tables=T)


def test_matchup_lookup_classifies_a_real_team():
    T = toy_matchup()
    r = cl.matchup("x", ["M", "M6", "JM", "P", "P"], tables=T)
    assert r["archetype"] == "magic_heavy" and r["build"] == ["A", "F"]
    assert r["classified"]["counts"]["magic"] == 3
    assert cl.matchup("x", ["P", "P", "PB", "M", "M"], tables=T)["archetype"] == "balanced"


def test_matchup_table_on_file_keys_in_step():
    p = cl.PATHS_H["matchup"]
    if not os.path.exists(p):
        pytest.skip("results/matchup_builds.json not written yet")
    T = json.load(open(p, encoding="utf-8"))
    for sh, row in T["shapers"].items():
        for arch, by_w in row.items():
            assert arch in mb.ARCHETYPES
            for w, c in by_w.items():
                assert w in mb.WEIGHTS
                assert len(c["build"]) == 6 and c["verdict"] in ("TIE", "CHANGE")
                assert (c["verdict"] == "TIE") == (c["build"] == c["basic_build"])
                assert (c["verdict"] == "CHANGE") == (c["gain"] > T["tie"])
                assert c["diff"] == [{"slot": k + 1, "basic": a, "matchup": b}
                                     for k, (a, b) in enumerate(zip(c["basic_build"], c["build"])) if a != b]
                assert cl.matchup(sh, arch, w)["build"] == c["build"]
