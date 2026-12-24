"""
Sim 2.0 step (e2b) tests: the first clear as a decision tree
(tools/first_clear_tree.py, data/enemy_behaviour.json "map"). Run from the
repo folder:
    python -m pytest tools/tests -q

  - the fixed route is the second loop exactly, and the tree keeps it when
    every other choice is worse
  - the search finds a better choice when there is one
  - a gank before the lane's first ward beats the same gank after it
  - a counter-jungled camp isn't there to take; steals cost what they say
  - being seen on one side frees the other side for the enemy jungler
  - collapses cut a gank; the default end gank goes in only if it pays
  - importing the tree changes no knob (old paths byte-identical)
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)

import pytest  # noqa: E402

import first_clear_tree as ft  # noqa: E402
import parasite  # noqa: E402
import search2  # noqa: E402
import second_loop  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402


def _mv(**kw):
    mv = dict(ft.map_values("human"))
    mv.update(kw)
    return mv


# ------------------------------------------------------------ data
def test_map_values_have_a_why():
    with open(os.path.join(ROOT, "data", "enemy_behaviour.json"), encoding="utf-8") as fh:
        d = json.load(fh)["map"]["presets"]
    for name in ("human", "passive", "aggressive"):
        for k, v in d[name].items():
            if k == "what":
                continue
            assert "value" in v and v.get("why"), (name, k)
    assert ft.map_values("e1") is None
    # the presets order the way their names say
    h, p, a = (ft.map_values(x) for x in ("human", "passive", "aggressive"))
    assert p["invade_chance"] < h["invade_chance"] < a["invade_chance"]
    assert p["cj_known_per_min"] < h["cj_known_per_min"] < a["cj_known_per_min"]


def test_importing_the_tree_changes_no_knob():
    code = ("import sys; sys.path.insert(0, r'%s'); from knobs import KNOBS; import json; "
            "a = json.dumps(KNOBS, sort_keys=True, default=str); import first_clear_tree; "
            "b = json.dumps(KNOBS, sort_keys=True, default=str); print(a == b)") % TOOLS
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT)
    assert out.stdout.strip() == "True", out.stderr


def test_total_xp_counts_past_levels():
    e = sim.make_engine(search2.shaper_setup("basko"))
    need = KNOBS["xp_to_next_level"]
    e.gain_xp(need[0] + 10)
    assert e.level == 2 and ft.total_xp(e) == pytest.approx(need[0] + 10)


# ------------------------------------------------------------ the fixed route
@pytest.mark.parametrize("sh", list(ft.SHAPERS))
def test_fixed_route_is_the_second_loop(sh):
    s = search2.shaper_setup(sh)
    r = second_loop.run(dict(s), None, end_s=480.0, targets=parasite.build_list(sh))
    m = ft.finish(ft.new_root(s, sh), 480.0, fixed=True)
    assert m.eng.vim == r["vim_from_kills"]
    assert m.eng.xp == r["xp"] and m.eng.level == r["level"]
    assert m.owned == r["items"] and m.eng.t == r["t"]
    assert m.eng.hp == r["hp"]          # potions refilled on a back (Petrus, Salous end lower without)


def test_root_offers_the_existing_routes():
    import route_order
    root = ft.new_root(search2.shaper_setup("basko"), "basko")
    acts = ft.actions(root)
    assert acts[0] == "next"
    assert len(acts) == len(route_order.routes())     # 'next' = his own route, + the other 9
    assert all(a.startswith("route:") for a in acts[1:])


def _fake_score(bonus):
    def f(r, ctx):
        acts = r.get("actions", [])
        v = sum(bonus.get(a.split(":")[0], -1.0) for a in acts)
        return v, {"first_back_spent": 0.0}
    return f


def test_tree_keeps_the_fixed_route_when_every_alternative_is_worse(monkeypatch):
    # every choice but 'keep clearing' costs 1: the best path is the root
    monkeypatch.setitem(ft.TREE, "max_depth", 2)
    res = ft.search("basko", "human", "human2014", parallel_ok=False, score_fn=_fake_score({"next": 0.0}))
    assert res["best"] is res["root"]
    s = ft.summarize(res)
    assert s["gain"] == 0 and s["actions"] == []


def test_tree_finds_a_better_choice(monkeypatch):
    # a back pays: the tree must find it
    monkeypatch.setitem(ft.TREE, "max_depth", 3)
    res = ft.search("basko", "human", "human2014", parallel_ok=False,
                    score_fn=_fake_score({"next": 0.0, "back": 5.0}))
    assert "back" in res["best"].actions and res["best"].value == 5.0


def test_replay_gives_the_search_value_and_seeds_keep_a_path(monkeypatch):
    monkeypatch.setitem(ft.TREE, "max_depth", 2)
    res = ft.search("basko", "human", "human2014", parallel_ok=False)
    b = res["best"]
    n = ft.replay("basko", "human", "human2014", b.actions)
    assert n is not None and n.value == pytest.approx(b.value, abs=1e-9)
    # a seed that the beam would drop (a back at the first camp) is kept in the frontier
    root_acts = ft.actions(ft.new_root(search2.shaper_setup("basko"), "basko"))
    res = ft.search("basko", "human", "human2014", parallel_ok=False, beam=1)
    kept = res["root"].children
    top = [c for c in kept if c.children]                 # beam 1: only one first choice is expanded
    assert len(top) == 1
    other = next(a for a in root_acts if a != top[0].label)
    seed = [other, "back"]
    res = ft.search("basko", "human", "human2014", parallel_ok=False, beam=1, seeds=[seed])
    found = [c for c in res["root"].children if c.actions == [other]][0]
    assert any(c.actions == seed for c in found.children)


# ------------------------------------------------------------ ganks
def test_gank_before_the_first_ward_beats_one_after():
    # aggressive laners ward first at 3:30: the same gank at 3:00 and 4:00
    s = search2.shaper_setup("freia")
    mv = ft.map_values("aggressive")
    early = ft.gank_lookup(s, 3, "aggressive", "human2014", "fish-s", 180.0, 1.0)
    late = ft.gank_lookup(s, 3, "aggressive", "human2014", "fish-s", 240.0, 1.0)
    assert early["up"] == 0.0 and late["up"] == 1.0
    assert early["called_off"] < late["called_off"]
    assert ft.gank_vim(early, 0.0, mv)[0] > ft.gank_vim(late, 0.0, mv)[0]


def _g(**kw):
    g = {"net3": 0.10, "v3_time": -0.07, "v3_dmg": 0.25, "v3_kill": 0.02, "v3_burn": 0.0, "v3_out": 0.01,
         "v3_hp": -0.15, "v3_death": 0.0, "called_off": 0.3, "died": 0.0, "hp_end": 0.8, "kill": 0.0,
         "net": 0.1, "start": 1.0, "detour_s": 0.0, "p_wards": 0.3, "up": 1.0, "lane": "lane-top"}
    g.update(kw)
    return g


def test_collapse_cuts_a_gank_more_when_they_know():
    mv = _mv()
    blind, _ = ft.gank_vim(_g(), 0.0, mv)
    known, _ = ft.gank_vim(_g(), 1.0, mv)
    none, _ = ft.gank_vim(_g(), 0.0, None)
    assert known < blind < none
    # a detour costs his clearing time
    assert ft.gank_vim(_g(detour_s=4.0), 0.0, mv)[0] < blind


def test_default_end_gank_goes_in_only_if_it_pays():
    bad = _g(net3=-0.5, v3_death=-0.4)
    ctx = {"mv": _mv(), "preset": "human", "horizon": 480.0, "invaded": None,
           "gank": lambda *a: bad}
    ev = {"kind": "gank", "from": "buff-ugger-w", "t_from": 290.0, "t0": 300.0, "t1": 315.0,
          "level": 5, "hp": 0.9, "place": "lane-top"}
    r = {"dead": False, "vim": 0.0, "xp": 0.0, "level": 5, "items": [], "events": [dict(ev, default=True)]}
    assert ft.score(r, ctx)[1]["ganks"] == 0.0
    r["events"] = [dict(ev, default=False, g=bad)]
    assert ft.score(r, ctx)[1]["ganks"] < 0.0


# ------------------------------------------------------------ the enemy on the map
def test_invaded_camp_is_not_there_to_take():
    s = search2.shaper_setup("basko")
    inv = {"camp": ft.invade_camp(), "done_s": 115}
    root = ft.new_root(s, "basko", inv)
    assert inv["camp"] not in root.route_left
    assert root.up_at[inv["camp"]] == 115 + 300          # buffs respawn 5:00 after the take
    m = ft.finish(ft.new_root(s, "basko", inv), 480.0)
    takes = [ev for ev in m.events if ev["place"] == inv["camp"]]
    assert all(ev["t0"] >= 415 for ev in takes)
    # a counter-jungled camp is not a choice while it is down
    n = ft.new_root(s, "basko", inv)
    ft.step_clear_camp(n, n.route_left[0])
    assert not any(a == "camp:" + inv["camp"] for a in ft.actions(n))


def _camp_event(place, t0, t1, vim=80.0, xp=150.0, kind="camp"):
    return {"kind": kind, "place": place, "t_from": t0 - 5, "t0": t0, "t1": t1, "vim": vim, "xp": xp,
            "level": 3, "hp": 0.8}


def test_a_steal_costs_the_camp_and_the_enemy_gain():
    # a huge steal rate: the camp is surely gone -> his Vim + XP x 0.5, twice
    mv = _mv(cj_from_s=0, cj_blind_per_min=1e4, cj_known_per_min=0.0, dip_per_min=0.0)
    ev = _camp_event("fish-s", 200.0, 215.0)
    gone, by = ft.steals([_camp_event("buff-ugger-w", 100.0, 120.0), ev], 220.0, "human", mv)
    want = (80.0 + 150.0 * KNOBS["v3_xp_in_vim"]) * (1 + ft.TREE["steal_enemy_gain"])
    assert by["fish-s"] == pytest.approx(want, rel=1e-6)
    # no rates, no loss
    zero = _mv(cj_blind_per_min=0.0, cj_known_per_min=0.0, dip_per_min=0.0)
    assert ft.steals([ev], 220.0, "human", zero)[0] == 0.0


def test_seen_on_top_frees_his_bottom_side():
    mv = _mv(cj_from_s=0, cj_blind_per_min=0.0, cj_known_per_min=2.0, dip_per_min=0.0)
    take = _camp_event("fish-s", 280.0, 295.0)            # bottom side
    gank = {"kind": "gank", "default": False, "from": "fungus-w", "t_from": 200.0, "t0": 210.0,
            "t1": 225.0, "level": 3, "hp": 0.9, "place": "lane-top"}
    near = _camp_event("fungus-w", 190.0, 200.0)          # top side, where he is
    seen = ft.steals([near, gank, take], 300.0, "human", mv)[1]
    unseen = ft.steals([near, take], 300.0, "human", mv)[1]
    assert seen.get("fish-s", 0) > 0 and unseen.get("fish-s", 0) == 0
    # the side he was seen on is not the one robbed while it is known
    assert seen.get("fungus-wsw", 0) == 0 or seen["fungus-wsw"] < seen["fish-s"]


def test_enemy_jungler_ward_sees_a_buff_and_tells_where_he_is():
    w = ft.ej_ward()
    assert any(p.startswith("buff-") for p in w["sees"])
    mv = ft.map_values("human")
    camp = next(p for p in w["sees"] if p.startswith("buff-"))
    kn = ft.knowledge([_camp_event(camp, 200.0, 220.0)], "human", mv)
    assert kn and kn[0][3] > 0.9                # its first ward is up at 3:20, a 20 s fight is seen
    kn0 = ft.knowledge([_camp_event(camp, 100.0, 120.0)], "human", mv)
    assert not kn0                              # no ward yet at 1:40 (from 2:30)


def test_what_if_moves_the_first_ward_and_the_join_then_restores():
    import vision
    j0 = KNOBS["v3_our_laners_join"]
    assert vision.up(120.0, "human") == 1.0              # first ward 1:30
    with ft.what_if(join=0.6, first_ward_s=180.0):
        assert KNOBS["v3_our_laners_join"] == 0.6
        assert vision.up(120.0, "human") == 0.0 and vision.up(200.0, "human") == 1.0
        assert vision.up(120.0, "passive") == 1.0      # only the human preset moves
        assert ft.WHAT_IF == {"first_ward_s": {"human": 180.0}}
    assert vision.up(120.0, "human") == 1.0 and KNOBS["v3_our_laners_join"] == j0 and not ft.WHAT_IF


def test_parasite_is_not_a_choice_before_it_is_up():
    n = ft.new_root(search2.shaper_setup("freia"), "freia")
    assert ft.do_parasite(n) is False and not n.parasite_done


# ------------------------------------------------------------ review fixes (e2b review)
def test_fixed_end_gank_is_valued_on_the_lane_he_walks_to():
    # Salous's route ends at fish-se (a bottom camp), then his pigs (boar-nw),
    # then he walks to the TOP lane: the end gank is valued on top, from the
    # more-seen of the two top camps nearest the pigs, and the sighting is on top
    s = search2.shaper_setup("salous")
    m = ft.finish(ft.new_root(s, "salous"), 480.0, fixed=True)
    ev = next(e for e in m.events if e["kind"] == "gank" and e["default"])
    camps = [e for e in m.events if e["kind"] == "camp"]
    assert camps[-1]["place"] == m.pigs and camps[-2]["place"] == "fish-se"
    lane = sim.nearest_lane(m.pigs)[0]
    assert ev["place"] == ev["lane"] == lane == "lane-top"
    assert ev["from"] is None and len(ev["from_options"]) == 2
    assert all(sim.nearest_lane(c)[0] == lane for c in ev["from_options"])
    frm = ft.end_gank_from(ev, "human")
    seen = {c: ft.p_seen_way(lane, c, ev["t0"], "human", ev["move_mps"]) for c in ev["from_options"]}
    assert seen[frm] == max(seen.values())
    asked = []

    def fake(level, camp, t, hp):
        asked.append(camp)
        return _g(net3=0.2, lane=sim.nearest_lane(camp)[0])
    ctx = {"mv": _mv(), "preset": "human", "horizon": 480.0, "invaded": None, "gank": fake}
    r = ft.rollout_job(ft.new_root(s, "salous"), 480.0, True)
    d = ft.score(r, ctx)[1]
    if ev["hp"] >= ft.TREE["min_gank_hp"]:
        assert asked == [frm] and d["gank_list"][0]["lane"] == "lane-top"
    # the knowledge source is on the same lane's side
    assert ("top" in [k[2] for k in ft.knowledge(r["events"], "human", _mv())])


def test_a_camp_in_progress_at_the_horizon_pays_only_its_share_before_it():
    ev = _camp_event("fish-s", 470.0, 490.0, vim=80.0, xp=150.0, kind="loop")
    r = {"dead": False, "vim": 80.0, "xp": 150.0, "level": 3, "items": [], "events": [ev]}
    ctx = {"mv": None, "preset": "human", "horizon": 480.0, "invaded": None, "gank": None}
    full = 80.0 + 150.0 * KNOBS["v3_xp_in_vim"]
    v, d = ft.score(r, ctx)
    assert d["overhang"] == pytest.approx(full / 2) and v == pytest.approx(full / 2)
    assert ft.score(r, dict(ctx, horizon=500.0))[0] == pytest.approx(full)
    assert ft.share_before(ev, 460.0) == 0.0 and ft.share_before(ev, 485.0) == pytest.approx(0.75)


def test_route_then_pigs_then_back_is_reachable():
    s = search2.shaper_setup("petrus")
    k = len(ft.new_root(s, "petrus").route_left)
    n = ft.replay("petrus", "human", "human2014", ["next"] * k + ["pigs", "back"])
    assert n is not None and n.pigs_done and n.done
    kinds = [e["kind"] for e in n.events]
    assert "gank" not in kinds[:kinds.index("back")]        # straight back from the pigs: no lane trip


def test_a_wait_at_the_lane_is_seen_only_with_the_wards_chance():
    # the default end gank that doesn't pay: he only waits at the lane, so the
    # enemy knows where he is only if a ward saw him (called_off), not for sure
    mv = _mv(cj_from_s=0, cj_blind_per_min=0.0, cj_known_per_min=2.0, dip_per_min=0.0)
    near = _camp_event("fungus-w", 190.0, 200.0)          # top side
    gank = {"kind": "gank", "default": True, "from": "fungus-w", "t_from": 200.0, "t0": 210.0,
            "t1": 225.0, "level": 3, "hp": 0.9, "place": "lane-top", "lane": "lane-top"}
    take = _camp_event("fish-s", 280.0, 295.0)            # bottom side
    events = [near, gank, take]
    for vim_ok, want_p in ((False, 0.3), (True, 1.0)):
        g = _g(called_off=0.3) if vim_ok else _g(net3=-0.5, v3_death=-0.4, called_off=0.3)
        ctx = {"mv": mv, "preset": "human", "horizon": 300.0, "invaded": None, "gank": lambda *a, g=g: g}
        r = {"dead": False, "vim": 160.0, "xp": 300.0, "level": 3, "items": [], "events": events}
        d = ft.score(r, ctx)[1]
        want = ft.steals(events, 300.0, "human", mv, seen={1: want_p})[0]
        assert d["steals"] == pytest.approx(want)
        assert (d["ganks"] > 0) == vim_ok
    full = ft.steals(events, 300.0, "human", mv)[0]
    part = ft.steals(events, 300.0, "human", mv, seen={1: 0.3})[0]
    assert 0 < part < full


def test_a_gank_is_not_charged_for_health_the_engine_already_pays():
    # v3_hp is left out of the gank's value: mid-clear the engine takes the
    # Health off him (apply), and at the end gank he recalls at once
    per = __import__("enemy_pools").v3_prices()["per_vim"]
    a = ft.gank_vim(_g(v3_hp=-0.15), 0.0, None)[0]
    b = ft.gank_vim(_g(v3_hp=0.0, net3=0.10 + 0.15), 0.0, None)[0]
    assert a == pytest.approx(b)
    assert a == pytest.approx((0.10 + 0.07 + 0.15) / per)


def test_a_steal_counts_at_most_one_respawn_before_his_take(monkeypatch):
    # fish-s is up from its spawn; he takes it far later: only a steal in the
    # last respawn before his take costs him (an earlier one would be back up)
    lam = 0.2                                              # steals per minute, fish-s only
    monkeypatch.setattr(ft, "steal_rates", lambda place, *a: lam if place == "fish-s" else 0.0)
    c = ft.all_places()["fish-s"]
    spawn, respawn = c["spawn_s"], sim._mmss(c["camp"]["respawn"])
    t_take = spawn + respawn + 200.0
    ev = _camp_event("fish-s", t_take, t_take + 10.0)
    _, by = ft.steals([ev], t_take + 20.0, "human", _mv(), dt=1.0)
    value = (80.0 + 150.0 * KNOBS["v3_xp_in_vim"]) * (1 + ft.TREE["steal_enemy_gain"])
    want = (1 - math.exp(-lam * respawn / 60.0)) * value
    assert by["fish-s"] == pytest.approx(want, rel=0.01)
    # a take sooner than one respawn after the spawn: its whole up time counts
    ev2 = _camp_event("fish-s", spawn + 60.0, spawn + 70.0)
    _, by2 = ft.steals([ev2], spawn + 80.0, "human", _mv(), dt=1.0)
    assert by2["fish-s"] == pytest.approx((1 - math.exp(-lam * 60.0 / 60.0)) * value, rel=0.02)


def _parasite_node(monkeypatch, hp, won=True, safe=None):
    n = ft.new_root(search2.shaper_setup("petrus"), "petrus")
    n.eng.t = 290.0
    safe = (won and hp >= KNOBS["parasite_safe_hp_share"]) if safe is None else safe
    fake = {"won": won, "safe": safe, "hp_share": hp, "engine": n.eng, "start_t": 300.0, "fight_s": 20.0,
            "vim": 158.0, "xp": 300.0, "team_vim": 750.0}
    monkeypatch.setattr(parasite, "parasite_take", lambda **kw: dict(fake))
    return n


def test_the_parasite_needs_its_safe_margin(monkeypatch):
    monkeypatch.setitem(ft.TREE, "parasite", True)       # the risky reading's rule (off by default since step f)
    m = ft.TREE["parasite_safe_margin"]
    assert m > 0
    line = KNOBS["parasite_safe_hp_share"]
    assert ft.do_parasite(_parasite_node(monkeypatch, line + m / 2)) is False      # 'safe', but inside the margin
    assert ft.do_parasite(_parasite_node(monkeypatch, line + m + 0.01)) is True
    # won but not 'safe' (parasite.py's own rule) is refused whatever its Health
    assert ft.do_parasite(_parasite_node(monkeypatch, 0.9, won=True, safe=False)) is False
    monkeypatch.setitem(ft.TREE, "parasite_safe_margin", 0.0)
    assert ft.do_parasite(_parasite_node(monkeypatch, line + 0.004)) is True       # Petrus's 25.4% at the plain line
    monkeypatch.setitem(ft.TREE, "parasite", False)
    assert ft.do_parasite(_parasite_node(monkeypatch, 0.9)) is False               # the no-Parasite reading


# ------------------------------------------------------------ golden numbers (e2b review: the core scoring pinned)
def _golden_path():
    """A hand-made path: farm, a gank from the clear (with Health and time
    parts), the team's Parasite, a back, a camp still in progress at 8:00,
    and the human preset's steals (counter-jungling, a dip camp, the enemy
    jungler's ward, sightings)."""
    g = _g(net3=0.12, v3_time=-0.06, v3_dmg=0.22, v3_kill=0.03, v3_burn=0.01, v3_out=0.02, v3_hp=-0.10,
           called_off=0.2, hp_end=0.7, detour_s=2.0, up=1.0, lane="lane-top")
    ev = [
        _camp_event("buff-fish-s", 90.0, 110.0, vim=100.0, xp=200.0),
        _camp_event("buff-fungus-sw", 150.0, 172.0, vim=100.0, xp=200.0),      # the enemy jungler's ward sees it (from 2:30)
        _camp_event("fungus-w", 190.0, 200.0, vim=60.0, xp=120.0),             # top; a dip camp
        {"kind": "gank", "default": False, "from": "fungus-w", "t_from": 200.0, "t0": 210.0, "t1": 225.0,
         "level": 3, "hp": 0.9, "place": "lane-top", "g": g},
        _camp_event("fish-s", 280.0, 295.0, vim=70.0, xp=140.0),               # bottom side
        {"kind": "parasite", "place": "parasite", "t_from": 296.0, "t0": 300.0, "t1": 320.0, "vim": 158.0,
         "xp": 300.0, "team_vim": 750.0, "level": 4, "hp": 0.4},
        {"kind": "back", "place": sim.FOUNTAIN_ID, "t_from": 330.0, "t0": 330.0, "t1": 345.0, "spent": 900.0,
         "items": []},
        _camp_event("fish-se", 400.0, 415.0, vim=70.0, xp=140.0, kind="loop"),  # bottom; a dip camp
        _camp_event("fungus-ssw", 470.0, 490.0, vim=50.0, xp=100.0, kind="loop"),  # half of it after 8:00
    ]
    vim = sum(e.get("vim", 0.0) for e in ev if e["kind"] != "gank")
    xp = sum(e.get("xp", 0.0) for e in ev if e["kind"] != "gank")
    r = {"dead": False, "vim": vim, "xp": xp, "level": 4, "items": [], "events": ev}
    ctx = {"mv": ft.map_values("human"), "preset": "human", "horizon": 480.0, "invaded": None,
           "gank": lambda *a: None}
    return r, ctx


