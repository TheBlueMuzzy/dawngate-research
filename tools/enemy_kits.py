"""
Sim 2.0 step (e1): enemy shapers that fight back with their REAL kits.

Before this step the gank target and the duel enemy were one stat block
("Average shaper": roster-average Health/Armor/MR, no kit). Now a gank or a
duel can be run against a named enemy that uses its own abilities: damage
(physical or magic), crowd control on our jungler (stun, root, slow,
silence) and its dash to get away. The old enemy stays the default:
sim.best_gank(setup, level) and late_game.duel(setup, check, dt) without an
enemy name give exactly the old numbers.

The enemy set (notes/sim2/STEP_E1.md): one shaper per slot of the game's own
bot plan (dgsim.log "Tuning.BotPlan"), each the most frequent enemy of that
slot in Muzzy's 3 matches (notes/sim2/damage_mix.md):
  carry/ranged                  Vex        (3 of 3 matches)
  mage or magical assassin      Amarynth   (1; the only mage he met)
  tank or melee support         Desecrator (2)
  ranged support                Zeri       (1; the only ranged support)
  bruiser or physical assassin  Freia      (3)

Kit numbers: data/shapers_*.json + the game's own scripts (numbers copied
here from .scratch/dg_scripts/data.json, quoted next to each one). Script
distances are metres; sim units = metres x 34.

Behaviour rule when ganked (each slice, in this order; knobs enemy_*):
  0. stunned, or busy casting / swinging -> nothing this slice
  1. ESCAPE: dash ready and (our jungler within enemy_dash_gap_units, or
     own Health at or below enemy_dash_below_hp) -> dash toward its tower
  2. SHIELD: a self-shield ready and Health at or below enemy_shield_below_hp
  3. CC: a crowd-control ability ready and our jungler in its range -> cast
  4. DAMAGE: a damage ability ready and in range -> cast
  5. FIGHT BACK: our jungler within enemy_fight_back_gap_units (caught) and
     within its attack range -> basic attack (it stops running to swing)
  otherwise it keeps running to its tower (as the old target did).
In a duel there is no running and no escape: every ability is used on
cooldown (a dash that deals damage is used for its damage) and basics on
every swing.

Entry points:
  gank_result(setup, enemy_name, level, hold=None, start_health=None) -> dict (for step e2)
  run_kit_gank / best_gank_vs (called by sim.run_gank / sim.best_gank)
  run_kit_duel (called by late_game.run_duel)
  python tools/enemy_kits.py --table   (the gank table, hold off vs on)
"""
import argparse
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

import basko as bk                      # noqa: E402
import desecrator as ds                 # noqa: E402
import freia as fr                      # noqa: E402
import gamedata                         # noqa: E402
import sim                              # noqa: E402
from knobs import KNOBS, enemy_damage_split   # noqa: E402

U = 34.0                                # units per metre (kits.md)

# slot of the bot plan -> (enemy, why)
ENEMY_SET = [
    ("carry/ranged", "Vex", "enemy in 3 of his 3 matches (Mikella 2, Nissa 1)"),
    ("mage or magical assassin", "Amarynth", "the only mage he met (match 3)"),
    ("tank or melee support", "Desecrator", "enemy in 2 matches (Renzo 1)"),
    ("support/ranged", "Zeri", "the only ranged support he met (match 1)"),
    ("bruiser or physical assassin", "Freia", "enemy in 3 of 3 matches (Cerulean 1)"),
]
ENEMY_NAMES = [n for _, n, _ in ENEMY_SET]
JUNGLERS = ["basko", "desecrator", "freia", "petrus", "salous", "viridian"]


# ------------------------------------------------------------------ data
def _shaper(name):
    return next(s for s in gamedata.shapers() if s["name"] == name)


def _line(bs, *keys):
    for k in keys:
        if k in bs:
            v = bs[k]
            return (v["base"], v["per_level"] or 0.0) if isinstance(v, dict) else (v, 0.0)
    raise KeyError(keys)


def base_stats(name):
    """Both file formats -> one dict of (base, per level) lines and numbers."""
    bs = _shaper(name)["base_stats"]
    if "base_attack_time_seconds" in bs:
        interval = bs["base_attack_time_seconds"]
        growth = gamedata._num(bs.get("attack_speed_growth_pct_per_level"))
    else:
        interval = bs["Attack interval (s)"]["base"]
        growth = gamedata._num(bs["Attacks per second"]["per_level"])
    ratio = bs.get("basic_attack_power_ratio")
    if ratio is None:
        ratio = bs["Basic attack Power ratio"]["base"]
    return {
        "hp": _line(bs, "health", "Health"),
        "armor": _line(bs, "armor", "Armor"),
        "mr": _line(bs, "magic_resistance", "Magic Resistance"),
        "ad": _line(bs, "basic_attack_damage", "Basic attack damage"),
        "ratio": float(ratio),
        "interval": float(interval), "as_growth_pct": float(growth),
        "range": float(_line(bs, "attack_range", "Attack range")[0]),
        "move": float(_line(bs, "movement_speed", "Movement Speed")[0]),
    }


def _abil(name, slot):
    return next(a for a in _shaper(name)["abilities"] if a.get("slot") == slot)


def _ranks_new(name, slot, key):
    """Vex / Zeri format: abilities[].ranks[key]."""
    return _abil(name, slot)["ranks"][key]


def _ranks_old(name, slot, i=0):
    """Amarynth format: abilities[].rank_values[i].values."""
    return _abil(name, slot)["rank_values"][i]["values"]


def _pct(s):
    return float(str(s).strip().rstrip("%")) / 100.0


# Vex (internal name Creature). Scripts: ability_Creature_*.
VEX = {
    "Q_DMG": _ranks_new("Vex", "Q", "physical_damage"),          # 60..200 baseDamage
    "Q_RATIO": _pct(_ranks_new("Vex", "Q", "power_ratio")[0]),   # 0.5 powerRatio
    "Q_RANGE": _ranks_new("Vex", "Q", "range")[0],               # 950 (length 27.95 m)
    "Q_CD": _ranks_new("Vex", "Q", "cooldown_s"),                # 12..8
    "Q_SHRED": 0.15, "Q_SHRED_S": 5.0,                           # modifier_Creature_Q_Shred -0.15, 5 s
    "W_PCT": [p / 100.0 for p in _ranks_new("Vex", "W", "max_health_pct")],   # 3..5% max Health
    "W_PCT_PER_POWER": 0.0002,                                   # powerRatio 0.0002 (+0.02% per Power)
    "W_ACTIVE_S": 8.0,
    "W_CD": _ranks_new("Vex", "W", "cooldown_s"),                # 20..16
    "E_DMG": _ranks_new("Vex", "E", "physical_damage"),          # 50..190 damageBase
    "E_RATIO": _pct(_ranks_new("Vex", "E", "power_ratio")[0]),   # 0.3
    "E_RANGE": _ranks_new("Vex", "E", "range")[0],               # 900 (26.48 m)
    "E_RADIUS": 7.9 * U,                                         # radius 7.9 m = 269
    "E_SLOW": [p / 100.0 for p in _ranks_new("Vex", "E", "slow_pct")],   # 0.30..0.50
    "E_ZONE_S": 4.0,                                             # duration 4
    "E_LAND_S": 0.15 + 0.35 + 0.25,                              # windupTime + dropDelay + dropTime
    "E_CD": _ranks_new("Vex", "E", "cooldown_s"),                # 12..8
    "R_BONUS": _ranks_new("Vex", "R", "bonus_attack_damage"),    # 30/45/60 (baseDamage)
    "R_S": 8.0,
    "R_CD": _ranks_new("Vex", "R", "cooldown_s"),                # 100/90/80
}

# Amarynth (internal TidalQueen). The scripts call Tidal Prison "W" (W_Globe)
# and Waverider "E" (E_Charge); the shaper file (player-facing) calls them E
# and W. Slots here follow the shaper file.
AMA = {
    "Q_DMG": _ranks_old("Amarynth", "Q", 0),                     # 50..230 (damage)
    "Q_RATIO": 0.7,                                              # damageCoefficient 0.7
    "Q_RANGE": 18.39 * U,                                        # range 18.39 m = 625
    "Q_CD": _abil("Amarynth", "Q")["cooldown_seconds"],          # 10..6
    "NIBBLE": [12.5, 20, 27.5, 35, 42.5],                        # Q_Nibble tickDamage, every 0.5 s
    "NIBBLE_RATIO": 0.15,                                        # Q_Nibble damageCoefficient
    "W_DMG": _ranks_old("Amarynth", "W", 0),                     # 65..245 (E_Charge damage)
    "W_RATIO": 0.6,                                              # E_Charge damageCoefficient
    "W_DASH": 15.0 * U,                                          # chargeDistance 15 m = 510
    "W_DASH_SPEED": 35.0 * U,                                    # chargeSpeed 35 m/s
    "W_CD": _abil("Amarynth", "W")["cooldown_seconds"],          # 18..10
    "E_SLOW": [p / 100.0 for p in _ranks_old("Amarynth", "E", 0)],   # 0.35..0.55 (W_Slow speedAdjustment)
    "E_S": 2.5,                                                  # W_Globe_Slow duration 2.5
    "E_DMG": _ranks_old("Amarynth", "E", 1),                     # 65..265 (W_Globe_Slow damage)
    "E_RATIO": 0.75,                                             # W_Globe_Slow damageCoefficient
    "E_RANGE": _abil("Amarynth", "E")["range_units"][0],         # 950 (shaper file; its script is missing)
    "E_CD": _abil("Amarynth", "E")["cooldown_seconds"],          # 13..9 (shaper file)
    "R_DMG": _ranks_old("Amarynth", "R", 0),                     # 200/325/450
    "R_RATIO": 0.8,                                              # damageCoefficient 0.8
    "R_RANGE": 29.42 * U,                                        # length 29.42 m = 1000
    "R_KNOCKUP": 0.75,                                           # R_Wave_Knockup 0.75 (IsStun)
    "R_CD": _abil("Amarynth", "R")["cooldown_seconds"],          # 130/120/110
    "MOMENTUM_S": 1.0,                                           # cooldownPerAbility 1
}

