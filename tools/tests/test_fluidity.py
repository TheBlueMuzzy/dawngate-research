"""Fluidity checks (Sim 2.0 step g, 2026-12-24): the sell-late timeline, the
parts-off knob, the margins. Fast: no fights."""
import pytest

import basko as bk
import fluidity_check as fc
import items as itm
import search2 as s2
from knobs import KNOBS

BUILD = ["Judgement", "Conquest", "Fluidity", "Ambition", "Rage", "Faith"]
# 10 vim a second from 0:00, so a buy's time is just its running cost / 10
CURVES = {"vim": [(0.0, 0.0), (1500.0, 15000.0)], "level": [(0.0, 1.0), (1800.0, 18.0)],
          "kills": [(0.0, 0.0), (1500.0, 250.0)], "fb_t": 300.0}


@pytest.fixture
def no_knob():
    old = KNOBS.pop("fluidity_off", None)
    yield KNOBS
    KNOBS.pop("fluidity_off", None)
    if old is not None:
        KNOBS["fluidity_off"] = old


def test_no_sell_is_search2_checkpoints():
    for tm in (0.85, 1.0, 1.15):
        assert fc.timeline(BUILD, CURVES, tm) == s2.checkpoints(BUILD, CURVES, tm)


def test_sell_pays_price_minus_refund_and_waits_for_the_minute():
    cum = [sum(itm.full_cost(n) for n in BUILD[:k + 1]) / 10.0 for k in range(6)]
    T = cum[4] + 30.0                       # after Rage, before Faith
    sell = {"t": T, "out": "Fluidity", "in": "Destruction"}
    tl = fc.timeline(BUILD, CURVES, 1.0, sell)
    ev = [cp["event"] for cp in tl]
    assert ev == ["buy"] * 5 + ["swap", "buy"]
    net = itm.full_cost("Destruction") - itm.item("Fluidity")["sell_value"]
    assert itm.item("Fluidity")["sell_value"] == 1050
    t_swap = max(T, cum[4] + net / 10.0)
    assert tl[5]["t"] == pytest.approx(t_swap)
    # Faith comes after, paid on top of the swap's net cost
    assert tl[6]["t"] == pytest.approx(max(t_swap, cum[5] + net / 10.0))
    # the new item takes Fluidity's slot, bought at the swap
    assert tl[5]["items"] == ["Judgement", "Conquest", "Destruction", "Ambition", "Rage"]
    assert tl[5]["extra"]["bought_at"]["Destruction"] == pytest.approx(t_swap)
    assert "Fluidity" not in tl[6]["extra"]["bought_at"]
    # before the swap: the build's own checkpoints (same states, so cached fights); the
    # held time of the last one is cut at the swap
    base = s2.checkpoints(BUILD, CURVES, 1.0)
    for a, b in zip(tl[:4], base[:4]):
        assert {k: a[k] for k in b} == b
    assert tl[4]["weight"] == pytest.approx(t_swap - base[4]["t"])
    # the weights still run to the horizon
    assert tl[-1]["t"] + tl[-1]["weight"] == pytest.approx(max(KNOBS["sim2_horizon_s"], tl[-1]["t"] + 60.0))


def test_sell_after_the_build_and_with_vim_short():
    cum6 = sum(itm.full_cost(n) for n in BUILD) / 10.0
    tl = fc.timeline(BUILD, CURVES, 1.0, {"t": cum6 + 5.0, "out": "Fluidity", "in": "Destruction"})
    assert [cp["event"] for cp in tl][-1] == "swap"
    net = itm.full_cost("Destruction") - 1050
    # he had no Vim left at the minute: the swap waits until he has the net cost
    assert tl[-1]["t"] == pytest.approx(cum6 + net / 10.0)
    assert len(tl[-1]["items"]) == 6


def test_sell_strife_counts_its_kills_from_the_swap():
    cum6 = sum(itm.full_cost(n) for n in BUILD) / 10.0
    tl = fc.timeline(BUILD, CURVES, 1.0, {"t": cum6 + 600.0, "out": "Fluidity", "in": "Strife"})
    sw = tl[-1]
    assert sw["t"] == pytest.approx(cum6 + 600.0)     # he has the Vim: the swap is at the minute asked
    assert sw["extra"]["soul_master_kills0"] == pytest.approx(s2.interp(CURVES["kills"], sw["t"]))


def test_selling_an_item_not_bought_yet_fails():
    with pytest.raises(ValueError):
        fc.timeline(BUILD, CURVES, 1.0, {"t": 60.0, "out": "Fluidity", "in": "Destruction"})


def test_jobs_are_build_jobs():
    setup = s2.shaper_setup("petrus")
    sc = {"mix": 0.4, "enemy": 1.15, "timing": 0.85}
    cps, jobs = s2.build_jobs(setup, BUILD, CURVES, "petrus_basic", ("duel", "gank"), sc, (0.05,))
    assert fc.jobs_for(setup, fc.timeline(BUILD, CURVES, 0.85), "petrus_basic", ("duel", "gank"), sc, (0.05,)) == jobs


def _stats(names, level=12, temp=None):
    page = s2.shaper_setup("petrus").get("page") or {}
    return bk.compute_stats(level, page, itm.profile(names), dict(temp or {})).as_dict()


def test_wrapper_installed_once():
    assert bk.compute_stats is fc.compute_stats_parts
    assert fc._ORIG_COMPUTE_STATS is not fc.compute_stats_parts
    fc.install()
    assert bk.compute_stats is fc.compute_stats_parts


