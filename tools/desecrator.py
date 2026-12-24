"""
Desecrator: his numbers. Base stats from data/shapers_A-K.json; ability
numbers from the game's own scripts (notes/sim2/kits.md section 3), which
match the wiki text in that file.

Tank, melee, MAGIC damage (abilities and passive), Pure Shaper (no
resource). Haste: 0.5% cooldown and 0.5 attack speed a point (both lower
than the bruisers' 0.6). Base stats: 530 Health +78, 20 Armor +3.1, 33 MR
+1, 61 attack +2.85, ratio 0.8, 1.5 s, +2.4% attack speed a level, 385
speed. His basic-attack script is missing from the extract, so the basic
numbers are the wiki's (UNSURE) and the basic is assumed physical.

How each ability is modelled (knobs desecrator_* in knobs.py):
  passive Mindrot  a basic attack adds 12 + 3 x level + 50% Power magic
           damage to its target (and silences a shaper 0.75 s), DOUBLE vs
           non-shapers (creatures). Once per 5 s per target.
  Q Forgotten Tombs  every creature in the camp takes the first-grave
           number (90-290 + 80% Power magic) and is knocked up 0.75 s.
  W Chilling Presence  no damage: -15..35% move AND attack speed for 2 s
           on every enemy within 450 (creatures swing slower).
  E Desecrated Ground  1 s after the cast: 75-235 + 70% Power magic to all
           in the circle + 1 s root; then a 3 s 30% slow zone.
  R Deathfog  up to 3 clouds in 14 s, each 8 s: max Health x (3/5/7% +
           0.016% x Power) magic each second, capped 125/200/275 a tick vs
           non-players; clouds don't stack. Shapers only by default.
"""
import gamedata

D = next(s for s in gamedata.shapers() if s["name"] == "Desecrator")
BS = D["base_stats"]                                # schema = Freia's (basko.compute_stats reads it)
ABIL = {a["slot"]: a for a in D["abilities"]}


def _ranks(slot, i=0):
    return ABIL[slot]["rank_values"][i]["values"]


CD_RATIO = BS["cdr_pct_per_haste_point"]          # 0.5 (game files hasteCoefficient 0.5)

# passive Mindrot (modifier_Desecrator_Passive: passiveBaseDamage 12,
# passiveDamagePerLevel 3, passiveDamageScaling 0.5; x2 vs non-shapers;
# _Passive_Silence_Cooldown duration 5)
P_BASE, P_PER_LEVEL, P_RATIO = 12.0, 3.0, 0.5
P_NON_SHAPER_MULT = 2.0
P_TARGET_CD = 5.0
P_SILENCE = 0.75

# Q Forgotten Tombs (ability_Desecrator_Q_Graves)
Q_BIG = _ranks("Q", 0)                              # 90..290 (firstGraveDamage)
Q_BIG_RATIO = 0.8                                   # firstGraveDamageCoefficient
Q_SMALL = _ranks("Q", 1)                            # 55..215 (damage)
Q_SMALL_RATIO = 0.4                                 # damageCoefficient
Q_BIG_REACH = 374                                   # 11 m (firstGraveSpacing 6 + firstGraveRadius 5) x 34
Q_KNOCKUP = 0.75                                    # modifier_Desecrator_Q_Knockup duration
Q_RANGE = ABIL["Q"]["range_units"][0]               # 985
Q_CD = ABIL["Q"]["cooldown_seconds"]                # 13..11
CD_PAID_AT = 0.1                                    # Q and E cooldowns are paid 0.1 s into the cast (kits.md)

# W Chilling Presence (ability_Desecrator_W_FrozenAura, _W_Slow, _W_TargetSlow)
W_SLOW = [p / 100.0 for p in _ranks("W", 0)]        # 0.15..0.35 move AND attack speed
W_SLOW_S = 2.0
W_RADIUS = ABIL["W"]["range_units"][0]              # 450
W_CD = ABIL["W"]["cooldown_seconds"]                # 10

# E Desecrated Ground (ability_Desecrator_E_GrabHands, _E_Root, _E_Slow)
E_DMG = _ranks("E", 0)                              # 75..235
E_RATIO = 0.7
E_ROOT = 1.0
E_ZONE_SLOW, E_ZONE_S = 0.30, 3.0
E_RANGE = ABIL["E"]["range_units"][0]               # 760
E_CD = ABIL["E"]["cooldown_seconds"]                # 12

# R Deathfog (ability_Desecrator_R_Mortar, modifier_Desecrator_R_MortarIcon)
R_PCT = [0.03, 0.05, 0.07]                          # percentHealth
R_PCT_PER_POWER = 0.00016                           # damageCoefficient: +0.016% per Power
R_CAP = [125, 200, 275]                             # maxDamage per tick vs non-players
R_CLOUD_S = 8.0
R_CASTS, R_WINDOW = 3, 14.0                         # reactivationTime 14
R_RANGE = ABIL["R"]["range_units"][0]               # 1700
R_CD = ABIL["R"]["cooldown_seconds"]                # 120/110/100


def cd_value(cd, rank):
    if isinstance(cd, list):
        return cd[max(rank, 1) - 1]
    return cd


def passive_damage(level, power, shaper):
    """Mindrot's magic damage on one basic: 12 + 3 x level + 50% Power,
    doubled vs non-shapers (24 + 6 x level + 100% Power)."""
    raw = P_BASE + P_PER_LEVEL * level + P_RATIO * power
    return raw if shaper else raw * P_NON_SHAPER_MULT


def q_damage(rank, power, big=True):
    if big:
        return Q_BIG[rank - 1] + Q_BIG_RATIO * power
    return Q_SMALL[rank - 1] + Q_SMALL_RATIO * power


def e_damage(rank, power):
    return E_DMG[rank - 1] + E_RATIO * power


def r_tick(rank, power, max_hp, shaper):
    """One second of Deathfog on one enemy (before MR)."""
    raw = max_hp * (R_PCT[rank - 1] + R_PCT_PER_POWER * power)
    return raw if shaper else min(R_CAP[rank - 1], raw)
