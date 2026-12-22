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
  * Hunter's +10% damage, kill heal and bonus vim count on it (settled: the
    fan server's IsCreep covers the Parasite; knob parasite_hunter).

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
        self._cc_immune = KNOBS["parasite_cc_immune"]

    # The game files make it immune to stuns, knockups and fear (data
    # "cc_immune"). With knob parasite_cc_immune on, a kit's push of its next
    # swing is ignored; its own reschedule after a swing always counts.
    @property
    def next_swing(self):
        return self._next_swing

    @next_swing.setter
    def next_swing(self, v):
        if (getattr(self, "_cc_immune", False) and getattr(self, "_next_swing", 0.0) > 0
                and not getattr(self, "_own_swing", False)):
            return                                # a stun / knockup / fear push: ignored
        self._own_swing = False
        self._next_swing = v

    def swing_at(self, eng, st):
        self._own_swing = True                    # the engine reschedules right after this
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
    if stage_for_fight(eng.t)[0] >= 2:
        return _solo_from_team(eng, walk_in, wait_s, hp_start, prep_s, to_place, max_s)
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


# ------------------------------------------------------------ stages 2 and 3 (step d2)
SC = DATA["stage_change"]
BREATH, ORBS, PATTERN = DATA["breath"], DATA["orbs"], DATA["pattern"]


def stage_for_fight(t_s):
    """(stage, when it can be hit) for a take that reaches the Parasite at
    t_s. The stage change starts 1.33 s before 15:00 / 25:00 and the new
    object is untargetable 1.33 s more, so a take arriving in that window
    waits for 15:01.3 / 25:01.3 and meets the new stage. A fight that has
    already started keeps its stage to the end (the change waits while it is
    in combat: RankUpTimer), so a take arriving before the window fights
    the old stage however long it lasts."""
    for st in DATA["stages"][1:]:
        a = st["from_s"] - SC["transform_s"]
        b = st["from_s"] + SC["new_object_untargetable_s"]
        if a <= t_s < b:
            return st["stage"], b
    return stage_at(t_s), t_s


def respawn(kill_t, stage):
    """After a kill at kill_t (stage `stage`): when it can be hit again, its
    stage and level. Back 300 s later (same object, full Health), then its
    spawn animation (untargetable 2 / 5 / 5 s). If a stage change fell due
    while it was dead it happens now: 1.33 s change + 1.33 s new object.
    Level by MATCH TIME (data "respawn"), not half."""
    alive = kill_t + DATA["respawn"]["respawn_s"]
    t = alive + SC["respawn_untargetable_s"][stage - 1]
    due = stage_at(alive)
    if due > stage:
        stage = due
        t += SC["transform_s"] + SC["new_object_untargetable_s"]
    return {"alive_t": alive, "targetable_t": t, "stage": stage, "level": level_at(t)}


def front_index(engs, alive):
    """Who stands nearest the Parasite (takes every basic and the fire)."""
    who = KNOBS["parasite_front"]
    idx = [i for i in alive]
    if who != "tankiest":
        named = [i for i in idx if engs[i].setup.get("shaper") == who]
        if named:
            return named[0]
    def tank(i):
        st = engs[i].stats()
        return engs[i].hp * (1 + max(0.0, st.armor) / 100.0)
    return max(idx, key=tank)


def zone_share(i, front, n):
    """Expected share of one Breath that member i stands in (data
    "targeting"): the Breath picks one of the n at random, the nearest twice
    as likely (math.random(1, n+1) falls back to its current target); the
    zone also covers parasite_zone_crowd - 1 others. Expected value, not one
    random roll."""
    if n <= 1:
        return 1.0
    q = (2.0 if i == front else 1.0) / (n + 1)
    c = min(KNOBS["parasite_zone_crowd"], n)
    return q + (1 - q) * (c - 1) / (n - 1)