# computed by the fixed code (e2b review fixes) and checked by hand where the
# rules allow above; steals per camp: by_<camp>
GOLDEN = {"total": 1634.8123538442226, "farm": 1158.0, "ganks": 188.98155075291837,
          "collapse": 148.55844924708163, "team_parasite": 600.0, "steals": 312.16919690869577,
          "by_buff-fungus-sw": 1.555024, "by_buff-ugger-w": 31.468851, "by_boar-nw": 35.955374,
          "by_fish-s": 62.661209, "by_fish-se": 79.052522, "by_fungus-ssw": 14.209741,
          "by_fungus-wsw": 18.641187, "by_fungus-w": 20.095013, "by_ugger-w": 24.265138}


def test_golden_score_of_a_hand_made_path():
    r, ctx = _golden_path()
    v, d = ft.score(r, ctx)
    x = KNOBS["v3_xp_in_vim"]
    # the parts that follow from the rules by hand
    assert d["overhang"] == pytest.approx(0.5 * (50.0 + 100.0 * x))
    assert d["farm"] == pytest.approx(r["vim"] + r["xp"] * x - d["overhang"])
    assert d["team_parasite"] == pytest.approx(750.0 * 4 / 5)
    per = __import__("enemy_pools").v3_prices()["per_vim"]
    g = r["events"][3]["g"]
    no_coll = (g["net3"] - g["v3_time"] - g["v3_hp"]) / per - g["detour_s"] * ft.jungle_vim_per_s()
    assert d["ganks"] == pytest.approx(no_coll - d["collapse"])
    assert d["collapse"] > 0
    # the pinned numbers (any change to the scoring rules moves one of them)
    for k, want in GOLDEN.items():
        got = v if k == "total" else (d["steals_by"].get(k[3:], 0.0) if k.startswith("by_") else d[k])
        assert got == pytest.approx(want, rel=1e-6, abs=1e-6), k


