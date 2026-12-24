"""
The second loop: what happens after the first clear and gank, up to 10:00.

Muzzy (2026-12-19): the money pigs are too tough in the first clear without
a leash; he takes them after the first clear and gank.

Model (knobs loop2_*):
  1. First clear (sim.run_clear, realistic: recalls if he would die), then
     the gank at the lane: loop2_gank_s seconds there (wait + chase + escape).
  2. Recall: channel, fountain heal (full Health, potions refilled to the
     start count), shop: vim = kill vim (+ Hunter bonus) + passive income
     since 0:00 - the 500 start. Buys towards the first core item of the
     shaper's suggested build, leaves first (Life -> Pride -> Glory).
  3. Walk out and keep farming the shaper's side: money pigs (first spawn
     3:30) and every camp from the first clear when it respawns (buff 5:00,
     small 3:00 after it was cleared). Next camp = the one he can START
     fighting soonest (walk + wait for spawn), nearest on a tie. Vanquish on
     big camps (knob vanquish_camp_types). Recalls when a camp would kill him
     (shops again).
  4. Stops at loop2_end_s (10:00). Reports level, vim earned, items, Health,
     camps done, recalls.
Not modelled: a second gank, lane pressure, invades, the Parasite.
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gamedata  # noqa: E402
import items as itm  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS, passive_vim  # noqa: E402

KNOBS.setdefault("loop2_gank_s", 15.0)      # at the lane: brush wait + chase + escape
KNOBS.setdefault("loop2_end_s", 600.0)      # 10:00, the level-8 duel moment
KNOBS.setdefault("loop2_shop_s", 10.0)      # standing in the fountain to buy

_ITEMS = None


def item_db():
    global _ITEMS
    if _ITEMS is None:
        with open(os.path.join(gamedata.ROOT, "data", "items.json"), encoding="utf-8") as f:
            _ITEMS = {i["name"]: i for i in json.load(f)}
    return _ITEMS


def shop(owned, target, vim):
    """Buy towards `target`: components first (in the tree's order), then
    combine. Stops at the first thing he can't afford. Returns (owned, vim)."""
    db = item_db()
    owned = list(owned)

    def need(name):
        nonlocal vim
        if name in owned:
            return True
        for c in db[name]["builds_from"]:
            if not need(c):
                return False
        cost = db[name]["cost_combine"]
        if vim < cost:
            return False
        for c in db[name]["builds_from"]:
            owned.remove(c)
        owned.append(name)
        vim -= cost
        return True

    need(target)
    return owned, vim


def set_items(eng, names):
    had_soul = eng.fx.get("soul_collector")
    eng.setup = dict(eng.setup, items=list(names))
    eng.prof = itm.profile(list(names), game_time_s=eng.t)
    eng.fx = eng.prof["fx"]
    # Soul Collector (Might, Decay) only counts kills made after it is bought.
    if eng.fx.get("soul_collector") and not had_soul:
        eng.soul_kills0 = eng.kills
    eng.underdog_stat = itm.underdog_stat(list(names), eng.page)


def run(setup, target_item, end_s=None, buys=None, targets=None, keep_engine=False):
    """`targets` (Sim 2.0 d, tools/parasite.py): a build list; each recall
    shops them in order, stopping at the first one not finished (overrides
    `target_item`). keep_engine: the result carries the engine ("engine").
    `buys` (item search, tools/item_builds.py): if given, the first recall
    buys exactly these items in order (components he owns are used) instead
    of shopping towards `target_item`. `target_item` None = later recalls
    buy nothing (the vim is kept)."""
    end_s = end_s or KNOBS["loop2_end_s"]
    old = KNOBS["include_money_pigs"]
    KNOBS["include_money_pigs"] = False
    try:
        first = sim.run_clear(dict(setup), recall=True, keep_engine=True)
    finally:
        KNOBS["include_money_pigs"] = old
    eng = first["engine"]
    start_pots = setup.get("consumables", []).count("Vitality Potion")
    spent = KNOBS["starting_vim"]
    earned0 = eng.vim
    pos = first["lane"]
    # camp place -> time it is up again
    KNOBS["include_money_pigs"] = True
    try:
        places = {c["place"]: c for c in sim.side_camps()}
    finally:
        KNOBS["include_money_pigs"] = old
    up_at = {}
    for row in first["log"]:
        c = places[row["camp"]]
        up_at[row["camp"]] = row["end"] + sim._mmss(c["camp"]["respawn"])
    for p, c in places.items():
        if c["camp"]["id"] == "boar" and p not in up_at:   # not already taken after the clear
            up_at[p] = c["spawn_s"]
    owned = list(setup.get("items", []))
    log = [{"what": "first clear", "end": first["end_time"] - first["to_lane_s"], "level": first["level"],
            "vim": round(first["vim"], 1)}]
    eng.wait(KNOBS["loop2_gank_s"])
    recalls = 0

    def recall_and_shop():
        nonlocal owned, spent, recalls
        eng.wait(KNOBS["recall_channel_s"])
        eng.wait(KNOBS["loop2_shop_s"])
        eng.hp = eng.stats().max_hp
        eng.potions = start_pots
        vim_now = KNOBS["starting_vim"] + eng.vim + passive_vim(eng.t) - spent
        left = vim_now
        if buys is not None and recalls == 0:
            for b in buys:
                owned, left = shop(owned, b, left)
        elif targets:
            for tg in targets:
                owned, left = shop(owned, tg, left)
                if tg not in owned:
                    break
        elif target_item:
            owned, left = shop(owned, target_item, left)
        spent += vim_now - left
        set_items(eng, owned)
        recalls += 1
        log.append({"what": "recall + shop", "t": round(eng.t), "items": list(owned), "vim_left": round(left)})

    recall_and_shop()
    pos = sim.FOUNTAIN_ID
    camps_done = 0
    while eng.t < end_s:
        # the camp he can start soonest
        best = None
        for p, c in places.items():
            arrive = eng.t + sim.walk_m(pos, p) * 34.0 / eng.stats().move
            start = max(arrive, up_at[p])
            key = (start, sim.walk_m(pos, p))
            if best is None or key < best[0]:
                best = (key, p)
        (start, _), p = best
        if start >= end_s:
            eng.wait(end_s - eng.t)
            break
        c = places[p]

        def go(e):
            e.walk(sim.walk_m(pos, p))
            if e.t < up_at[p]:
                e.wait(up_at[p] - e.t)
            e.quiet_s = e.t - e.last_taken
            enemies = [sim.make_creature(cr["creature_id"], e.t)
                       for cr in c["camp"]["creatures"] for _ in range(cr["count"])]
            e.vanquish(enemies, c["camp"].get("type"))
            return e.fight(enemies, no_death=False)

        trial = copy.deepcopy(eng)
        if not go(trial):
            recall_and_shop()
            pos = sim.FOUNTAIN_ID
            continue
        t0 = eng.t
        go(eng)
        camps_done += 1
        up_at[p] = eng.t + sim._mmss(c["camp"]["respawn"])
        log.append({"what": p, "start": round(t0), "end": round(eng.t), "hp": round(eng.hp), "level": eng.level,
                    "vim": round(eng.vim, 1)})
        pos = p
    vim_total = KNOBS["starting_vim"] + eng.vim + passive_vim(eng.t)
    return {"t": eng.t, "level": eng.level, "xp": eng.xp, "kills": eng.kills,
            "vim_from_kills": eng.vim, "vim_loop2_kills": eng.vim - earned0, "vim_total": vim_total,
            "items": owned, "hp": eng.hp, "max_hp": eng.stats().max_hp, "camps_loop2": camps_done,
            "recalls_loop2": recalls, "first_clear_recalls": first["recalls"], "log": log,
            "pos": pos, "vim_unspent": vim_total - spent,
            **({"engine": eng} if keep_engine else {})}


if __name__ == "__main__":
    import three_loadouts as tl
    B = tl.bases()
    _, builds = tl.suggested()
    KNOBS["dt"] = 0.025
    for sh, base in B.items():
        r = run(dict(base), builds[sh]["core"][0])
        print(sh, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items() if k != "log"})
        for row in r["log"]:
            print("   ", row)
