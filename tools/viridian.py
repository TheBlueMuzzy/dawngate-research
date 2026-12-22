"""
Viridian (internal name DeepOne): his numbers. Ability numbers from
data/shapers_L-Z.json, checked against the game's scripts
(notes/sim2/kits.md section 4). Base stats from the same file, put in the
shape basko.compute_stats reads (BS below).

Assassin, melee, physical, Rage 0-100 (0 at spawn). Haste: 0.6% cooldown
a point (game files hasteCoefficient 0.6 on Q's knife timer, W, R; E's
script is missing), 0.3 attack speed a point (wiki, UNSURE). His basic
script is missing: 59 + 2.6/level, ratio 0.3, 1.5 s, +2.6%/level are the
wiki's (UNSURE, the 0.3 ratio looks low).

How each ability is modelled (knobs viridian_* in knobs.py):
  passive Adrenal Glands  +10 Rage per basic hit and per knife hit. Out of
           combat -1 Rage every 0.25 s; each point drained heals 0.72 +
           0.12 x (level - 1) + 1% Power (only while hurt).
  Q Knife Toss  2 knives held; a new one every 6 s x (1 - cooldown cut);
           0.75 s between throws (Haste doesn't cut it). Auto-targets the
           nearest enemy with no knife in it (his basic target first).
           55-195 + 55% Power; the target takes +5..15% damage from him per
           knife stack (2 max, 5 s); it can't be knifed again for 5 s.
           A throw delays his next basic by at least 0.25 s.
  W Surge  dash + 10-20% move speed 4 s; his next basic deals +40-200 +
           60% Power. That hit unlocks the recast (same again). Cooldown
           starts at the recast or when the 4 s window ends.
  E Heartstrike  55-175 + 75% Power + up to 65-265 by Rage (all Rage
           spent); pulls the knife out of the target (knife back to him).
           Script missing: wiki numbers (UNSURE).
  R Deep Rising  shapers only: 200/325/450 + 70% Power and a stun/drag.
"""
import gamedata

V = next(s for s in gamedata.shapers() if s["name"] == "Viridian")
_B = V["base_stats"]
ABIL = {a["slot"]: a["ranks"] for a in V["abilities"] if a["slot"] in ("Q", "W", "E", "R")}

# Base stats in basko.compute_stats's shape (keys as in shapers_A-K.json).
# Haste ratios: kits.md table (ability coefficient 0.6 from the game files,
# attack speed 0.3 from the wiki: UNSURE).
BS = {
    "health": {"base": _B["Health"]["base"], "per_level": _B["Health"]["per_level"]},                 # 530 +78
    "health_regen_per_5s": {"base": _B["Health regeneration (per 5 s)"]["base"],
                            "per_level": _B["Health regeneration (per 5 s)"]["per_level"]},          # 7.5 +0.6
    "armor": {"base": _B["Armor"]["base"], "per_level": _B["Armor"]["per_level"]},                    # 19.5 +3.3
    "magic_resistance": {"base": _B["Magic Resistance"]["base"],
                         "per_level": _B["Magic Resistance"]["per_level"]},                          # 33 +1
    "basic_attack_damage": {"base": _B["Basic attack damage"]["base"],
                            "per_level": _B["Basic attack damage"]["per_level"]},                    # 59 +2.6
    "basic_attack_power_ratio": _B["Basic attack Power ratio"]["base"],                              # 0.3 (UNSURE)
    "base_attack_time_seconds": _B["Attack interval (s)"]["base"],                                    # 1.5
    "attack_speed_growth_pct_per_level": 2.6,                                                         # "2.6% attack speed"
    "attack_range": _B["Attack range"]["base"],                                                       # 130
    "movement_speed": _B["Movement Speed"]["base"],                                                   # 395
    "attack_speed_per_haste_point": 0.3,                                                              # wiki (UNSURE)
    "cdr_pct_per_haste_point": 0.6,                                                                   # game files
}
CD_RATIO = BS["cdr_pct_per_haste_point"]