def test_a_gank_from_the_clear_walks_on_the_clock_and_costs_his_health():
    s = search2.shaper_setup("basko")
    n = ft.new_root(s, "basko")
    while n.eng.level < 2 or n.pos not in ft.own_camps():
        assert ft.step_clear_camp(n, n.route_left[0])
    g = _g(start=1.0, hp_end=0.6, lane=sim.nearest_lane(n.pos)[0])
    ctx = {"gank": lambda *a: g}
    hp0 = n.eng.hp / n.eng.stats().max_hp
    trial = __import__("copy").deepcopy(n.eng)
    lane, lane_m = sim.nearest_lane(n.pos)
    trial.walk(lane_m)
    c = ft.apply(n, "gank", ctx)
    ev = c.events[-1]
    assert ev["kind"] == "gank" and ev["place"] == lane and c.pos == lane
    assert ev["t0"] == pytest.approx(trial.t) and ev["t0"] - ev["t_from"] > 5.0      # the walk is on his clock
    assert c.eng.t == pytest.approx(ev["t0"] + KNOBS["loop2_gank_s"])
    hp_in = trial.hp / trial.stats().max_hp                  # his Health when he reaches the lane
    assert hp_in >= hp0
    assert c.eng.hp / c.eng.stats().max_hp == pytest.approx(max(0.05, hp_in - 0.4))  # the Health he lost


