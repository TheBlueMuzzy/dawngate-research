"""
The Parasite (the boss in the middle of the map) for the sim. Sim 2.0 step (d).

Every number comes from data/parasite.json (sources there; mostly
notes/sim2/map_vim.md section 3 and the game's own scripts).

What it does in a fight (stage 1, 5:00-15:00):
  * Its level comes from the MATCH TIME: level 1 at 5:00, level 2 at 5:30,
    +1 every 30 s, max 20 at 14:30. It does not level up during a fight.
  * It swings at the jungler every 1.6 s: 50 + its Power, physical.
  * Fire: each swing puts a fire stack on him (3 s, max 30). A swing on a
    target that already burns adds magic damage = stacks x 10. A new stack
    resets the 3 s for the whole pile (game files; knob parasite_fire_refresh),
    so a long solo fight ramps: 2nd swing +20, 3rd +30 ... 30th +300.
  * While he burns he heals 50% less (Mortal Strike, inside the fire debuff in
    the game files; knob parasite_mortal_strike). Potions, Lifedrain, regen.
  * Kill: 150 + 5 per level vim to EVERY teammate (team total 5x), 300 + 15
    per level XP to whoever is near (solo: all of it).
  * Hunter's +10% damage, kill heal and bonus vim count on it (UNSURE: knob
    parasite_hunter).

Hooks for step (e) (the decision tree):
  parasite_take(setup, minute, start_health, items, ...) -> one solo take.
  AGGRO_RANGE_M: 27 m in the 2014 data, but AGGRO_ON_SIGHT is False on the fan
  server Muzzy plays on (it fights only its attackers): see data/parasite.json.

The solo-take judge (python tools/parasite.py): every shaper at 5/6/7/8/10/
12/14 min, two ways in:
  * "farm": as he stands after farming to that minute (second_loop.py model:
    his items, his Health, from his last camp);
  * "back": he recalls first: full Health, potions refilled, spends all his
    vim on his build list, walks from the fountain.
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gamedata  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS, passive_vim  # noqa: E402

with open(os.path.join(gamedata.ROOT, "data", "parasite.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)

AGGRO_RANGE_M = DATA["aggro_range_m"]
AGGRO_ON_SIGHT = DATA["aggro_on_sight"]
WALK_M = {k: v for k, v in DATA["walk_m_to_parasite"].items() if k != "source"}
SHAPERS = ["basko", "petrus", "salous", "freia", "desecrator", "viridian"]
MINUTES = [5, 6, 7, 8, 10, 12, 14]


# ------------------------------------------------------------ level and stats
def stage_at(t_s):
    """Stage 1 from 5:00, 2 from 15:00, 3 from 25:00 (None before 5:00)."""
    for st in reversed(DATA["stages"]):
        if t_s >= st["from_s"]:
            return st["stage"]
    return None


def level_at(t_s):
    """Level by match time: 1 when the stage starts, 2 at +0:30 (5:30,
    15:30, 25:30), +1 every 30 s, max 20 / 20 / 30."""
    stage = stage_at(t_s)
    if stage is None:
        return 0
    lv = DATA["levels"]
    first = lv["first_level_up_s"][stage - 1]
    if t_s < first:
        return 1
    return min(lv["max_level"][stage - 1], 2 + int((t_s - first) // lv["every_s"]))


def stats_at(t_s):
    """The Parasite's numbers at this match time (stage + level)."""
    stage = stage_at(t_s)
    if stage is None:
        raise ValueError("the Parasite is not up before 5:00")
    st = DATA["stages"][stage - 1]
    lvl = level_at(t_s)
    g = lambda pair: pair[0] + pair[1] * (lvl - 1)
    return {"stage": stage, "level": lvl, "hp": g(st["health"]), "armor": g(st["armor"]),
            "mr": g(st["mr"]), "power": g(st["power"]), "basic": st["basic"],
            "fire_per_stack": st["fire_per_stack"], "vim": g(st["vim"]), "xp": g(st["xp"])}


# ------------------------------------------------------------ fire on the jungler
FIRE = DATA["fire"]


def fire_stacks(eng, t):
    """Fire stacks on the jungler now."""
    return sum(1 for x in getattr(eng, "parasite_fire", []) if x > t)


