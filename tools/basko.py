"""
Basko, The Enforcer: his numbers from data/shapers_A-K.json, and how his
stats add up at a given level with a loadout page and items.

Order of stat maths (the same for every stat):
  1. permanent flat  = base + growth x (level - 1) + loadout flat + item flat
  2. x (1 + loadout % / 100)                      <- "%" stones and sparks
  3. + temporary flat (jungle buffs, flasks, passives)
  4. x temporary multipliers (Power Buff +10%, Surge +10%, ...)
"""
import itertools

import gamedata
from knobs import KNOBS

B = gamedata.basko()
BS = B["base_stats"]
ABIL = {a["slot"]: a for a in B["abilities"]}


def _ranks(slot, i):
    return ABIL[slot]["rank_values"][i]["values"]


# Ability numbers by rank (index 0 = rank 1)
Q_BASE = _ranks("Q", 0)          # 45..125  (+40% Power)
Q_EMP = _ranks("Q", 1)           # 65..205  (+80% Power), applies on-hit
Q_RATIO, Q_EMP_RATIO = 0.40, 0.80
Q_CD = ABIL["Q"]["cooldown_seconds"]           # 3 s

W_TICK = _ranks("W", 0)          # magic damage per second per linked enemy
W_TICK_RATIO = 0.175
W_SHIELD = _ranks("W", 1)        # shield per second per linked enemy
W_SHIELD_RATIO = 0.20
W_SHIELD_CAP = _ranks("W", 2)    # max shield (+400% Power)
W_SHIELD_CAP_RATIO = 4.0
W_VS_CREATURE = 0.33             # shield is 33% as strong vs creatures
W_DURATION, W_SHIELD_LIFE = 4.0, 2.0
W_CD = ABIL["W"]["cooldown_seconds"]           # 14/13/12/11/10

E_DMG = _ranks("E", 0)           # each cast, area, +50% Power
E_RATIO = 0.50
E_CD = ABIL["E"]["cooldown_seconds"]           # 10

R_MIN = _ranks("R", 0)           # 150/225/300 (+60%) at full health
R_MAX = _ranks("R", 1)           # 300/450/600 (+120%) at <=25% health
R_MIN_RATIO, R_MAX_RATIO = 0.60, 1.20
R_CD = ABIL["R"]["cooldown_seconds"]

# Ranges in game units (34 units = 1 m), from the kit data:
#   Q rushes a target up to 300 away; W chains everything within 500 and
#   breaks past 650; E steps/leaps 250; R throws 1000 and pulls Basko in.
Q_RANGE = ABIL["Q"]["range_units"][0]        # 300
W_RANGE = ABIL["W"]["range_units"][0]        # 500
W_BREAK = 650
W_SLOW = 0.25
E_RANGE = ABIL["E"]["range_units"][0]        # 250
R_RANGE = ABIL["R"]["range_units"][0]        # 1000
ATTACK_RANGE = BS["attack_range"]            # 130
MOVE_SPEED = BS["movement_speed"]            # 390

UNDERDOG_PCT = 0.35
UNDERDOG_S = 5.0
UNDERDOG_CD = 30.0

AS_RATIO = BS["attack_speed_per_haste_point"]   # 0.6
CD_RATIO = BS["cdr_pct_per_haste_point"]        # 0.6
MASTERY_OVERLOAD = 0.005                         # 0.5% per point


def cd_value(cd, rank):
    if isinstance(cd, list):
        return cd[max(rank, 1) - 1]
    return cd


def base_line(name, level, bs=None):
    """A base stat at `level`. bs = another shaper's base_stats (Freia);
    None = Basko's (also Petrus's and Salous's: theirs are the same)."""
    line = (bs or BS)[name]
    return line["base"] + line["per_level"] * (level - 1)


# ------------------------------------------------------------- rank orders
def legal_orders():
    """Every way to spend levels 1-5 on Q/W/E that keeps each ability's
    rank at or below (level + 1) // 2. Returned as strings like 'WQEWW'."""
    out = []
    for seq in itertools.product("QWE", repeat=5):
        ranks = {"Q": 0, "W": 0, "E": 0}
        ok = True
        for lvl, a in enumerate(seq, start=1):
            ranks[a] += 1
            cap = (lvl + 1) // 2 if KNOBS["rank_cap_rule"] else 5
            if ranks[a] > cap:
                ok = False
                break
        if ok:
            out.append("".join(seq))
    return out