def test_runner_up_is_a_different_path_and_a_small_gap_is_a_tie(monkeypatch):
    monkeypatch.setitem(ft.TREE, "max_depth", 3)
    res = ft.search("basko", "human", "human2014", parallel_ok=False,
                    score_fn=_fake_score({"next": 0.0, "back": 5.0, "pigs": 4.99}))
    s = ft.summarize(res)
    ru = s["runner_up"]
    assert ru is not None and ru["value"] <= s["value"]
    assert ft.path_signature(res["runner_up"].raw) != ft.path_signature(res["best"].raw)
    assert ru["tie"] == (ru["gap"] < ft.TREE["tie_vim"])


def test_mid_clear_gank_health_is_charged_once_at_the_larger_price(monkeypatch):
    # his Health lost in a mid-clear gank: charged at max(v3_hp's price, the
    # engine's own charge = the same policy without the loss, scored)
    per = __import__("enemy_pools").v3_prices()["per_vim"]
    g = _g(v3_hp=-0.2)
    price = 0.2 / per
    gank = {"kind": "gank", "default": False, "from": "fungus-w", "t_from": 200.0, "t0": 210.0, "t1": 225.0,
            "level": 3, "hp": 0.9, "place": "lane-top", "g": g}
    real = {"dead": False, "events": [gank], "actions": ["gank"], "tag": "real"}
    ctx = {"setup": None, "sh": "basko", "invaded": None, "horizon": 480.0}
    for shadow_gain, want_cut in ((0.0, price), (price / 2, price / 2), (2 * price, 0.0), (-50.0, price)):
        monkeypatch.setattr(ft, "shadow_job", lambda *a: {"dead": False, "events": [], "tag": "shadow"})
        monkeypatch.setattr(ft, "score", lambda r, c, sg=shadow_gain: (1000.0 + (sg if r["tag"] == "shadow" else 0.0), {}))
        v, d = ft.score_all([real], ctx, parallel_ok=False)[0]
        assert v == pytest.approx(1000.0 - want_cut), shadow_gain
        assert d["hp_price"] == pytest.approx(price)
    # no mid-clear gank: nothing changes
    monkeypatch.setattr(ft, "score", lambda r, c: (7.0, {}))
    assert ft.score_all([dict(real, events=[])], ctx, False)[0][0] == 7.0


