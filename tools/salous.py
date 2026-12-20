"""
Salous, the Penitent: his ability numbers from data/shapers_L-Z.json.

His base stats are the same as Basko's and Petrus's (515 Health +77,
19 Armor +3.4, 59 attack +2.4, 1.5 s attack, 130 range, 390 speed), so the
stat maths in basko.compute_stats is shared. No Underdog (his passive is
Pure Shaper + movement speed), so sim.SalousEngine switches it off.

How each ability is modelled (assumptions are salous_* knobs in knobs.py):
  passive        +8/11/14/17/20 % movement speed by the number of enemy
                 SHAPERS he damaged in the last 5 s. Creatures never count,
                 so in the jungle it is never on.
  Q Judgment     first cast: a 1000-range shockwave that hits the first
                 enemy and up to 2 behind it (in a camp: knob
                 salous_q_camp_hits), marks them 4 s. Recast once per marked
                 enemy within the 4 s: a lunge onto it (single target).
                 In a gank the shot + lunge is his gap-closer.
  W Spirit Seals +Haste for 4 s and 3 seals. A seal breaks on an enemy in
                 contact (one every salous_w_seal_break_s), hitting all
                 nearby enemies. All 3 broken -> the Haste is refreshed
                 for another 4 s (the ally Haste is ignored: no allies).
  E Penance      single target, range 170, damage + 1.5 s root. A root
                 stops running (gank chase) but not attacking.
  R Absolution   arc, range 680, damage to all in it. Adjacent enemies are
                 stunned 1.5 s; farther ones slowed 80 % (near) to 40 %
                 (at 680) for 2 s. Shapers only (not in the jungle).
"""
import gamedata

S = next(s for s in gamedata.shapers() if s["name"] == "Salous")
ABIL = {a["slot"]: a["ranks"] for a in S["abilities"] if a["slot"] in ("Q", "W", "E", "R")}


def _ratio(slot, key="power_ratio"):
    """'30%' -> 0.30"""
    return float(ABIL[slot][key][0].rstrip("%")) / 100.0


# passive: Gamepedia's steps by enemy shapers damaged (1, 2, 3, 4, 5+)
PASSIVE_MOVE_PCT = [8, 11, 14, 17, 20]
PASSIVE_WINDOW_S = 5.0

# Q Judgment
Q_DMG = ABIL["Q"]["physical_damage"]               # 30..90 each
Q_RATIO = _ratio("Q")                               # 0.30
Q_LUNGE = ABIL["Q"]["lunge_physical_damage"]       # 70..130
Q_LUNGE_RATIO = _ratio("Q", "lunge_power_ratio")    # 0.50
Q_MARK_S = ABIL["Q"]["mark_s"][0]                   # 4 s
Q_CD = ABIL["Q"]["cooldown_s"]                      # 11..7
Q_RANGE = ABIL["Q"]["range"][0]                     # 1000

# W Spirit Seals
W_HASTE = ABIL["W"]["haste"]                        # 20..60
W_DMG = ABIL["W"]["physical_damage_per_seal"]       # 30..90 per seal
W_RATIO = _ratio("W")                               # 0.30
W_DURATION = ABIL["W"]["duration_s"][0]             # 4 s
W_RADIUS = ABIL["W"]["radius"][0]                   # 255
W_SEALS = 3
W_CD = ABIL["W"]["cooldown_s"]                      # 11..7

# E Penance
E_DMG = ABIL["E"]["physical_damage"]                # 50..190
E_RATIO = _ratio("E")                               # 0.50
E_ROOT = ABIL["E"]["root_s"][0]                     # 1.5 s
E_RANGE = ABIL["E"]["range"][0]                     # 170
E_CD = ABIL["E"]["cooldown_s"]                      # 12..8

# R Absolution
R_DMG = ABIL["R"]["physical_damage"]                # 150/225/300
R_RATIO = _ratio("R")                               # 0.60
R_STUN = ABIL["R"]["stun_s"][0]                     # 1.5 s (adjacent)
R_SLOW_S = ABIL["R"]["slow_s"][0]                   # 2 s
R_SLOW_NEAR, R_SLOW_FAR = 0.80, 0.40                # "40% to 80%" by distance
R_RANGE = ABIL["R"]["range"][0]                     # 680
R_CD = ABIL["R"]["cooldown_s"]                      # 150/130/110


def cd_value(cd_list, rank):
    return cd_list[max(rank, 1) - 1]


def passive_move_pct(shapers_hit):
    """Movement speed % for this many enemy shapers damaged in the last 5 s."""
    if shapers_hit <= 0:
        return 0.0
    return float(PASSIVE_MOVE_PCT[min(shapers_hit, len(PASSIVE_MOVE_PCT)) - 1])


def r_slow(distance):
    """R's slow for an enemy this far away (not adjacent): 80 % close in,
    falling in a straight line to 40 % at the edge (680)."""
    f = min(1.0, max(0.0, distance / R_RANGE))
    return R_SLOW_NEAR + (R_SLOW_FAR - R_SLOW_NEAR) * f