def ranks_at(order, level, max_order=None):
    """Ability ranks at `level`. `order` covers levels 1-5; after that the
    ultimate goes up at 6/11/16 and the basics follow `max_order` (e.g. "QWE"
    = max Q, then W, then E). Without it: the ability with most points at
    level 5 first, ties broken by which was taken first (a shortcut, untested)."""
    ranks = {"Q": 0, "W": 0, "E": 0, "R": 0}
    count5 = {a: order.count(a) for a in "QWE"}
    prio = list(max_order) if max_order else \
        sorted("QWE", key=lambda a: (-count5[a], order.index(a) if a in order else 9))
    for lvl in range(1, level + 1):
        if lvl <= 5:
            ranks[order[lvl - 1]] += 1
            continue
        if lvl in (6, 11, 16):
            ranks["R"] += 1
            continue
        if lvl in KNOBS["no_rank_levels"]:   # game files: a spell point instead
            continue
        for a in prio:
            cap = (lvl + 1) // 2 if KNOBS["rank_cap_rule"] else 5
            if ranks[a] < 5 and ranks[a] < cap:
                ranks[a] += 1
                break
    return ranks


# ------------------------------------------------------------- stat totals
class Stats:
    """Plain holder for Basko's current numbers."""
    __slots__ = ("level", "max_hp", "base_hp", "armor", "base_armor", "mr",
                 "base_mr", "power", "haste", "cdr", "mastery", "pen_flat",
                 "pen_pct", "lifedrain", "regen5", "move", "attack_dmg",
                 "attack_interval", "cdr_coef")

    def as_dict(self):
        return {k: getattr(self, k) for k in self.__slots__}


def permanent_flat(page, prof, key):
    return page.get(key, 0.0) + prof["flat"].get(key, 0.0)


def compute_stats(level, page, prof, temp, bs=None):
    """page: loadout totals; prof: item profile (items.py);
    temp: dict of temporary effects from the fight engine;
    bs: another shaper's base_stats (None = Basko's)."""
    bs = bs or BS
    s = Stats()
    s.level = level
    pct = lambda k: 1 + page.get(k, 0.0) / 100.0

    s.base_hp = base_line("health", level, bs)
    hp = (s.base_hp + permanent_flat(page, prof, "Health") + temp.get("hp_flat_perm", 0)) * pct("Health_pct")
    hp += temp.get("hp_flat", 0.0)

    s.base_armor = base_line("armor", level, bs)
    armor = (s.base_armor + permanent_flat(page, prof, "Armor") + temp.get("armor_perm", 0)) * pct("Armor_pct")
    armor += temp.get("armor_flat", 0.0)

    s.base_mr = base_line("magic_resistance", level, bs)
    mr = (s.base_mr + permanent_flat(page, prof, "MagicResist") + temp.get("mr_perm", 0)) * pct("MagicResist_pct")
    mr += temp.get("mr_flat", 0.0)

    power = (permanent_flat(page, prof, "Power") + temp.get("power_perm", 0)) * pct("Power_pct")
    power += temp.get("power_flat", 0.0)

    haste = permanent_flat(page, prof, "Haste") * pct("Haste_pct")
    haste += temp.get("haste_flat", 0.0)

    mastery = permanent_flat(page, prof, "Mastery") + temp.get("mastery_flat", 0.0)

    # passives that turn one stat into another (use totals so far)
    power += hp * temp.get("power_per_hp", 0.0)          # Juggernaut
    power += armor * temp.get("power_per_armor", 0.0)    # Hoplite stone

    # Underdog: +35% of the chosen stat, for 5 s
    ud = temp.get("underdog")
    if ud == "Power":
        power *= 1 + UNDERDOG_PCT
    elif ud == "Health":
        hp += (hp - s.base_hp) * UNDERDOG_PCT
    elif ud == "Armor":
        armor += (armor - s.base_armor) * UNDERDOG_PCT
    elif ud == "MagicResist":
        mr += (mr - s.base_mr) * UNDERDOG_PCT
    elif ud == "Haste":
        haste *= 1 + UNDERDOG_PCT

    power *= temp.get("power_mult", 1.0)
    haste *= temp.get("haste_mult", 1.0)
    mastery *= temp.get("mastery_mult", 1.0)

    s.max_hp, s.armor, s.mr, s.power, s.haste, s.mastery = hp, armor, mr, power, haste, mastery
    s.cdr = min(0.9, permanent_flat(page, prof, "CDR_pct") / 100.0)
    s.pen_flat = permanent_flat(page, prof, "Penetration") + temp.get("pen_flat", 0.0)
    s.pen_pct = 0.0
    ld = permanent_flat(page, prof, "Lifedrain_pct") + temp.get("lifedrain_flat", 0.0)
    if ud == "Lifedrain":
        ld *= 1 + UNDERDOG_PCT
    s.lifedrain = ld / 100.0
    s.regen5 = (base_line("health_regen_per_5s", level, bs)
                + permanent_flat(page, prof, "HealthRegen_per5")) + temp.get("regen_flat", 0.0)
    move_pct = permanent_flat(page, prof, "MoveSpeed_pct") + temp.get("move_pct", 0.0)
    s.move = soft_cap_move((bs["movement_speed"] + 0.5 * haste) * (1 + move_pct / 100.0))
    s.attack_dmg = base_line("basic_attack_damage", level, bs) + bs["basic_attack_power_ratio"] * power
    growth = bs["attack_speed_growth_pct_per_level"] / 100.0 * (level - 1)
    s.attack_interval = haste_attack_interval(bs["base_attack_time_seconds"], bs["attack_speed_per_haste_point"],
                                              haste, growth)
    s.cdr_coef = bs["cdr_pct_per_haste_point"]     # this shaper's % cooldown cut per Haste point
    return s