def _pct(s):
    return float(str(s).rstrip("%")) / 100.0


# passive Adrenal Glands (modifier_DeepOne_Passive)
RAGE_MAX = 100.0
RAGE_PER_HIT = 10.0                                 # ragePerHit = ragePerShaper = 10
RAGE_DRAIN_PER_S = 1.0 / 0.25                       # rageDegen 1 every rageTickRate 0.25 s
HEAL_BASE, HEAL_PER_LEVEL, HEAL_RATIO = 0.72, 0.12, 0.01   # per Rage point

# Q Knife Toss (ability_DeepOne_Q_HomingKnife, _Q_KnifeGenerator, _Q_DamageIncrease)
Q_DMG = ABIL["Q"]["physical_damage"]                # 55..195
Q_RATIO = _pct(ABIL["Q"]["power_ratio"][0])         # 0.55
Q_AMP = [p / 100.0 for p in ABIL["Q"]["damage_amp_pct"]]   # 0.05..0.15 per stack
Q_AMP_S = 5.0
Q_AMP_MAX = 2
Q_MARK_S = 5.0                                      # modifier_DeepOne_Q_Marker duration
Q_KNIVES = 2
Q_KNIFE_S = 6.0                                     # _Q_KnifeGenerator duration x (1 - CDR%)
Q_LOCKOUT = 0.75                                    # cooldown 0.75, hasStaticCooldown
Q_BASIC_DELAY = 0.25                                # miniCooldown
Q_PRIORITY_S = 2.0                                  # _Q_BasicAttack_Marker duration
Q_RANGE = ABIL["Q"]["range"][0]                     # 625

# W Surge (ability_DeepOne_W_StreamRide, modifier_DeepOne_W_Swim)
W_MOVE = ABIL["W"]["movespeed_pct"]                 # 10..20 %
W_BONUS = ABIL["W"]["bonus_physical_damage"]        # 40..200
W_RATIO = _pct(ABIL["W"]["power_ratio"][0])         # 0.60
W_WINDOW = ABIL["W"]["window_s"][0]                 # 4 s
W_DASH = ABIL["W"]["range"][0]                      # 500
W_CD = ABIL["W"]["cooldown_s"]                      # 13..9

# E Heartstrike (script missing: wiki)
E_DMG = ABIL["E"]["physical_damage"]                # 55..175
E_RATIO = _pct(ABIL["E"]["power_ratio"][0])         # 0.75
E_RAGE_BONUS = ABIL["E"]["max_rage_bonus_damage"]   # 65..265 at 100 Rage
E_RANGE = ABIL["E"]["range"][0]                     # 170
E_CD = ABIL["E"]["cooldown_s"]                      # 12..8

# R Deep Rising (ability_DeepOne_R_Predator, _R_Impaled)
R_DMG = ABIL["R"]["physical_damage"]                # 200/325/450
R_RATIO = _pct(ABIL["R"]["power_ratio"][0])         # 0.70
R_RANGE = ABIL["R"]["range"][0]                     # 1000
R_STUN = 0.6                                        # the 29.4 m charge at 50 m/s (dragged, can't act)
R_CD = ABIL["R"]["cooldown_s"]                      # 130/120/110


def cd_value(cd, rank):
    if isinstance(cd, list):
        return cd[max(rank, 1) - 1]
    return cd


def heal_per_rage(level, power):
    return HEAL_BASE + HEAL_PER_LEVEL * (level - 1) + HEAL_RATIO * power


def knife_damage(rank, power):
    return Q_DMG[rank - 1] + Q_RATIO * power


def w_bonus(rank, power):
    return W_BONUS[rank - 1] + W_RATIO * power


def e_damage(rank, power, rage):
    """Heartstrike before Armor: base + the Rage part (straight line to 100)."""
    share = min(1.0, max(0.0, rage / RAGE_MAX))
    return E_DMG[rank - 1] + E_RATIO * power + E_RAGE_BONUS[rank - 1] * share