def _v3_vals(pct, killed=False, run_m=45.0):
    import enemy_pools as ep
    pr = ep.v3_prices()
    ctx = {"walk_s": 20.0, "brush_wait_s": 2.0, "regen_share_per_s": 0.002, "lane_s": pr["lane_s"],
           "jungle_s": pr["jungle_s"], "recall_out_s": 30.0, "target_units_per_s": 3.0 * ft.sim.UNITS_PER_M}
    r = {"net": 0.0, "killed": killed, "died": False, "hp_end": 0.8, "pct": pct, "enemy_escaped": not killed,
         "lost_pct": 0.2, "run_units": run_m * ft.sim.UNITS_PER_M, "chase_s": 3.0, "escape_s": 2.0,
         "dash_cd_left": 4.0}
    return ep._run_vals(r, ctx), ctx


def test_target_damage_that_neither_kills_nor_recalls_is_worth_only_its_lane_time(monkeypatch):
    # e2b review fix 10: a 40% gank, no kill, no recall (our laners don't
    # join here, so it stays at 40%): worth at most the lane time it costs
    monkeypatch.setitem(ft.KNOBS, "v3_our_laners_join", 0.0)
    v, ctx = _v3_vals(0.40)
    assert v["v3_dmg"] == pytest.approx(0.40)          # the old price: the damage share
    w = ft.dmg_by_effect(v)
    assert w["v3_dmg"] == 0.0
    gain = w["net3"] - w["v3_time"] - w["v3_hp"] - w["v3_death"]
    beyond = (45.0 - ft.KNOBS["v3_lane_xp_radius_m"]) / 3.0     # its run past the wave's XP radius, s
    assert beyond > 0
    lane_time = ctx["lane_s"] * (min(3.0, beyond) + beyond) + w["v3_burn"]
    assert gain == pytest.approx(w["v3_out"] + w["v3_burn"])
    assert gain <= lane_time + 1e-12
    # with our laners joining sometimes: only the join branch that makes it
    # recall (40% + 30% leaves 30% < 35%) keeps its damage
    monkeypatch.setitem(ft.KNOBS, "v3_our_laners_join", 0.3)
    v, _ = _v3_vals(0.40)
    assert ft.dmg_by_effect(v)["v3_dmg"] == pytest.approx(0.3 * 0.70)
    # a kill and a forced recall keep the damage (the recall rule max(dmg, recall) stays)
    for pct, killed in ((1.0, True), (0.70, False)):
        v, _ = _v3_vals(pct, killed)
        assert ft.dmg_by_effect(v)["v3_dmg"] == pytest.approx(v["v3_dmg"])
        assert ft.dmg_by_effect(v)["net3"] == pytest.approx(v["net3"])
    # a called-off gank is untouched
    c = {"called_off": 1.0, "v3_dmg": 0.0, "net3": -0.1}
    assert ft.dmg_by_effect(c) is c


def test_he_does_not_start_a_camp_below_the_minimum_health(monkeypatch):
    # TREE min_camp_start_hp: below it a camp counts as "would kill him"
    # after a choice; the fixed route (heal) is unchanged
    def low_node():
        n = ft.new_root(search2.shaper_setup("basko"), "basko")
        assert ft.step_clear_camp(n, n.route_left[0], "refuse")
        n.eng.hp = 0.15 * n.eng.stats().max_hp
        return n
    n = low_node()
    assert ft.step_clear_camp(n, n.route_left[0], "refuse") is False
    n = low_node()
    assert ft.step_clear_camp(n, n.route_left[0], "back") and n.done and n.events[-1]["kind"] == "back"
    monkeypatch.setitem(ft.TREE, "min_camp_start_hp", 0.0)
    n = low_node()
    left = len(n.route_left)
    ft.step_clear_camp(n, n.route_left[0], "refuse")
    assert len(n.route_left) == left - 1 or n.dead