def haste_attack_interval(base_interval, as_coef, haste, growth=0.0):
    """THE place Haste turns into a basic-attack interval. Attack speed is
    +as_coef % per Haste point (data/shapers_*.json attack_speed_per_haste_point)
    and +growth from his level (attack_speed_growth_pct_per_level x (level - 1)).
    knobs attack_speed_sum True (the engine, g review: 0x008D8770 adds them):
      interval = base / (1 + as_coef x Haste / 100 + growth);
    False (step b-g): base / (1 + growth) / (1 + as_coef x Haste / 100).
    Never faster than the game files' basicAttackCooldownMinimum (knobs
    fastest_attack_s, 0.4 s). knobs haste_cap_attacks: also cut at most
    haste_cut_cap off the interval."""
    if KNOBS.get("attack_speed_sum"):
        iv = base_interval / (1.0 + growth + as_coef * haste / 100.0)
        base_interval = base_interval / (1 + growth)    # the level's interval, for the cap below
    else:
        base_interval = base_interval / (1 + growth)    # the old order of operations, kept byte for byte
        iv = base_interval * 100.0 / (100.0 + as_coef * haste)
    if KNOBS.get("haste_cap_attacks") and KNOBS.get("haste_cut_cap") is not None:
        iv = max(iv, base_interval * (1.0 - KNOBS["haste_cut_cap"]))
    return max(KNOBS["fastest_attack_s"], iv)


def haste_cooldown(base_cd, stats):
    """THE place Haste (and loadout / item CDR) turns into an ability
    cooldown, for every shaper. coef = the shaper's cdr_pct_per_haste_point
    (stats.cdr_coef, from data/shapers_*.json: Basko/Petrus/Salous 0.6,
    Freia 0.2). knobs haste_model:
      "ratio" (default, THE ENGINE's, g review: 0x008D8770 / 0x008DAF00):
                 cd x 100 / (100 + coef x Haste) x (1 - CDR), never below 1%
                 of cd (the engine's max(0.01, ...)); with a cap, never more
                 than `cap` off.
      "flat_pct" (step b-g): cd x (1 - min(cap, coef x Haste / 100 + CDR))
                 ("50 Haste on a 0.6 shaper = 30% CDR").
    knobs haste_cut_cap: hasteMultiplierCap (None, the engine: nothing reads
    it; the old set had 0.4)."""
    coef = getattr(stats, "cdr_coef", None)
    if coef is None:
        coef = CD_RATIO
    cap = KNOBS.get("haste_cut_cap")
    if KNOBS.get("haste_model", "flat_pct") == "ratio":
        cd = base_cd * 100.0 / (100.0 + coef * stats.haste) * (1 - stats.cdr)
        return max(cd, base_cd * (1.0 - cap)) if cap is not None else max(cd, base_cd * 0.01)
    cut = coef * stats.haste / 100.0 + stats.cdr
    if cap is not None:
        cut = min(cap, cut)
    return base_cd * (1.0 - min(cut, 0.99))


def soft_cap_move(raw):
    """Game files (AttributeTuning MoveSpeedThreshold, in m/s x 34 units):
    above ~415 counts 0.8x, above 510 0.5x, below 220 0.5x; the bands join up."""
    m = raw / 34.0
    if m > 15.0:
        m = 6.92 + 0.5 * m
    elif m > 12.2:
        m = 2.42 + 0.8 * m
    elif m < 6.48:
        m = 3.24 + 0.5 * m
    return m * 34.0


def ability_cooldown(base_cd, stats):
    """Cooldown after Haste and CDR: see haste_cooldown (one helper for all)."""
    return haste_cooldown(base_cd, stats)