def add_fire_stack(eng, t):
    live = [x for x in getattr(eng, "parasite_fire", []) if x > t]
    end = t + FIRE["stack_s"]
    if KNOBS["parasite_fire_refresh"]:
        n = min(FIRE["max_stacks"], len(live) + 1)
        live = [end] * n                      # the whole pile gets a fresh 3 s
    else:
        live.sort()
        if len(live) >= FIRE["max_stacks"]:
            live.pop(0)                       # the oldest drops (only at the cap)
        live.append(end)
    eng.parasite_fire = live
    eng.parasite_fire_peak = max(getattr(eng, "parasite_fire_peak", 0), len(live))
    if KNOBS["parasite_mortal_strike"]:
        eng.heal_cut = DATA["mortal_strike"]["heal_cut"]
        eng.heal_cut_until = max(live)


class Parasite(sim.Enemy):
    """The Parasite as an enemy in Engine.fight. Its own swing (swing_at):
    the physical basic, then the fire."""

    def __init__(self, t_s):
        s = stats_at(t_s)
        ba = DATA["basic_attack"]
        super().__init__("The Parasite", s["hp"], s["armor"], s["mr"], attack=s["basic"],
                         interval=ba["interval_s"], vim=s["vim"], xp=s["xp"], power=s["power"] * ba["power_ratio"])
        self.stage, self.level = s["stage"], s["level"]
        self.fire_per_stack = s["fire_per_stack"]
        self.hunter_ok = KNOBS["parasite_hunter"]
        self.is_parasite = True

    def swing_at(self, eng, st):
        t = eng.t
        burning = fire_stacks(eng, t) > 0         # read before the hit (game files)
        before = eng.dmg_taken
        eng.take_hit(self, st)                    # 50 + Power, physical (Armor)
        eng.parasite_phys = getattr(eng, "parasite_phys", 0.0) + eng.dmg_taken - before
        add_fire_stack(eng, t)
        if burning:
            before = eng.dmg_taken
            eng.take_magic(fire_stacks(eng, t) * self.fire_per_stack, st)   # magic (MR)
            eng.parasite_fire_dmg = getattr(eng, "parasite_fire_dmg", 0.0) + eng.dmg_taken - before


# ------------------------------------------------------------ one take (hook for step e)
def parasite_take(setup=None, minute=None, start_health=None, items=None, level=6, xp=0.0,
                  engine=None, from_place="fountain-mortal", to_place=None, max_s=300.0, prep_s=0.0):
    """One solo Parasite take. Returns a dict.

    Either give `engine` (a sim engine mid-game: its time, level, items,
    Health, potions are used; it is copied, not changed) or `setup` +
    `minute` + `level` (+ `items`) for a fresh engine at that match time.
    start_health: None = as is (a fresh engine starts full), a number =
    that much Health (capped at max). items: replaces his items.
    He walks from `from_place` to the centre, Vanquishes, fights (ultimates
    only from level 6, and only Freia's and Desecrator's are allowed on the
    Parasite: knobs freia_r_camp_types / desecrator_r_camp_types), and if he
    wins walks on to `to_place` (default knob parasite_walk_out_to).
    The Parasite's level is set when he arrives (it doesn't level mid-fight).
    """
    to_place = to_place or KNOBS["parasite_walk_out_to"]
    if engine is not None:
        eng = copy.deepcopy(engine)
        if items is not None:
            import second_loop
            second_loop.set_items(eng, items)
    else:
        s = dict(setup)
        if items is not None:
            s["items"] = list(items)
        eng = sim.make_engine(s, level=level, t=minute * 60.0, xp=xp)
    st = eng.stats()
    eng._last_max_hp = st.max_hp
    if start_health is not None:
        eng.hp = min(st.max_hp, float(start_health))
    t_from = eng.t
    hp_start = eng.hp
    eng.walk(WALK_M[from_place])
    walk_in = eng.t - t_from
    wait_s = 0.0
    if stage_at(eng.t) is None:
        t_w = eng.t
        eng.wait(DATA["stages"][0]["from_s"] - eng.t)    # stand at the pit until 5:00
        wait_s = eng.t - t_w
    eng.parasite_fire, eng.parasite_fire_peak = [], 0
    eng.parasite_phys = eng.parasite_fire_dmg = 0.0
    eng.heal_cut_until = -1.0
    eng.quiet_s = eng.t - eng.last_taken
    p = Parasite(eng.t)
    vim0, t0, lvl0 = eng.vim, eng.t, eng.level
    vq0, r0, dealt0 = eng.vanq_dmg, eng.casts.get("R", 0), eng.dmg_dealt
    eng.vanquish([p], "parasite")
    eng.fight_camp_type = "parasite"
    try:
        won = eng.fight([p], max_s=max_s)
    finally:
        eng.fight_camp_type = None
        if hasattr(eng, "camp_type"):
            eng.camp_type = None    # Freia/Desecrator: R not left "on" for the next fight (review item 8)
    fight_s = eng.t - t0
    st = eng.stats()
    out = {
        "won": bool(won), "start_t": t0, "walk_in_s": walk_in, "fight_s": fight_s,
        "hp_start": hp_start, "hp_left": max(0.0, eng.hp), "max_hp": st.max_hp,
        "hp_share": max(0.0, eng.hp) / st.max_hp,
        "parasite_level": p.level, "parasite_hp": p.max_hp,
        "parasite_hp_left_share": max(0.0, p.hp) / p.max_hp,
        "level_before": lvl0, "level_after": eng.level,
        "fire_peak": eng.parasite_fire_peak, "taken_phys": eng.parasite_phys,
        "taken_fire": eng.parasite_fire_dmg, "vanquish": eng.vanq_dmg - vq0,
        "r_casts": eng.casts.get("R", 0) - r0, "dealt": eng.dmg_dealt - dealt0,
        "items": list(eng.setup.get("items", [])),
        "vim": 0.0, "team_vim": 0.0, "xp": 0.0, "walk_out_s": 0.0,
        "wait_s": wait_s, "prep_s": prep_s,
    }
    if won:
        out["vim"] = eng.vim - vim0                     # his share (+ Hunter bonus if it counts)
        out["team_vim"] = p.vim * 5                     # every teammate gets p.vim
        out["xp"] = p.xp
        t1 = eng.t
        eng.walk(WALK_M[to_place])
        out["walk_out_s"] = eng.t - t1
    # every second the take costs him: a recall + shop before it (prep_s), the
    # walk in, any wait for 5:00, the fight, the walk out (review sim2d-review)
    out["take_s"] = prep_s + out["walk_in_s"] + wait_s + fight_s + out["walk_out_s"]
    out["vim_per_min"] = out["vim"] / out["take_s"] * 60.0 if won else 0.0
    out["safe"] = bool(won and out["hp_share"] >= KNOBS["parasite_safe_hp_share"])
    out["engine"] = eng
    return out