def _end_fight(eng):
    """The tail of Engine.fight (and the kits' own fight() resets)."""
    eng.in_combat = False
    eng.out_of_combat_since = eng.t
    eng.combat_since = None
    eng.fight_camp_type = None
    if hasattr(eng, "camp_type"):
        eng.camp_type = None
    if hasattr(eng, "e_pending"):
        eng.e_pending = []
    if hasattr(eng, "r_clouds"):
        eng.r_clouds, eng.r_next_tick = [], 1e9
    if hasattr(eng, "w_emp_until"):
        eng.w_emp_until = min(eng.w_emp_until, eng.t)


def team_fight(engs, jungler=0, max_s=300.0):
    """One Parasite fight for 1-5 shapers (any stage). `engs` are standing at
    the Parasite (they are changed: pass copies). The first one to arrive
    waits for the rest; a take arriving in a stage change waits for the new
    stage (stage_for_fight).

    Each member's own engine fights it (his kit, items, heals); they step
    together, 0.05 s at a time. The Parasite acts on its own clock (data
    "pattern", "targeting"):
      * basics (and the fire) on the nearest member (knob parasite_front);
      * stage 2/3: after 4 basics a special: stage 2 Breath, stage 3 Orbs and
        Breath in turn (Orbs first);
      * Breath: 8 ticks of magic on whoever is in its 5 m zone (expected
        share, zone_share; knob parasite_breath_ticks);
      * Orbs: one at every member; each member takes parasite_zone_crowd
        orbs (his and his neighbours'), none with parasite_orb_dodge;
      * immune to stuns / knockups / fear (its own clock ignores them).
    Only the jungler (index `jungler`) has Vanquish and Hunter.
    Returns a dict (see the end)."""
    n0 = len(engs)
    t0 = max(e.t for e in engs)
    stage, t_start = stage_for_fight(t0)
    for e in engs:
        if e.t < t_start:
            e.wait(t_start - e.t)
    p = Parasite(t_start)
    basic = p.attack
    p.attack = 0.0                     # the members' engines never swing it; this loop does
    xp_total, p.xp = p.xp, 0.0         # XP is shared below, not all to the killer
    ba = DATA["basic_attack"]
    private = []
    for i, e in enumerate(engs):
        e.parasite_fire, e.parasite_fire_peak = [], 0
        e.parasite_phys = e.parasite_fire_dmg = 0.0
        e.parasite_zone = 0.0
        e.heal_cut_until = -1.0
        e.quiet_s = e.t - e.last_taken
        e.fight_camp_type = "parasite"
        if hasattr(e, "camp_type"):
            e.camp_type = "parasite"       # Freia / Desecrator: R allowed (knobs *_r_camp_types)
        e.start_fight([p])
        private.append({"dots": [], "burn_until": -1, "hunter_ok": KNOBS["parasite_hunter"] if i == jungler else False})
    alive = list(range(n0))
    hp0 = [e.hp for e in engs]
    vim0 = [e.vim for e in engs]
    dealt0 = [e.dmg_dealt for e in engs]
    lvl0 = [e.level for e in engs]

    def enter(i):
        p.dots, p.burn_until, p.hunter_ok = private[i]["dots"], private[i]["burn_until"], private[i]["hunter_ok"]

    def leave(i):
        private[i]["dots"], private[i]["burn_until"] = p.dots, p.burn_until

    j = engs[jungler]
    enter(jungler)
    j.vanquish([p], "parasite")
    leave(jungler)
    dt = KNOBS["dt"]
    t = t_start
    end = t_start + max_s
    p.aggro = True
    next_basic = t_start + KNOBS["creature_first_swing_s"]
    last_basic, agent_free, counter, alternate = -1e9, t_start, 0, False
    ready = {"breath": -1e9, "orbs": -1e9}
    events = []                        # (time, kind, raw, shares {i: share}) zone damage to come
    log = []
    front = front_index(engs, alive)

    def zone_hit(raw, shares):
        for i, sh in shares.items():
            if i in alive and sh > 0:
                e = engs[i]
                st = e.stats()
                before = e.dmg_taken
                e.take_magic(raw * sh, st)
                e.parasite_zone += e.dmg_taken - before

    while p.alive and alive and t < end - 1e-9:
        # ---- the Parasite, at t
        for ev in [ev for ev in events if ev[0] <= t + 1e-9]:
            events.remove(ev)
            zone_hit(ev[2], ev[3])
        if t >= agent_free - 1e-9:
            special_due = stage >= 2 and counter >= PATTERN["basics_per_special"] and \
                t >= last_basic + KNOBS["parasite_special_after_basic_s"] - 1e-9
            if special_due:
                kind = "breath" if stage == 2 or alternate else "orbs"
                if t >= ready[kind] - 1e-9:
                    alternate = (kind == "orbs")
                    counter = 0
                    n = len(alive)
                    if kind == "breath":
                        raw = BREATH["damage"][stage - 1] + BREATH["power_ratio"] * p.power
                        shares = {i: zone_share(i, front, n) for i in alive}
                        for k in range(min(BREATH["ticks"], KNOBS["parasite_breath_ticks"])):
                            events.append((t + BREATH["first_tick_s"] + k * BREATH["tick_s"], "breath", raw, shares))
                        agent_free = t + BREATH["agent_free_s"]
                    else:
                        raw = ORBS["damage"] + ORBS["power_ratio"] * p.power
                        hits = 0 if KNOBS["parasite_orb_dodge"] else min(KNOBS["parasite_zone_crowd"], n)
                        events.append((t + ORBS["land_s"], "orbs", raw, {i: hits for i in alive}))
                        agent_free = t + ORBS["agent_free_s"]
                    ready[kind] = t + (BREATH if kind == "breath" else ORBS)["cooldown_s"]
                    log.append((round(t, 2), kind))
            elif t >= next_basic - 1e-9 and (stage == 1 or counter < PATTERN["basics_per_special"]):
                e = engs[front]
                st = e.stats()
                p.attack = basic
                p.swing_at(e, st)          # the basic + the fire, on the nearest member
                p.attack = 0.0
                if stage >= 2:
                    counter += 1
                last_basic = t
                slow = 1 / 0.7 if p.stacks("subdue", t) else 1.0
                if p.stacks("lockdown", t):
                    slow = 1 / 0.6
                aslow = p.stacks("atk_slow", t)
                if aslow:
                    slow *= 1 / (1 - aslow)
                next_basic = t + ba["interval_s"] * slow
                log.append((round(t, 2), "basic", front))
        # ---- the members, t -> t + dt
        for i in list(alive):
            e = engs[i]
            if e.hp <= 0:
                continue
            enter(i)
            if i == jungler and KNOBS.get("vanquish_mid_fight", True) and KNOBS["vanquish"] and e.t >= e.vanq_ready:
                e.vanquish([p], "parasite")
            if p.alive:
                e.step(dt)
            else:
                e.t += dt
            leave(i)
        t += dt
        for i in list(alive):
            if engs[i].hp <= 0:
                alive.remove(i)
                log.append((round(t, 2), "dies", i))
                if i == front and alive:
                    front = front_index(engs, alive)
    for i in range(n0):
        engs[i].t = max(engs[i].t, t)
        _end_fight(engs[i])
    won = not p.alive
    killer = None
    members = []
    share = DATA["reward"]["xp_share_each"]
    for i, e in enumerate(engs):
        st = e.stats()
        got_vim = e.vim - vim0[i]
        if won and i in alive and got_vim > 0:
            killer = i
        members.append({
            "shaper": e.setup.get("shaper"), "level": lvl0[i], "items": list(e.setup.get("items", [])),
            "alive": i in alive, "hp_start": hp0[i], "hp_left": max(0.0, e.hp), "max_hp": st.max_hp,
            "hp_share": max(0.0, e.hp) / st.max_hp, "dealt": e.dmg_dealt - dealt0[i],
            "taken_phys": e.parasite_phys, "taken_fire": e.parasite_fire_dmg, "taken_zone": e.parasite_zone,
            "fire_peak": e.parasite_fire_peak, "front": False, "vim": 0.0, "xp": 0.0})
    if won:
        n_near = len(alive)
        xp_each = xp_total * share[min(n_near, len(share)) - 1]
        for i in range(len(engs)):
            e, m = engs[i], members[i]
            if i != killer:
                e.vim += p.vim                    # every teammate gets it, dead or alive (the killer got it in kill())
            m["vim"] = e.vim - vim0[i]
        for i in alive:                           # XP: only those alive and near
            e, m = engs[i], members[i]
            e.gain_xp(xp_each)
            m["xp"] = xp_each
            m["level_after"] = e.level
    front_names = sorted({x[2] for x in log if x[1] == "basic"})
    for i in front_names:
        members[i]["front"] = True
    buff = DATA["reward"]["buffs"].get(str(stage)) if won else None
    return {
        "won": won, "stage": stage, "parasite_level": p.level, "parasite_hp": p.max_hp,
        "parasite_hp_left_share": max(0.0, p.hp) / p.max_hp, "arrive_t": t0, "start_t": t_start,
        "fight_s": t - t_start, "n": n0, "deaths": n0 - len(alive), "members": members,
        "vim_each": p.vim if won else 0.0, "team_vim": p.vim * 5 if won else 0.0,
        "xp_total": xp_total if won else 0.0, "buff": buff,
        "strider": DATA["reward"]["empowered_minions"] if (won and stage == 3) else None,
        "safe": bool(won and len(alive) == n0 and
                     min(m["hp_share"] for m in members) >= KNOBS["parasite_safe_hp_share"]),
        "log": log, "killer": killer,
    }


