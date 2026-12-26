"""
Every number the data does NOT give us lives here, in one place.

Each knob has a plain-English note: what it means, why this default, and
how much the answer cares about it (see results/basko_hunter.md for the
sensitivity runs). Change a value here and re-run `python tools/run_all.py`.
"""
import json
import os

KNOBS = {
    # ---------------------------------------------------------------- economy
    # Vim you have at 0:00. Game files (RewardsTuning) confirm 500.
    "starting_vim": 500,
    # Passive vim. Game files (RewardsTuning passiveGold 100,
    # passiveStartDelayInSeconds 60): 100 a minute, paid from 1:00 on.
    # Use passive_vim(t) below, never per_min * t.
    "passive_vim_per_min": 100,
    "passive_vim_start_s": 60,
    # Spirit Wells (Sim 2.0, notes/sim2/map_vim.md; LevelGameplayTuning, GMS
    # wells.h, checked against match DB 2226 vs model 2145): each of your wells
    # gains a worker every 15 s from 0:00, up to 18 (full at 4:30); each worker
    # pays 1.5 vim a minute to every player on its side. 2 wells = ~142 vim
    # by 5:00, then 54 a minute. 0 wells = the old sim (no well income).
    "spirit_wells": 2,
    "well_worker_every_s": 15,
    "well_max_workers": 18,
    "well_vim_per_worker_min": 1.5,
    # Hunter role: 25% chance of +30 vim per creature kill -> we use the
    # average, 7.5 vim per kill, so the sim has no dice.
    "hunter_bonus_vim_expected": 0.25 * 30,

    # -------------------------------------------------------------- levelling
    # Experience needed to go from level n to n+1 (index 0 = level 1 -> 2).
    # Game files (LevelUpTuning xpRequired, cumulative 260, 610, 1050 ...):
    # 260, then +90 a level. (Was a guess: 280, +100.)
    "xp_to_next_level": [260, 350, 440, 530, 620, 710, 800, 890, 980, 1070,
                         1160, 1250, 1340, 1430, 1520, 1610, 1700, 1790, 1880],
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
    # Sim 2.0 (Muzzy 2026-12-23 "3. yes"; his matches 3-4: clear, then his own
    # pigs, then the first back): run_clear takes the own-side Money Pigs after
    # the last route camp (waits for their 3:30 spawn). +~177 vim, +215 XP.
    # False = the old clear (route camps only).
    "pigs_after_clear": True,
    # Simulation time step in seconds. Smaller = more exact, slower.
    "dt": 0.05,
    # Time Basko is locked in place casting an ability (no attack meanwhile).
    "cast_time_s": 0.25,
    # GAME FILES (2026-12-22, LevelUpTuning): levels 10 and 20 give a spell
    # point, not an ability rank.
    "no_rank_levels": (10, 20),
    # GAME FILES (AttributeTuning basicAttackCooldownMinimum): the fastest
    # basic attack, whatever the Haste.
    "fastest_attack_s": 0.4,
    # Sim 2.0 (b), SETTLED in the g review (2026-12-23) from the game's own
    # engine code (Dawngate.exe host 1.0.903.854; cooldown multiplier at
    # 0x008D8770, the CooldownReductionPercent getter at 0x008DAF00): how
    # Haste cuts COOLDOWNS (basko.haste_cooldown, the one helper every
    # shaper uses).
    # "ratio" (default since the g review): cd x (1 - CDR) / (1 + coef x
    # Haste / 100), never below 1% of the cooldown. 50 Haste on a 0.6 shaper
    # = 23.1% off, not 30%.
    # "flat_pct" (the default from step b to step g, not the engine's): coef
    # x Haste % off, plus CDR in the same total.
    # The old set stays reachable for the old paths: env DG_HASTE=old
    # (OLD_HASTE at the end of this file).
    "haste_model": "ratio",
    # Engine hasteMultiplierCap: at most this share cut off a cooldown, in
    # both models. None (g review): no engine code that applies a cooldown
    # reads it (every AttributeTuning read is +8 / +0xC / +0x10 / +0x18 or
    # the move-speed thresholds), so the engine has no cap. The old 0.4 (a
    # 0.6 shaper reached it at ~67 Haste) is in OLD_HASTE.
    "haste_cut_cap": None,
    # Also cap the basic-attack interval cut (False: attack speed keeps the
    # ratio shape with only the 0.4 s floor above).
    "haste_cap_attacks": False,
    # ENGINE (g review, 0x008D8770 + 0x008DE5F0): basic attacks add the
    # level's attack speed and Haste into ONE sum:
    # interval = base / (1 + coef x Haste / 100 + level growth).
    # True = that. False = the step b-g product
    # base / (1 + growth) / (1 + coef x Haste / 100), which gave a little
    # more attack speed at high Haste and level.
    # Move speed was already the engine's: + Haste / 68 m/s (= 0.5 x Haste
    # in the sim's units), then the soft caps on the total (basko.stats).
    "attack_speed_sum": True,
    # UNSURE (real-engine test bench): does Rage (Furious Assault) pierce a
    # jungle creature's defences? False = no (creatures have no bonus
    # Armor/MR, the sim's reading); True = a what-if where half of a
    # creature's Armor/MR is pierced. Used by the gap flags (sim2_picks).
    "rage_pierce_creatures": False,
    # What-if (Muzzy 2026-12-24: players stack Armor vs a physical threat that's
    # popping off, MR vs magic): the duel/kill enemy's item Armor / MR x this
    # (late_game.enemy_items). 1.0 = spends like the average legendary.
    "enemy_item_armor_mult": 1.0,
    "enemy_item_mr_mult": 1.0,
    # GAME FILES (Artificer ability wind-ups): how long each Petrus cast locks
    # him (Q 0.2, W 0.4 jump, R 0.15); E has none listed, so the default.
    "petrus_cast_time_s": {"Q": 0.2, "W": 0.4, "E": 0.25, "R": 0.15},
    # Onslaught (E): the second cast becomes ready this long after the first,
    # and stays ready this long. Cooldown counts from the first cast.
    "e_recast_delay_s": 0.5,
    "e_recast_window_s": 4.0,
    # Creatures swing for the first time this long after the fight starts.
    "creature_first_swing_s": 0.75,
    # Fraction of walking (between camps and on the way to a lane) spent in
    # tall grass. Only Adventurer (+8% speed in grass) cares. NOT in the
    # data: no repo file, map picture or the map data file marks where the
    # grass is (the map data only says the brush exists). A guess; the
    # report shows what Adventurer is worth at 0, 25% and 50%.
    "grass_fraction_of_travel": 0.25,
    # Walk around walls (terrain map, tools/terrain.py) instead of in
    # straight lines between camps.
    "use_terrain_paths": True,
    # The clear ends when Basko reaches the nearest lane middle, ready to
    # gank (so walking speed on the gank path counts in the clear time).
    "clear_ends_at_lane": True,
    # If the sim sees Basko would die at the next camp, he recalls first.
    # Channel time is not in the data (guess); the fountain "regains all
    # health in about 5 s" (map data).
    "recall_channel_s": 8.0,
    # Vanquish spell (smite): opendawngate.com/wiki/spells/vanquish and the
    # OpenDawngate server code: 300 + 30 x level true damage, 75 s cooldown,
    # creatures only. Used at the start of a camp on its biggest creature.
    "vanquish": True,
    "vanquish_base": 300.0,
    "vanquish_per_level": 30.0,
    "vanquish_cooldown_s": 75.0,
    # Vanquish again the moment it is ready mid-fight on a listed camp (Muzzy's match 4, 2026-12-21)
    "vanquish_mid_fight": True,
    # Petrus' basic attacks: "biggest" = on the big creature while the spin finishes the small ones (how
    # Muzzy plays: match 4 small fish died at 14 s, the big one at 17 s), "smallest" = the old rule
    "petrus_basic_target": "biggest",
    # Which camps get it (data/jungle.json camp "type"). Muzzy (2026-12-19):
    # "usually on the big camps and money pigs and the center monster
    # (parasite). The small camps are easy enough. Always on the biggest
    # creature." None = whenever ready.
    "vanquish_camp_types": ["buff", "vim camp (no buff)", "parasite"],
    "fountain_heal_s": 5.0,
    # Seconds of walking before Outrider's +10% speed is back.
    "outrider_refresh_s": 5.0,

    # ------------------------------------------------------------ gank burst
    # The gank is a chase, then a trade. Timeline:
    #   0 s      Basko steps out of the grass/fog this far from the target
    #            (units; 34 units = 1 m). His W reaches 500, Q 300, E 250,
    #            R 1000. Not in the data: a guess at "lane edge to laner".
    "gank_reveal_gap_units": 500,
    #   +0.5 s   the target sees him and runs straight away at its own
    #            movement speed (each of the 34 other shapers in turn,
    #            weighted equally). W slows it 25%; E's leap stuns 0.75 s.
    "gank_reaction_s": 0.5,
    #   5 s      the window closes. Damage dealt in it counts (as a share
    #            of the target's Health); so does the Health Basko loses.
    "gank_window_s": 5.0,
    # Enemy shapers near Basko during a lane gank: the target plus its
    # lane partner (the data says each lane has a Gladiator and a
    # Tactician). Brawler counts these. The partner fights back for the
    # whole window; the target only runs.
    "gank_enemies_near": 2,
    # The partner's damage: the roster's average basic attack at that
    # level, plus ability damage (magic) at this multiple of it.
    # Not in the data; 1.0 = abilities do as much as basic attacks.
    "enemy_ability_dps_ratio": 1.0,
    # Sim 2.0 (b): the enemy's damage mix as the MAGIC share of its damage
    # (0.3 = 70/30 physical/magic, 0.5 = 50/50, 0.7 = 30/70). None = use
    # enemy_ability_dps_ratio as it is. When set, the enemy's total damage
    # stays what that ratio gives and only the split moves (0.5 = today's
    # enemy); see enemy_damage_split below. Read by the duel
    # (late_game.run_duel) and both gank models (sim.py, the lane partner).
    "enemy_magic_share": None,
    # Gank score = damage dealt (share of target Health) minus this times
    # Health lost (share of Basko's max Health). 1.0 = an even trade is 0.
    "gank_hp_weight": 1.0,
    # Levels for the two gank checks.
    "gank_levels": [3, 6],
    # Does the target wear items? The brief says base stats only.
    "target_item_armor": 0,
    "target_item_mr": 0,
    "target_item_health": 0,
    # ------------------------------------------- the gank, approach model
    # (2026-12-19, sim.run_gank / sim.gank_approach / evaluate.parts)
    # Which gank model scores the early game:
    #   "approach" = walk to the lane brush, maybe get spotted, chase the
    #                target until it reaches its tower, then escape from its
    #                lane partner; value per gank x ganks per minute.
    #   "classic"  = the old one: start 500 from the target, fixed 5 s
    #                window, no tower, no walk, no escape (kept only to show
    #                old scores next to new ones).
    # Why the change: in the classic model Outrider/Adventurer changed
    # nothing, because every kit closes the 500 gap with a dash (Basko Q/E/R,
    # Petrus W leap, Salous Q lunge) and the target could never get away.
    "gank_model": "approach",
    # APPROACH: the walk from the last camp of the route to the nearest lane
    # middle (terrain path). Outrider is off for its first 5 s (he just left
    # a camp); Adventurer counts in the grass share of the walk.
    # Then he waits in the lane brush this long for the laner to step up.
    # Guess. It also decides Warden: the shield needs 10 s without damage,
    # so walk + wait must reach 10 s (the walk is about 8-9 s).
    "gank_brush_wait_s": 2.0,
    # SPOTTED: only the last stretch of the walk, near the lane, can be seen
    # by the laner or a ward (each shaper has a free ward every 3 min - map
    # data). Time in that stretch outside the grass = "exposed" seconds.
    # GAME FILES (2026-12-22, BattlegroundsGameplayTuning
    # playerFoWVisibleRadius): a shaper sees 35.3 m (was a 25 m guess).
    "gank_exposed_m": 35.3,
    # Chance per exposed second that the laner notices and backs off.
    # P(seen) = 1 - exp(-rate x exposed seconds): an expected value, no dice.
    # Guess: 0.15 -> about 1 in 6 ganks seen with 1.6 s exposed.
    "gank_spot_rate_per_s": 0.15,
    # What a spotted gank is worth (share of a target's Health): the laner
    # backs off, nobody fights. 0 = nothing gained, nothing lost (the lost
    # farm of the laner is ignored).
    "gank_seen_value": 0.0,
    # CHASE: the target stands at the lane middle (early waves meet there)
    # this many metres toward its own tower (0 = at the middle) ...
    "gank_laner_from_middle_m": 0.0,
    # ... and runs to its outer Binding (tower). Once it is this close to
    # the Binding it is safe and the chase ends (no tower dives). Game files:
    # the lane Binding's range is 28 m = 952 units (was a guess of 800).
    "gank_tower_range_units": 952,
    # The chase can't last longer than this (long stuns + slows).
    "gank_max_s": 8.0,
    # A kill is worth this much more than its damage (share of a target's
    # Health): the laner is gone for the respawn, gives kill vim, and loses
    # the wave. Guess. Damage is capped at 100% of the target's Health.
    "gank_kill_bonus": 0.5,
    # A death in a gank (kit enemies, enemy_kits.death_cost): the gank first
    # loses all it could earn (100% damage + the kill bonus), then this much
    # more - he is out for the respawn and the enemy gets kill vim (the
    # mirror of gank_kill_bonus). So a death always scores below any gank he
    # survives. Must be above 0.
    "gank_death_penalty": 0.5,
    # ESCAPE: after the chase he walks off the lane to the nearest jungle
    # edge (the jungle lines both sides of a lane, so this is sideways, not
    # back down the whole chase), then into the brush (as deep as
    # `gank_brush_depth_units`), while the lane partner chases him.
    # 600 units (~18 m) to the jungle edge is a guess (no lane widths in
    # the data). A first try walked back the full chase (~2000 units, 5 s
    # of being hit): too long, the escape cost more than the whole chase.
    "gank_escape_to_fog_units": 600,
    # The partner runs at the roster's average speed and hits him while
    # it is within this range (melee ~130, ranged ~500: a mix). Guess.
    "partner_range_units": 300,
    # Each basic attack stops the chasing partner this long (the swing's
    # wind-up), so a chaser that keeps attacking falls behind. Guess,
    # the same as Basko's cast_time_s.
    "partner_attack_windup_s": 0.25,
    # The last part of the escape is inside the brush (tall grass, so
    # Adventurer's +8% counts there); out of sight there, the partner stops.
    "gank_brush_depth_units": 300,
    # The partner gives up after this long anyway.
    "gank_escape_max_s": 6.0,
    # TEMPO: ganks per minute. One gank "cycle" = walk to lane + brush wait
    # + chase + escape + walk back + this much farming in between (one or
    # two camps and their walks, ~30 s each - a guess). A faster jungler
    # fits more cycles in the same minutes: gank value is multiplied by
    # (reference cycle / this page's cycle). The clear part of the score
    # already counts the first arrival (clear ends at the lane), so tempo
    # here is only the "more ganks later" part - no double counting.
    "gank_cycle_farm_s": 45.0,
    "gank_tempo": True,

    # ------------------------------------------- Sim 2.0 (e1): enemy kits
    # (tools/enemy_kits.py, notes/sim2/STEP_E1.md) Only used when a gank or
    # duel names an enemy; the old "Average shaper" ignores all of these.
    # Each enemy's ability order: (levels 1-5, max order), R at 6/11/16.
    # No bot skill orders in the game files: the rule is "main damage
    # ability at 1, the CC at 2, the third at 3, max the damage ability".
    "enemy_kit_orders": {
        "Vex": ("QEWQQ", "QEW"),         # Q damage, E slow, W on-hit
        "Amarynth": ("QEWQQ", "QEW"),    # Q bite, E Tidal Prison (slow), W Waverider (dash)
        "Desecrator": ("QEWQQ", "QEW"),  # as our Desecrator (kits.md opener)
        "Zeri": ("QEWQQ", "QEW"),        # Q slow + shred, E silence, W Power
        "Freia": ("QWEQQ", "QWE"),       # Q bleed, W dash, E slow/stun
    },
    # The enemy laner's level minus the gank level (0 = same level). Laners
    # are often a level up early; 0 keeps it comparable with the old target.
    "enemy_level_offset": 0,
    # ESCAPE: it dashes away when our jungler gets this close (units) ...
    # (guess: "he's on top of me" = melee reach plus a step)
    "enemy_dash_gap_units": 250,
    # ... or when its Health falls to this share (guess).
    "enemy_dash_below_hp": 0.4,
    # FIGHT BACK: it stops to basic-attack only once caught, i.e. our
    # jungler is within this many units (a fleeing laner doesn't stop to
    # shoot from 500 away). Guess: a little past melee reach (130).
    "enemy_fight_back_gap_units": 200,
    # A self-shield (Zeri's R on herself) goes up at this Health share.
    "enemy_shield_below_hp": 0.5,
    # Time an enemy cast or swing stops it running (s). Scripts' wind-ups
    # are 0.15-0.4 s; one number for all (simpler, UNSURE).
    "enemy_cast_time_s": 0.25,
    "enemy_attack_windup_s": 0.25,
    # Skillshots (Vex Q/E, Desecrator Q/E, Zeri Q, Amarynth E/R) land.
    # False = only targeted abilities, auras and basics land (a what-if).
    "enemy_skillshots_land": True,
    # Step e1b: who the enemy team can be (data/enemy_pools.json):
    # "bots" (his 2026 bot matches), "human2014" (2014 human games) or
    # "both" (half each). Used by enemy_pools.gank_value when no pool is given.
    "enemy_pool": "both",
    # Step e1b: how the enemy behaves (data/enemy_behaviour.json):
    # "human" | "passive" | "aggressive" | "e1" (step e1's rule).
    "enemy_preset": "human",
    # ------------------------------------------- Sim 2.0 (e2a): vision + gank value v3
    # (tools/vision.py, data/vision.json, notes/sim2/STEP_E2A.md)
    # How the lane sees him coming under a preset:
    #   "wards" = the enemy laners' wards on cooldown in smart spots, his
    #             walk in, the minute of the gank (tools/vision.py);
    #   "flat"  = step e1b's flat ward_chance per preset (kept to re-make
    #             e1b's numbers byte-for-byte).
    # Preset "e1" has no wards either way.
    "vision_model": "wards",
    # Game time of a gank at each level when no time is given (s): the mean
    # time the 6 junglers' own clear + second loop first reach that level
    # (sim.run_clear / second_loop.run logs, 2026-12-22: L2 107-118,
    # L3 140-168, L4 184-232, L5 235-303, L6 349-432, L7 418-515,
    # L8 520-602). Only the FALLBACK since the e2a review (A3): gank_value
    # uses each jungler's own time (vision.level_times: Basko reaches L4 at
    # 215 s, after the aggressive laners' first ward at 210 s; the mean
    # 205 s is before it). This table is for calls with no jungler.
    # Step e2b passes the real time.
    "vision_time_by_level": {1: 90, 2: 113, 3: 155, 4: 205, 5: 265, 6: 392, 7: 467, 8: 565},
    # ... and above the last level, this much more per level (s): the loop's
    # pace at levels 7-9 (~100 s a level).
    "vision_time_per_level_after_s": 100.0,
    # THE FLASK OF FORESIGHT (data/vision.json flask, presets' flask_chance)
    # is not an early warning: its eye only senses an enemy within 36 m
    # (modifier_Item_Consumable_ForesightPotion [47]), about the laner's own
    # sight (35.3 m). What it adds is seeing him through the gank brush and
    # fog, so a gank the wards missed is still spotted at the brush and
    # called off. Its chance is flask_chance x this: the share of his last
    # 36 m that is brush or fog, where the laner couldn't see him without
    # it. No grass map, so 1.0 (all of it: the gank brush). UNSURE.
    "flask_brush_share": 1.0,
    # Which gank value enemy_pools.gank_value reports next to the old one:
    #   "v3" = adds net3 / ev3 (what a gank buys, below) to every result;
    #   "v2" = step e1b's value only (net / ev), the dicts byte-identical.
    # net / ev are ALWAYS the old (v2) value; v3 only adds keys.
    "gank_value_version": "v3",
    # GANK VALUE v3. One currency: "share of a target's Health", as net.
    # Prices come from the kill bonus (gank_kill_bonus 0.5 = what a kill buys
    # beyond its damage): a kill = the kill's Vim + the target's lane time
    # lost while it is dead and walks back. So 1 Vim (or Vim's worth) is
    # worth gank_kill_bonus / (v3_kill_vim + v3_kill_out_s x lane Vim/s).
    # The kill's Vim: RewardsTuning playerKillStreakGold[0] = 300 (ad_dump).
    "v3_kill_vim": 300.0,
    # Seconds a killed laner is out of lane: respawn ~21 s at L4 / 3.5 min
    # (map data respawn: 15 + 0.5 x level + 1.25 x minute) + the walk from
    # its fountain to the lane middle ~34 s (382 m, terrain.walk_m, at the
    # roster's average 382.5 units/s).
    "v3_kill_out_s": 55.0,
    # A laner's income per second in lane. Vim: a wave (every 30 s) is
    # 3 melee x 4 + 3 ranged x 3 Vim, x3 on a last hit (map data "rw" g,
    # RewardsTuning playerMinionFatalHitGoldBonusRatio 3) = 63 Vim per lane
    # per wave; the role bonuses (Gladiator +200% on last hits, Tactician
    # proximity +200%, patch 26 notes) raise it -> ~3 Vim/s per laner
    # (between 2.1 and 6.3). XP: 3 x 58 + 3 x 28 = 258 XP a wave (map data
    # "rw" x), two laners near share 0.65 each (minionXPRewardNearbyShare)
    # -> 5.6 XP/s.
    "v3_lane_vim_per_s": 3.0,
    "v3_lane_xp_per_s": 5.6,
    # What 1 XP is worth in Vim. Guess (UNSURE): half a Vim - XP buys
    # levels, Vim buys items; both matter early.
    "v3_xp_in_vim": 0.5,
    # His own income per second while he clears (what a gank's time costs
    # him): Vim ~1.9/s (first back at 6:01 with 1783 Vim, STEP_C, minus the
    # 500 start and ~600 passive -> ~683 over 360 s); XP ~5.3/s (level 5,
    # 1580 XP, at ~300 s: LevelUpTuning + the clear logs).
    "v3_jungle_vim_per_s": 1.9,
    "v3_jungle_xp_per_s": 5.3,
    # Count his time (walk in + back, brush wait, chase, escape, any detour)
    # as farm he didn't get. False = the old view (time is free).
    "v3_count_time": True,
    # A target that ends the gank below this share of its Health recalls
    # (8 s channel + the walk back): it can't hold a lane against two.
    # Guess. Above it, it only loses the time it spends beyond the wave's
    # XP radius (below). A recall is how it pays back the Health already
    # counted as damage, so it is credited only beyond that damage
    # (max(damage, recall), e2a review A5), and burns no dash.
    "v3_target_recall_below": 0.35,
    # The wave's XP radius (m): a laner within it of a dying minion still
    # gets its XP (RewardsTuning radiusForMinionKillRewards 32.9). A chased
    # target is "out of lane" only beyond it: the part of its run past
    # 32.9 m, out and back (e2a review A5).
    "v3_lane_xp_radius_m": 32.9,
    # A gank the lane saw coming (called off): the laner still backs off
    # for this long (s) of lost farm. Guess: one or two last hits.
    "v3_seen_backoff_s": 5.0,
    # A burnt dash: for each second of its cooldown left after the gank the
    # target plays this much "out of lane" (it can't step up into our
    # laners' all-in without its escape). Guess.
    "v3_dash_burn_share": 0.5,
    # ... counted for at most this many seconds of the cooldown: the window
    # in which our laners (or his next visit) can use it. A 100 s ultimate
    # escape (Dibs R) is not worth 100 s of pressure. Guess.
    "v3_dash_burn_max_s": 30.0,
    # Summoner spells: the kits don't use any (none in the enemy kits), so
    # none can be burnt. UNSURE in STEP_E2A.md.
    # OUR LANERS JOIN: the chance our own two laners of that lane join the
    # gank (they are there, but often too far or busy with the wave), and
    # the most of the target's Health their hits add when they do. They only
    # join a gank where he reached the target and hit it, and add at most
    # what he landed: min(v3_our_laners_damage, his share). A gank that lands
    # nothing gets nothing (e2a review A1). GUESSES, and the lever the v3
    # rankings rest on (STEP_E2A.md UNSURE, first line). Superseded: join is
    # 0.6 since step (f) (Muzzy answered, below); the damage share is still
    # a guess.
    # Muzzy (2026-12-23), how often our laners joined his ganks: "Often
    # (~60%)" -> join 0.6 (was 0.3, a guess). The damage share stays a guess.
    "v3_our_laners_join": 0.6,
    "v3_our_laners_damage": 0.3,
    # Enemy Freia's Rage at the start of a gank: where it settles out of
    # combat (as our Freia's engine, freia.RAGE_SPLIT).
    "freia_enemy_rage_start": 50,
    # HOLD TO BAIT (Muzzy: "sometimes you hold it trying to bait out a
    # mobility ability"): our jungler keeps his catch ability until the
    # enemy has used its dash, then lands it. Off by default.
    "gank_hold_bait": False,
    # The catch ability held, per jungler (the one that stops or ties the
    # target): Basko W chains (a dash breaks them), Desecrator Q knock-up,
    # Freia E slow + stun, Petrus W leap stun, Salous E root, Viridian R
    # impale (level 6+ only: at 3-4 he has nothing to hold).
    "gank_hold_slots": {"basko": "W", "desecrator": "Q", "freia": "E",
                        "petrus": "W", "salous": "E", "viridian": "R"},
    # He gives up holding after this long if the enemy never dashes (s).
    # Guess: a gank is ~3-8 s long.
    "gank_hold_max_s": 3.0,

    # Rogue passive: Basko comes out of the fog, so the first basic attack
    # on the target is a Sneak Attack.
    "rogue_first_hit": True,
    # Reaper (+30 Power for 10 s on a kill or assist): Basko's kill counts
    # when his damage passes the target's Health inside the window. Assists
    # (an ally gets the kill) are not given, so Reaper is a lower bound.
    # Warden: classic model - the 7% shield is always up at the gank start;
    # approach model - only if walk + brush wait reach 10 s.
    # Outrider: on until his first hit (approach model: only if the walk +
    # wait gave it 5 s to come back after the last camp).
    # Hoplite: 10% of his Armor as Power, everywhere.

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
    #   clear: % less time (camps + walk to a lane); hp: HP left as % of
    #   Basko's max HP; gank: better trade (damage dealt minus Health lost)
    #   as a share of the empty page's damage (levels 3 and 6).
    "weights": {"clear": 1.0, "hp": 1.0, "gank": 1.0},
    # Restrict the page search (used by tools/compare_haste_armor.py):
    # None = everything allowed. A set of stat names = only stones whose
    # stats are all in it, and only sparks of those stats (so a socket
    # colour with no allowed spark rules its stone out). A set of passive
    # ids = only those passive stones.
    "page_allowed_stats": None,
    "page_allowed_passives": None,
    # Passive ids that must be on the page, and placement numbers that must
    # stay where they are (tools/muzzy_page_compare.py).
    "page_required_passives": None,
    "page_fixed": None,

    # ------------------------------------------------ late-game duel check
    # (tools/late_game.py) Basko fights one enemy shaper of his level, face
    # to face, until it dies. The enemy is the roster average at that level
    # and has spent the same vim on items as Basko, split like the average
    # legendary item (per 1000 vim: Health 53, Power 7.3, Armor 4.0, MR 2.4;
    # other stats ignored). Its basic attacks hit for attack + Power; its
    # abilities add magic damage per second = enemy_ability_dps_ratio x its
    # basic attack damage per second. Basko never dies in the duel: Health
    # below 0 says how far short he was (smooth, like the clear score).
    # build: "start" = start_chosen items, "core" = best core pair,
    # "full" = full build, all from results/basko_results.json.
    "duel_checks": [
        {"level": 3, "build": "start", "game_time_s": 200, "creature_kills": 30},
        {"level": 11, "build": "core", "game_time_s": 900, "creature_kills": 150},
        {"level": 16, "build": "full", "game_time_s": 1500, "creature_kills": 250},
    ],
    "duel_late_levels": [11, 16],     # the levels that make up the "late" score
    "duel_max_s": 40.0,
    # The rhythm of a real fight (Muzzy, 2026-12-26): he goes in, backs off or chases, goes back in. None = he never stops hitting.
    # Measured over 178 fights in his 7 recorded matches (tools/live_feed/momentum.mjs): in 1.9 s, out 1.5 s, and while out he still
    # takes about 0.65 of the damage a second = {"in_s": 1.9, "out_s": 1.5, "out_damage": 0.65}
    "fight_rhythm": None,
    # "Early + late" score used to re-rank pages (tools/late_game.py; the main
    # pipeline still optimises the early score only):
    #   early = the balanced score (levels 1-6 clear + ganks)
    #   late  = Basko's Health left at the end of the duel (share of his max),
    #           above the empty page, averaged over levels 11 and 16 and over
    #           the even and the tank enemy (a 2-3 s burst and a ~2x longer fight)
    "early_late_weights": {"early": 1.0, "late": 1.0},
    # What the page solver maximises: "early" (the balanced score) or
    # "early_late" (needs late_checks: the calibrated duels, each with its
    # items and the empty page's result; tools/early_late_opt.py fills them).
    "objective": "early",
    "late_checks": None,

    # --------------------------------------------------- item phases
    # When the item phases happen, for the item search.
    #   core: about 11:00, Basko level 9, creatures level 6
    #   full: about 25:00, Basko level 16, creatures level 20
    "core_phase": {"level": 9, "game_time_s": 660, "creature_kills": 90},
    "full_phase": {"level": 16, "game_time_s": 1500, "creature_kills": 250},

    # ------------------------------------------------------------ Petrus
    # (tools/petrus.py, sim.PetrusEngine) Picked with setup["shaper"] = "petrus".
    # Reprimand (Q) "...plus 3-15% of the target's maximum Health (maximum
    # 100-500 against minions and creatures)". We read the cap as limiting
    # the max-Health PART ("pct_part"): the bracket follows that part, and a
    # cap on the whole hit would make rank 1 Q a flat 100 vs every creature.
    # "total" = the other reading. In a one-side clear (creatures 200-1600
    # Health) the max-Health part never reaches the cap with "pct_part".
    "petrus_q_cap_on": "pct_part",
    # Unyielding Progress (E): the 3 s spin's damage is dealt in ticks this
    # far apart (0.5 s -> 6 ticks, each 1/6 of the total; the first at the
    # cast). Game files: tickRate 0.5, 40/55/70/85/100 +30% Power a tick.
    # Each tick that hits an enemy shaper cuts his other cooldowns 0.33 s.
    "petrus_e_tick_s": 0.5,
    # Can he basic-attack while spinning? The data doesn't say; spins of this
    # kind usually replace attacks. False = no attacks during the spin.
    "petrus_e_can_attack": False,
    # Basic-attack weave vs a shaper (burst check 2026-12-22). The old play is
    # abilities first: R > W > Q > E spin, and a basic only when all four are
    # down; in a burst kill the target dies in the spin before ANY basic, so
    # on-hit items (Conquest's Aftermath + Precision) never fired.
    #   "off"       - the old ability-first order
    #   "aftermath" - land a basic first whenever Conquest's Aftermath is armed
    #   "always"    - land a basic first whenever the basic is ready
    # A weave costs the basic's wind-up (game files: ability_Artificer_Basic
    # timeToHit 0.23). sim2 judges try every mode in "weave_modes" and keep
    # the best per judge (like R opener / finisher); None = just petrus_weave.
    "petrus_weave": "off",
    "petrus_basic_windup_s": 0.23,
    "weave_modes": None,
    # E waits for W: if W comes ready within this many seconds he attacks and
    # casts W first, because the spin would block it (sim.PetrusEngine.
    # spin_now says why W and not Q). 3.0 = the spin's length: a spin never
    # holds W back. A guess at how a player plays; any value 0.5-3 gave the
    # same clears in the 2026-12-19 check.
    "petrus_e_wait_s": 3.0,
    # Maridian Education (R): does the launched target hit a wall (+175-425
    # +70% Power)? Depends on where the fight is; duels and ganks assume no.
    "petrus_r_wall_hit": False,
    # How far R launches the target (units; the data gives no number). Only
    # matters in the gank chase (the target lands this much farther away).
    # While flying it can't run: knob petrus_r_airborne_s.
    # GAME FILES (2026-12-22): 16 m = 544 units at 50 m/s = about 0.32 s.
    "petrus_r_knockback_units": 544,
    "petrus_r_airborne_s": 0.32,

    # ------------------------------------------------------------ Salous
    # (tools/salous.py, sim.SalousEngine) Picked with setup["shaper"] = "salous".
    # Judgment (Q): the shockwave hits "the first enemy and 2 behind them".
    # In a camp the creatures stand together, so we assume it reaches this
    # many of them (every camp has 2-4 creatures). Each one hit can be
    # lunged at once (a recast) while the 4 s mark lasts.
    "salous_q_camp_hits": 3,
    # Spirit Seals (W): how fast the 3 seals break while an enemy is in
    # contact (one seal every this many seconds). Not in the data: the
    # seals orbit at radius 255, so a melee fight brushes one past the
    # enemy about every half turn; 0.5 s -> all 3 gone 1.5 s after the
    # cast, which refreshes the Haste for another 4 s.
    "salous_w_seal_break_s": 0.5,
    # In a gank the seals only touch the target within the orbit radius
    # (255) - a chased target out past that breaks none.
    # Absolution (R): an enemy this close counts as "directly adjacent"
    # (stunned 1.5 s instead of slowed). Melee range 130 + a bit; in the
    # duel he is always in melee, so it always stuns there.
    "salous_r_adjacent_units": 200,
    # R in the jungle? No: a 110-150 s cooldown is worth more saved for the
    # gank that follows the clear, and the sim's gank starts with R ready.
    # (Basko and Petrus don't use R on creatures either.)

    # ------------------------------------------------------------ Freia
    # (tools/freia.py, sim.FreiaEngine) Picked with setup["shaper"] = "freia".
    # Rage at the start of the game (0:00). GAME FILES (2026-12-22):
    # modifier_Survivor_PassiveIcon's Activate sets 50 (was assumed 0). Any
    # engine made later (gank, duel) starts at 50 too.
    "freia_rage_start": 50.0,
    # "Gradually generates Rage when she has less than 50". GAME FILES
    # (2026-12-22): +0.5 every 0.3 s up to 50, in or out of combat = 1.67/s
    # (Muzzy's rough in-game read 2026-12-20 was "like 1 per second").
    "freia_rage_regen_per_s": 0.5 / 0.3,
    # "Loses it gradually if she has more than 50 while out of combat".
    # GAME FILES (2026-12-22): -0.5 every 0.3 s out of combat = 1.67/s.
    "freia_rage_decay_per_s": 0.5 / 0.3,
    # How long after a first cast the 50-Rage recast can be used, per
    # ability. GAME FILES (2026-12-22): reactivationTime Q 3, W 4, E 3.
    "freia_recast_window_s": {"Q": 3.0, "W": 4.0, "E": 3.0},
    # Does the cooldown count from the first cast (True) or from the recast /
    # the window's end (False)? GAME FILES (2026-12-22): False, Q/W/E pay
    # their cooldown in Deactivate (after the recast or the window's end).
    "freia_cd_from_first_cast": False,
    # Which recast gets the Rage first when several are open. Assumed "QWE":
    # Q's recast is her biggest single hit (the bleed's rest + extra).
    "freia_recast_priority": "QWE",
    # Gouge (Q) bleed: ticks this far apart. GAME FILES (2026-12-22): 3
    # ticks of tickDamage (the recast counts whole seconds left) = 1 s.
    "freia_q_tick_s": 1.0,
    # Gouge's range: the data says only "Melee". Assumed 170, the same as
    # Crippling Blow's "Melee Range (170)".
    "freia_q_range": 170,
    # Crippling Blow recast on the Crippled target. GAME FILES (2026-12-22):
    # the recast hits again for the same damage, plus the 1 s stun (True).
    "freia_e_recast_damage": True,
    # Blinding Speed recast "dashing and attacking again": assumed the same
    # area hit as the first cast and the same 600 reach.
    "freia_w_recast_range": 600,
    # Mounting Fury: does a new stack refresh every stack's 3 s (True) or
    # does each stack keep its own 3 s (False)? Not in the data. Assumed True
    # (the usual way stacking buffs work).
    "freia_fury_refresh_all": True,
    # Mounting Fury Haste per stack. GAME FILES (2026-12-22): 5 + 0.32 x
    # level (False = counted from level 0 with freia.py's 5 / 0.32).
    "freia_fury_base_at_level1": False,
    # Wrath (R) bonus "up to ... depending on the target's missing Health":
    # assumed a straight line, full bonus at this missing share (1.0 = only
    # at 0 Health; 0.5 would give the full bonus at half Health).
    "freia_r_full_bonus_missing": 1.0,
    # R in the jungle? Assumed no (like Basko/Petrus/Salous: an 80 s
    # cooldown is kept for the gank). Set to a list of camp types (see
    # vanquish_camp_types) to use it on those camps when ready.
    # Sim 2.0 (d): on the Parasite (camp type "parasite") yes - no jungle camp
    # has that type, so the clears are unchanged.
    "freia_r_camp_types": ["parasite"],
    # Impulse's Zealous Charge dash (Freia's gank chase only). The item text
    # gives no range. Assumed 600, like her W leap.
    "zealous_charge_range": 450.0,   # game files: 13.24 x 34

    # ------------------------------------------------------------ Desecrator
    # (tools/desecrator.py, sim.DesecratorEngine) Picked with setup["shaper"]
    # = "desecrator". Spec: notes/sim2/kits.md section 3.
    # Wind-ups (s). GAME FILES: Q timeToHit 0.1, W 0.1, E timeToReleaseAgent
    # 0.1, R 0.35 (+0.2 before the corpse flies).
    "desecrator_cast_time_s": {"Q": 0.1, "W": 0.1, "E": 0.1, "R": 0.35},
    # Forgotten Tombs (Q) in a camp: how many creatures take the big first-
    # grave number (all within 11 m = 374 u of him). Camps stand in melee,
    # so assumed every creature (None = all). The rest take the small number.
    "desecrator_q_big_hits": None,
    # Desecrated Ground (E): damage lands this long after the cast.
    # GAME FILES: timeToHit 1.
    "desecrator_e_delay_s": 1.0,
    # Deathfog (R) in the jungle? Assumed no (like the others: a 100-120 s
    # cooldown is kept for the gank). A list of camp types (see
    # vanquish_camp_types) uses it on those camps when ready.
    # Sim 2.0 (d): on the Parasite yes (kits.md: "strong Parasite tool from
    # level 6"); no jungle camp has the type "parasite", so clears are unchanged.
    "desecrator_r_camp_types": ["parasite"],
    # R: a cloud lands this long after the cast (0.35 wind-up + 0.2 + 30 m
    # fall at 60 m/s = 0.5 s). kits.md: about 1.05 s.
    "desecrator_r_land_s": 1.05,

    # ------------------------------------------------------------ Viridian
    # (tools/viridian.py, sim.ViridianEngine) Picked with setup["shaper"] =
    # "viridian" (internal name DeepOne). Spec: notes/sim2/kits.md section 4.
    # Knives held at the start of the game. Assumed full (2): the ammo
    # modifier's max; the spawn value isn't in the extracted Lua (UNSURE).
    "viridian_knives_start": 2,
    # Surge (W) dash time in a camp (s): the cast locks him this long.
    # GAME FILES: timeToRelease 0.4 (the most a dash takes); in a camp the
    # dash is short, so this is on the slow side (UNSURE).
    "viridian_w_cast_s": 0.4,
    # Surge's bonus damage crits with the basic it rides on. MEASURED
    # (2026-12-25, 35 crits in his match). False = the sim before that day.
    "viridian_w_crits": True,
    # Heartstrike (E): cast it once Rage is at least this much (or when it
    # would kill its target). A play choice, MEASURED (2026-12-22, first
    # clear, his QEWEE Ravager setup): 100 Rage 171.2 s of fights, 80 172.3,
    # 60 165.1, 50 162.0, 40 159.5, 30 158.5, 20 160.4, 0 167.9. Waiting for
    # a full bar wastes E's 12 s cooldown; 20-40 is a flat best band -> 40
    # (the top of the band: more of the Rage bonus per cast).
    "viridian_e_min_rage": 40.0,
    # E's Rage bonus: a straight line from 0 Rage (no bonus) to 100 (full).
    # Script missing (UNSURE).
    "viridian_e_rage_linear": True,
    # Does E's Rage spend heal like the drain (0.72 + 0.12/level + 1% Power a
    # point)? Wiki: "When Viridian's Rage is drained or consumed, Viridian
    # heals". Script missing (UNSURE). True = heals.
    "viridian_e_spend_heals": True,
    # Wind-ups (s) for Q/E/R. GAME FILES: Q timeToHit 0.1, R 0.1. E's
    # script is missing: assumed the shared cast_time_s 0.25 (UNSURE).
    "viridian_cast_time_s": {"Q": 0.1, "E": 0.25, "R": 0.1},

    # ------------------------------------------- Sim 2.0 (b): search + robustness
    # (tools/search2.py, tools/sim2_picks.py; goals in data/goals.json)
    # Vim per point of each stat at item prices (notes/sim2/items_economy.md
    # section 1). Power/Haste/Mastery/Penetration/move speed exact; Health,
    # Armor, MR, Lifedrain, regen fitted (UNSURE ranges in that note).
    "stat_vim": {"Power": 30.0, "Haste": 30.0, "Mastery": 60.0, "Penetration": 40.0,
                 "MoveSpeed_pct": 60.0, "Lifedrain_pct": 45.0, "Health": 2.0,
                 "HealthRegen_per5": 18.0, "Armor": 15.0, "MagicResist": 10.0},
    # Vim-value layer: moments where every item is measured. t = game time (s),
    # level/kills there, other_vim = the other items held, stood in for by
    # raw stats (the "bundle", below). Roughly: 1st legendary (~9:00), 3rd
    # (~15:00, the level-11 duel check) and 6th (25:00, the full phase).
    "sim2_anchors": [
        {"t": 540, "level": 8, "kills": 75, "other_vim": 0},
        {"t": 900, "level": 11, "kills": 150, "other_vim": 5700},
        {"t": 1500, "level": 16, "kills": 250, "other_vim": 14250},
    ],
    # The bundle = raw stats in the average legendary's mix (Health, Power,
    # Armor, MR, Haste, Mastery, Penetration, Lifedrain), scaled so 1 vim of
    # bundle costs 1 vim at stat_vim prices. A value "in vim" = how much
    # bundle gives the same gain. Ladder points (vim of bundle) it is read on:
    "sim2_bundle_ladder": [0, 750, 1500, 2250, 3000, 4500, 6000],
    # Buy-time curves after the second loop (which runs to 10:00): points
    # (t s, value). Vim = vim earned for items (legendaries' full price);
    # 17100 at 25:00 = the full phase's assumption (tools/petrus_identity.py).
    # Level/kills: the core/full phase and duel-check anchors. Past the last
    # point vim goes on at the 10:00-25:00 rate; level stops at 18.
    "sim2_vim_after_10": [[1500, 17100]],
    "sim2_level_after_10": [[900, 11], [1500, 16], [1800, 18]],
    "sim2_kills_after_10": [[660, 90], [900, 150], [1500, 250]],
    # Power over time: the build is judged after each legendary buy and each
    # state weighs as long as it is held; the last one until this time.
    "sim2_horizon_s": 1800,
    # Real match lengths in minutes (the human clock, end of this file). When
    # set, a state weighs as many seconds as it is really played, averaged
    # over these matches, instead of until sim2_horizon_s. None = off.
    "sim2_match_minutes": None,
    # Stage 2 (full sim) judges this many of stage 1's best, plus a sample of
    # the rest to check stage 1 (rank correlation). 150, not 50: stage 1's rank
    # correlation with the full sim is only 0.3-0.7 (Armor's winner was
    # stage-1 rank 2779), and 150 builds cost about a minute.
    "sim2_stage2_n": 150,
    "sim2_stage2_check_n": 40,
    # Stage 1 adds pair interactions (two items together minus each alone)
    # times this. Each is the difference of three noisy numbers, so it is
    # shrunk: on the builds stage 2 judged, 1.0 ranked worst, 0 missed the
    # tank synergies (Armor), 0.25-0.5 ranked best (notes/sim2/STEP_B.md).
    "sim2_pair_shrink": 0.5,
    # Stage 1: above this many item sets, only the best sets by an
    # order-free estimate get their buy orders tried.
    "sim2_stage1_max_sets": 20000,
    # Robustness grid on the finalists: enemy damage mix (from
    # sim2_damage_mix_file, weighted) x enemy = enemy vim x (behind / even /
    # ahead) x timing = our vim curve x (buys land later / on time /
    # earlier). Plus the time steps (STEPS).
    "sim2_grid": {"enemy": [0.85, 1.0, 1.15], "timing": [0.85, 1.0, 1.15]},
    "sim2_finalists": 10,
    # A slot 4-6 item is "confident" when it wins this share of scenarios.
    "sim2_confident_share": 0.7,
    # Playstyle layer + gap flags (search2 section 5; why per line there).
    # Identity: the biggest damage source must be >= this share, else "all-round".
    "sim2_identity_min_share": 0.35,
    # Body / tempo vs the ref (the bundle shaper at the same vim): effective
    # Health >= 1.2x = tank, <= 0.9x = glass; kills >= 1.25x faster = fast.
    "sim2_tank_ehp": 1.2, "sim2_glass_ehp": 0.9, "sim2_fast_kill": 1.25,
    # "with sustain": heals >= 25% of max Health in the even duel.
    "sim2_sustain_share": 0.25,
    # Stacked stat: >= 50% of the build's stat vim in one stat and >= 2.5x the next.
    "sim2_stack_share": 0.5, "sim2_stack_ratio": 2.5,
    # Haste past the cooldown cap worth a flag (Haste points).
    "sim2_haste_waste_flag": 15,
    # A lead "comes mostly from" a weak part when the other reading takes
    # away more than this share of it; leads under lead_min are no lead.
    "sim2_lead_lost": 0.5, "sim2_lead_min": 0.02,
    # No-CC proxy: share of damage from attacks + spin that CC would stop.
    "sim2_cc_exposed": 0.6,
    # No-Parasite proxy: damage per second on the tanky check below this x the field.
    "sim2_parasite_dps": 0.9,
    # Tie-break group: top share within this of the robust pick (and mean within TIE).
    "sim2_tiebreak_share": 0.1,
    # "Clearer identity" only when its biggest damage source is this much bigger
    # a share than the other build's (else the old order decides).
    "sim2_clarity_margin": 0.05,
    # Finalists re-judged on the grid under the other Haste model (best by mean).
    # 10 (was 15): keeps each goal's run inside one 10-minute foreground run
    # now that studies add finalists; the pick is always included.
    "sim2_other_model_n": 10,
    # Gap-flag field: the finalists + this many stage-2 builds spread over its ranking.
    "sim2_field_extra": 30,
    # The vim curve: an item is "on" it when (stats at vim rates + measured
    # passive worth) / price is within this band of 1; above = over, below = under.
    "sim2_curve_band": 0.1,
    # The grid's enemy damage mixes and their weights (Muzzy's matches): this file,
    # written by the damage-mix research (notes/sim2/damage_mix.md). Never hard-coded.
    "sim2_damage_mix_file": "data/damage_mix.json",
    # Item studies (goal "study" + Glory when the pool has it): this many best
    # stage-2 builds with the item, and without it, join the grid.
    "sim2_study_n": 4,
}