# ------------------------------------------------------------ the jungler at a minute
def build_list(sh):
    """What he buys, in order: the guide's first back (Petrus, Freia), then
    the game's suggested core + offensive items (data/suggested_builds.json)."""
    import search2
    import three_loadouts as tl
    _, builds = tl.suggested()
    S = json.load(open(os.path.join(gamedata.ROOT, "data", "suggested_builds.json"), encoding="utf-8"))
    b = S["shapers"][sh]
    out = []
    for name in search2.default_first_back(sh) + b["core"] + b["offensive"]:
        if name not in out:
            out.append(name)
    return out


_FARM = {}


def farm_run(sh, end_s):
    """second_loop.py's farm model to end_s, shopping build_list on recalls."""
    import search2
    import second_loop
    key = (sh, end_s, KNOBS["dt"])
    if key not in _FARM:
        _FARM[key] = second_loop.run(search2.shaper_setup(sh), None, end_s=end_s,
                                     targets=build_list(sh), keep_engine=True)
    return _FARM[key]


def farm_state(sh, minute):
    """(engine, place, note) for the jungler at `minute` in the farm model.
    Before his first back (the first clear plus a lane visit end at 5:00-6:40)
    he is taken straight after the first clear, at the lane edge, instead of
    the gank."""
    import search2
    r = farm_run(sh, minute * 60.0)
    rec = [row for row in r["log"] if row["what"] == "recall + shop"]
    if rec and rec[0]["t"] > minute * 60.0 + 1:
        old = KNOBS["include_money_pigs"]
        KNOBS["include_money_pigs"] = False
        try:
            c = sim.run_clear(dict(search2.shaper_setup(sh)), recall=True, keep_engine=True)
        finally:
            KNOBS["include_money_pigs"] = old
        eng = c["engine"]
        if eng.t < minute * 60.0:
            eng.wait(minute * 60.0 - eng.t)
        return eng, c["lane"], "after the first clear"
    return r["engine"], r["pos"], "farming"