def _solo_from_team(eng, walk_in, wait_s, hp_start, prep_s, to_place, max_s):
    """parasite_take for stage 2/3 (or a take arriving in a stage change):
    the team fight with one member, in parasite_take's dict."""
    lvl0, vim0 = eng.level, eng.vim
    r = team_fight([eng], jungler=0, max_s=max_s)
    m = r["members"][0]
    won = r["won"]
    out = {
        "won": won, "start_t": r["start_t"], "walk_in_s": walk_in, "fight_s": r["fight_s"],
        "hp_start": hp_start, "hp_left": m["hp_left"], "max_hp": m["max_hp"], "hp_share": m["hp_share"],
        "parasite_level": r["parasite_level"], "parasite_hp": r["parasite_hp"],
        "parasite_hp_left_share": r["parasite_hp_left_share"], "stage": r["stage"],
        "level_before": lvl0, "level_after": eng.level, "fire_peak": m["fire_peak"],
        "taken_phys": m["taken_phys"], "taken_fire": m["taken_fire"], "taken_zone": m["taken_zone"],
        "vanquish": None, "r_casts": None, "dealt": m["dealt"], "items": m["items"],
        "vim": eng.vim - vim0 if won else 0.0, "team_vim": r["team_vim"], "xp": m["xp"], "buff": r["buff"],
        "walk_out_s": 0.0, "wait_s": wait_s + (r["start_t"] - r["arrive_t"]), "prep_s": prep_s,
    }
    if won:
        t1 = eng.t
        eng.walk(WALK_M[to_place])
        out["walk_out_s"] = eng.t - t1
    out["take_s"] = prep_s + walk_in + out["wait_s"] + out["fight_s"] + out["walk_out_s"]
    out["vim_per_min"] = out["vim"] / out["take_s"] * 60.0 if won else 0.0
    out["safe"] = bool(won and out["hp_share"] >= KNOBS["parasite_safe_hp_share"])
    out["engine"] = eng
    return out


