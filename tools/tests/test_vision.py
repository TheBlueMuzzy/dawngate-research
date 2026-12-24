"""
Sim 2.0 step (e2a) tests: the vision model (tools/vision.py,
data/vision.json) and gank value v3 (tools/enemy_pools.py). Run from the
repo folder:
    python -m pytest tools/tests -q

  - ward numbers are the game files' (data/vision.json)
  - wards over time: none before the first, then on cooldown
  - P(seen) stays in 0..1, follows the presets, and the detour rule holds
  - the mix of seen + unseen runs gives e1b's numbers bit for bit
  - gank value v3's parts do what their doc says
  - the old paths (flat ward chance, value v2, preset e1) are unchanged
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, TOOLS)

import numpy as np  # noqa: E402

import enemy_kits as ek  # noqa: E402
import enemy_pools as ep  # noqa: E402
import search2  # noqa: E402
import sim  # noqa: E402
import terrain  # noqa: E402
import vision  # noqa: E402

KNOBS = ek.KNOBS


# ------------------------------------------------------------------ ward data
def test_ward_numbers_are_the_game_files():
    # ability_Item_Ward.txt: cooldown [6], duration [87], sight [91], cast range [19]
    assert vision.ward("cooldown_s") == 180
    assert vision.ward("duration_s") == 180
    assert vision.ward("sight_m") == 29
    assert vision.ward("cast_range_m") == 15.8
    assert vision.ward("visible_for_s") == 3
    # condition_Bot_Ward wardSearchRadius: the bots never stack two wards
    assert vision.ward("spacing_m") == 29


def test_wards_over_time():
    for pr in vision.PRESETS:
        pv = vision.preset_values(pr)
        first = pv["first_ward_s"]
        assert vision.up(first - 1, pr) == 0.0                         # not yet
        assert vision.up(first, pr) == 1.0                              # the first one
        assert vision.up(first + vision.ward("duration_s") - 1, pr) == 1.0
        assert vision.up(first + vision.ward("duration_s"), pr) == pv["cooldown_use"]
    assert vision.up(1000, "e1") == 0.0                                 # e1: no wards
    # aggressive wards late, passive early
    assert vision.preset_values("passive")["first_ward_s"] < vision.preset_values("human")["first_ward_s"] \
        < vision.preset_values("aggressive")["first_ward_s"]


def test_seconds_for_level():
    assert vision.seconds_for_level(3) == KNOBS["vision_time_by_level"][3]
    top = max(KNOBS["vision_time_by_level"])
    assert vision.seconds_for_level(top + 2) == \
        KNOBS["vision_time_by_level"][top] + 2 * KNOBS["vision_time_per_level_after_s"]
    # the old name still works and gives the same seconds (e2a review B3)
    for lv in (1, 3, 6, top + 2):
        assert vision.minute_for_level(lv) == vision.seconds_for_level(lv)


def test_notice_grows_with_metres_and_shrinks_with_speed():
    a = vision.notice(10, "human", 10.0)
    assert 0 < a < vision.notice(20, "human", 10.0) < 1
    assert vision.notice(10, "human", 20.0) < a
    assert vision.notice(0, "human", 10.0) == 0
    # the passive laner watches more, the aggressive one less
    assert vision.notice(10, "aggressive", 10.0) < a < vision.notice(10, "passive", 10.0)


# ------------------------------------------------------------------ P(seen)
def test_p_seen_bounds_and_presets():
    for lane in vision.LANES:
        for camp in vision.plan(lane, "human")["camps"]:
            for pr in vision.PRESETS:
                for t in (60, 155, 392, 900):
                    r = vision.p_seen(lane, camp, t, pr, 11.0)
                    assert 0.0 <= r["p_wards"] <= r["p"] <= 1.0
                    assert abs(r["p"] - (1 - (1 - r["p_wards"]) * (1 - r["p_flask"]))) < 1e-12
    # aggressive: no ward before its first; flask only on passive
    r = vision.p_seen("lane-top", "buff-ugger-w", 155, "aggressive", 11.0)
    assert r["p_wards"] == 0.0 and r["up"] == 0.0
    assert vision.p_seen("lane-top", "buff-ugger-w", 155, "passive", 11.0)["p_flask"] == 0.25
    assert vision.p_seen("lane-top", "buff-ugger-w", 155, "e1", 11.0)["p"] == 0.0


def test_wards_down_means_p_seen_down():
    for lane in vision.LANES:
        for camp in vision.plan(lane, "human")["camps"]:
            early = vision.p_seen(lane, camp, 200, "human", 11.0)       # first ward up (100%)
            late = vision.p_seen(lane, camp, 600, "human", 11.0)        # on cooldown (95%)
            assert late["p_wards"] <= early["p_wards"] + 1e-12


def test_detour_rule(monkeypatch):
    for lane in vision.LANES:
        for camp in vision.plan(lane, "human")["camps"]:
            r = vision.p_seen(lane, camp, 400, "human", 11.0)
            assert r["detour_s"] <= vision.detour_max_s() + 1e-9
            # no speed given: the shortest walk, no detour
            r0 = vision.p_seen(lane, camp, 400, "human")
            assert r0["via"] is None and r0["detour_s"] == 0.0
    # he only detours when it pays: with no detour budget P(seen) can only go up
    before = {(ln, c): vision.p_seen(ln, c, 400, "human", 11.0)["p"]
              for ln in vision.LANES for c in vision.plan(ln, "human")["camps"]}
    monkeypatch.setattr(vision, "detour_max_s", lambda: 0.0)
    for (ln, c), p in before.items():
        assert vision.p_seen(ln, c, 400, "human", 11.0)["p"] >= p - 1e-12


def test_plan_wards_are_reachable_and_spaced():
    for pr in vision.PRESETS:
        reach = vision.preset_values(pr)["walk_off_lane_m"] + vision.ward("cast_range_m")
        for lane in vision.LANES:
            w = vision.plan(lane, pr)["wards"]
            assert len(w) == 2                                          # two laners, one ward each
            assert all(x["off_lane_m"] <= reach + 1e-6 for x in w)
            d = math.dist(w[0]["xy"], w[1]["xy"])
            assert d >= vision.ward("spacing_m") - 1.0                  # 1 m: pixel rounding


def test_p_knows_camp_bounds():
    for pr in vision.PRESETS + ("e1",):
        for camp in vision.own_camps():
            r = vision.p_knows_camp(camp, 400, pr)
            assert 0.0 <= r["p"] <= 1.0
            if not r["by"]:
                assert r["p"] == 0.0


def test_graph_from_is_the_old_graph():
    g = terrain._load_grid()
    a, b = terrain._build_graph(), terrain.graph_from(g)
    assert a.shape == b.shape and a.nnz == b.nnz
    assert abs(a.sum() - b.sum()) < 1e-6


# ------------------------------------------------------------------ gank value
def _ctx():
    return {"walk_s": 10.0, "brush_wait_s": 2.0, "regen_share_per_s": 0.002, "move_mps": 11.0,
            "lane_s": 0.004, "jungle_s": 0.003, "recall_out_s": 30.0, "target_units_per_s": 340.0}


def _run(**kw):
    r = {"called_off": False, "died": False, "killed": False, "pct": 0.4, "lost_pct": 0.2,
         "chase_s": 4.0, "escape_s": 6.0, "run_units": 680.0, "dash_cd_left": None}
    r.update(kw)
    return r


def test_v3_called_off(monkeypatch):
    monkeypatch.setitem(KNOBS, "v3_our_laners_join", 0.0)
    c = _ctx()
    v = ep.v3_run({"called_off": True}, c)
    assert v["v3_dmg"] == 0 and v["v3_kill"] == 0 and v["v3_hp"] == 0
    assert abs(v["v3_out"] - c["lane_s"] * KNOBS["v3_seen_backoff_s"]) < 1e-12
    assert abs(v["v3_time"] + c["jungle_s"] * 2 * c["walk_s"]) < 1e-12
    assert abs(v["net3"] - (v["v3_out"] + v["v3_time"])) < 1e-12


def test_v3_parts(monkeypatch):
    monkeypatch.setitem(KNOBS, "v3_our_laners_join", 0.0)
    c = _ctx()
    v = ep.v3_run(_run(), c)
    # Health back on the walk out
    assert abs(v["v3_hp"] + KNOBS["gank_hp_weight"] * (0.2 - 0.002 * 10.0)) < 1e-12
    # out of lane: only beyond the wave's XP radius (32.9 m = 1118.6 units);
    # a 680-unit run never leaves it
    r_units = KNOBS["v3_lane_xp_radius_m"] * sim.UNITS_PER_M
    assert v["v3_out"] == 0.0
    far = ep.v3_run(_run(run_units=2000.0), c)
    beyond = (2000.0 - r_units) / 340.0                                     # 2.6 s past it, < the 4 s chase
    assert abs(far["v3_out"] - c["lane_s"] * 2 * beyond) < 1e-12           # out and back
    # his time: walk in + back, brush wait, chase, escape
    assert abs(v["v3_time"] + c["jungle_s"] * (20.0 + 2.0 + 4.0 + 6.0)) < 1e-12
    # low target recalls: credited only beyond the damage (max of the two)
    pct_lo = 1.0 - KNOBS["v3_target_recall_below"] + 0.01
    lo = ep.v3_run(_run(pct=pct_lo, run_units=2000.0, dash_cd_left=20.0), c)
    assert c["lane_s"] * c["recall_out_s"] < pct_lo                          # 0.12 < 0.66: the damage is bigger
    assert abs(lo["v3_out"] - c["lane_s"] * beyond) < 1e-12                 # only the chase past the radius
    assert lo["v3_burn"] == 0.0                                             # recalled: the dash is back by then
    c2 = dict(c, recall_out_s=200.0)                                        # a recall worth 0.8 > 0.66
    lo2 = ep.v3_run(_run(pct=pct_lo), c2)
    assert abs(lo2["v3_dmg"] + lo2["v3_out"] - c["lane_s"] * 200.0) < 1e-12
    # burnt dash, capped
    b = ep.v3_run(_run(dash_cd_left=100.0), c)
    assert abs(b["v3_burn"] - KNOBS["v3_dash_burn_max_s"] * c["lane_s"] * KNOBS["v3_dash_burn_share"]) < 1e-12
    # time off: no time part
    monkeypatch.setitem(KNOBS, "v3_count_time", False)
    assert ep.v3_run(_run(), c)["v3_time"] == 0


def test_v3_laners_join_can_kill(monkeypatch):
    monkeypatch.setitem(KNOBS, "v3_our_laners_join", 1.0)
    monkeypatch.setitem(KNOBS, "v3_our_laners_damage", 0.3)
    v = ep.v3_run(_run(pct=0.75), _ctx())
    assert v["v3_dmg"] == 1.0 and v["v3_kill"] == KNOBS["gank_kill_bonus"]
    assert v["v3_burn"] == 0 and v["v3_out"] == 0                      # dead: in the kill bonus


def test_v3_laners_join_only_what_he_landed(monkeypatch):
    # e2a review A1: our laners join only a gank where he hit the target,
    # and add at most what he landed
    monkeypatch.setitem(KNOBS, "v3_our_laners_join", 1.0)
    monkeypatch.setitem(KNOBS, "v3_our_laners_damage", 0.3)
    c = _ctx()
    nothing = ep.v3_run(_run(pct=0.0, lost_pct=0.0), c)
    assert nothing["v3_dmg"] == 0.0 and nothing["v3_kill"] == 0.0
    small = ep.v3_run(_run(pct=0.1), c)
    assert abs(small["v3_dmg"] - 0.2) < 1e-12                          # 0.1 + min(0.3, 0.1)
    big = ep.v3_run(_run(pct=0.5), c)
    assert abs(big["v3_dmg"] - 0.8) < 1e-12                            # 0.5 + 0.3 (capped)
    # no join at all = his own damage
    monkeypatch.setitem(KNOBS, "v3_our_laners_join", 0.0)
    assert ep.v3_run(_run(pct=0.1), c)["v3_dmg"] == 0.1


def test_extras_leave_the_run_unchanged():
    s = search2.shaper_setup("basko")
    a = ek.run_kit_gank(s, 3, "Vex", None, partner="Zeri", preset="human", seen=False,
                        partner_mode="help", seed=3)
    b = ek.run_kit_gank(s, 3, "Vex", None, partner="Zeri", preset="human", seen=False,
                        partner_mode="help", seed=3, extras=True)
    assert "dash_cd_left" not in a and "dash_cd_left" in b
    b.pop("dash_cd_left")
    assert repr(a) == repr(b)


def test_mix_is_pair_stats_bit_for_bit():
    s = search2.shaper_setup("freia")
    for lv in (3, 6):
        ap = sim.gank_approach(s, lv)
        ctx = ep.v3_context(s, lv, ap)
        for pr in ("human", "aggressive", "e1"):
            old = ep._pair_stats(s, lv, pr, "Vex", "Zeri", 2, None, ap)
            parts = ep._pair_parts(s, lv, pr, "Vex", "Zeri", 2, None, ap, ctx)
            beh = ek.behaviour(pr)
            w = 0.0 if beh is None else beh["ward_chance"]
            new = ep._mix(parts, pr, w, ep.KEYS + ep.V3_KEYS)
            assert old["policy"] == new["policy"]
            for k in ep.KEYS:
                assert old[k] == new[k], (lv, pr, k)


def test_v3_keeps_the_v2_numbers(monkeypatch):
    s = search2.shaper_setup("basko")
    monkeypatch.setitem(KNOBS, "vision_model", "flat")
    monkeypatch.setitem(KNOBS, "gank_value_version", "v2")
    v2 = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="human", seeds=1)
    monkeypatch.setitem(KNOBS, "gank_value_version", "v3")
    v3 = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="human", seeds=1)
    for k in ep.KEYS + ("ev", "p_seen", "walk_s"):
        assert v2[k] == v3[k], k
    assert "net3" in v3 and "net3" not in v2


def test_e1_preset_unchanged_by_the_vision_model(monkeypatch):
    s = search2.shaper_setup("basko")
    new = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="e1", seeds=1)
    monkeypatch.setitem(KNOBS, "vision_model", "flat")
    monkeypatch.setitem(KNOBS, "gank_value_version", "v2")
    old = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="e1", seeds=1)
    for k in ep.KEYS + ("ev", "p_seen", "walk_s"):
        assert old[k] == new[k], k


def test_wards_drive_called_off():
    # the ward model's P(seen) is what calls the gank off (no Nissa in the lane)
    s = search2.shaper_setup("basko")
    v = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="human", seeds=1)
    assert abs(v["called_off"] - v["vision"]["p"]) < 1e-9
    assert v["ev"] == v["net"] and v["ev3"] == v["net3"]
    late = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="aggressive", seeds=1, minute=1.0)
    assert late["vision"]["p"] == 0.0 and late["called_off"] == 0.0     # no ward yet
    assert abs(late["minute"] - 1.0) < 1e-12


# ------------------------------------------------------------------ e2a review A2: the gaps
def test_wall_blocks_a_wards_sight():
    # buff-ugger-w's camp pixel (128, 276) seen from two walkable spots 20 m
    # away: one in the open, one with a wall in between
    g = terrain._load_grid()
    camp = (128, 276)
    assert terrain.snap(*vision.own_camps()["buff-ugger-w"]) == camp
    open_spot, walled = (155, 278), (130, 303)
    assert g[open_spot[1], open_spot[0]] and g[walled[1], walled[0]]       # both walkable
    f = np.linspace(0, 1, 200)
    line = [(int(round(walled[0] + (camp[0] - walled[0]) * x)), int(round(walled[1] + (camp[1] - walled[1]) * x)))
            for x in f]
    assert not all(g[r, c] for c, r in line)                                # a wall on the straight line
    assert vision.visible(open_spot, np.array([camp]), 29)[0]
    assert not vision.visible(walled, np.array([camp]), 29)[0]


def test_p_knows_camp_sees_a_ward_20m_from_the_camp(monkeypatch):
    # today no smart ward sees a camp (p = 0 everywhere), so put one there
    real = vision.plan
    near = {"px": [155, 278]}                      # 20 m from buff-ugger-w, in the open

    def fake(lane, preset):
        p = dict(real(lane, preset))
        p["wards"] = [near] if lane == "lane-top" else []
        return p
    monkeypatch.setattr(vision, "plan", fake)
    for t in (100, 400):
        r = vision.p_knows_camp("buff-ugger-w", t, "human")
        assert r["by"] == [("lane-top", 0)]
        assert abs(r["p"] - vision.up(t, "human")) < 1e-12 and r["p"] > 0
    assert vision.p_knows_camp("buff-ugger-w", 400, "e1")["p"] == 0.0


def test_detour_is_charged_to_net3(monkeypatch):
    # from ugger-wnw into top he walks a ~3.7 s detour round both wards;
    # it costs his clearing time whether the gank is seen or not
    s = search2.shaper_setup("basko")
    v = ep.gank_value(s, 6, lane=("Vex", "Desecrator"), preset="human", seeds=1, from_camp="ugger-wnw")
    d = v["vision"]["detour_s"]
    assert 3.0 < d <= vision.detour_max_s()
    real = vision.p_seen

    def no_detour(*a, **kw):
        return dict(real(*a, **kw), detour_s=0.0)
    monkeypatch.setattr(vision, "p_seen", no_detour)
    v0 = ep.gank_value(s, 6, lane=("Vex", "Desecrator"), preset="human", seeds=1, from_camp="ugger-wnw")
    charge = ep.v3_prices()["jungle_s"] * d
    assert abs((v0["net3"] - v["net3"]) - charge) < 1e-12
    assert abs((v0["v3_time"] - v["v3_time"]) - charge) < 1e-12
    assert v0["net"] == v["net"]                                           # v2 doesn't price time


def test_nissa_pet_counted_once_on_the_wards_path():
    s = search2.shaper_setup("basko")
    v = ep.gank_value(s, 3, lane=("Nissa", "Desecrator"), preset="human", seeds=1)
    pet = ek.behaviour("human")["pet_vision_chance"]
    want = 1 - (1 - v["vision"]["p"]) * (1 - pet)
    assert 0 < v["vision"]["p"] < want < 1
    assert abs(v["called_off"] - want) < 1e-9


def test_from_camp_is_honoured():
    s = search2.shaper_setup("basko")
    base = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="human", seeds=1)
    v = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="human", seeds=1, from_camp="fish-s")
    ap = sim.gank_approach(dict(s, route=["fish-s"]), 3)
    assert ap["lane"] == "lane-bottom" and ap["last_camp"] == "fish-s"
    assert sim.gank_approach(s, 3)["lane"] != "lane-bottom"                # the default route ends elsewhere
    assert abs(v["walk_s"] - ap["walk_s"]) < 1e-12 and v["walk_s"] != base["walk_s"]
    move = sim.make_engine(s, level=3).stats().move / sim.UNITS_PER_M
    want = vision.p_seen("lane-bottom", "fish-s", vision.seconds_for_level(3, s), "human", move)
    assert abs(v["vision"]["p"] - want["p"]) < 1e-12


def test_ev3_under_the_e1_rule():
    # e1 has no wards: ev3 = (1 - p) net3 + p x (a called-off gank's net3)
    s = search2.shaper_setup("basko")
    v = ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="e1", seeds=1)
    p = v["p_seen"]
    assert 0 < p < 1
    ap = sim.gank_approach(s, 3)
    off = ep.v3_run({"called_off": True}, ep.v3_context(s, 3, ap))["net3"]
    assert abs(v["ev3"] - ((1 - p) * v["net3"] + p * off)) < 1e-12
    assert v["ev3"] != v["net3"]


def test_a_rebuild_never_rewrites_the_tracked_plan(monkeypatch, tmp_path):
    # e2a review A7 / B7: a what-if that changes the key rebuilds into the
    # untracked cache; only --build (force) writes results/vision_plan.json
    tracked, work = tmp_path / "vision_plan.json", tmp_path / "_cache" / "vision_plan.json"
    monkeypatch.setattr(vision, "CACHE", str(tracked))
    monkeypatch.setattr(vision, "WORK_CACHE", str(work))
    monkeypatch.setattr(vision, "_PLAN", None)
    monkeypatch.setattr(vision, "_plan_lane", lambda lane, pr: {"lane": lane, "preset": pr})
    monkeypatch.setattr(vision, "_key", lambda: "what-if")
    vision.build()
    assert work.exists() and not tracked.exists()
    monkeypatch.setattr(vision, "_PLAN", None)
    assert vision.build()["key"] == "what-if"                              # read back from the work cache
    vision.build(force=True)
    assert tracked.exists()
    monkeypatch.setattr(vision, "_PLAN", None)                              # put the real plan back after


def test_plan_key_ignores_line_endings(monkeypatch):
    real_open = open
    src = real_open(os.path.join(TOOLS, "vision.py"), "rb").read()
    lf, crlf = src.replace(b"\r\n", b"\n"), src.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    keys = []
    for body in (lf, crlf):
        import io
        import builtins

        def fake_open(path, mode="r", *a, **kw):
            if str(path).endswith("vision.py") and "b" in mode:
                return io.BytesIO(body)
            return real_open(path, mode, *a, **kw)
        monkeypatch.setattr(builtins, "open", fake_open)
        keys.append(vision._key())
        monkeypatch.setattr(builtins, "open", real_open)
    assert keys[0] == keys[1]


def test_enemy_side_camp_is_a_clear_error():
    # e2a review B1: a counter-jungle gank (enemy-side camp) is step e2b
    import pytest
    s = search2.shaper_setup("basko")
    assert "ugger-e" not in vision.own_camps()
    with pytest.raises(ValueError, match="own side"):
        ep.gank_value(s, 3, lane=("Vex", "Desecrator"), preset="human", seeds=1, from_camp="ugger-e")
    with pytest.raises(ValueError, match="own side"):
        vision.p_seen("lane-top", "ugger-e", 300, "human", 11.0)
    with pytest.raises(ValueError, match="own side"):
        vision.p_knows_camp("ugger-e", 300, "human")


def test_each_jungler_gets_his_own_level_time():
    # e2a review A3: the gank's minute is the jungler's own first reach of
    # the level (clear + second loop), the knob only when no jungler is given
    s = search2.shaper_setup("basko")
    own = vision.level_times(s)
    assert own[2] < own[3] < own[4] < own[6]
    assert vision.seconds_for_level(4, s) == own[4]
    assert vision.seconds_for_level(4) == KNOBS["vision_time_by_level"][4]
    assert vision.seconds_for_level(1, s) == KNOBS["vision_time_by_level"][1]   # he starts at 1
    # Basko reaches L4 after the aggressive laners' first ward (3:30), the
    # knob's mean (3:25) doesn't: his L4 gank meets a ward
    first = vision.preset_values("aggressive")["first_ward_s"]
    assert own[4] > first > vision.seconds_for_level(4)
    v = ep.gank_value(s, 4, lane=("Vex", "Desecrator"), preset="aggressive", seeds=1)
    assert abs(v["minute"] * 60 - own[4]) < 1e-9 and v["vision"]["up"] == 1.0
    # from_camp keeps his own time (from his own route)
    w = ep.gank_value(s, 4, lane=("Vex", "Desecrator"), preset="aggressive", seeds=1, from_camp="fish-s")
    assert abs(w["minute"] * 60 - own[4]) < 1e-9


def test_flask_is_a_catch_in_the_brush(monkeypatch):
    # e2a review A4: the Flask's chance = flask_chance x flask_brush_share
    r = vision.p_seen("lane-top", "ugger-wnw", 400, "passive", 11.25)     # no ward sees this way
    assert r["p_wards"] == 0.0 and r["p"] == vision.preset_values("passive")["flask_chance"]
    monkeypatch.setitem(KNOBS, "flask_brush_share", 0.4)
    r = vision.p_seen("lane-top", "ugger-wnw", 400, "passive", 11.25)
    assert abs(r["p_flask"] - 0.25 * 0.4) < 1e-12 and abs(r["p"] - 0.1) < 1e-12
    monkeypatch.setitem(KNOBS, "flask_brush_share", 0.0)
    r = vision.p_seen("lane-bottom", "fish-s", 400, "passive", 11.25)
    assert r["p"] == r["p_wards"] > 0


def test_v3_longer_empty_chase_does_not_score_higher(monkeypatch):
    # e2a review A5: chasing longer with no more damage, the target kiting
    # inside the wave's XP radius, must not pay more than a short chase
    monkeypatch.setitem(KNOBS, "v3_our_laners_join", 0.0)
    c = _ctx()
    short = ep.v3_run(_run(chase_s=4.0, run_units=1000.0), c)
    long_ = ep.v3_run(_run(chase_s=9.0, run_units=1000.0), c)
    assert long_["net3"] < short["net3"]
    # and the recall cliff is gone: just under / over the recall line
    # differ by about the damage step, not by a whole recall
    lo = 1.0 - KNOBS["v3_target_recall_below"]
    a = ep.v3_run(_run(pct=lo - 0.01, run_units=1000.0), c)
    b = ep.v3_run(_run(pct=lo + 0.01, run_units=1000.0), c)
    assert abs((b["net3"] - a["net3"]) - 0.02) < 1e-9