def fresh_back(sh, eng):
    """He recalls now: channel, full Health, potions refilled, spends all
    his vim on the build list. Returns a new engine."""
    import second_loop
    import search2
    e = copy.deepcopy(eng)
    e.wait(KNOBS["recall_channel_s"])
    e.wait(KNOBS["loop2_shop_s"])
    setup = search2.shaper_setup(sh)
    owned = list(e.setup.get("items", []))
    # vim he holds: all earned - what his items cost (start items = the 500)
    vim = KNOBS["starting_vim"] + e.vim + passive_vim(e.t) - items_cost(owned) - start_consumables_cost(setup)
    for tg in build_list(sh):
        owned, vim = second_loop.shop(owned, tg, vim)
        if tg not in owned:
            break
    second_loop.set_items(e, owned)
    st = e.stats()
    e._last_max_hp = st.max_hp
    e.hp = st.max_hp
    e.potions = setup.get("consumables", []).count("Vitality Potion")
    e.vim_left = vim
    return e


def items_cost(names):
    import items as itm
    return sum(itm.full_cost(n) for n in names)


def start_consumables_cost(setup):
    import second_loop
    db = second_loop.item_db()
    return sum(db[c]["cost_combine"] if c in db else 0 for c in setup.get("consumables", []))


def farm_rate(sh, minute, half_window_s=90.0):
    """Jungle vim per minute around `minute` in the farm model (kills + Hunter
    bonus; passive and wells come either way and are left out)."""
    r = farm_run(sh, 16 * 60.0)
    pts = [(90.0, 0.0)] + [(row["end"], row["vim"]) for row in r["log"] if "vim" in row]
    pts.sort()

    def vim_at(t):
        prev = pts[0]
        for p in pts:
            if p[0] >= t:
                if p[0] == prev[0]:
                    return p[1]
                return prev[1] + (p[1] - prev[1]) * (t - prev[0]) / (p[0] - prev[0])
            prev = p
        return pts[-1][1]
    a, b = minute * 60.0 - half_window_s, minute * 60.0 + half_window_s
    return (vim_at(b) - vim_at(a)) / (b - a) * 60.0


# ------------------------------------------------------------ the judge
def judge(shapers=SHAPERS, minutes=MINUTES):
    rows = []
    for sh in shapers:
        for m in minutes:
            eng, pos, note = farm_state(sh, m)
            farm = parasite_take(engine=eng, from_place=pos)
            back_eng = fresh_back(sh, eng)
            back = parasite_take(engine=back_eng, from_place="fountain-mortal",
                                 prep_s=KNOBS["recall_channel_s"] + KNOBS["loop2_shop_s"])
            rows.append({"shaper": sh, "minute": m, "state": note, "farm_rate": farm_rate(sh, m),
                         "level": eng.level, "farm": strip(farm), "back": strip(back),
                         "farm_from": pos})
    return rows


def strip(r):
    return {k: v for k, v in r.items() if k != "engine"}


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def table(rows):
    lines = ["| Shaper | Min | Lvl | Way in | Start | Items | Result | Fight s | Health left | Fire peak | Vim (team) | XP | Take s | Vim/min take | Farm vim/min |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        for way in ("farm", "back"):
            x = r[way]
            res = ("SAFE" if x["safe"] else "win") if x["won"] else f"DIES (P {x['parasite_hp_left_share']:.0%} left)"
            lines.append(
                f"| {r['shaper']} | {r['minute']} | {x['level_before']} | {way} | {mmss(x['start_t'])} (P lvl {x['parasite_level']}) "
                f"| {', '.join(x['items'])} | {res} | {x['fight_s']:.1f} | {x['hp_left']:.0f}/{x['max_hp']:.0f} "
                f"| {x['fire_peak']} | {x['vim']:.0f} ({x['team_vim']:.0f}) | {x['xp']:.0f} | {x['take_s']:.0f} "
                f"| {x['vim_per_min']:.0f} | {r['farm_rate']:.0f} |")
    return "\n".join(lines)


def earliest(rows):
    out = {}
    for sh in dict.fromkeys(r["shaper"] for r in rows):
        mine = [r for r in rows if r["shaper"] == sh]
        out[sh] = {}
        for way in ("farm", "back"):
            win = [r["minute"] for r in mine if r[way]["won"]]
            safe = [r["minute"] for r in mine if r[way]["safe"]]
            out[sh][way] = {"win": min(win) if win else None, "safe": min(safe) if safe else None}
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--shapers", default=",".join(SHAPERS))
    ap.add_argument("--minutes", default=",".join(map(str, MINUTES)))
    ap.add_argument("--no-refresh", action="store_true", help="fire stacks keep their own 3 s")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    if a.no_refresh:
        KNOBS["parasite_fire_refresh"] = False
    rows = judge(a.shapers.split(","), [int(x) for x in a.minutes.split(",")])
    print(table(rows))
    print()
    for sh, e in earliest(rows).items():
        print(sh, e)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1, default=str)