# ---------------------------------------------------------------- Parasite
# Sim 2.0 (d), tools/parasite.py. Numbers: data/parasite.json.
KNOBS.update({
    # Fire stacks: a new stack resets the 3 s of the whole pile (True) or each
    # stack keeps its own 3 s (False). GAME FILES (modifier_Parasite_Fire,
    # OnStackModifier: IncrementStackCount + ResetDuration) -> True.
    "parasite_fire_refresh": True,
    # Mortal Strike (50% less healing) while the fire is on the jungler.
    # GAME FILES: the fire debuff requests modifier_StatusEffect_MortalStrike.
    "parasite_mortal_strike": True,
    # Hunter's +10% damage / kill heal / bonus vim on the Parasite. The role
    # checks IsCreep(target); whether the Parasite counts: UNSURE, assumed yes.
    "parasite_hunter": True,
    # "Safe" solo take: won with at least this share of max Health left
    # (room for an enemy jungler showing up). My call.
    "parasite_safe_hp_share": 0.25,
    # item slots in the bag (a full build = six items, items_search.py / report.py)
    "item_slots": 6,
    # Where he walks after the take (the lane middle is 109-119 m away).
    "parasite_walk_out_to": "lane-top",
    # The Parasite ignores stuns / roots / knockups / fear (GAME FILES:
    # modifier_Parasite_Passive.txt:351-405 makes it immune). True = the files
    # (default since step d2, 2026-12-22: a stage-1 bug fix). False = what-if
    # only: stuns push its next swing in the stage-1 solo fights (step d's
    # first table). The stage 2/3 team fights are immune whatever this says.
    "parasite_cc_immune": True,
    # Sim 2.0 (d2), stage 2/3 team fights (tools/parasite.py team_fight).
    # Players in one zone attack (Breath 5 m, an orb 4 m): the target + the
    # ones next to him. Our six are all melee, so they crowd the Parasite's
    # front (its basic reaches 8 m in a 280-degree cone; a melee basic is
    # 3.8 m): a 5 m circle on one of them covers about one neighbour. My call.
    "parasite_zone_crowd": 2,
    # Breath ticks a player in the zone takes (of 8, 0.5 s apart): 8 = he
    # stands and keeps hitting; a player who steps out at once takes ~2.
    "parasite_breath_ticks": 8,
    # Orbs show a danger circle 2 s before they land: True = everyone steps
    # out (no orb damage), False = nobody does.
    "parasite_orb_dodge": False,
    # Seconds from the 4th basic to the special (the files: "the next think";
    # the brain's think rate is not in them). My guess.
    "parasite_special_after_basic_s": 0.5,
    # Who stands nearest (and so takes every basic and the fire): "tankiest"
    # (most Health x Armor) or a shaper name.
    "parasite_front": "tankiest",
})


