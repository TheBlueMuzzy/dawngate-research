"""
Freia, the Survivor: her numbers from data/shapers_A-K.json.

Her base stats differ from Basko's (540 Health +80, 19 Armor +3.1,
61 attack +2.7, 1.4 s attack, +2.5% attack speed a level, 400 speed), and
so does her Haste: 1 attack speed and 0.2% cooldown per point (Basko: 0.6
and 0.6). basko.compute_stats takes her base stats (bs=BS here), and her
cooldowns use ability_cooldown below. No Underdog (her passive is Mounting
Fury), so sim.FreiaEngine switches it off.

How each ability is modelled (assumptions are freia_* knobs in knobs.py):
  passive  Rage 0-100. Below 50 it fills by itself; above 50 it drains out
           of combat. +5 per basic attack on her target. Each basic attack
           also adds a Mounting Fury stack (2 vs a shaper, max 6): Haste
           5.3 (+0.3 a level) each, for 3 s.
  recasts  Q, W and E can each be cast a second time for 50 Rage, inside a
           window after the first cast (knob freia_recast_window_s).
  Q Gouge  single target: a bleed over 3 s (in ticks). Recast on the
           Gouged target: the bleed's rest at once + an extra hit.
  W Blinding Speed  leap up to 600 onto a target, hits everyone near.
           Recast: dash + the same hit again, +60% move speed for 3 s.
  E Crippling Blow  single target, range 170: damage + 40% slow for 3 s.
           Recast on the Crippled target: 1 s stun.
  R Wrath  fear everyone within 340 for 1.5 s (they don't swing); 8 s of
           double Mounting Fury Haste and bonus damage on her basic attacks,
           bigger the more Health the target is missing.
"""
import gamedata
from knobs import KNOBS

F = next(s for s in gamedata.shapers() if s["name"] == "Freia")
BS = F["base_stats"]
ABIL = {a["slot"]: a for a in F["abilities"]}


def _ranks(slot, i=0):
    return ABIL[slot]["rank_values"][i]["values"]


# Haste conversion (Freia's own, from her base_stats)
CD_RATIO = BS["cdr_pct_per_haste_point"]          # 0.2 % cooldown per Haste

# passive: Rage + Mounting Fury
RAGE_MAX = F["resource"]["pool_level1"]           # 100
RAGE_SPLIT = 50                                    # "less than 50" / "more than 50"
RAGE_PER_ATTACK = 5
RECAST_COST = 50                                   # "for 50 Rage"
FURY_HASTE_BASE, FURY_HASTE_PER_LEVEL = 5.0, 0.32   # game files: 5 + 0.32 x level
FURY_MAX = 6
FURY_S = 3.0

# Q Gouge
Q_BLEED = _ranks("Q", 0)                           # 65..260 over 3 s
Q_BLEED_RATIO = 0.75
Q_BLEED_S = 3.0
Q_EXTRA = _ranks("Q", 1)                           # 50..210 on the recast
Q_EXTRA_RATIO = 0.60
Q_CD = ABIL["Q"]["cooldown_seconds"]               # 9..5

# W Blinding Speed
W_DMG = _ranks("W", 0)                             # 40..120 each enemy near
W_RATIO = 0.35
W_RANGE = ABIL["W"]["range_units"][0]              # 600
W_MOVE_PCT, W_MOVE_S = 60, 3.0
W_CD = ABIL["W"]["cooldown_seconds"]               # 9..5

# E Crippling Blow
E_DMG = _ranks("E", 0)                             # 40..120
E_RATIO = 0.25
E_SLOW, E_SLOW_S = 0.40, 3.0
E_STUN = 1.0
E_RANGE = ABIL["E"]["range_units"][0]              # 170
E_CD = ABIL["E"]["cooldown_seconds"]               # 13..9

# R Wrath
R_BONUS = _ranks("R", 0)                           # 175/250/325 "up to"
R_BONUS_RATIO = 0.85
R_FEAR_S = 1.5
R_DURATION = 8.0
R_RADIUS = ABIL["R"]["range_units"][0]             # 340
R_CD = ABIL["R"]["cooldown_seconds"]               # 80/70/60


def recast_window(slot):
    """Seconds the 50-Rage recast stays open (knob, per ability; a plain
    number = the same for all)."""
    w = KNOBS["freia_recast_window_s"]
    return w[slot] if isinstance(w, dict) else w


def cd_value(cd_list, rank):
    return cd_list[max(rank, 1) - 1]


def ability_cooldown(base_cd, stats):
    """Her Haste cuts cooldowns 0.2% a point: cd x 100 / (100 + 0.2 x Haste);
    loadout CDR on top (the same shape as basko.ability_cooldown)."""
    return base_cd * 100.0 / (100.0 + CD_RATIO * stats.haste) * (1 - stats.cdr)


def fury_haste_per_stack(level):
    """5.3 (+0.3 per level). Read as 5.3 at level 1 unless the knob says
    the +0.3 counts from level 0 (then 5.6 at level 1)."""
    lv = level - 1 if KNOBS["freia_fury_base_at_level1"] else level
    return FURY_HASTE_BASE + FURY_HASTE_PER_LEVEL * lv


def bleed_total(rank, power):
    return Q_BLEED[rank - 1] + Q_BLEED_RATIO * power


def r_bonus(rank, power, missing_share):
    """Wrath's bonus on one basic attack: up to the full number, by the
    target's missing Health share. Full bonus at knob
    freia_r_full_bonus_missing missing (1.0 = straight line 0..100%)."""
    f = min(1.0, max(0.0, missing_share / KNOBS["freia_r_full_bonus_missing"]))
    return (R_BONUS[rank - 1] + R_BONUS_RATIO * power) * f