def buff_vim(stage):
    """A cheap vim reading of the team buff: its Power at the shop's price of
    Power (items.VIM_PER_POINT, 38 vim a point), per player, while it lasts.
    The regen (3% max Health per 5 s) has no shop price in that table: left
    out. Rented for 120 / 180 s, so it is NOT the same as owning items."""
    import items as itm
    b = DATA["reward"]["buffs"][str(stage)]
    return b["power"] * itm.VIM_PER_POINT["Power"]


def parasite_team_take(members, minute, max_s=300.0):
    """A take by a group at `minute` (any stage). members: list of
    (shaper, engine) or shaper names. A name = that shaper as the farm model
    has him at `minute`, after a back (full Health, all vim spent on
    build_list: the step (d) 'back' rule). The FIRST one is the jungler
    (Vanquish, Hunter). Everyone walks from the fountain; the fight starts
    when the last one arrives. Returns team_fight's dict + 'take_s'."""
    engs = []
    for m in members:
        if isinstance(m, str):
            eng, _, _ = farm_state(m, minute)
            engs.append(fresh_back(m, eng))
        else:
            engs.append(copy.deepcopy(m))
    prep = KNOBS["recall_channel_s"] + KNOBS["loop2_shop_s"]
    t_from = min(e.t for e in engs) - prep
    for e in engs:
        e.walk(WALK_M["fountain-mortal"])
        if stage_at(e.t) is None:
            e.wait(DATA["stages"][0]["from_s"] - e.t)
    out = team_fight(engs, jungler=0, max_s=max_s)
    out["take_s"] = max(e.t for e in engs) - t_from
    out["engines"] = engs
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
    # six item slots (a full build = six items): when the bag overflows, the
    # first-back items go first (sold, oldest first; no sell refund counted),
    # then the newest buy waits (review sim2d2-review: Petrus/Freia held 7 at 32:00)
    first_back = set(search2.default_first_back(sh))
    while len(owned) > KNOBS["item_slots"]:
        old = [n for n in owned if n in first_back]
        owned.remove(old[0] if old else owned[-1])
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