# Zeri (internal Artist). Scripts: ability_Artist_*.
ZERI = {
    "Q_DMG": _ranks_new("Zeri", "Q", "magic_damage"),            # 65..245 aoeDamage
    "Q_RATIO": 0.55,                                             # aoeCoefficient
    "Q_RANGE": 29.42 * U,                                        # range 29.42 m = 1000
    "Q_SHRED": _ranks_new("Zeri", "Q", "mr_reduction"),          # 15..35 MR (Q_Shred)
    "Q_SHRED_RATIO": 0.125,                                      # shredCoefficient
    "Q_SLOW": [p / 100.0 for p in _ranks_new("Zeri", "Q", "slow_pct")],   # 0.25..0.45 decaying
    "Q_S": 3.0,
    "Q_CD": _ranks_new("Zeri", "Q", "cooldown_s"),               # 11..7
    "W_POWER": _ranks_new("Zeri", "W", "passive_power"),         # +8..24 Power (powerPerLevel)
    "E_DMG": _ranks_new("Zeri", "E", "magic_damage"),            # 55..235
    "E_RATIO": 0.6,
    "E_RANGE": 17.65 * U,                                        # range 17.65 m = 600
    "E_SILENCE": 1.0, "E_SILENCE_PER_POWER": 0.0025,             # E_Greyscale baseDuration / durationCoefficient
    "E_CD": _ranks_new("Zeri", "E", "cooldown_s"),               # 10
    "R_HP": _ranks_new("Zeri", "R", "bonus_health"),             # 300/400/500 healthGranted
    "R_RATIO": 1.15,                                             # healthCoefficient
    "R_S": 5.0,
    "R_CD": _ranks_new("Zeri", "R", "cooldown_s"),               # 115/100/85
}

# Freia (internal Survivor): the jungler module's numbers (freia.py) + scripts.
FRE = {
    "RAGE_PER_HIT": 10,                                          # ragePerHit 10 (Q/W/E scripts)
    "W_DASH": fr.W_RANGE,                                        # 600 (17.65 m): dash onto an ally minion
    "W_DASH_SPEED": 75.0 * U,                                    # W_Dash speed 75 m/s
    "SPRINT": 0.60, "SPRINT_S": 3.0,                             # W_Sprint moveSpeedAmount 0.6, 3 s
    "E_SLOW": fr.E_SLOW, "E_SLOW_S": fr.E_SLOW_S, "E_STUN": fr.E_STUN,   # 0.4 3 s, 1 s
    "R_FEAR": fr.R_FEAR_S,                                       # 1.5 (R_Fear)
}


def cd_at(cd, rank):
    """Cooldown at `rank` (a one-number list = the same at every rank)."""
    if isinstance(cd, (list, tuple)):
        return cd[min(max(rank, 1), len(cd)) - 1]
    return cd


# ------------------------------------------------------------------ fight context
class Fight:
    """What an enemy can do to our jungler in one fight. Holds the CC on
    him (stun, root, slows), shreds on his Armor / MR, zones on the ground
    (1-D: positions along the chase line) and delayed hits."""

    def __init__(self, eng, tgt, mode):
        self.eng, self.tgt, self.mode = eng, tgt, mode   # mode "gank" or "duel"
        self.stun_until = -1.0
        self.root_until = -1.0
        self.slows = []           # [pct, start, until, decays]
        self.zones = []           # dict(x, r, until, slow, tick, next_tick, src)
        self.later = []           # [time, fn]
        self.armor_shred = (0.0, -1.0)    # share, until
        self.mr_shred = (0.0, -1.0)       # points, until
        self.run = 0.0            # how far the target has run (gank)
        self.cc_log = []          # (t, kind, seconds)
        self.dmg_mult = 1.0       # step (h) duel calibration: every hit on him x this (1.0 = the kit as it is)

    @property
    def t(self):
        return self.eng.t

    def gap(self):
        g = self.eng.gap
        return 0.0 if g is None else g

    def x_jungler(self):
        """The jungler's place on the chase line (target starts at 0)."""
        return self.run - self.gap()

    def jungler_stats(self):
        st = self.eng.stats()
        t = self.t
        a_share, a_until = self.armor_shred
        m_pts, m_until = self.mr_shred
        if a_until > t or m_until > t:
            s2 = bk.Stats()
            for k in bk.Stats.__slots__:
                setattr(s2, k, getattr(st, k))
            if a_until > t:
                s2.armor = st.armor * (1 - a_share)
            if m_until > t:
                s2.mr = st.mr - m_pts
            return s2
        return st

    # damage to the jungler
    def magic(self, raw):
        if raw > 0:
            if self.dmg_mult != 1.0:
                raw *= self.dmg_mult
            self.eng.take_magic(raw, self.jungler_stats())

    def phys(self, raw, src=None):
        """Physical ability damage (not a basic: no on-basic item effects).
        The same "all damage" cuts as Engine.take_magic / take_hit: Power
        Lock on the enemy (-10% of all it deals) and Avatar (Hope, -10%).
        src: who deals it (default the target; the lane partner's view
        passes itself)."""
        if raw <= 0:
            return
        if self.dmg_mult != 1.0:
            raw *= self.dmg_mult
        src = self.tgt if src is None else src
        st = self.jungler_stats()
        dmg = raw * 100.0 / (100.0 + max(0.0, st.armor))
        if src.stacks("power_lock", self.t):
            dmg *= 0.9
        if self.eng.avatar_until > self.t:
            dmg *= 0.9
        self.eng.take_damage(dmg, st)

    def basic(self, enemy):
        """A basic attack: the engine's own enemy-hit path (Armor, Toughness,
        basic-damage cuts, Lockdown stacks)."""
        if self.dmg_mult != 1.0:          # step (h): the basic's damage x dmg_mult (put back after)
            a, p = enemy.attack, enemy.power
            enemy.attack, enemy.power = a * self.dmg_mult, p * self.dmg_mult
            try:
                self.eng.take_hit(enemy, self.jungler_stats())
            finally:
                enemy.attack, enemy.power = a, p
            return
        self.eng.take_hit(enemy, self.jungler_stats())

    # crowd control on the jungler
    def stun(self, seconds, kind="stun"):
        """Stun / knock-up / fear: no casts, no basics, no moving."""
        until = self.t + seconds
        self.stun_until = max(self.stun_until, until)
        self.eng.cast_lock = max(self.eng.cast_lock, until)
        self.cc_log.append((self.t, kind, seconds))

    def root(self, seconds):
        """No walking, dashing or leaping (Engine.can_move); he still casts
        his other abilities and basic-attacks if the target is in reach."""
        self.root_until = max(self.root_until, self.t + seconds)
        self.eng.rooted_until = max(self.eng.rooted_until, self.root_until)
        self.cc_log.append((self.t, "root", seconds))

    def silence(self, seconds):
        """No abilities (basics still go): every ability waits until it ends."""
        until = self.t + seconds
        for k in self.eng.ready:
            self.eng.ready[k] = max(self.eng.ready[k], until)
        self.cc_log.append((self.t, "silence", seconds))

    def slow(self, pct, seconds, decays=False):
        self.slows.append([pct, self.t, self.t + seconds, decays])
        self.cc_log.append((self.t, "slow", seconds))

    def impaired(self):
        """Movement impaired (stun, slow, root): Vex's Q shreds then."""
        t = self.t
        return self.stun_until > t or self.root_until > t or any(s[2] > t for s in self.slows) or \
            any(z["slow"] and self._in_zone(z) for z in self.zones if z["until"] > t)

    def _in_zone(self, z):
        return abs(self.x_jungler() - z["x"]) <= z["r"]

    def move_mult(self):
        """Share of his speed he keeps now (0 = can't move)."""
        t = self.t
        if self.stun_until > t or self.root_until > t:
            return 0.0
        m = 1.0
        for pct, s0, s1, decays in self.slows:
            if s1 > t:
                p = pct * (1 - (t - s0) / (s1 - s0)) if decays else pct
                m *= 1 - p
        for z in self.zones:
            if z["slow"] and z["until"] > t and self._in_zone(z):
                m *= 1 - z["slow"]
        return m

    def zone(self, r, seconds, slow=0.0, tick=None, src=""):
        """A ground zone centred on the jungler now (aimed at him)."""
        self.zones.append({"x": self.x_jungler(), "r": r, "until": self.t + seconds, "slow": slow,
                           "tick": tick, "next_tick": self.t, "src": src})
        if slow:
            self.cc_log.append((self.t, "slow zone", seconds))

    def at(self, delay, fn):
        self.later.append([self.t + delay, fn])

    def update(self):
        """Delayed hits and zone ticks that are due now."""
        t = self.t
        due = [x for x in self.later if x[0] <= t + 1e-9]
        self.later = [x for x in self.later if x[0] > t + 1e-9]
        for _, fn in due:
            fn()
        for z in self.zones:
            if z["tick"] and z["until"] > t and t >= z["next_tick"] - 1e-9:
                if self._in_zone(z):
                    z["tick"]()
                z["next_tick"] += 1.0
        self.zones = [z for z in self.zones if z["until"] > t]