def test_parts_off_nothing_changes_without_the_knob(no_knob):
    base = fc._ORIG_COMPUTE_STATS(12, {}, itm.profile(BUILD), {}).as_dict()
    assert _stats(BUILD) == _stats(BUILD)       # deterministic
    page = s2.shaper_setup("petrus").get("page") or {}
    assert bk.compute_stats(12, {}, itm.profile(BUILD), {}).as_dict() == base
    KNOBS["fluidity_off"] = []
    assert bk.compute_stats(12, {}, itm.profile(BUILD), {}).as_dict() == base
    # nothing taken out = the same numbers through the take-out path
    s = fc.take_out(fc._ORIG_COMPUTE_STATS(12, page, itm.profile(BUILD), {"move_pct": 15}), [], 12, page,
                    itm.profile(BUILD), {"move_pct": 15})
    assert s.as_dict() == fc._ORIG_COMPUTE_STATS(12, page, itm.profile(BUILD), {"move_pct": 15}).as_dict()


def test_parts_off_needs_fluidity(no_knob):
    other = [n for n in BUILD if n != "Fluidity"]
    before = _stats(other)
    KNOBS["fluidity_off"] = list(fc.PARTS)
    assert _stats(other) == before


@pytest.mark.parametrize("temp", [{}, {"move_pct": 15, "haste_mult": 1.2, "power_mult": 1.1}])
def test_each_part_moves_only_its_own_number(no_knob, temp):
    full = _stats(BUILD, temp=temp)
    without = _stats([n for n in BUILD if n != "Fluidity"], temp=temp)
    fields = {"cd": {"haste"}, "as": {"attack_interval"}, "move": {"move"}, "move_pct": {"move"},
              "power": {"power", "attack_dmg"}}
    for part, own in fields.items():
        KNOBS["fluidity_off"] = [part]
        s = _stats(BUILD, temp=temp)
        changed = {k for k in full if s[k] != pytest.approx(full[k], abs=1e-12)}
        assert changed == own, part
    # every part off = the build without Fluidity, for every number the parts touch
    KNOBS["fluidity_off"] = list(fc.PARTS)
    s = _stats(BUILD, temp=temp)
    for k in ("haste", "attack_interval", "move", "power", "attack_dmg", "max_hp", "armor", "mr"):
        assert s[k] == pytest.approx(without[k]), k
    # Haste on cooldowns alone = the cooldown he'd have without Fluidity's Haste
    KNOBS["fluidity_off"] = ["cd"]
    st = bk.compute_stats(12, s2.shaper_setup("petrus").get("page") or {}, itm.profile(BUILD), dict(temp))
    KNOBS.pop("fluidity_off")
    st0 = bk.compute_stats(12, s2.shaper_setup("petrus").get("page") or {}, itm.profile([n for n in BUILD if n != "Fluidity"]), dict(temp))
    assert bk.haste_cooldown(10.0, st) == pytest.approx(bk.haste_cooldown(10.0, st0))


def test_move_parts_add_with_the_spin(no_knob):
    """Fluidity's 10% and the spin's 15% are one 25% on (base + Haste / 2), then
    the soft caps: neither is counted twice."""
    page = s2.shaper_setup("petrus").get("page") or {}
    s = _stats(BUILD, temp={"move_pct": 15})
    items_pct = itm.profile(BUILD)["flat"]["MoveSpeed_pct"]
    assert items_pct == 10 + sum(itm.item(n)["stats"].get("Movement Speed (%)", 0) for n in BUILD if n != "Fluidity")
    pct = items_pct + 15 + page.get("MoveSpeed_pct", 0)
    assert s["move"] == pytest.approx(bk.soft_cap_move((bk.BS["movement_speed"] + 0.5 * s["haste"]) * (1 + pct / 100.0)))


def test_window_score_and_margins():
    rows = [{"t": 0.0, "end": 100.0, "score": 1.0, "duel": 1.0}, {"t": 100.0, "end": 300.0, "score": 4.0, "duel": 0.0}]
    assert fc.window_score(rows, 50.0, 150.0) == pytest.approx(2.5)
    assert fc.window_score(rows, 0.0, 300.0) == pytest.approx((100 + 800) / 300)
    base = {"score": 0.3, "cps": [{"t": 0.0, "end": 300.0, "score": 1.0, "duel": 1.0, "event": "buy"}]}
    var = {"score": 0.5, "cps": [{"t": 0.0, "end": 200.0, "score": 1.0, "duel": 1.0, "event": "buy"},
                                 {"t": 200.0, "end": 300.0, "score": 2.0, "duel": 0.5, "event": "swap"}]}
    m = fc.sell_margins(base, var, ("duel",))
    assert m["t_swap"] == 200.0
    assert m["after"] == pytest.approx(1.0)
    assert m["after_duel"] == pytest.approx(-0.5)
    assert m["whole"] == pytest.approx(0.2)


def test_sell_candidates():
    pool = s2.goal_pool(s2.load_goals()["petrus_basic"])
    ok, skipped = fc.sell_candidates(BUILD, pool)
    assert not set(ok) & set(BUILD)
    assert set(ok) | {n for n, _ in skipped} == set(pool) - set(BUILD)
    assert "Retribution" in {n for n, _ in skipped}      # shares a unique passive with the build
    assert "Destruction" in ok


def test_damage_items():
    assert fc.is_damage_item("Destruction")
    assert fc.is_damage_item("Judgement")
    assert fc.is_damage_item("Adamance")          # 35 Power
    assert not fc.is_damage_item("Stability")     # Health, MR, Haste; anti-cc / mobility tags
    assert fc.is_damage_item("Glory")             # no Power, but a damage-over-time passive
