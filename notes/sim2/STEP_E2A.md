# Sim 2.0 step (e2a): vision from wards + gank value v3 (2026-12-22)

Branch `dev/sim2-c`. Commits: aa7ead4 (ward data + WIP model) · 8c02885 (notice model, ways in, gank value v3) · b6d9680 (tests, table, write-up) · review fixes 5e30c45, 680cda4, 070b7dc, 48045f2, 92014d5, 1ada201, f2a304d, dc981d5 + the commit with this note's numbers.

## In one look
- The flat "ward chance" (human 50% / passive 70% / aggressive 20%) is replaced by a **vision model**: the enemy laners' real wards, kept up on cooldown, in smart spots.
- Ward numbers come from the game files (below). Every guess is in data/vision.json with its why, and in UNSURE.
- P(seen) now depends on **the lane, the camp he comes from, the minute and his speed**.
- **Human laners' wards see about 70% of ganks** at L3 (was 50%), 64-66% at L6.
  - With Nissa's pet on top, the share called off is 70-75% at L3 and 67-72% at L6.
- Passive laners: wards + Flask 81-85%; called off 83-87% (was 70%).
- Aggressive laners: **no ward before 3:30**, then 23-45%.
  - Each jungler now ganks at his own time for a level. 4 of 6 junglers reach L4 after 3:30, so their L4 ganks meet the first ward.
- He walks around a likely ward if it costs him at most 5 s. From one camp (ugger-wnw, top) that always gets him in unseen.
- **Gank value v3** adds what a gank buys and costs: the target's dash burnt, the target out of lane, our laners joining, his Health back on the walk out, and his walk time.
  - Every weight is a knob with a why.
  - The old value (v2, `net`) is still in every result.