def knob(name):
    return KNOBS[name]


def well_vim(t):
    """Spirit Well vim earned by time t (s): worker k arrives at k x 15 s
    (k = 1..18) and pays 1.5 a minute from then on, per well."""
    every, n = KNOBS["well_worker_every_s"], KNOBS["well_max_workers"]
    worker_s = sum(max(0.0, t - every * k) for k in range(1, n + 1))
    return KNOBS["spirit_wells"] * KNOBS["well_vim_per_worker_min"] * worker_s / 60.0


def passive_vim(t):
    """Vim earned by time t (s) without killing anything: 100 a minute from
    1:00 (game files) + Spirit Well income (well_vim)."""
    base = KNOBS["passive_vim_per_min"] * max(0.0, t - KNOBS["passive_vim_start_s"]) / 60.0
    return base + well_vim(t)


def enemy_damage_split():
    """(physical multiplier, magic multiple) for the enemy in duels and ganks.
    Magic damage per second = magic multiple x its basic-attack damage per
    second; its basic attacks are scaled by the physical multiplier.
    enemy_magic_share None: (1, enemy_ability_dps_ratio), as before.
    Share s: the total stays what the default ratio gives (1 + ratio, i.e.
    2x the basic attacks at ratio 1) and is split (1 - s) physical, s magic,
    so 50/50 = today's enemy and only the mix moves."""
    ratio = KNOBS["enemy_ability_dps_ratio"]
    share = KNOBS.get("enemy_magic_share")
    if share is None:
        return 1.0, ratio
    share = min(max(float(share), 0.0), 1.0)
    total = 1.0 + ratio
    return total * (1.0 - share), total * share