class PartnerView:
    """The Fight as the lane partner sees it (step e1b): the same CC,
    zones and delayed hits on our jungler, but its own distance to him
    (gap) and to the gank target (ally_gap); its physical hits are its
    own (Power Lock on it). Everything else is the Fight's."""

    def __init__(self, fight, unit, gap_fn, ally_gap_fn):
        object.__setattr__(self, "_f", fight)
        object.__setattr__(self, "_unit", unit)
        object.__setattr__(self, "_gap", gap_fn)
        object.__setattr__(self, "_ally_gap", ally_gap_fn)

    def __getattr__(self, k):
        return getattr(self._f, k)

    def __setattr__(self, k, v):
        setattr(self._f, k, v)

    def gap(self):
        return self._gap()

    def ally_gap(self):
        return self._ally_gap()

    def ally_to_jungler(self):
        """The gank target's distance to him (the Fight's own gap)."""
        return self._f.gap()

    def phys(self, raw, src=None):
        self._f.phys(raw, src=self._unit)


def behaviour(preset):
    """The values of a behaviour preset (data/enemy_behaviour.json) as a
    flat dict, or None for step e1's rule (preset None or "e1")."""
    if preset in (None, "e1"):
        return None
    path = os.path.join(gamedata.ROOT, "data", "enemy_behaviour.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    p = data["presets"][preset]
    out = {k: (v["value"] if isinstance(v, dict) and "value" in v else v) for k, v in p.items() if k != "what"}
    out["name"] = preset
    return out


# ------------------------------------------------------------------ the enemies
class KitEnemy(sim.Enemy):
    """One enemy shaper with its kit, at one level. `items` = flat stats
    from items (Health, Power, Armor, MagicResist); None = the gank's
    target_item_* knobs (0 by default: base stats only, as before)."""
    NAME = ""
    HAS_DASH = False
    DASH_SLOT = None   # the ability slot of its dash (held-bait waits for it)
    CC = ()            # ability slots used as crowd control, in priority order
    DAMAGE = ()        # ability slots used for damage
    DUEL_DAMAGE = ()   # extra slots used for damage in a duel (a dash)
    ORDER = ("QEWQQ", "QEW")   # ability order when knob enemy_kit_orders has no entry (e1b kits)

    def __init__(self, level, items=None):
        lvl = level + KNOBS["enemy_level_offset"]
        b = base_stats(self.NAME)
        if items is None:
            items = {"Health": KNOBS["target_item_health"], "Armor": KNOBS["target_item_armor"],
                     "MagicResist": KNOBS["target_item_mr"], "Power": 0.0}
        self.lvl = lvl
        self.ability_power = items.get("Power", 0.0)
        hp = b["hp"][0] + b["hp"][1] * (lvl - 1) + items.get("Health", 0.0)
        ar = b["armor"][0] + b["armor"][1] * (lvl - 1) + items.get("Armor", 0.0)
        mr = b["mr"][0] + b["mr"][1] * (lvl - 1) + items.get("MagicResist", 0.0)
        ad = b["ad"][0] + b["ad"][1] * (lvl - 1)
        interval = b["interval"] / (1 + b["as_growth_pct"] / 100.0 * (lvl - 1))
        order, max_order = KNOBS["enemy_kit_orders"].get(self.NAME) or self.ORDER
        self.ranks = bk.ranks_at(order, lvl, max_order)
        super().__init__(self.NAME, hp, ar, mr, attack=ad, interval=interval, is_shaper=True)
        self.bonus_armor, self.bonus_mr = items.get("Armor", 0.0), items.get("MagicResist", 0.0)
        self.after_ranks()
        self.power = b["ratio"] * self.ability_power     # basic attack's Power part (Engine.take_hit adds it)
        # The jungler's engine swings any enemy with aggro and attack > 0 on
        # its own clock, and resets next_swing on its first hit if aggro is
        # off. The kit swings itself (range, windup), so: attack stays 0 for
        # the engine, aggro on; swing() puts the basic's damage in for the hit.
        self.basic_ad = ad
        self.attack = 0.0
        self.aggro = True
        self.base_max_hp = self.max_hp
        self.move = b["move"]
        self.attack_range = b["range"]
        self.ready = {"Q": 0.0, "W": 0.0, "E": 0.0, "R": 0.0}
        self.lock_until = -1.0           # casting or swinging: not running
        self.dash_used_at = None
        self.dash_until, self.dash_speed = -1.0, 0.0
        self.dash_start = -1.0           # e1b review: a dash with a wind-up moves from here (Faris E, Dibs R)
        self.sprint_pct, self.sprint_until = 0.0, -1.0
        self.casts = []                  # (t, slot)
        self.dealt = 0.0                 # bookkeeping: damage it dealt to our jungler
        self.beh = None                  # e1b: a behaviour preset (None = step e1's rule)
        self.rng = None                  # e1b: random draws for skillshots (presets only)

    def after_ranks(self):
        """Kit changes that depend on ranks (Zeri's W Power)."""

    # helpers
    def rank(self, slot):
        return self.ranks[slot]

    def has(self, slot, t):
        return self.ranks[slot] > 0 and t >= self.ready[slot]

    def power_now(self, t):
        """Power for its abilities now: -10 while Subdue, Power Down or
        Power Lock is on it (the same cut Engine.take_hit makes on a basic)."""
        cut = 10 if self.stacks("power_down", t) or self.stacks("subdue", t) or self.stacks("power_lock", t) else 0
        return max(0.0, self.ability_power - cut)

    def cast(self, slot, cd, t):
        self.ready[slot] = t + cd
        self.lock_until = t + KNOBS["enemy_cast_time_s"]
        self.casts.append((round(t, 3), slot))

    def range_of(self, slot):
        return 0.0

    def dash_ready(self, t):
        return False

    def hp_frac(self):
        return self.hp / self.base_max_hp

    def can_act(self, t):
        """Stunned (or knocked up) = nothing. Rooted still casts and swings
        (only running and dashing stop: see rooted)."""
        return self.alive and self.hp > 0 and self.stunned_until <= t and t >= self.lock_until

    def rooted(self, t):
        """Our jungler's root (Salous E, Desecrator E): no running, no dash."""
        return self.rooted_until > t

    def run_speed(self, t):
        """Running speed now (the chase moves it), before the jungler's slows."""
        if self.dash_until > t and t >= self.dash_start:
            return self.dash_speed
        sp = self.move
        if self.sprint_until > t:
            pct = self.sprint_pct
            if getattr(self, "sprint_len", None):    # e1b: a sprint that fades to 0 (Nissa W)
                pct *= (self.sprint_until - t) / self.sprint_len
            sp *= 1 + pct
        return sp

    def landed(self, f):
        """Skillshots land (knob enemy_skillshots_land) - targeted ones always do.
        With a behaviour preset: each lands with the preset's accuracy."""
        if self.beh is not None:
            return self.rng.random() < self.beh["accuracy"]
        return KNOBS["enemy_skillshots_land"]

    # ---- step e1b: the behaviour presets (data/enemy_behaviour.json)
    def cornered(self, f):
        """It can't get away: he is faster now and catches it before its
        tower, and it has no escape ready (or it is rooted)."""
        t = f.t
        if self.rooted(t):
            return True
        if self.dash_ready(t):
            return False
        vt = self.run_speed(t) * (1 - (self.slow_pct if self.slow_until > t else 0.0))
        vj = f.eng.stats().move * f.move_mult()
        left = max(0.0, f.flee - f.run)
        if vt <= 1e-9:
            return True
        if vj <= vt:
            return False
        return max(0.0, f.gap() - 150.0) / (vj - vt) < left / vt

    def fight_pays(self, f):
        """The trade so far, read off the Health bars: it would kill him
        (with its partner) before he kills it, with room to spare."""
        el = f.t - f.t0
        if el < self.beh["read_after_s"]:
            return False
        rate_in = f.eng.dmg_dealt / el                    # his damage on it
        rate_out = max(0.0, f.hp0 - f.eng.hp) / el        # all damage on him
        t_me = self.hp / max(rate_in, 1.0)
        t_him = max(0.0, f.eng.hp) / max(rate_out, 1.0)
        return t_him * self.beh["pays_margin"] < t_me

    def wants_fight(self, f):
        rule = self.beh["fight"]
        g = f.gap()
        if rule == "always":
            return g <= self.attack_range
        if rule == "cornered":
            return self.cornered(f)
        if rule == "pays":
            return self.cornered(f) or self.fight_pays(f)
        return g <= KNOBS["enemy_fight_back_gap_units"]      # "gap": e1's rule

    def wants_dash(self, f):
        rule = self.beh["dash"]
        g = f.gap()
        low = self.hp_frac() <= self.beh["dash_below_hp"]
        if rule == "early":
            return low or g <= self.beh["dash_gap_units"]
        if rule == "late":
            return low
        if rule == "hold":       # wait for his gap-closer, don't die holding it
            return low or (f.closer_used and g <= self.beh["dash_gap_units"])
        return low or g <= self.beh["dash_gap_units"]         # "gap"

    def act_preset(self, f):
        """The gank rule under a preset: escape, shield, then CC (always),
        damage (only when it fights, or preset damage_while_running) and
        basics (only when it fights)."""
        t = f.t
        if not self.can_act(t) or getattr(self, "gone", False):
            return None
        g = f.gap()
        if self.dash_ready(t) and not self.rooted(t) and self.wants_dash(f):
            self.dash(f)
            return "dash"
        if self.hp_frac() <= self.beh["shield_below_hp"] and self.shield(f):
            return "shield"
        fight = self.wants_fight(f)
        slots = list(self.CC) + (list(self.DAMAGE) if fight or self.beh["damage_while_running"] else [])
        for s in slots:
            if self.has(s, t) and g <= self.range_of(s) and self.use(s, f):
                return s
        if fight and g <= self.attack_range and t >= self.next_swing:
            self.fight_back(f)
            self.swing(f)
            return "basic"
        return None

    def act_partner(self, f, mode, ally):
        """The lane partner (f = its PartnerView). help: CC, damage and
        basics on our jungler; peel: its shield / heal on the target when it
        is low, CC and basics, no damage spells; leave: nothing."""
        t = f.t
        if mode == "leave" or not self.can_act(t) or getattr(self, "gone", False):
            return None
        peel_hp = self.beh["peel_below_hp"] if self.beh is not None else 0.6
        if hasattr(self, "help_ally") and 0 < ally.hp <= peel_hp * ally.base_max_hp:     # not on a dead ally
            s = self.help_ally(f, ally)
            if s:
                return s
        g = f.gap()
        slots = list(self.CC) + (list(self.DAMAGE) if mode == "help" else [])
        for s in slots:
            if self.has(s, t) and g <= self.range_of(s) and self.use(s, f):
                return s
        if g <= self.attack_range and t >= self.next_swing:
            if mode == "help":
                self.fight_back(f)
            self.swing(f)
            return "basic"
        return None

    # the rule
    def act(self, f):
        if self.beh is not None:
            return self.act_preset(f)
        t = f.t
        if not self.can_act(t):
            return None
        g = f.gap()
        if f.mode == "gank":
            if self.dash_ready(t) and not self.rooted(t) and (g <= KNOBS["enemy_dash_gap_units"]
                                       or self.hp_frac() <= KNOBS["enemy_dash_below_hp"]):
                self.dash(f)
                return "dash"
            if self.hp_frac() <= KNOBS["enemy_shield_below_hp"] and self.shield(f):
                return "shield"
        elif self.hp_frac() <= KNOBS["enemy_shield_below_hp"] and self.shield(f):
            return "shield"
        slots = list(self.CC) + list(self.DAMAGE) + (list(self.DUEL_DAMAGE) if f.mode == "duel" else [])
        for s in slots:
            if self.has(s, t) and g <= self.range_of(s) and self.use(s, f):
                return s
        caught = f.mode == "duel" or g <= KNOBS["enemy_fight_back_gap_units"]
        if caught and g <= self.attack_range and t >= self.next_swing:
            self.fight_back(f)
            self.swing(f)
            return "basic"
        return None

    def use(self, slot, f):
        """Cast `slot` on the jungler. Returns True if cast."""
        return False

    def dash(self, f):
        pass

    def shield(self, f):
        return False

    def fight_back(self, f):
        """Self-buffs used when it starts trading (Vex W/R)."""

    def basic_bonus(self, f):
        """Extra damage riding on a basic (Vex W, Desecrator passive)."""

    def basic_damage(self, t):
        """The basic attack's flat damage now (Vex's R adds to it)."""
        return self.basic_ad

    def swing(self, f):
        t = f.t
        before = f.eng.hp
        self.attack = self.basic_damage(t)
        f.basic(self)
        self.attack = 0.0
        self.bad_dreams(f)
        self.basic_bonus(f)
        self.dealt += max(0.0, before - f.eng.hp)
        slow = 1 / 0.7 if self.stacks("subdue", t) else 1.0
        if self.stacks("lockdown", t):
            slow = 1 / 0.6
        aslow = self.stacks("atk_slow", t)
        if aslow:
            slow *= 1 / (1 - aslow)
        self.next_swing = t + self.interval * slow
        self.lock_until = t + KNOBS["enemy_attack_windup_s"]

    def deal(self, f, raw, kind):
        before = f.eng.hp
        if kind == "magic":
            f.magic(raw)
        else:
            f.phys(raw)
        if raw > 0:
            self.bad_dreams(f)
        self.dealt += max(0.0, before - f.eng.hp)

    def bad_dreams(self, f):
        """e1b: Dibs Q's Bad Dreams on him - the first time another enemy
        shaper damages him (an ability or a basic: "the first time another
        allied Shaper damages an enemy", Dibs Q text) it adds magic damage."""
        bd = getattr(f, "bad_dreams", None)
        if bd is not None and bd[2] is not self and bd[1] > f.t:
            f.bad_dreams = None
            f.magic(bd[0])


class Vex(KitEnemy):
    """Ranged carry, physical. No dash, one slow (E). W makes basics deal
    3-5% of the jungler's max Health as magic (every 3rd basic; all basics
    for 8 s when cast). R: +30/45/60 basic damage for 8 s."""
    NAME = "Vex"
    CC = ("E",)
    DAMAGE = ("Q",)

    def __init__(self, level, items=None):
        super().__init__(level, items)
        self.basics_done = 0
        self.w_until = -1.0
        self.r_until = -1.0

    def range_of(self, slot):
        return {"Q": VEX["Q_RANGE"], "E": VEX["E_RANGE"]}.get(slot, 0.0)

    def use(self, slot, f):
        t, r, P = f.t, self.rank(slot), self.power_now(f.t)
        if slot == "Q":
            self.cast("Q", cd_at(VEX["Q_CD"], r), t)
            if self.landed(f):
                if f.impaired():
                    f.armor_shred = (VEX["Q_SHRED"], t + VEX["Q_SHRED_S"])
                self.deal(f, VEX["Q_DMG"][r - 1] + VEX["Q_RATIO"] * P, "phys")
            return True
        if slot == "E":
            self.cast("E", cd_at(VEX["E_CD"], r), t)
            if self.landed(f):
                def land():
                    f.zone(VEX["E_RADIUS"], VEX["E_ZONE_S"], slow=VEX["E_SLOW"][r - 1], src="Vex E")
                    self.deal(f, VEX["E_DMG"][r - 1] + VEX["E_RATIO"] * P, "phys")
                f.at(VEX["E_LAND_S"], land)
            return True
        return False

    def fight_back(self, f):
        t = f.t
        if self.has("W", t):
            self.ready["W"] = t + cd_at(VEX["W_CD"], self.rank("W"))
            self.w_until = t + VEX["W_ACTIVE_S"]
            self.casts.append((round(t, 3), "W"))
        if self.has("R", t):
            self.ready["R"] = t + cd_at(VEX["R_CD"], self.rank("R"))
            self.r_until = t + VEX["R_S"]
            self.casts.append((round(t, 3), "R"))

    def basic_damage(self, t):
        return self.basic_ad + (VEX["R_BONUS"][self.rank("R") - 1] if self.r_until > t else 0.0)

    def basic_bonus(self, f):
        t = f.t
        self.basics_done += 1
        r = self.rank("W")
        if r <= 0:
            return
        active = self.w_until > t
        passive_on = t >= self.ready["W"]          # the passive is off while W is on cooldown
        if active or (passive_on and self.basics_done % 3 == 0):
            mx = f.eng.stats().max_hp
            self.deal(f, (VEX["W_PCT"][r - 1] + VEX["W_PCT_PER_POWER"] * self.power_now(t)) * mx, "magic")


class Amarynth(KitEnemy):
    """Burst mage, magic. Tidal Prison (E): slow 35-55% for 2.5 s, then a
    burst; Q's barracudas bite every 0.5 s while he is in the prison.
    Waverider (W): a 510-unit dash (escape; in a duel it is damage).
    Riptide (R): damage + 0.75 s knock-up. Momentum: an ability's damage
    takes 1 s off her other cooldowns."""
    NAME = "Amarynth"
    HAS_DASH = True
    DASH_SLOT = "W"
    CC = ("E", "R")
    DAMAGE = ("Q",)
    DUEL_DAMAGE = ("W",)

    def __init__(self, level, items=None):
        super().__init__(level, items)
        self.prison_until = -1.0

    def range_of(self, slot):
        return {"Q": AMA["Q_RANGE"], "E": AMA["E_RANGE"], "R": AMA["R_RANGE"], "W": 150.0}.get(slot, 0.0)

    def momentum(self, slot):
        for s in self.ready:
            if s != slot:
                self.ready[s] -= AMA["MOMENTUM_S"]

    def dash_ready(self, t):
        return self.has("W", t)

    def dash(self, f):
        t, r = f.t, self.rank("W")
        self.ready["W"] = t + cd_at(AMA["W_CD"], r)
        self.dash_speed = AMA["W_DASH_SPEED"]
        self.dash_until = t + AMA["W_DASH"] / AMA["W_DASH_SPEED"]
        self.lock_until = self.dash_until
        self.dash_used_at = t
        self.casts.append((round(t, 3), "W dash"))

    def use(self, slot, f):
        t, r, P = f.t, self.rank(slot), self.power_now(f.t)
        if slot == "E":
            self.cast("E", cd_at(AMA["E_CD"], r), t)
            if self.landed(f):
                self.prison_until = t + AMA["E_S"]
                f.slow(AMA["E_SLOW"][r - 1], AMA["E_S"])

                def burst():
                    self.deal(f, AMA["E_DMG"][r - 1] + AMA["E_RATIO"] * P, "magic")
                    self.momentum("E")
                f.at(AMA["E_S"], burst)
            return True
        if slot == "Q":
            self.cast("Q", cd_at(AMA["Q_CD"], r), t)
            self.deal(f, AMA["Q_DMG"][r - 1] + AMA["Q_RATIO"] * P, "magic")
            self.momentum("Q")
            # barracudas: a bite every 0.5 s for what is left of the prison
            k = 1
            while t + 0.5 * k <= self.prison_until + 1e-9:
                f.at(0.5 * k, lambda: self.deal(f, AMA["NIBBLE"][r - 1] + AMA["NIBBLE_RATIO"] * P, "magic"))
                k += 1
            return True
        if slot == "R":
            self.cast("R", cd_at(AMA["R_CD"], r), t)
            if self.landed(f):
                self.deal(f, AMA["R_DMG"][r - 1] + AMA["R_RATIO"] * P, "magic")
                f.stun(AMA["R_KNOCKUP"], "knock-up")
                self.momentum("R")
            return True
        if slot == "W":                         # duel: ride through him for the damage
            self.cast("W", cd_at(AMA["W_CD"], r), t)
            self.deal(f, AMA["W_DMG"][r - 1] + AMA["W_RATIO"] * P, "magic")
            self.momentum("W")
            return True
        return False


class Desecrator(KitEnemy):
    """Tank, magic abilities. No dash. Q: knock-up 0.75 s from 985 (the big
    number inside 374). E: lands 1 s later, root 1 s, then a 30% slow zone
    for 3 s. W: 15-35% slow (move and attack speed) for 2 s within 450.
    Passive: a basic adds 12 + 3 x level + 50% Power magic and silences
    0.75 s (once per 5 s). R: a cloud on him, 3/5/7% of his max Health a
    second for 8 s, up to 3 clouds in 14 s."""
    NAME = "Desecrator"
    CC = ("Q", "E", "W")
    DAMAGE = ("R",)

    def __init__(self, level, items=None):
        super().__init__(level, items)
        self.passive_ready = 0.0
        self.r_casts_left, self.r_window_until, self.r_next = 0, -1.0, 0.0

    def range_of(self, slot):
        return {"Q": ds.Q_RANGE, "E": ds.E_RANGE, "W": ds.W_RADIUS, "R": ds.R_RANGE}.get(slot, 0.0)

    def has(self, slot, t):
        if slot == "R" and self.r_casts_left > 0 and t < self.r_window_until:
            return t >= self.r_next
        return super().has(slot, t)

    def use(self, slot, f):
        t, r, P = f.t, self.rank(slot), self.power_now(f.t)
        if slot == "Q":
            self.cast("Q", cd_at(ds.Q_CD, r), t)
            if self.landed(f):
                big = f.gap() <= ds.Q_BIG_REACH
                self.deal(f, ds.q_damage(r, P, big=big), "magic")
                f.stun(ds.Q_KNOCKUP, "knock-up")
            return True
        if slot == "E":
            self.cast("E", cd_at(ds.E_CD, r), t)
            if self.landed(f):
                def land():
                    self.deal(f, ds.E_DMG[r - 1] + ds.E_RATIO * P, "magic")
                    f.root(ds.E_ROOT)
                    f.zone(6.0 * U, ds.E_ROOT + ds.E_ZONE_S, slow=ds.E_ZONE_SLOW, src="Desecrator E")
                f.at(1.0, land)
            return True
        if slot == "W":
            self.cast("W", cd_at(ds.W_CD, r), t)
            f.slow(ds.W_SLOW[r - 1], ds.W_SLOW_S)
            return True
        if slot == "R":
            if not (self.r_casts_left > 0 and t < self.r_window_until):
                self.r_casts_left, self.r_window_until = ds.R_CASTS, t + ds.R_WINDOW
                self.ready["R"] = t + cd_at(ds.R_CD, r)     # cooldown counted from the first cast (UNSURE)
            self.r_casts_left -= 1
            self.r_next = t + 1.05 + ds.R_CLOUD_S          # next cloud as this one ends
            self.lock_until = t + KNOBS["enemy_cast_time_s"]
            self.casts.append((round(t, 3), "R"))

            def tick():
                mx = f.eng.stats().max_hp
                self.deal(f, (ds.R_PCT[r - 1] + ds.R_PCT_PER_POWER * P) * mx, "magic")
            # the cloud lands ~1.05 s after the cast, radius 7 m = 238 (kits.md section 3)
            f.at(1.05, lambda: f.zone(7.0 * U, ds.R_CLOUD_S, tick=tick, src="Desecrator R"))
            return True
        return False

    def basic_bonus(self, f):
        t = f.t
        if t >= self.passive_ready:
            self.passive_ready = t + ds.P_TARGET_CD
            self.deal(f, ds.passive_damage(self.lvl, self.power_now(t), shaper=True), "magic")
            f.silence(ds.P_SILENCE)


class Zeri(KitEnemy):
    """Ranged support, magic. No dash. Q: damage + MR shred + a 25-45%
    slow fading over 3 s (1000 range). E: damage + 1 s silence (600).
    W passive: +8-24 Power. R: on herself, +300/400/500 bonus Health for
    5 s (used when low)."""
    NAME = "Zeri"
    CC = ("E", "Q")
    DAMAGE = ()

    def after_ranks(self):
        r = self.ranks["W"]
        if r > 0:
            self.ability_power += ZERI["W_POWER"][r - 1]

    def __init__(self, level, items=None):
        super().__init__(level, items)
        self.r_hp, self.r_until = 0.0, -1.0

    def range_of(self, slot):
        return {"Q": ZERI["Q_RANGE"], "E": ZERI["E_RANGE"]}.get(slot, 0.0)

    def use(self, slot, f):
        t, r, P = f.t, self.rank(slot), self.power_now(f.t)
        if slot == "Q":
            self.cast("Q", cd_at(ZERI["Q_CD"], r), t)
            if self.landed(f):
                f.mr_shred = (ZERI["Q_SHRED"][r - 1] + ZERI["Q_SHRED_RATIO"] * P, t + ZERI["Q_S"])
                self.deal(f, ZERI["Q_DMG"][r - 1] + ZERI["Q_RATIO"] * P, "magic")
                f.slow(ZERI["Q_SLOW"][r - 1], ZERI["Q_S"], decays=True)
            return True
        if slot == "E":
            self.cast("E", cd_at(ZERI["E_CD"], r), t)
            self.deal(f, ZERI["E_DMG"][r - 1] + ZERI["E_RATIO"] * P, "magic")
            f.silence(ZERI["E_SILENCE"] + ZERI["E_SILENCE_PER_POWER"] * P)
            return True
        return False

    def shield(self, f):
        t = f.t
        if not self.has("R", t):
            return False
        r = self.rank("R")
        self.ready["R"] = t + cd_at(ZERI["R_CD"], r)
        self.lock_until = t + KNOBS["enemy_cast_time_s"]
        self.casts.append((round(t, 3), "R"))
        bonus = ZERI["R_HP"][r - 1] + ZERI["R_RATIO"] * self.power_now(t)
        self.hp += bonus
        self.max_hp += bonus
        self.r_hp, self.r_until = bonus, t + ZERI["R_S"]

        def expire():
            self.max_hp -= self.r_hp
            self.hp = min(self.hp, self.max_hp)
            self.r_hp = 0.0
        f.at(ZERI["R_S"], expire)
        return True


class Freia(KitEnemy):
    """Physical assassin / bruiser, melee. W: dash 600 onto an ally minion
    toward her tower (escape), recast for +60% speed 3 s (50 Rage). E
    (melee): 40% slow 3 s, recast at once for a 1 s stun (50 Rage). Q:
    bleed 65-260 over 3 s, recast for the extra hit (50 Rage). R (340
    around her): 1.5 s fear. Rage starts at knob freia_enemy_rage_start;
    +10 per ability hit, +5 per basic."""
    NAME = "Freia"
    HAS_DASH = True
    DASH_SLOT = "W"
    CC = ("E", "R")
    DAMAGE = ("Q",)
    DUEL_DAMAGE = ("W",)

    def __init__(self, level, items=None):
        super().__init__(level, items)
        self.rage = float(KNOBS["freia_enemy_rage_start"])

    def range_of(self, slot):
        # Q and E: melee, range 5 m = 170 (ability_Survivor_Q_Bleed / _E_SlowStun)
        return {"Q": 5.0 * U, "E": fr.E_RANGE, "R": fr.R_RADIUS, "W": fr.W_RANGE}.get(slot, 0.0)

    def gain(self, n):
        self.rage = min(fr.RAGE_MAX, self.rage + n)

    def recast(self):
        if self.rage >= fr.RECAST_COST:
            self.rage -= fr.RECAST_COST
            return True
        return False

    def dash_ready(self, t):
        return self.has("W", t)

    def dash(self, f):
        t, r = f.t, self.rank("W")
        self.ready["W"] = t + fr.cd_value(fr.W_CD, r)
        self.dash_speed = FRE["W_DASH_SPEED"]
        self.dash_until = t + FRE["W_DASH"] / FRE["W_DASH_SPEED"]
        self.lock_until = self.dash_until
        self.dash_used_at = t
        self.casts.append((round(t, 3), "W dash"))
        if self.recast():                       # sprint away
            self.sprint_pct, self.sprint_until = FRE["SPRINT"], self.dash_until + FRE["SPRINT_S"]

    def use(self, slot, f):
        t, r, P = f.t, self.rank(slot), self.power_now(f.t)
        if slot == "Q":
            self.cast("Q", fr.cd_value(fr.Q_CD, r), t)
            total = fr.bleed_total(r, P)
            for k in range(1, int(fr.Q_BLEED_S) + 1):
                f.at(float(k), lambda: self.deal(f, total / fr.Q_BLEED_S, "phys"))
            self.gain(FRE["RAGE_PER_HIT"])
            if self.recast():
                self.deal(f, fr.Q_EXTRA[r - 1] + fr.Q_EXTRA_RATIO * P, "phys")
            return True
        if slot == "E":
            self.cast("E", fr.cd_value(fr.E_CD, r), t)
            self.deal(f, fr.E_DMG[r - 1] + fr.E_RATIO * P, "phys")
            f.slow(FRE["E_SLOW"], FRE["E_SLOW_S"])
            self.gain(FRE["RAGE_PER_HIT"])
            if self.recast():
                f.stun(FRE["E_STUN"], "stun")
            return True
        if slot == "R":
            self.cast("R", fr.cd_value(fr.R_CD, r), t)
            f.stun(FRE["R_FEAR"], "fear")
            return True
        if slot == "W":                          # duel: leap onto him for the damage
            self.cast("W", fr.cd_value(fr.W_CD, r), t)
            self.deal(f, fr.W_DMG[r - 1] + fr.W_RATIO * P, "phys")
            self.gain(FRE["RAGE_PER_HIT"])
            return True
        return False

    def basic_bonus(self, f):
        self.gain(fr.RAGE_PER_ATTACK)


KITS = {"Vex": Vex, "Amarynth": Amarynth, "Desecrator": Desecrator, "Zeri": Zeri, "Freia": Freia}


def all_kits():
    """The e1 kits + the e1b kits (tools/enemy_kits_more.py, loaded on first use)."""
    if "Nissa" not in KITS:
        import enemy_kits_more
        KITS.update(enemy_kits_more.KITS_MORE)
    return KITS


def make_enemy(name, level, items=None):
    return all_kits()[name](level, items)


# ------------------------------------------------------------------ the gank
def hold_slot(setup):
    """The jungler's catch ability held to bait the enemy's dash (knob)."""
    return KNOBS["gank_hold_slots"].get(setup.get("shaper", "basko"))


def death_cost():
    """What dying takes off a gank's value (`net`): all a gank can earn
    (damage share 1.0 + knob gank_kill_bonus), then knob gank_death_penalty
    more. So a death always scores below any gank he survives from the same
    start Health (that one loses less than all his Health)."""
    return 1.0 + KNOBS["gank_kill_bonus"] + KNOBS["gank_death_penalty"]


def run_kit_gank(setup, level, enemy_name, r_policy=None, approach=None, hold=None, start_health=None,
                 preset=None, partner=None, seed=0, seen=None, partner_mode=None, extras=False):
    """One lane gank against a named enemy with its kit. Same steps as
    sim.run_gank (approach model): walk in, chase to its tower, escape from
    its lane partner. New: the target fights back by the rule above, its CC
    stops / slows our jungler, its dash moves it away, and he can die.
    hold (None = knob gank_hold_bait): hold the catch ability until the
    enemy has used its dash (or knob gank_hold_max_s has passed).
    start_health: None = full Health; 0.4 = he starts the gank at 40%.

    Step e1b (all left out = step e1 exactly):
      preset   a behaviour preset (data/enemy_behaviour.json): "human",
               "passive", "aggressive"; None or "e1" = step e1's rule.
      partner  the lane partner's name (a kit); None = the roster-average
               partner as before.
      seed     the random draws of a preset run (ward, partner mode,
               skillshots): the same seed gives the same gank.
      seen     force the ward branch (True / False); None = draw it. A
               seen gank is called off (e1b review): outcome "called
               off", net = knob gank_seen_value, called_off True, walk_s
               = the walk in (presets only; the e1 rule has no wards).
      partner_mode  force "help" / "peel" / "leave"; None = draw it.

    Step e2a: extras=True adds "dash_cd_left" (seconds of the target's
    dash cooldown left when the gank ends; None if it never dashed) for
    gank value v3 (enemy_pools). Off by default: the dict stays as before."""
    if hold is None:
        hold = KNOBS["gank_hold_bait"]
    beh = behaviour(preset)
    rng = random.Random(seed) if beh is not None else None
    ap = approach or sim.gank_approach(setup, level)
    eng = sim.make_engine(setup, level=level)
    eng.flasks_pending = []
    tgt = make_enemy(enemy_name, level)
    tgt.immortal = True            # we watch its Health ourselves (kill = Health <= 0)
    eng.enemies = [tgt]
    start = eng.t
    reaction = KNOBS["gank_reaction_s"]
    dt = KNOBS["dt"]
    quiet = ap["walk_s"] + KNOBS["gank_brush_wait_s"]
    eng.in_combat = False
    eng.out_of_combat_since = start - quiet
    eng.last_taken = start - quiet
    eng.grass_share = 0.0
    reveal = float(KNOBS["gank_reveal_gap_units"])
    # e1b: a warded lane sees him coming -> he calls the gank off (below)
    ward_seen = False
    if beh is not None:
        tgt.beh, tgt.rng = beh, rng
        w = beh["ward_chance"]
        if "Nissa" in (enemy_name, partner):     # her pet sits in a bush (passive)
            w = 1 - (1 - w) * (1 - beh["pet_vision_chance"])
        ward_seen = (rng.random() < w) if seen is None else bool(seen)
    eng.gap = reveal
    near = KNOBS["gank_enemies_near"]
    eng.enemy_shapers_near = near
    p_dmg, p_int = sim.partner_attack(level)
    phys_k, magic_k = enemy_damage_split()
    partner_e = sim.Enemy("Lane partner", 1e9, 0, 0, attack=p_dmg * phys_k, interval=p_int, is_shaper=True)
    partner_e.next_swing = start + reaction
    magic_dps = magic_k * p_dmg / p_int
    # e1b: a named lane partner with its own kit. pl["x"] = where it stands
    # on the chase line (the target starts at 0, he at -gap); it walks at its
    # own speed and can fall behind (e1b review A4)
    kp, mode, pv, pl = None, None, None, {"x": 0.0, "esc": None}
    if partner is not None:
        kp = make_enemy(partner, level)
        kp.beh, kp.rng = beh, rng
        if partner_mode is not None:
            mode = partner_mode
        elif beh is None:
            mode = "help"
        else:
            x, acc = rng.random(), 0.0
            mode = "leave"
            for m in ("help", "peel", "leave"):
                acc += beh["partner"][m]
                if x < acc:
                    mode = m
                    break
        kp.ally = tgt
        kp.next_swing = start + reaction
        for s in kp.ready:
            kp.ready[s] = start + reaction
        pl["x"] = -reveal + (float(beh["partner_start_units"]) if beh is not None else 450.0)
    tgt.next_swing = start + reaction
    for s in tgt.ready:
        tgt.ready[s] = start + reaction        # it reacts before it casts
    st = eng.stats()
    eng._last_max_hp = st.max_hp
    eng.tick(0.0, st)
    if start_health is not None:
        eng.hp = sim.start_hp(start_health, st.max_hp)
    hp0 = eng.hp
    if ward_seen:
        # e1b review: a lane that sees him coming backs off, so he calls the
        # gank off (the old sim.best_gank rule: worth knob gank_seen_value).
        # What it cost him is the walk in (walk_s, for step e2).
        r = called_off_result(enemy_name, tgt, ap, hp0, st.max_hp, preset, partner, mode, seed)
        if extras:
            r["dash_cd_left"] = None
        return r
    f = Fight(eng, tgt, "gank")
    flee = ap["flee_units"]
    if beh is not None or kp is not None:
        f.t0, f.hp0, f.flee, f.closer_used = start + reaction, hp0, flee, False
    if kp is not None:
        def p_gap():
            """The partner's distance to him (in the escape: its own number)."""
            if pl["esc"] is not None:
                return pl["esc"]
            return abs(pl["x"] - f.x_jungler())

        def p_ally_gap():
            """The partner's distance to the gank target."""
            if pl["esc"] is not None:
                return pl["esc"] + f.gap()
            return abs(pl["x"] - f.run)
        pv = PartnerView(f, kp, p_gap, p_ally_gap)
        want = kp.attack_range if kp.attack_range > 200 else 130.0
    end = start + KNOBS["gank_max_s"]
    contact = None
    outcome = "time"
    slot = hold_slot(setup) if hold else None
    # hold only if there is something to bait (the enemy has learned its
    # dash at this level) and something to hold (he has learned the slot)
    held = (slot is not None and tgt.HAS_DASH and tgt.ranks[tgt.DASH_SLOT] > 0
            and eng.ranks.get(slot, 0) > 0)
    hold_end = None
    while eng.t < end - 1e-9:
        t = eng.t
        if held and hold_end is None:
            if tgt.dash_used_at is not None or t - start >= KNOBS["gank_hold_max_s"]:
                hold_end = t
            else:
                eng.ready[slot] = max(eng.ready[slot], t + dt)
        pace = max(1.0, tgt.move)
        safe_at = min(end, t + max(0.0, flee - f.run) / pace + max(0.0, start + reaction - t))
        gap_before = eng.gap
        eng.step(dt, r_policy=r_policy, window_end=safe_at)
        t = eng.t
        if beh is not None and eng.gap < gap_before - 1.0:
            f.closer_used = True       # e1b: his dash / leap / pull closed the gap
        if contact is None and eng.gap <= bk.ATTACK_RANGE:
            contact = t - start
        if not eng.in_combat and (eng.last_dealt >= start or eng.last_taken >= start):
            eng.in_combat = True
        f.update()
        # the enemy acts (after its reaction time)
        if kp is not None:
            # Mina's hop (W, range 600) needs her partner within 600 of HER
            tgt.ally_near = mode != "leave" and not getattr(kp, "gone", False) and p_ally_gap() <= 600.0
        if t - start >= reaction and tgt.hp > 0:
            tgt.act(f)
        # e1b: the named lane partner walks in (help / peel) and acts
        if kp is not None and t - start >= reaction and mode != "leave":
            d = pl["x"] - f.x_jungler()
            if abs(d) > want:
                step = min(partner_speed(kp, t) * dt, abs(d) - want)
                pl["x"] -= step if d > 0 else -step
            kp.act_partner(pv, mode, tgt)
        st = eng.stats()
        # the target runs: not while stunned, rooted, casting or swinging; a
        # dash ignores slows
        if t - start >= reaction and tgt.stunned_until <= t and not tgt.rooted(t) and tgt.hp > 0:
            if tgt.dash_until > t and t >= tgt.dash_start:
                speed = tgt.dash_speed
            elif t >= tgt.lock_until:
                chained = eng.w_until >= t and tgt in eng.w_links
                speed = tgt.run_speed(t) * (1 - (bk.W_SLOW if chained else 0.0))
                if tgt.slow_until > t:
                    speed *= 1 - tgt.slow_pct
            else:
                speed = 0.0
            eng.gap += speed * dt
            f.run += speed * dt
        # he runs after it when he is not casting / stunned / rooted
        if eng.gap > bk.ATTACK_RANGE and t >= eng.cast_lock:
            eng.gap = max(bk.ATTACK_RANGE, eng.gap - st.move * f.move_mult() * dt)
        if eng.gap > bk.W_BREAK and eng.w_links:
            eng.w_links = []
        if contact is None and eng.gap <= bk.ATTACK_RANGE:
            contact = t - start
        if kp is None and near >= 2 and t - start >= reaction:
            if t >= partner_e.next_swing:
                eng.take_hit(partner_e, f.jungler_stats())
                partner_e.next_swing = t + p_int
            eng.take_magic(magic_dps * dt * (near - 1), f.jungler_stats())
        if tgt.hp <= 0:
            outcome = "kill"
            break
        if eng.hp <= 0:
            outcome = "died"
            break
        if f.run >= flee or getattr(tgt, "gone", False):
            outcome = "safe"
            break
    chase_s = eng.t - start
    p_gap_end = pv.gap() if kp is not None else None
    base = tgt.base_max_hp
    dealt = min(1.0, eng.dmg_dealt / base)
    killed = outcome == "kill"
    hp_after_chase = eng.hp
    if outcome != "died" and kp is None:
        esc = sim.escape(eng, KNOBS["gank_escape_to_fog_units"] + KNOBS["gank_brush_depth_units"],
                         partner_e, p_int, magic_dps, near - 1)
    elif outcome != "died":
        # e1b review: the named partner chases him out with its whole kit
        # (the chase's cast logic, its ranges and cooldowns) at its own speed
        esc = kit_escape(eng, f, kp, pv, pl, mode, tgt, want,
                         KNOBS["gank_escape_to_fog_units"] + KNOBS["gank_brush_depth_units"])
    else:
        esc = {"escape_s": 0.0, "escaped": False}
    mx = eng.stats().max_hp
    lost = max(0.0, hp0 - eng.hp)
    lost_pct = lost / mx
    died = eng.hp <= 0
    enemy_escaped = outcome == "safe"
    if died:
        outcome = "died"          # also when he dies in the escape after it got away (or after a kill)
    value = dealt + KNOBS["gank_kill_bonus"] * (1.0 if killed else 0.0) - KNOBS["gank_hp_weight"] * lost_pct
    if died:
        value -= death_cost()
    out = {"enemy": enemy_name, "damage": eng.dmg_dealt, "target_hp": base, "pct": dealt,
            "lost": lost, "lost_pct": lost_pct,
            "chase_lost_pct": max(0.0, hp0 - hp_after_chase) / mx,
            "escape_lost_pct": max(0.0, hp_after_chase - eng.hp) / mx,
            "net": value, "killed": killed, "outcome": outcome, "died": died,
            "ttk": chase_s if killed else None,
            "hp_end": max(0.0, eng.hp) / mx,
            "enemy_escaped": enemy_escaped,
            "dash_used_at": None if tgt.dash_used_at is None else tgt.dash_used_at - start,
            "hold": bool(held), "hold_slot": slot if held else None,
            "hold_released_at": None if hold_end is None else hold_end - start,
            "enemy_dealt": tgt.dealt, "enemy_casts": [(round(c[0] - start, 2), c[1]) for c in tgt.casts],
            "cc_on_jungler": [(round(c[0] - start, 2), c[1], round(c[2], 2)) for c in f.cc_log],
            "contact_s": contact if contact is not None else chase_s,
            "chase_s": chase_s, "escape_s": esc["escape_s"], "escaped": esc["escaped"],
            "run_units": f.run}
    if beh is not None or kp is not None:
        out.update(preset=preset, partner=partner, partner_mode=mode, ward_seen=ward_seen, seed=seed,
                   partner_dealt=kp.dealt if kp is not None else None,
                   partner_casts=[(round(c[0] - start, 2), c[1]) for c in kp.casts] if kp is not None else [],
                   called_off=False, walk_s=ap["walk_s"],
                   partner_gap_end=p_gap_end)
    if extras:
        # e2a: the target's dash cooldown left as the gank ends (v3's burnt dash)
        slot = getattr(tgt, "DASH_SLOT", None)
        used = tgt.dash_used_at is not None and slot is not None and slot in tgt.ready
        out["dash_cd_left"] = max(0.0, tgt.ready[slot] - eng.t) if used else None
    return out


def kit_escape(eng, f, kp, pv, pl, mode, ally, want, distance):
    """sim.escape with a named lane partner (e1b review): he walks
    `distance` back into the brush (kit speed-ups first; the last
    gank_brush_depth_units are tall grass) while the partner chases at its
    own speed (partner_speed) and acts as in the chase (act_partner: CC,
    damage spells in "help", basics, peel), each within its range and off
    cooldown. Its CC on him applies (slows, stuns, roots, zones). Hits
    already on their way (delayed hits, damage over time) still land.
    He runs straight away from the partner: its distance grows by his step
    and shrinks by its own (it walks to its attack range, `want`)."""
    dt = KNOBS["dt"]
    brush = KNOBS["gank_brush_depth_units"]
    chasing = mode != "leave" and not getattr(kp, "gone", False)
    eng.enemies = []               # the target is dead or under its tower
    eng.enemy_shapers_near = 1 if chasing else 0
    eng.in_combat = True
    pl["esc"] = pv.gap()           # from here on: its distance to him (one number)
    st = eng.stats()
    eng._last_max_hp = st.max_hp
    eng.escape_boost(st)
    t0 = eng.t
    left = distance
    while left > 1e-9 and eng.t - t0 < KNOBS["gank_escape_max_s"] - 1e-9 and eng.hp > 0:
        t = eng.t
        eng.grass_share = 1.0 if left <= brush else 0.0
        quiet_since = max(eng.last_dealt, eng.last_taken)
        eng.in_combat = t - quiet_since < KNOBS["outrider_refresh_s"]
        eng.out_of_combat_since = quiet_since
        st = eng.stats()
        eng._last_max_hp = st.max_hp
        eng.tick(dt, st)
        f.update()
        moved = st.move * f.move_mult() * dt if t >= eng.cast_lock else 0.0
        left -= moved
        eng.gap = f.gap() + moved      # away from the target too (he leaves its zones)
        pl["esc"] += moved
        if chasing and not getattr(kp, "gone", False):
            if pl["esc"] > want:
                pl["esc"] = max(want, pl["esc"] - partner_speed(kp, t) * dt)
            kp.act_partner(pv, mode, ally)
        eng.t += dt
    return {"escape_s": eng.t - t0, "escaped": left <= 1e-9}


def partner_speed(kp, t):
    """The lane partner's own speed now (e1b review): 0 while it casts,
    swings, is stunned or rooted, or has left (Mina in her host); its
    sprint counts and any slow on it applies."""
    if t < kp.lock_until or kp.stunned_until > t or kp.rooted(t) or getattr(kp, "gone", False):
        return 0.0
    v = kp.run_speed(t)
    if kp.slow_until > t:
        v *= 1 - kp.slow_pct
    return v


def called_off_result(enemy_name, tgt, ap, hp0, max_hp, preset, partner, mode, seed):
    """A gank the lane saw coming (e1b review): he turns back before the
    fight. Value knob gank_seen_value (0: as sim.best_gank's p_seen
    branch), no damage either way. walk_s = the walk in it cost him (step
    e2 counts the time)."""
    return {"enemy": enemy_name, "damage": 0.0, "target_hp": tgt.base_max_hp, "pct": 0.0,
            "lost": 0.0, "lost_pct": 0.0, "chase_lost_pct": 0.0, "escape_lost_pct": 0.0,
            "net": KNOBS["gank_seen_value"], "killed": False, "outcome": "called off", "died": False,
            "ttk": None, "hp_end": hp0 / max_hp, "enemy_escaped": False,
            "dash_used_at": None, "hold": False, "hold_slot": None, "hold_released_at": None,
            "enemy_dealt": 0.0, "enemy_casts": [], "cc_on_jungler": [],
            "contact_s": 0.0, "chase_s": 0.0, "escape_s": 0.0, "escaped": True, "run_units": 0.0,
            "preset": preset, "partner": partner, "partner_mode": mode, "ward_seen": True, "seed": seed,
            "partner_dealt": 0.0 if partner is not None else None, "partner_casts": [],
            "called_off": True, "walk_s": ap["walk_s"], "partner_gap_end": None}


def gank_result(setup, enemy_name, level, hold=None, approach=None, start_health=None,
                preset=None, partner=None, seed=0, seen=None, partner_mode=None):
    """THE call for step (e2): one gank vs `enemy_name` at `level`, the
    better R timing kept at level 6+ (as sim.best_gank). Returns the
    run_kit_gank dict plus "policy". enemy_name None = the old average
    shaper (sim.run_gank over the roster speeds is NOT used here: one run
    at the roster's average speed).
    hold: None = knob gank_hold_bait (as sim.best_gank); True / False
    forces it.
    start_health: None = full Health; a share of his max (0.4 = 40%,
    capped at 1) = he starts the gank that low. `setup` is not changed.
    preset / partner / seed / seen / partner_mode: step e1b, see
    run_kit_gank (ignored for enemy_name None). For the expected value over
    many ganks and team comps use enemy_pools.gank_value."""
    ap = approach or sim.gank_approach(setup, level)
    policies = ("finisher", "opener") if level >= 6 else (None,)
    if enemy_name is None:
        v = sim.partner_move()
        start = 1.0 if start_health is None else min(1.0, start_health)
        runs = []
        for p in policies:
            r = sim.run_gank(setup, level, v, p, approach=ap, start_health=start_health)
            r["enemy_escaped"] = r["outcome"] == "safe"
            r["died"] = r["lost_pct"] >= start - 1e-12     # the old loop does not stop at 0 Health
            if r["died"]:
                r["net"] -= death_cost()
                r["outcome"] = "died"
            runs.append((p, r))
    else:
        runs = [(p, run_kit_gank(setup, level, enemy_name, p, approach=ap, hold=hold,
                                 start_health=start_health, preset=preset, partner=partner, seed=seed,
                                 seen=seen, partner_mode=partner_mode)) for p in policies]
    p, r = max(runs, key=lambda x: x[1]["net"])
    out = dict(r, policy=p)
    if enemy_name is None:
        out.update(enemy="Average shaper", hp_end=max(0.0, start - r["lost_pct"]),
                   ttk=r["chase_s"] if r["killed"] else None,
                   dash_used_at=None, hold=False, hold_slot=None, hold_released_at=None,
                   # the old target never hits back, casts or crowd-controls
                   enemy_dealt=0.0, enemy_casts=[], cc_on_jungler=[])
    return out


def best_gank_vs(setup, level, enemy_name, hold=None):
    """sim.best_gank against one named enemy: its own speed only (no roster
    weighting), same keys as sim.best_gank."""
    ap = sim.gank_approach(setup, level)
    policies = ("finisher", "opener") if level >= 6 else (None,)
    r = max((run_kit_gank(setup, level, enemy_name, p, approach=ap, hold=hold) for p in policies),
            key=lambda x: x["net"])
    keys = ("pct", "lost_pct", "chase_lost_pct", "escape_lost_pct", "net", "contact_s",
            "chase_s", "escape_s")
    out = {k: r[k] for k in keys}
    out.update(kill_share=1.0 if r["killed"] else 0.0, escaped_share=1.0 if r["escaped"] else 0.0,
               by_speed=[dict({k: r[k] for k in keys}, speed=make_enemy(enemy_name, level).move, share=1.0,
                              killed=r["killed"], outcome=r["outcome"])],
               enemy=enemy_name, run=r)
    p = ap["p_seen"]
    out["p_seen"] = p
    out["ev"] = (1 - p) * out["net"] + p * KNOBS["gank_seen_value"]
    out["ev_dealt"] = (1 - p) * out["pct"]
    out["approach_s"] = ap["walk_s"]
    out["exposed_s"] = ap["exposed_s"]
    out["cycle_s"] = (2 * ap["walk_s"] + KNOBS["gank_brush_wait_s"] + out["chase_s"]
                      + out["escape_s"] + KNOBS["gank_cycle_farm_s"])
    return out


# ------------------------------------------------------------------ the duel
def run_kit_duel(setup, check, r_policy=None, enemy_name="Vex"):
    """late_game.run_duel against a named enemy with its kit: its level is
    check["level"], its items the same vim-worth of average legendary
    stats as the old enemy (late_game.enemy_items). No dmg_mult / hp_mult
    calibration: the kit's own damage. It uses every ability on cooldown
    and swings on every attack; no running, no escape.
    Its margin is NOT on the old duel's scale: it stops when either one
    dies, so a loss = minus the enemy's Health left (the old duel fights on
    below 0: a loss = how far short he was). Never rank the two together.
    check dmg_mult / hp_mult (the old enemy's calibration) don't apply to a
    kit: anything but 1 raises instead of being silently ignored."""
    for k in ("dmg_mult", "hp_mult"):
        if check.get(k, 1.0) != 1.0:
            raise ValueError(f"{k}={check[k]}: the kit duel uses the kit's own damage and Health; "
                             "calibration multipliers are for the old average enemy only")
    import late_game as lg
    lv = check["level"]
    eng = sim.make_engine(dict(setup, kills0=check["creature_kills"]), level=lv, t=check["game_time_s"])
    eng.flasks_pending = []
    vim = check.get("enemy_vim", sum(lg.it.full_cost(n) for n in setup.get("items", [])))
    tgt = make_enemy(enemy_name, lv, lg.enemy_items(vim))
    eng.enemies = [tgt]
    eng.in_combat = False
    eng.out_of_combat_since = eng.t - 60
    eng.last_taken = eng.t - 60
    eng.grass_share = 0.0
    eng.enemy_shapers_near = 1
    eng.tick(0.0, eng.stats())
    eng.start_fight([tgt])
    start = eng.t
    tgt.next_swing = start
    f = Fight(eng, tgt, "duel")
    if check.get("kit_dmg_mult") is not None:      # step (h): the even-duel calibration (search2.matchup_duel)
        f.dmg_mult = float(check["kit_dmg_mult"])
    dt = KNOBS["dt"]
    while tgt.hp > 0 and eng.hp > 0 and eng.t < start + KNOBS["duel_max_s"]:
        eng.step(dt, r_policy=r_policy)
        f.update()
        if tgt.hp > 0:
            tgt.act(f)
    won = tgt.hp <= 0 and eng.hp > 0
    if tgt.hp <= 0:
        tgt.alive = False
    mx = eng.stats().max_hp
    margin = eng.hp / mx - (max(0.0, tgt.hp) / tgt.base_max_hp if tgt.hp > 0 else 0.0)
    return {"enemy": enemy_name, "margin": margin, "ttk": eng.t - start, "won": won,
            "max_hp": mx, "enemy_hp": tgt.base_max_hp, "hp_end": max(0.0, eng.hp) / mx,
            "enemy_left": max(0.0, tgt.hp) / tgt.base_max_hp,
            "dealt": eng.dmg_dealt, "taken": getattr(eng, "dmg_taken", 0.0), "enemy_dealt": tgt.dealt,
            "enemy_casts": len(tgt.casts), "cc_on_jungler": len(f.cc_log)}


# ------------------------------------------------------------------ table
def gank_table(levels=(3, 4, 6), junglers=None, enemies=None):
    import search2
    junglers = junglers or JUNGLERS
    enemies = enemies if enemies is not None else ENEMY_NAMES + [None]
    rows = []
    for sh in junglers:
        setup = search2.shaper_setup(sh)
        for lv in levels:
            ap = sim.gank_approach(setup, lv)
            for en in enemies:
                for hold in ((False, True) if en is not None else (False,)):
                    r = gank_result(setup, en, lv, hold=hold, approach=ap)
                    rows.append({"jungler": sh, "level": lv, "enemy": r["enemy"], "hold": hold,
                                 "hold_slot": r.get("hold_slot"), "killed": r["killed"],
                                 "ttk": r["ttk"], "hp_end": r["hp_end"], "pct": r["pct"],
                                 "outcome": r["outcome"], "died": r["died"],
                                 "enemy_escaped": r["enemy_escaped"], "dash_used_at": r["dash_used_at"],
                                 "net": r["net"], "policy": r["policy"],
                                 "cc_on_jungler": r.get("cc_on_jungler", [])})
    return rows


def _fmt(r):
    if r["died"]:
        k = "KILL+DIED" if r["killed"] else "DIED"
    else:
        k = "KILL" if r["killed"] else ("got away" if r["enemy_escaped"] else "time")
    ttk = f"{r['ttk']:.1f}s" if r["ttk"] is not None else "-"
    dash = f"{r['dash_used_at']:.1f}" if r["dash_used_at"] is not None else "-"
    return f"{k:8s} {ttk:>6s} hp {r['hp_end']*100:4.0f}% dmg {r['pct']*100:4.0f}% dash {dash:>4s}"


def print_table(rows):
    for sh in JUNGLERS:
        print(f"\n== {sh}")
        for r in rows:
            if r["jungler"] != sh:
                continue
            tag = (f" hold {r['hold_slot']}" if r["hold"] else "") if r["hold_slot"] or not r["hold"] else " hold -"
            print(f"  L{r['level']} {r['enemy']:15s}{tag:8s} {_fmt(r)}")


def hold_summary(rows):
    """Hold on vs off: per jungler x enemy x level, the change."""
    out = []
    off = {(r["jungler"], r["level"], r["enemy"]): r for r in rows if not r["hold"]}
    for r in rows:
        if not r["hold"]:
            continue
        o = off[(r["jungler"], r["level"], r["enemy"])]
        out.append({"jungler": r["jungler"], "level": r["level"], "enemy": r["enemy"], "slot": r["hold_slot"],
                    "kill_off": o["killed"], "kill_on": r["killed"],
                    "ttk_off": o["ttk"], "ttk_on": r["ttk"],
                    "hp_off": o["hp_end"], "hp_on": r["hp_end"],
                    "dmg_off": o["pct"], "dmg_on": r["pct"],
                    "dash_off": o["dash_used_at"], "dash_on": r["dash_used_at"]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--table", action="store_true", help="gank table, 6 junglers x levels 3/4/6 x 5 enemies + average")
    ap.add_argument("--json", help="also write the rows here")
    a = ap.parse_args(argv)
    if not a.table:
        ap.print_help()
        return
    rows = gank_table()
    print_table(rows)
    hs = hold_summary(rows)
    print("\n== hold the catch ability to bait the dash (only enemies with a dash change)")
    for h in hs:
        if h["kill_off"] != h["kill_on"] or abs(h["dmg_off"] - h["dmg_on"]) > 1e-9:
            print(f"  {h['jungler']:10s} L{h['level']} vs {h['enemy']:10s} hold {h['slot']}: "
                  f"kill {h['kill_off']}->{h['kill_on']}, dmg {h['dmg_off']*100:.0f}%->{h['dmg_on']*100:.0f}%, "
                  f"hp {h['hp_off']*100:.0f}%->{h['hp_on']*100:.0f}%")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"rows": rows, "hold": hs}, fh, indent=1)


if __name__ == "__main__":
    main()