- **Headline vs e1b** (after the review fixes):
  - Under v2, Freia is the best L6 ganker in 7 of 8 cells. Basko is best in human teams vs aggressive laners: Freia reaches L6 at 5:59, while the aggressive laners' first ward is still up for sure.
  - Under v3, Freia is best in 5 of 8 L6 cells. Viridian is best in bots vs aggressive; Basko in human teams vs aggressive and vs the e1 rule.
  - **Under v3 the rankings rest on one guess: our laners joining** (30% of ganks, up to 30% of the target's Health). With no join, Freia is best in 7 of 8. Muzzy will be asked about it (UNSURE, first line).
  - Ganks vs aggressive laners are worth **1.27x** under v3 (+0.079 vs +0.063). Without our laners joining they are worth about nothing (+0.006).
  - Under the e1 rule v3 stays negative (−0.042; v2 −0.071).
- Old results are byte-identical (proof at the end). Tests: 310 pass (279 + 31 in test_vision.py).
- Run it:
  - `python tools/vision.py`: the spots and P(seen) per camp and minute. `--build` rebuilds the tracked results/vision_plan.json (nothing else writes it).
  - `python tools/enemy_pools.py --table`: the gank table. `--vision flat --value v2` gives e1b's table.

## 1. Ward mechanics (game files)
- Files: `.scratch/dg_scripts/dis/ability_Item_Ward.txt` ([n] = the bytecode line of its main function).
- Every shaper has the ward (slot 1, F key): `ad_dump/PlayerClass/PlayerClass.json`.
  - 41 of the 42 PC_* have wardAbility = ability_Item_Ward.
  - The 42nd, PC_Outlaw (not in the roster), has ability_Outlaw_Passive_Ward with the same numbers (180 s / 15.8 m / 29 m / 3 s).
- **Cooldown 180 s** ([6]); modifier_Item_Ward_Cooldown duration 180 ([10]).
- **A ward lives 180 s** ([87] effectTimeOut 180). So one ward per player, and "on cooldown" = a ward always up.
- **Sight 29 m** ([91] visionRadius 29).
- **Thrown up to 15.8 m** ([19] range), on the ground.
- **Visible 3 s, then invisible** ([89] visibilityTimeOut 3; then SetStealthType FullyInvisible).
- **No cooldown reduction** ([63] hasteCoefficient 0, [73] static cooldown).
  - Patch 29 fixed loadout CDR on wards (data/sparks.json).
- **Can't be cleared in practice**:
  - it has a health bar and is targetable (NonPlayerClass wardskin_default);
  - but it is invisible, and no shop item reveals.
- Charges: none (one cast, one cooldown).
- The only vision item is the **Flask of Foresight**:
  - 150 Vim; lasts 240 s;
  - an eye turns yellow when an enemy shaper is within 36 m and red at 24 m, through fog and grass;
  - source: modifier_Item_Consumable_ForesightPotion [10], [47], [49].
  - 36 m is about the laner's own sight (35.3 m). So the Flask is **not an early warning**: it shows him in the gank brush (section 3).
- Two vision abilities are in the scripts but on no item. Not modelled:
  - ability_Item_Vision: 35 s cooldown, a 15 m reveal anywhere for 6 s;
  - ability_Item_Foresight: 75 s, an 8 s eye at 48/32 m.
- Kits that see:
  - Nissa's pet sits as a ward for 120 s (modifier_HighHuntress_Pet_Ward [11]). This is the presets' pet_vision_chance, kept.
  - Varion's E flare (30.89 m, 18-14 s cooldown, 10 m reveal for 5 s) is not counted.

## 2. The game's own ward spots
- The bots' ward rule holds **18 spots** named by the designers (MortalTopShroom, MortalBotTower, SpiritTopMid, ...).
  - File: condition_Bot_Ward, raw/3681D755-A3AD6CBB-000000000AB0416B.bin.
  - Disassembled in .scratch/dawngate-e2a/condition_Bot_Ward.txt.
- The bots never place a ward within 29 m of another ([16] wardSearchRadius). That is the sim's spacing.
- The sim uses the 18 spots as extra candidates and to name its picks. Not as behaviour (bots are dumb: Muzzy).
- None of the picks below is one of the 18. The nearest bot spots are 22-67 m away:
  - the bot spots sit at towers and the river;
  - the smart spots sit at his jungle exits.

## 3. The model (tools/vision.py, data/vision.json)
### Where the laners ward
- Each enemy laner has one ward, so each lane has two.
- **Candidate spots**: walkable ground every 2 m that the laner can reach. It walks up to walk_off_lane_m off the lane line, then throws up to 15.8 m.
  - The lane line runs from our outer Binding to their outer Binding through the lane middle.
  - The end at our tower is cut back by tower range (28 m) + walk_off_lane_m, so **no laner walks into our tower's range to ward**.
  - It may still throw a ward into that range: the human bottom ward lands 20.1 m from our outer tower, the aggressive one 22.4 m. That is legal in game.
  - Passive (own_half_only): only their half of the lane.
- **His ways in**: from each of his own-side camps whose nearest lane this is (top: 6 camps, bottom: 4).
  - The shortest walk, plus one way through each of 16 points just outside the laner's own sight (35.3 m round the lane middle). He can come in from any side.
  - The laners plan for every way that adds at most 5 s (detour_max_s at the roster's average speed).
- **What a ward sees**: the part of a way farther than 35.3 m from the lane middle, within 29 m of the ward, with no wall in between.
  - Closer than 35.3 m, the laner sees him anyway.
- **Does the laner notice?** A ward only warns if the laner looks.
  - notice = 1 − exp(−notice_rate × seconds shown).
  - Seconds shown = metres seen ÷ his speed.
- **The pick**: the two laners pick their spots together, as a **pair**.
  - Each pair is scored by how well it catches his least-seen way in from each camp, averaged over the camps.
  - Plus buff_weight per buff camp of his the pair sees.
  - Ties: more of the game's spots, then nearer the lane.
  - The first try picked one spot at a time. It left a free way round the first ward: from 4 of 6 top camps he got in at 0%.

### Over time
- up(t) = 0 before first_ward_s, 1 for the first ward's 180 s, then cooldown_use (the share of the time a ward is up).
- P(wards) = 1 − Π over the two wards (1 − up × notice).
- **The Flask** means "a laner sees him in the gank brush, so the gank is called off". It is a late catch, not an early warning.
  - Its chance = flask_chance × flask_brush_share.
  - flask_brush_share (knob, 1.0) = the share of his last 36 m that is brush or fog. We have no grass map, so all of it.
- P(seen) = 1 − (1 − P(wards)) × (1 − flask_chance × flask_brush_share).
- Nissa's pet is added on top, in enemy_pools, as in e1b.
- **The gank's time**: each jungler's own first reach of the level (his clear + second loop; vision.level_times).
  - L6: Petrus 5:49, Freia 5:59, Desecrator 6:36, Basko 6:39, Viridian 6:59, Salous 7:12.
  - The knob vision_time_by_level (the junglers' mean) is only the fallback when no jungler is given.

### The jungler's detour rule
- Wards are invisible, but he knows the smart spots and that they are kept up.
- Of the ways in that add at most **5 s** (detour_max_s), he takes the one least likely to be noticed (ties: the shorter).
- A detour costs his time in gank value v3 (seen or not).

### What the enemy knows about his camps
- `p_knows_camp(camp, t, preset)` = the chance a laner's ward sees him at that camp.
- **No smart laner ward sees any of his camps** (all presets, every minute). The spots that catch ganks are at his jungle exits, not on his buffs.
  - The nearest ward is 30.6 m from any of his camps; sight is 29 m.
  - The first (one-at-a-time) pick did put a human ward on buff-ugger-w. The pair pick gives that up for a second exit.
  - So news of his buffs has to come from somewhere else: the enemy jungler's wards (step e2b), or a higher buff_weight.

### Presets (data/vision.json, each value with its why)
| | human | passive | aggressive |
|---|---|---|---|
| first ward | 1:30 (first waves meet 1:28) | 1:00 (arrives in lane) | 3:30 (after the first trades) |
| ward up after the first | 95% | 97% | 60% |
| notices a ward | 0.5/s (minimap every 2 s) | 1.0/s | 0.25/s |
| walks off lane to ward | 20 m | 10 m, own half only | 25 m |
| buff weight | 0.5 | 0 | 0.5 |
| Flask of Foresight on | 0% | 25% | 0% |

- Passive's Flask 25%: each of the two laners keeps one up about 1/8 of the time.
  - That is one 150-Vim Flask per ~32 min each: about 5 Vim a minute, under 3% of a laner's income. A guess.

### The picks (world metres; distance off the lane)
| | top lane wards | bottom lane wards |
|---|---|---|
| human | (−102.9, 56.9) 13 m · (−63.5, 35.0) 29 m | (28.5, −96.3) 13 m · (74.4, −98.5) 25 m |
| passive | (−94.1, 67.9) 16 m · (−76.6, 43.8) 14 m | (43.8, −74.4) 15 m · (67.9, −91.9) 15 m |
| aggressive | same as human | (26.3, −94.1) 16 m · (56.9, −102.9) 14 m |

## 4. P(seen) per lane, camp and minute
- Wards + flask, his speed 11.25 m/s. "+3.4 s" = he takes a detour that long.

| his last camp → lane | human 2:35 (L3) | human 6:32 (L6) | passive L3 / L6 | aggressive L3 / L6 |
|---|---|---|---|---|
| buff-ugger-w → top | 0.70 | 0.66 | 0.84 / 0.82 | 0 / 0.27 |
| buff-fungus-sw → top | 0.54 | 0.51 | 0.25 / 0.25 (+3.4 s) | 0 / 0.19 |
| fungus-w → top | 0.37 | 0.35 | 0.76 / 0.74 | 0 / 0.12 |
| fungus-wsw → top | 0.56 | 0.53 | 0.25 / 0.25 (+3.4 s) | 0 / 0.20 |
| ugger-w → top | 0.63 | 0.60 | 0.84 / 0.82 (+2.3 s) | 0 / 0.24 |
| ugger-wnw → top | 0 (+3.7 s) | 0 (+3.7 s) | 0.25 / 0.25 (+3.7 s) | 0 / 0 (+3.7 s) |
| buff-fish-s → bottom | 0.68 | 0.65 | 0.85 / 0.83 | 0 / 0.23 |
| fish-s → bottom | 0.84 | 0.80 | 0.87 / 0.86 | 0 / 0.43 (+2.0 s) |
| fish-se → bottom | 0.68 | 0.65 | 0.85 / 0.83 | 0 / 0.23 |
| fungus-ssw → bottom | 0.82 | 0.78 | 0.88 / 0.86 | 0 / 0.36 |

- Not shown: "detours" of 0.0-0.1 s (ugger-w → top for human and aggressive; buff-fish-s → bottom for every preset). They are ways of the same length: harmless.
- 0.25 for passive = the Flask only (the wards see none of that way): a laner sees him in the gank brush.
- e1b's flat numbers for comparison: human 0.50, passive 0.70, aggressive 0.20, at every camp and minute.
- **Bottom is better warded than top**: 4 camps to cover, not 6.
- **His safest gank: from ugger-wnw into top.** A 3.7 s detour takes him round both wards, for every preset.

## 5. Gank value v3 (tools/enemy_pools.py v3_run, knobs v3_*)
- The currency stays e1b's: a share of the target's Health (a kill = +0.5, knob gank_kill_bonus).
- **The price of a second** (v3_prices) comes from the kill bonus:
  - a kill is worth its bounty (300 Vim) + the 55 s the target spends dead and walking back;
  - a laner's second = 3.0 Vim of farm + 5.6 XP (XP counted at 0.5 Vim);
  - so per_vim = 0.5 ÷ (300 + 55 × 5.8) = 0.00081;
  - a lane second = 0.0047; his clearing second (1.9 Vim + 5.3 XP) = 0.0037.
- Parts (each a knob):
  - **dmg / kill**: our laners join 30% of ganks (v3_our_laners_join), but **only ganks where he hit the target**. They add what he landed, at most 30% of the target's Health (v3_our_laners_damage). A kill when the total reaches 100%.
  - **hp**: his Health lost, minus his regen over the walk back.
  - **burn**: the target's dash cooldown left × a lane second × 0.5. Capped at 30 s. It can't step up without its dash. None if it recalls (the dash is back first).
  - **out**: the target out of lane, **only while it is beyond the wave's XP radius** (32.9 m, RewardsTuning radiusForMinionKillRewards).
    - It counts the part of its run past 32.9 m: going out (at most the chase) and walking back.
    - Below 35% Health it recalls. The recall is how it pays back the Health already counted in dmg, so it pays only what it is worth beyond that damage (dmg + recall = the bigger of the two).
    - Today that is nothing: a recall's 42 s is worth 0.20, and a target below 35% has lost at least 0.65.
  - **time**: his walk in and back, brush wait, chase and escape × his clearing second.
  - A called-off gank: the laner backs off 5 s; he loses the walk in and back.
- Summoner spells are not in the sim, so there is no summoner burn.

### Mean of the parts (every jungler × level × pool, wards + v3)
| preset | dmg | kill | hp | death | burn | out | time | **net3** | net (v2) |
|---|---|---|---|---|---|---|---|---|---|
| human | +0.151 | +0.014 | −0.094 | −0.001 | +0.002 | +0.017 | −0.073 | **+0.016** | +0.035 |
| passive | +0.079 | +0.008 | −0.034 | −0.000 | +0.001 | +0.020 | −0.068 | **+0.006** | +0.036 |
| aggressive | +0.451 | +0.053 | −0.341 | −0.002 | +0.000 | +0.008 | −0.090 | **+0.079** | +0.063 |
| e1 rule | +0.489 | +0.044 | −0.483 | −0.003 | +0.008 | +0.002 | −0.098 | **−0.042** | −0.071 |

### What v3 − v2 is made of
| preset | v3 − v2 | our laners join (net3 − net3 with join 0) | net3 with join 0 | out | time |
|---|---|---|---|---|---|
| human | −0.019 | +0.026 | −0.010 | +0.017 | −0.073 |
| passive | −0.030 | +0.013 | −0.007 | +0.020 | −0.068 |
| aggressive | +0.017 | +0.074 | +0.006 | +0.008 | −0.090 |
| e1 rule | +0.029 | +0.085 | −0.127 | +0.002 | −0.098 |

- **Walk time is the biggest cost after Health**: −0.07 to −0.10, about 20 s of his clearing.
- **Out of lane pays back only a little of it**: +0.002 to +0.020. Most targets stay near the wave, and a low target that recalls pays with its Health, not twice.
- **Our laners joining is the biggest gain**: +0.01 to +0.09. Without it, v3 is at or below zero for every preset except aggressive (+0.006).
- **Burn is tiny** (0 to +0.008): most targets don't dash in the chase, a dash counts 30 s at most, and none counts when the target recalls.

## 6. The gank table re-run: what moved vs e1b, and why
| preset | called off: e1b → e2a | net (v2): e1b → e2a | net3 (join 0) | kills: e1b → e2a | positive cells (of 36): e1b / e2a v2 / e2a v3 (join 0) |
|---|---|---|---|---|---|
| human | 0.56 → **0.72** | +0.054 → +0.035 | +0.016 (−0.010) | 1.3% → 0.9% | 32 / 32 / 22 (12) |
| passive | 0.74 → **0.85** | +0.063 → +0.036 | +0.006 (−0.007) | 1.1% → 0.7% | 36 / 36 / 18 (11) |
| aggressive | 0.30 → 0.30 | +0.062 → +0.063 | +0.079 (+0.006) | 4.1% → 3.8% | 22 / 22 / 23 (16) |
| e1 rule | 0 → 0 | −0.071 → −0.071 | −0.042 (−0.127) | 2.6% → 2.6% | 8 / 8 / 14 (3) |

### Why
- **Human and passive laners see more ganks** (72% / 85% called off, was 56% / 74%).
  - Smart spots on his jungle exits catch more than the old flat 50% / 70%.
  - Fewer ganks go in, so kills and values drop.
- **Aggressive laners: the same share called off as e1b (30%), for a different reason.**
  - No ward before 3:30, so every L3 gank and the L4 ganks of Freia and Petrus (3:13, 3:04) see only Nissa's pet.
  - Basko, Desecrator, Salous and Viridian reach L4 at 3:32-3:48: the first ward is up, and 43-54% are called off.
  - At L6: 29-54% called off. Freia and Petrus (5:59, 5:49) still have the first ward up for sure; the others meet it up 60% of the time.
- **Under v3, aggressive ganks are worth 1.27x v2** (+0.079 vs +0.063).
  - Our laners joining adds +0.074. Out of lane (+0.008) doesn't cover his walk time (−0.090).
  - With join 0, aggressive ganks are +0.006: worth about nothing.
- **Under v3, the e1 rule stays negative** (−0.042, v2 −0.071).
  - Our laners joining adds +0.085; without it −0.127.
  - Out of lane is +0.002: under the e1 rule targets end low and recall, and a recall pays with the Health already counted.
- **Under v3, human and passive ganks are worth less than v2** (+0.016 / +0.006 vs +0.035 / +0.036).
  - 72% / 85% are called off, and each still costs his walk in and back (about −0.07).

### Who ganks best at L6: net (v2), net3 and net3 with no join, side by side
| pool, preset | net (v2) | net3 | net3, join 0 |
|---|---|---|---|
| bots, human | **Freia** +0.074 > Basko +0.061 | **Freia** +0.055 > Basko +0.049 | **Freia** +0.023 > Basko +0.016 |
| bots, passive | **Freia** +0.086 > Basko +0.053 | **Freia** +0.049 > Basko +0.024 | **Freia** +0.040 > Basko +0.008 |
| bots, aggressive | **Freia** +0.140 > Basko +0.105 | **Viridian** +0.153 > Freia +0.134 | **Freia** +0.094 > Viridian +0.063 |
| bots, e1 rule | **Freia** −0.041 > Basko −0.111 | **Freia** −0.024 > Viridian −0.067 | **Freia** −0.115 > Viridian −0.165 |
| human teams, human | **Freia** +0.095 > Basko +0.074 | **Freia** +0.0751 > Basko +0.0746 (a tie) | **Freia** +0.050 > Basko +0.045 |
| human teams, passive | **Freia** +0.077 > Basko +0.061 | **Freia** +0.044 > Viridian +0.040 | **Freia** +0.032 > Viridian +0.025 |
| human teams, aggressive | **Basko** +0.246 > Freia +0.193 | **Basko** +0.277 > Freia +0.199 | **Basko** +0.216 > Freia +0.149 |
| human teams, e1 rule | **Freia** +0.015 > Basko −0.054 | **Basko** +0.053 > Freia +0.043 | **Freia** −0.016 > Viridian −0.040 |

- v2: Freia best in 7 of 8. v3: Freia 5, Basko 2, Viridian 1. v3 with join 0: Freia 7, Basko 1.
- **Basko vs aggressive laners (human teams) beats Freia under every value.** Freia's L6 comes at 5:59, when the aggressive laners' first ward is still up for sure: 48% of her ganks are called off, 33% of Basko's.
- **Why Basko and Viridian gain under v3** (bots aggressive, human teams e1): our laners joining. Their mid-sized hits are the ones a join turns into kills.
  - It is not short ganks: Basko's time cost is the same as Freia's or bigger.
- Before 6, under v3: Freia is best at L3 and L4 in every human-team cell. In bots, Basko is best at L3 vs aggressive and under the e1 rule; Freia everywhere else.
- Petrus is still the worst ganker at L6 everywhere.
- **Step e2b: rank by net and net3 side by side**, until Muzzy has answered the join question.

### Best target (L6)
- bots: Zeri 23 of 24 (e1b and e2a v2) → 23 under v3 (+ Vex 1).
- human teams: Dibs 8 / Mina 7 / Viyana 7 / Fenmore 2 → under v3 Dibs 9 / Viyana 7 / Mina 6 / Fenmore 2.

### What-ifs (human preset, both pools, every team): called off / net3
| change | Basko L3 | Basko L6 | Freia L3 | Freia L6 |
|---|---|---|---|---|
| default | 0.72 / +0.037 | 0.69 / +0.071 | 0.71 / +0.072 | 0.68 / +0.072 |
| notice 0.25/s | 0.50 / +0.101 | 0.48 / +0.148 | 0.49 / +0.160 | 0.47 / +0.147 |
| notice 1.0/s | 0.91 / −0.018 | 0.87 / +0.004 | 0.91 / −0.005 | 0.87 / +0.006 |
| Flask 25% | 0.79 / +0.017 | 0.77 / +0.042 | 0.78 / +0.044 | 0.76 / +0.044 |
| first ward 3:00 | **0.10 / +0.216** | 0.69 / +0.071 | **0.10 / +0.315** | 0.71 / +0.061 |

- **The first-ward time is the biggest lever**: a gank before the first ward is worth 4-6x one after it.
- **The laner's attention is the second**: notice 0.25 → 1.0 moves called-off ganks from 47-50% to 87-91%.
- Minute (Freia L6): 0.71 called off at 2:00 and 4:00; 0.68 at 8:00 and 12:00. After the first ward it is up 95% of the time, not 100%.
- First ward 3:00 moves Freia's L6 too (0.68 → 0.71): her L6 at 5:59 is inside that first ward's 180 s.

## What moved in the review fixes, and why (mean per preset, every jungler × level × pool)
| Fix | human | passive | aggressive | e1 rule | Why |
|---|---|---|---|---|---|
| A1 our laners join only ganks he landed, adding at most what he landed | net3 −0.003 | −0.002 | −0.004 | −0.015 | before, a gank that hit nothing got +0.3 of the target's Health from our laners; few ganks land nothing, so it moves little |
| A3 each jungler's own time for a level | 0 | 0 | called off 0.20 → 0.30; net −0.007; net3 −0.025 | 0 | 4 junglers reach L4 after the first ward (3:30); Freia and Petrus reach L6 while it is still up for sure |
| A4 the Flask = "sees him in the brush" | 0 | 0 | 0 | 0 | the same maths with flask_brush_share 1.0; now it says what it means |
| A5 out only beyond the XP radius; a recall pays max(damage, recall); no burn on a recall | net3 −0.020 (out −0.020) | −0.011 (−0.011) | −0.063 (−0.061) | −0.066 (−0.064) | a target near the wave still gets its XP; a recall pays back Health already counted |
| A2, A6-A8, B1, B3, B7: tests, docs, errors, cache | 0 | 0 | 0 | 0 | no number moves |

- Headline before → after:
  - aggressive v3 2.4x → **1.27x** v2;
  - e1 rule under v3 +0.040 → **−0.042** (still negative);
  - v3 best at L6: Basko 3 / Freia 5 → Freia 5 / Basko 2 / Viridian 1;
  - v3 positive cells: human 30 → 22, passive 25 → 18, aggressive 31 → 23, e1 23 → 14.
- v2 (`net`) moved only in 12 aggressive rows (A3): L4 for Basko, Desecrator, Salous, Viridian; L6 for Freia, Petrus.
- Sections 3 and 4 (vision.py's report) didn't move: byte-identical to before the fixes.

## UNSURE
- **Our laners join 30% of ganks, for up to 30% of the target's Health**: a guess, and **the lever the v3 rankings rest on**.
  - With it at 0: Freia best at L6 in 7 of 8 cells; v3 at or below zero for every preset but aggressive.
  - Muzzy will be asked: how often do his laners follow up a gank, and for how much?
- **Tall grass**: no grass map. Walls block a ward's sight; grass doesn't.
- **The Flask's brush share** (flask_brush_share 1.0): all of his last 36 m counted as brush or fog, for want of a grass map.
- **Ward ready at 0:00**: no file says. The presets set the first ward time.
- **First-ward times** (1:30 / 1:00 / 3:30): guesses from the wave timing. The biggest vision lever.
  - Aggressive's 3:30 sits among the junglers' L4 times (3:04-3:48): which L4 ganks meet a ward hangs on it.
- **The laner's attention** (notice_rate_per_s 0.5 / 1.0 / 0.25): a guess per preset. The second biggest vision lever.
- **cooldown_use** (0.95 / 0.97 / 0.6) and **walk_off_lane_m** (20 / 10 / 25): guesses.
- **Flask chance** (0 / 25% / 0): guesses.
- **The laners know his ways in and pick the best pair**: that is a strong laner. A weaker one would take the game's own spots (bots) or one spot each.
- **He knows the smart spots** (the detour rule), though he can't see the wards. The 5 s is a guess (two auto-attacks of farming).
- **The ways in**: 16 points round the lane. More points could find a few more detours.
- **v3 prices**: XP at 0.5 Vim; a kill = 300 Vim + 55 s; a laner's second = 3.0 Vim + 5.6 XP; his = 1.9 Vim + 5.3 XP.
  - From the e1/e1b knobs and the bot logs. Not checked against human games.
- **Out of lane**: the target is taken to run away at the roster's speed.
  - A chase inside the 32.9 m radius pays nothing, however long.
  - A chase that drives it farther out still pays: about two lane seconds per second it runs past 32.9 m, against one of his. A price call.
- **Burn**: dash only (summoners are not in the sim), at most 30 s, half a lane second per second; none on a recall.
- **Recall below 35% Health**: a guess.
- **Not counted**: Varion's flare, and the enemy jungler's wards (step e2b).
- **The detour doesn't change the fight**: he arrives the same way (the approach and the chase are e1b's).
- **The R policy (finisher / opener) is still picked by the v2 value**, so the v2 keys stay bit-identical.
- **His own lane's exposure is not in the preset P(seen)**. That is the last 35.3 m, which the laner sees anyway.
  - A gank seen in the open is e1b's approach model, used only by the e1 rule.

## For step (e2b)
### The hooks
```
enemy_pools.gank_value(setup, level, comp=None, lane=None, preset=None,
                       start_health=None, pool=None, n=None, seed=1,
                       seeds=4, cache=None, minute=None, from_camp=None)
```
- `minute`: the game time of the gank, in **minutes**. None = this jungler's own first reach of `level` (vision.seconds_for_level(level, setup)).
- `from_camp`: the camp he walks in from (it decides the lane and the walk). None = the route's last camp.
  - **His own side's camps only.** An enemy-side camp (a counter-jungle gank) raises a ValueError that says so. e2b adds counter-jungling.
- New keys:
  - `vision` (vision.p_seen's dict) and `minute`;
  - `net3`, `ev3`, `sd3`;
  - the v3 parts `v3_dmg v3_kill v3_hp v3_death v3_burn v3_out v3_time`.
- `net` / `ev` are still the v2 value.

```
vision.p_seen(lane, camp, t_seconds, preset, speed_mps=None)
  -> {p, p_wards, p_flask, up, detour_s, via, metres, way_seen_m}
vision.p_knows_camp(camp, t_seconds, preset) -> {p, by}
vision.plan(lane, preset) -> {wards, camps, ways, entries, score, ...}
vision.seconds_for_level(level, setup=None) -> seconds (the old name minute_for_level still works)
vision.level_times(setup) -> {level: seconds} (his clear + second loop)
vision.up(t_seconds, preset) -> share of time a laner's ward is up
enemy_pools.v3_prices() -> {per_vim, lane_s, jungle_s}
enemy_pools.v3_run(run, ctx) -> the v3 parts of one run
```
- Units: every vision `t` is in **seconds**; only gank_value's `minute=` is in minutes.
- Knobs:
  - `vision_model`: "wards" | "flat";
  - `gank_value_version`: "v3" | "v2";
  - `flask_brush_share`;
  - `v3_*`, each with its derivation in tools/knobs.py.
- p_knows_camp is 0 for every camp today (the nearest laner ward is 30.6 m away; sight 29 m). A tree that reads "the enemy doesn't know where I am" from it is reading the absence of the enemy jungler's wards, not a result.
- For the first-clear tree: call gank_value with `minute=` and `from_camp=` per node. The first-ward time decides whether a level-2/3 gank is worth it.
- A what-if that edits vision data rebuilds the plan into results/_cache/ (untracked). Only `python tools/vision.py --build` writes the tracked results/vision_plan.json.

## Proof old results are unchanged
- **e1b's review dump** (old-path clears, second loop, best_gank / run_gank, duels, every e1 kit gank and duel):
  - 781,163 bytes, sha256 80622a90…ca0f8, **old = new** (re-run after the review fixes).
- **The e2a review's gank_value dump** (.scratch/dawngate-e2a-review/mydump.py: 4 junglers × L2/3/4/6 × 4 presets × 3 lanes incl. Nissa + a 6-comp pool, plus gank_result with presets):
  - flat + v2, and flat + v3 (the parts/_mix path, v2 keys);
  - 279,986 bytes, sha256 66b4d06b…2606, **old = new, both modes** (re-run after the review fixes).
- **`--table --vision flat --value v2`**: text and JSON byte-identical to e1b's table (re-run after the review fixes).
- **Preset e1 rows under the new defaults** (wards + v3): 0 of their 690 v2 values (incl. per-target nets) differ from e1b's.
- **The mix of runs** equals e1b's `_pair_stats` bit for bit (test_mix_is_pair_stats_bit_for_bit).
- `test_gank_value_charges_vision_once` (e1b) now pins flat + v2, the path it was written for. Its wards version is `test_wards_drive_called_off`.
- Tests: **310 pass** (279 + 31 in tools/tests/test_vision.py).
  - The review's breaks that went unseen (no detour charge, Nissa's pet twice, from_camp ignored, walls ignored) each fail a test now.
  - So do: the old flat join, ev3 = net3 under e1, p_knows_camp always 0, the tracked plan written on a what-if, the key on raw bytes, no own-camp check, the mean level time, the Flask without its brush share, the old out formula, a burn on a recall, a recall paid in full.