# ---------------------------------------------------------------- Haste: the engine formula vs the old one
# The engine's Haste (g review, 2026-12-23) is the default above. The Haste
# the sim used from step (b) to step (g) is kept so every old path can still
# be reproduced byte for byte: run any tool with env DG_HASTE=old.
ENGINE_HASTE = {"haste_model": "ratio", "haste_cut_cap": None, "attack_speed_sum": True}
OLD_HASTE = {"haste_model": "flat_pct", "haste_cut_cap": 0.4, "attack_speed_sum": False}
if os.environ.get("DG_HASTE") == "old":
    KNOBS.update(OLD_HASTE)


# ---------------------------------------------------------------- the clock: the sim's old one vs real matches
# Value engine step 1 (2026-12-26, notes/VALUE-ENGINE-AUDIT.md). The knobs
# above give a jungler 17,100 Vim by 25:00; real ones have earned about
# 10,400 (after the start) and the median match ends before the 5th
# legendary. Run any tool with env DG_CLOCK=human for the measured clock;
# without it every old number comes out as before.
HUMAN_CLOCK_FILE = "data/human_clock.json"        # tools/audit/human_clock.mjs
HUMAN_MIX_FILE = "data/damage_mix_human.json"     # tools/audit/damage_mix.mjs


def human_clock():
    """The knobs of the measured clock. Only what comes after 10:00 is
    replaced: up to there the sim's own first clears already earn what
    people earn (3,300-3,950 Vim at 10:00 against 3,610)."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, HUMAN_CLOCK_FILE), encoding="utf-8") as f:
        data = json.load(f)
    at = {c["min"]: c for c in data["clock"]}
    vim = lambda m: at[m]["vim"] - data["start_vim"]             # what he can put into items after the start
    later = [m for m in range(15, 41, 5) if m in at]
    anchor = lambda t: {"t": t, "level": min(18, at[t // 60]["level"]), "kills": at[t // 60]["last_hits"],
                        "other_vim": max(0, vim(t // 60) - 2850)}        # one legendary is the item being measured
    return {"sim2_vim_after_10": [[m * 60, vim(m)] for m in later],
            "sim2_level_after_10": [[m * 60, min(18, at[m]["level"])] for m in later],
            "sim2_kills_after_10": [[m * 60, at[m]["last_hits"]] for m in later],
            "sim2_anchors": [anchor(a["t"]) for a in KNOBS["sim2_anchors"]],
            "sim2_match_minutes": list(data["match_minutes"]),
            "sim2_damage_mix_file": HUMAN_MIX_FILE}


if os.environ.get("DG_CLOCK") == "human":
    KNOBS.update(human_clock())


def haste_name():
    """'engine' / 'old' when the knobs are one of the two sets, else the model's name."""
    cur = {k: KNOBS.get(k) for k in ENGINE_HASTE}
    if cur == ENGINE_HASTE:
        return "engine"
    if cur == OLD_HASTE:
        return "old"
    return KNOBS.get("haste_model", "flat_pct")


def other_haste():
    """(name, knob overrides) of the Haste formula the what-if runs compare
    with. On the engine formula: the old set (OLD_HASTE). Otherwise the
    other model with everything else kept, exactly as before the g review
    (so the old paths stay byte for byte)."""
    if haste_name() == "engine":
        return "old", dict(OLD_HASTE)
    other = "ratio" if KNOBS["haste_model"] == "flat_pct" else "flat_pct"
    return other, {"haste_model": other}


def haste_text():
    """The Haste formula in use, for the reports."""
    cap = KNOBS.get("haste_cut_cap")
    capt = "no cooldown cap" if cap is None else f"cooldown cut capped at {cap:.0%}"
    return f"'{KNOBS['haste_model']}' ({capt}, attack speed {'one sum' if KNOBS.get('attack_speed_sum') else 'a product'})"
