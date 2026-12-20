"""
Every number the data does NOT give us lives here, in one place.

Each knob has a plain-English note: what it means, why this default, and
how much the answer cares about it (see results/basko_hunter.md for the
sensitivity runs). Change a value here and re-run `python tools/run_all.py`.
"""

KNOBS = {
    # ---------------------------------------------------------------- economy
    # Vim you have at 0:00. Not in any source. 500 buys one basic item
    # (340-460) plus a potion, which is what most MOBAs aim a start at.
    "starting_vim": 500,
    # Passive vim per minute. Patch 26 says "increased by 100 Vim per minute,
    # up from 40" - we read it as 100 per minute in total.
    "passive_vim_per_min": 100,
    # Hunter role: 25% chance of +30 vim per creature kill -> we use the
    # average, 7.5 vim per kill, so the sim has no dice.
    "hunter_bonus_vim_expected": 0.25 * 30,

    # -------------------------------------------------------------- levelling
    # Experience needed to go from level n to n+1 (index 0 = level 1 -> 2).
    # NOT in the data. Chosen so one full clear of a side (1,875 XP)
    # ends at level 5, a common MOBA rhythm. Changes the rank-up timing.
    "xp_to_next_level": [280, 380, 480, 580, 680, 780, 880, 980, 1080, 1180,
                         1280, 1380, 1480, 1580, 1680, 1780, 1880, 1980, 2080],
    # A basic ability's rank may not be higher than (level + 1) // 2
    # (rank 1 at level 1, rank 2 at level 3, rank 3 at level 5).
    # Not in the data; the usual MOBA rule.
    "rank_cap_rule": True,
    # The ultimate (Uprising) is learned at level 6.
    "ultimate_level": 6,

    # -------------------------------------------------------------- the clear
    # Which camps count as "one side": the 10 camps on the Mortal (south-west)
    # half that spawn at 1:30. The Money Pigs spawn at 3:30, so they are left
    # out unless this is True.
    "include_money_pigs": False,
    # Simulation time step in seconds. Smaller = more exact, slower.
    "dt": 0.05,
    # Time Basko is locked in place casting an ability (no attack meanwhile).
    "cast_time_s": 0.25,
    # Onslaught (E): the second cast becomes ready this long after the first,
    # and stays ready this long. Cooldown counts from the first cast.
    "e_recast_delay_s": 0.5,
    "e_recast_window_s": 4.0,
    # Creatures swing for the first time this long after the fight starts.
    "creature_first_swing_s": 0.75,
    # Fraction of travel time spent in tall grass (only the Adventurer
    # passive cares). Guess from the map picture.
    "grass_fraction_of_travel": 0.25,
    # If the sim sees Basko would die at the next camp, he recalls first.
    # Channel time is not in the data (guess); the fountain "regains all
    # health in about 5 s" (map data).
    "recall_channel_s": 8.0,
    "fountain_heal_s": 5.0,
    # Seconds of walking before Outrider's +10% speed is back.
    "outrider_refresh_s": 5.0,

    # ------------------------------------------------------------ gank burst
    # The combo window: how long Basko keeps hitting after he lands on the
    # target. Long enough for W's 4 chain ticks plus a second Q.
    "gank_window_s": 5.0,
    # Levels for the two gank checks.
    "gank_levels": [3, 6],
    # Does the target wear items? The brief says base stats only.
    "target_item_armor": 0,
    "target_item_mr": 0,
    "target_item_health": 0,
    # Rogue passive: Basko comes out of the fog, so the first basic attack
    # on the target is a Sneak Attack.
    "rogue_first_hit": True,

    # ---------------------------------------------------- level-scaled text
    # Passive text like "5-14 (by level)" - we stretch it from level 1 to
    # this level. Max shaper level is not in the data.
    "scaling_max_level": 20,

    # ----------------------------------------------------- underdog passive
    # Does loadout stat count as "vim invested" for Underdog's choice?
    # "items_only" (loadout is free, so it is not vim) or "with_loadout".
    "underdog_mode": "items_only",

    # ------------------------------------------------------- the objective
    # Balanced score = weighted sum of three gains over the empty page:
    #   clear: % less time; hp: HP left as % of Basko's max HP; burst: % more
    #   damage (average of the level 3 and level 6 gank).
    "weights": {"clear": 1.0, "hp": 1.0, "burst": 1.0},

    # --------------------------------------------------- item phases
    # When the item phases happen, for the item search.
    #   core: about 11:00, Basko level 9, creatures level 6
    #   full: about 25:00, Basko level 16, creatures level 20
    "core_phase": {"level": 9, "game_time_s": 660, "creature_kills": 90},
    "full_phase": {"level": 16, "game_time_s": 1500, "creature_kills": 250},
}


def knob(name):
    return KNOBS[name]
