"""
Sim 2.0 step (f) tests: Muzzy's answers as defaults, the risky solo-Parasite
reading, and the build picks starting from the tree's policy. Run from the
repo folder:
    python -m pytest tools/tests -q

  - the new defaults: no solo Parasite in the tree, our laners join 60%,
    first ward still 1:30
  - the solo take is still reachable (the risky reading), and the default
    search only notes it (never takes it)
  - the tree's curves for the fixed route ARE search2.make_curves (every
    jungler), and a tree policy moves the first back / route as it says
  - sim2_picks' switch: --fixed-route is the old path (make_curves, the old
    files); the tree mode writes its own files
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, TOOLS)

import pytest  # noqa: E402

import first_clear_tree as ft  # noqa: E402
import parasite  # noqa: E402
import search2  # noqa: E402
import sim2_picks  # noqa: E402
import vision  # noqa: E402
from knobs import KNOBS  # noqa: E402

# Petrus, human / human2014, from the e2b table (results/first_clear_tree.json at dcf9807)
PETRUS_SOLO = ['next', 'next', 'next', 'next', 'camp:fungus-wsw', 'next', 'next', 'next', 'camp:buff-ugger-w',
               'pigs', 'back+parasite']
PETRUS_NO_PARASITE = ['next', 'next', 'next', 'next', 'next', 'next', 'next', 'next', 'next', 'pigs', 'next', 'back']


# ------------------------------------------------------------ the defaults (Muzzy 2026-12-23)
def test_muzzys_answers_are_the_defaults():
    assert ft.TREE["parasite"] is False                    # "solo sometimes, but not usually"
    assert KNOBS["v3_our_laners_join"] == 0.6              # "Often (~60%)"
    assert vision.preset_values("human")["first_ward_s"] == 90    # "About 1:30 (keep)"
    assert ft.TREE["parasite_safe_margin"] == 0.05         # the risky reading keeps e2b's 30% line


def _parasite_node(monkeypatch, hp, won=True):
    n = ft.new_root(search2.shaper_setup("petrus"), "petrus")
    n.eng.t = 290.0
    fake = {"won": won, "safe": won and hp >= KNOBS["parasite_safe_hp_share"], "hp_share": hp, "engine": n.eng,
            "start_t": 300.0, "fight_s": 20.0, "vim": 158.0, "xp": 300.0, "team_vim": 750.0}
    monkeypatch.setattr(parasite, "parasite_take", lambda **kw: dict(fake))
    return n


def test_the_default_tree_never_takes_a_solo_parasite_but_notes_the_try(monkeypatch):
    del ft.PARASITE_TRIES[:]
    n = _parasite_node(monkeypatch, 0.9)
    assert ft.do_parasite(n) is False and not n.parasite_done
    assert ft.PARASITE_TRIES and ft.PARASITE_TRIES[-1][1] == 0.9       # the probe noted it
    assert ft.solo_ok(ft.PARASITE_TRIES)                                # ... as one the risky reading would take
    monkeypatch.setitem(ft.TREE, "parasite_probe", False)
    del ft.PARASITE_TRIES[:]
    assert ft.do_parasite(_parasite_node(monkeypatch, 0.9)) is False and not ft.PARASITE_TRIES
    monkeypatch.setitem(ft.TREE, "parasite", True)                      # the risky reading takes it
    assert ft.do_parasite(_parasite_node(monkeypatch, 0.9)) is True


def test_the_solo_parasite_policy_is_still_reachable():
    """e2b's Petrus line (back at 4:21, the Parasite at 5:00) is refused by
    the default and replays with the solo take allowed, keeping ~36%."""
    assert ft.replay("petrus", "human", "human2014", PETRUS_SOLO) is None
    with ft.parasite_allowed(True):
        n = ft.replay("petrus", "human", "human2014", PETRUS_SOLO)
    assert n is not None
    hp = [ev["hp"] for ev in n.raw["events"] if ev["kind"] == "parasite"]
    assert hp and hp[0] >= KNOBS["parasite_safe_hp_share"] + ft.TREE["parasite_safe_margin"]
    assert ft.TREE["parasite"] is False                                 # restored
    assert ft.parasite_hp_on("petrus", "human", "human2014", PETRUS_SOLO) == pytest.approx(hp[0])


def _fake_branch(acts, ok=0, best_hp=None):
    return {"actions": acts, "decisions": [], "value": 100.0, "fixed": 0.0, "gain": 100.0,
            "parasite_best_hp": best_hp, "parasite_ok_tries": ok, "parasite_n_tries": 3,
            "detail": {"first_back_t": 260.0}, "runner_up": None, "horizons": {}}


def _fake_out(ok, best_hp):
    return {"ev": 100.0, "ev_fixed": 0.0, "gain": 100.0, "gain_at": {}, "normal": _fake_branch(["next"], ok, best_hp)}


def test_the_risky_reading_is_searched_only_when_the_default_search_saw_a_take(monkeypatch):
    calls = []

    def run_both(*a, **kw):
        calls.append(ft.TREE["parasite"])
        out = _fake_out(0, 0.36)
        out["normal"]["actions"] = ["next", "back+parasite"]
        out["normal"]["value"] = 300.0
        return out

    monkeypatch.setattr(ft, "_run_both", run_both)
    monkeypatch.setattr(ft, "parasite_hp_on", lambda *a, **kw: 0.36)
    # no take the tree would accept anywhere in the default search: the same search, not run again
    out = ft._solo_reading("petrus", "human", "human2014", None, None, _fake_out(0, 0.2))
    assert out["solo_parasite"]["same"] and not calls
    # a take it would accept: searched with the solo Parasite on, reported apart from the default
    out = ft._solo_reading("petrus", "human", "human2014", None, None, _fake_out(2, 0.36))
    assert calls == [True] and ft.TREE["parasite"] is False
    sp = out["solo_parasite"]
    assert not sp["same"] and sp["uses"] and sp["hp_kept"] == 0.36 and sp["value"] == 300.0
    assert out["normal"]["actions"] == ["next"]                         # the default is untouched


# ------------------------------------------------------------ curves from a tree policy
@pytest.mark.parametrize("sh", ft.SHAPERS)
def test_the_fixed_route_curves_are_make_curves(sh):
    setup = search2.shaper_setup(sh)
    for fb in (search2.default_first_back(sh), ["Might"]):
        c = ft.policy_curves(setup, fb, sh, [])
        c.pop("policy")
        assert c == search2.make_curves(setup, fb)


def test_a_tree_policy_moves_the_first_back_and_the_route():
    setup = search2.shaper_setup("petrus")
    fb = search2.default_first_back("petrus")
    fixed = search2.make_curves(setup, fb)
    c = ft.policy_curves(setup, fb, "petrus", PETRUS_NO_PARASITE)
    assert c["fb_t"] < fixed["fb_t"] - 10                 # no walk to the lane: he backs sooner
    assert c["policy"]["route"][-2:] == ["boar-nw", "buff-ugger-w"]   # his pigs, then his last camp, then back
    n = ft.replay("petrus", "human", "human2014", PETRUS_NO_PARASITE)
    back = [ev for ev in n.raw["events"] if ev["kind"] == "back"][0]
    assert c["fb_t"] == round(back["t1"])                 # the policy's own back
    assert c["vim_at_fb"] == round(back["vim_now"])       # the Vim he carries into it
    # the risky policy needs the solo take allowed, and the right items
    assert ft.policy_curves(setup, fb, "petrus", PETRUS_SOLO) is None
    with ft.parasite_allowed(True):
        r = ft.policy_curves(setup, fb, "petrus", PETRUS_SOLO)
        assert r is not None and r["policy"]["parasite_hp"] >= 0.30
        assert ft.policy_curves(setup, ["Power", "Time"], "petrus", PETRUS_SOLO) is None   # not safe with Burst's back


def test_only_the_first_back_buys_the_goals_items():
    """As second_loop.run(buys=...): the first back buys exactly these,
    a later back buys nothing (the Vim is kept for the legendaries)."""
    n = ft.new_root(search2.shaper_setup("petrus"), "petrus")
    n.buys = ["Might"]
    n.eng.vim += 5000.0
    ft.recall_and_shop(n)
    first = list(n.owned)
    assert "Might" in first and n.events[-1]["spent"] > 0
    n.buys = ["Might", "Life"]                 # a second back: nothing more, whatever the list says
    ft.recall_and_shop(n)
    assert n.owned == first and n.events[-1]["spent"] == 0
    assert n.events[-1]["vim_now"] > 1000      # ... and he carries the Vim on


# ------------------------------------------------------------ the picks' switch
def test_fixed_route_switch_is_the_old_path(monkeypatch):
    monkeypatch.setitem(sim2_picks.CURVES, "from", "fixed")
    setup = search2.shaper_setup("freia")
    fb = search2.default_first_back("freia")
    c, info = sim2_picks.goal_curves("freia", setup, fb)
    assert info is None and c == search2.make_curves(setup, fb)
    j, md, lg = sim2_picks.out_paths()
    assert [os.path.basename(p) for p in (j, md, lg)] == ["sim2_picks.json", "sim2_picks.md", "sim2_picks.log"]
    assert sim2_picks.__doc__.startswith("Sim 2.0 step (b) runner")     # the json's "note" is unchanged
    monkeypatch.setitem(sim2_picks.CURVES, "from", "tree")
    assert os.path.basename(sim2_picks.out_paths()[0]) == "sim2_picks_tree.json"
    monkeypatch.setitem(sim2_picks.CURVES, "reading", "solo_parasite")
    assert os.path.basename(sim2_picks.out_paths()[0]) == "sim2_picks_risky.json"


def _table(tmp_path, ru_gap=40.0):
    row = {"jungler": "petrus", "preset": "human", "pool": "human2014",
           "normal": {"actions": PETRUS_NO_PARASITE, "value": 1.0, "gain": 1.0,
                      "horizons": {"450": {"value": 1.0}, "480": {"value": 1.0}, "510": {"value": 1.0}},
                      "runner_up": {"actions": PETRUS_NO_PARASITE[:-1] + ["end"], "gap": ru_gap, "tie": ru_gap < 25}},
           "solo_parasite": {"same": False, "actions": PETRUS_SOLO, "value": 2.0, "gain": 2.0, "horizons": {},
                             "runner_up": None, "hp_kept": 0.36}}
    p = tmp_path / "tree.json"
    p.write_text(json.dumps([row]), encoding="utf-8")
    return str(p)


def test_picks_policy_keeps_the_readings_apart(tmp_path):
    path = _table(tmp_path)
    d = ft.picks_policy("petrus", reading="default", path=path)
    assert d["actions"] == PETRUS_NO_PARASITE and d["parasite"] is False
    r = ft.picks_policy("petrus", reading="solo_parasite", path=path)
    assert r["actions"] == PETRUS_SOLO and r["parasite"] is True and r["hp_kept"] == 0.36
    old = tmp_path / "old.json"
    rows = json.loads(open(path, encoding="utf-8").read())
    del rows[0]["solo_parasite"]
    old.write_text(json.dumps(rows), encoding="utf-8")
    with pytest.raises(ValueError):                         # an e2b table: re-run the tree first
        ft.picks_policy("petrus", path=str(old))


def test_a_tie_at_8_is_broken_by_7_30_and_8_30(tmp_path, monkeypatch):
    """Petrus human / human2014 in step f: the 8:00 best is 6 Vim ahead of
    its runner-up, which is ahead at 7:30 and 8:30: the picks take it."""
    best_h = {"450": {"value": 100.0}, "480": {"value": 106.0}, "510": {"value": 100.0}}
    path = _table(tmp_path, ru_gap=6.0)
    rows = json.loads(open(path, encoding="utf-8").read())
    rows[0]["normal"].update(horizons=best_h, value=106.0, gain=6.0)
    rows[0]["normal"]["runner_up"]["value"] = 100.0
    open(path, "w", encoding="utf-8").write(json.dumps(rows))
    ru_acts = rows[0]["normal"]["runner_up"]["actions"]
    monkeypatch.setattr(ft, "horizon_gains", lambda sh, pr, po, acts, inv=None: (
        {"450": {"value": 142.0}, "480": {"value": 100.0}, "510": {"value": 252.0}} if acts == ru_acts else best_h))
    pol = ft.picks_policy("petrus", path=path)
    assert pol["actions"] == ru_acts and "broken by 7:30 / 8:30" in pol["chosen"]
    assert pol["runner_up"]["actions"] == PETRUS_NO_PARASITE        # the 8:00 best is kept as the alternative
    assert pol["gain"] == pytest.approx(0.0)                         # 100 - (106 - 6)
    # behind on the mean: the 8:00 best stays
    monkeypatch.setattr(ft, "horizon_gains", lambda sh, pr, po, acts, inv=None: (
        {"450": {"value": 101.0}, "480": {"value": 100.0}, "510": {"value": 100.0}} if acts == ru_acts else best_h))
    pol = ft.picks_policy("petrus", path=path)
    assert pol["actions"] == PETRUS_NO_PARASITE and pol["chosen"] == "best at 8:00"
    # not a tie at 8:00 (40 behind): never replaces the best, whatever 7:30 / 8:30 say
    monkeypatch.setattr(ft, "horizon_gains", lambda sh, pr, po, acts, inv=None:
                        {h: {"value": 999.0} for h in ("450", "480", "510")})
    assert ft.picks_policy("petrus", path=_table(tmp_path, ru_gap=40.0))["actions"] == PETRUS_NO_PARASITE


def test_a_runner_up_under_25_vim_is_an_alternative(tmp_path, monkeypatch):
    monkeypatch.setattr(ft, "horizon_gains", lambda sh, pr, po, acts, inv=None:
                        {h: {"value": 1.0, "fixed": 0.0, "gain": 1.0} for h in ("450", "480", "510")})
    pol = ft.picks_policy("petrus", path=_table(tmp_path, ru_gap=40.0))
    assert ft.policy_alternatives("petrus", pol) == []                  # 40 Vim behind at 8:00, level at 7:30 / 8:30
    pol = ft.picks_policy("petrus", path=_table(tmp_path, ru_gap=10.0))
    alt = ft.policy_alternatives("petrus", pol)
    assert len(alt) == 1 and "tie at 8:00" in alt[0][1]
    # ahead at 7:30 by 30: an alternative even with a 40-Vim gap at 8:00
    monkeypatch.setattr(ft, "horizon_gains", lambda sh, pr, po, acts, inv=None:
                        {"450": {"value": 31.0}, "480": {"value": 1.0}, "510": {"value": 1.0}})
    pol = ft.picks_policy("petrus", path=_table(tmp_path, ru_gap=40.0))
    alt = ft.policy_alternatives("petrus", pol)
    assert len(alt) == 1 and "ahead at 7:30" in alt[0][1]
