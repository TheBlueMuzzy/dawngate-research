"""
Petrus, the Artificer: his ability numbers from data/shapers_L-Z.json.

His base stats are the same as Basko's (515 Health +77, 19 Armor +3.4,
59 attack +2.4, 1.5 s attack, 130 range, 390 speed), so the stat maths in
basko.compute_stats is shared. The one stat difference: Basko's Underdog
passive does NOT apply to Petrus (his passive is only "Pure Shaper":
abilities cost nothing but their cooldowns). sim.PetrusEngine switches
Underdog off.

How each ability is modelled (assumptions are knobs in knobs.py):
  Q Reprimand    single target, range 170. Flat + 60% Power, plus a share
                 of the target's max Health. Against creatures the
                 max-Health part is capped (knob petrus_q_cap_on).
  W Force Slam   leap of up to 450 (closes the gap), area hit + 0.75 s stun.
  E Unyielding   a 3 s spin, area (radius 275), damage split into ticks
    Progress     (knob petrus_e_tick_s). +15% move speed while spinning.
                 Any other cast ends it early. Each tick that hits an
                 enemy shaper cuts Q/W/R cooldowns by 0.33 s.
                 No basic attacks while spinning (knob petrus_e_can_attack).
  R Maridian     shapers only, range 275, knocks the target back
    Education    (knob petrus_r_knockback_units). Wall bonus only if knob
                 petrus_r_wall_hit is True (default: no wall).
"""
import gamedata

P = next(s for s in gamedata.shapers() if s["name"] == "Petrus")
ABIL = {a["slot"]: a["ranks"] for a in P["abilities"] if a["slot"] in ("Q", "W", "E", "R")}


def _ratio(slot, key="power_ratio"):
    """'60%' -> 0.60"""
    return float(ABIL[slot][key][0].rstrip("%")) / 100.0


# Q Reprimand
Q_DMG = ABIL["Q"]["physical_damage"]              # 75/100/125/150/175
Q_RATIO = _ratio("Q")                              # 0.60
Q_HP_PCT = [v / 100.0 for v in ABIL["Q"]["max_health_pct"]]   # 3..15 %
Q_CREATURE_CAP = ABIL["Q"]["cap_vs_minions_creatures"]       # 100..500
Q_CD = ABIL["Q"]["cooldown_s"]                     # 9/8/7/6/5
Q_RANGE = ABIL["Q"]["range"][0]                    # 170

# W Force Slam
W_DMG = ABIL["W"]["physical_damage"]               # 55..155
W_RATIO = _ratio("W")                              # 0.45
W_STUN = ABIL["W"]["stun_s"][0]                    # 0.75 s
W_CD = ABIL["W"]["cooldown_s"]                     # 11..7
W_RANGE = ABIL["W"]["range"][0]                    # 450

# E Unyielding Progress
E_DMG = ABIL["E"]["physical_damage_total"]         # 240..600 over the spin
E_RATIO = _ratio("E")                              # 1.80 over the spin
E_DURATION = ABIL["E"]["duration_s"][0]            # 3 s
E_RADIUS = ABIL["E"]["range"][0]                   # 275
E_MOVE_PCT = ABIL["E"]["movespeed_pct"][0]         # +15 %
E_CDR_PER_SHAPER_HIT = ABIL["E"]["cdr_per_shaper_hit_s"][0]  # 0.33 s
E_CD = ABIL["E"]["cooldown_s"]                     # 14..10

# R Maridian Education
R_DMG = ABIL["R"]["physical_damage"]               # 200/375/550
R_RATIO = _ratio("R")                              # 0.90
R_WALL = ABIL["R"]["wall_bonus_damage"]            # 175/300/425
R_WALL_RATIO = _ratio("R", "wall_power_ratio")     # 0.70
R_CD = ABIL["R"]["cooldown_s"]                     # 100/90/80
R_RANGE = ABIL["R"]["range"][0]                    # 275


def q_damage(rank, power, target_max_hp, vs_creature, cap_on="pct_part"):
    """Reprimand's raw physical damage (before Armor).
    cap_on: "pct_part" = the cap limits only the max-Health part (our
    reading of the text: the "(maximum ...)" follows the %-of-Health part);
    "total" = the cap limits the whole hit."""
    flat = Q_DMG[rank - 1] + Q_RATIO * power
    pct = Q_HP_PCT[rank - 1] * target_max_hp
    if vs_creature and cap_on == "pct_part":
        pct = min(pct, Q_CREATURE_CAP[rank - 1])
    total = flat + pct
    if vs_creature and cap_on == "total":
        total = min(total, Q_CREATURE_CAP[rank - 1])
    return total


def cd_value(cd_list, rank):
    return cd_list[max(rank, 1) - 1]