# ------------------------------------------------------------ the stage 2/3 judge (step d2)
LATE_MINUTES = {2: [15, 18, 20, 24], 3: [25, 28, 32]}
# The jungler first (Vanquish, Hunter). Freia: the fastest stage-1 solo taker
# (STEP_D) = the likely jungler; Petrus: the tankiest of the six, stands in
# front and takes the basics + fire; Desecrator: magic damage (stage 3 has
# Armor 140 vs MR 95) and a tank; Basko, Salous: the other two bruisers.
# Viridian left out (the weakest solo taker).
TEAMS = [["freia", "petrus"], ["freia", "petrus", "desecrator"],
         ["freia", "petrus", "desecrator", "basko"],
         ["freia", "petrus", "desecrator", "basko", "salous"]]
PLAYS = {"stand": {}, "dodge": {"parasite_breath_ticks": 2, "parasite_orb_dodge": True}}


def _with(knobs, fn, *a, **k):
    old = {x: KNOBS[x] for x in knobs}
    KNOBS.update(knobs)
    try:
        return fn(*a, **k)
    finally:
        KNOBS.update(old)


def judge_late(stage, shapers=SHAPERS, teams=TEAMS, minutes=None):
    """Stage 2 or 3: every shaper alone and each team, at each minute, after
    a back (full Health, all vim spent: step (d)'s 'back' rule), walking from
    the fountain; two ways to play the zones (PLAYS)."""
    minutes = minutes or LATE_MINUTES[stage]
    rows = []
    for m in minutes:
        for sh in shapers:
            eng, _, _ = farm_state(sh, m)
            for play, kn in PLAYS.items():
                r = _with(kn, parasite_take, engine=fresh_back(sh, eng), from_place="fountain-mortal",
                          prep_s=KNOBS["recall_channel_s"] + KNOBS["loop2_shop_s"])
                rows.append({"minute": m, "team": [sh], "play": play, "solo": strip(r)})
        for tm in teams:
            for play, kn in PLAYS.items():
                r = _with(kn, parasite_team_take, tm, m)
                r.pop("engines", None)
                rows.append({"minute": m, "team": tm, "play": play, "fight": r})
    return rows


def _cell_solo(x):
    if not x["won"]:
        return f"dies (P {x['parasite_hp_left_share']:.0%})"
    return ("SAFE" if x["safe"] else "win") + f" {x['hp_share']:.0%}"


def late_tables(rows):
    out = []
    mins = list(dict.fromkeys(r["minute"] for r in rows))
    for play in PLAYS:
        out.append(f"\n**Solo, {play}** (after a back; cell = result, Health left; 'dies (P x%)' = Parasite Health left)\n")
        out.append("| Shaper | " + " | ".join(f"{m}:00" for m in mins) + " |")
        out.append("|---|" + "---|" * len(mins))
        for sh in dict.fromkeys(r["team"][0] for r in rows if "solo" in r):
            cells = []
            for m in mins:
                x = [r for r in rows if "solo" in r and r["team"] == [sh] and r["minute"] == m and r["play"] == play][0]["solo"]
                cells.append(_cell_solo(x))
            out.append(f"| {sh} | " + " | ".join(cells) + " |")
        out.append(f"\n**Teams, {play}** (first = jungler; cell = result, fight s, Health left each)\n")
        out.append("| Team | " + " | ".join(f"{m}:00" for m in mins) + " |")
        out.append("|---|" + "---|" * len(mins))
        for tm in dict.fromkeys(tuple(r["team"]) for r in rows if "fight" in r):
            cells = []
            for m in mins:
                x = [r for r in rows if "fight" in r and tuple(r["team"]) == tm and r["minute"] == m and r["play"] == play][0]["fight"]
                hp = "/".join(f"{mm['hp_share']:.0%}" if mm["alive"] else "dead" for mm in x["members"])
                res = ("SAFE" if x["safe"] else "win") if x["won"] else f"LOSES (P {x['parasite_hp_left_share']:.0%})"
                cells.append(f"{res} {x['fight_s']:.0f}s s{x['stage']} L{x['parasite_level']} [{hp}]")
            out.append(f"| {'+'.join(tm)} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def smallest_safe(rows):
    """Per minute and play: the smallest group (solo or team) that takes it
    safely (wins, nobody dies, everyone at 25%+ Health)."""
    res = {}
    for r in rows:
        x = r.get("solo") or r.get("fight")
        if not x["safe"]:
            continue
        key = (r["minute"], r["play"])
        n = len(r["team"])
        if key not in res or n < res[key][0]:
            res[key] = (n, [r["team"]])
        elif n == res[key][0]:
            res[key][1].append(r["team"])
    return res


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--shapers", default=",".join(SHAPERS))
    ap.add_argument("--minutes", default=None)
    ap.add_argument("--stage", type=int, default=1, help="1 = step (d) solo judge; 2 or 3 = team takes (step d2)")
    ap.add_argument("--no-refresh", action="store_true", help="fire stacks keep their own 3 s")
    ap.add_argument("--no-cc-immune", action="store_true",
                    help="what-if: stage-1 stuns push its swings (the files say it is immune)")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    if a.no_refresh:
        KNOBS["parasite_fire_refresh"] = False
    if a.no_cc_immune:
        KNOBS["parasite_cc_immune"] = False
    if a.stage in (2, 3):
        mins = [int(x) for x in a.minutes.split(",")] if a.minutes else None
        rows = judge_late(a.stage, a.shapers.split(","), minutes=mins)
        print(late_tables(rows))
        print()
        for (m, play), (n, tms) in sorted(smallest_safe(rows).items()):
            print(f"{m}:00 {play}: smallest safe = {n}: " + "; ".join("+".join(t) for t in tms))
        if a.json:
            with open(a.json, "w", encoding="utf-8") as f:
                json.dump(rows, f, indent=1, default=str)
        sys.exit(0)
    rows = judge(a.shapers.split(","), [int(x) for x in (a.minutes or ",".join(map(str, MINUTES))).split(",")])
    print(table(rows))
    print()
    for sh, e in earliest(rows).items():
        print(sh, e)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1, default=str)
