# Sim 2.0 step (e2a): vision from wards + gank value v3 (2026-12-22)

Branch `dev/sim2-c`. Commits: aa7ead4 (ward data + WIP model) · 8c02885 (notice model, ways in, gank value v3) · the commit with this note (tests, table, write-up).

## In one look
- The flat "ward chance" (human 50% / passive 70% / aggressive 20%) is replaced by a **vision model**: the enemy laners' real wards, kept up on cooldown, in smart spots.
- Ward numbers come from the game files (below). Every guess is in data/vision.json with its why, and in UNSURE.
- P(seen) now depends on **the lane, the camp he comes from, the minute and his speed**.
- **Human laners see about 70% of ganks** at L3 (was 50%), 65-69% at L6.
- Passive laners see 83-87% (was 70%).
- Aggressive laners see **none before 3:30**, then 23-43%.
- He walks around a likely ward if it costs him at most 5 s. From one camp (ugger-wnw, top) that always gets him in unseen.
- **Gank value v3** adds what a gank buys and costs: the target's dash burnt, the target out of lane, our laners joining, his Health back on the walk out, and his walk time.
  - Every weight is a knob with a why.
  - The old value (v2, `net`) is still in every result.
- **Headline vs e1b**:
  - Under v2, Freia is still the best L6 ganker in every cell.
  - Under v3, Basko ties or passes her in 2 of the 8 L6 cells: human teams, human preset (tie) and human teams, e1 rule.
  - Ganks vs aggressive laners are worth **2.4x more** under v3. Those laners don't ward early, and they lose lane time.
- Old results are byte-identical (proof at the end). Tests: 297 pass (279 + 18 new).
- Run it:
  - `python tools/vision.py`: the spots and P(seen) per camp and minute. `--build` rebuilds results/vision_plan.json.
  - `python tools/enemy_pools.py --table`: the gank table. `--vision flat --value v2` gives e1b's table.

## 1. Ward mechanics (game files)
- Files: `.scratch/dg_scripts/dis/ability_Item_Ward.txt` ([n] = the bytecode line of its main function).
- Every shaper has the ward (slot 1, F key): `ad_dump/PlayerClass/PlayerClass.json` wardAbility = ability_Item_Ward for every PC_*.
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
  - The end at our tower is cut back by tower range (28 m) + walk_off_lane_m, so nobody wards under our tower.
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
- P(seen) = 1 − (1 − P(wards)) × (1 − flask_chance).
- Nissa's pet is added on top, in enemy_pools, as in e1b.

### The jungler's detour rule
- Wards are invisible, but he knows the smart spots and that they are kept up.
- Of the ways in that add at most **5 s** (detour_max_s), he takes the one least likely to be noticed (ties: the shorter).
- A detour costs his time in gank value v3 (seen or not).

### What the enemy knows about his camps
- `p_knows_camp(camp, t, preset)` = the chance a laner's ward sees him at that camp.
- **No smart laner ward sees any of his camps** (all presets, every minute). The spots that catch ganks are at his jungle exits, not on his buffs.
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
| Flask of Foresight | 0% | 25% | 0% |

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

- 0.25 for passive = the Flask only (the wards see none of that way).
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
  - **dmg / kill**: our laners join 30% of ganks (v3_our_laners_join) and add 30% of the target's Health (v3_our_laners_damage). A kill when that reaches 100%.
  - **hp**: his Health lost, minus his regen over the walk back.
  - **burn**: the target's dash cooldown left × a lane second × 0.5. Capped at 30 s. It can't step up without its dash.
  - **out**: the target out of lane.
    - Below 35% Health it recalls (channel + walk back).
    - Otherwise it loses the chase + its walk back.
  - **time**: his walk in and back, brush wait, chase and escape × his clearing second.
  - A called-off gank: the laner backs off 5 s; he loses the walk in and back.
- Summoner spells are not in the sim, so there is no summoner burn.

### Mean of the parts (every jungler × level × pool, wards + v3)
| preset | dmg | kill | hp | death | burn | out | time | **net3** | net (v2) |
|---|---|---|---|---|---|---|---|---|---|
| human | +0.154 | +0.014 | −0.094 | −0.001 | +0.002 | +0.037 | −0.073 | **+0.039** | +0.035 |
| passive | +0.081 | +0.008 | −0.034 | −0.000 | +0.001 | +0.031 | −0.068 | **+0.019** | +0.036 |
| aggressive | +0.518 | +0.059 | −0.389 | −0.003 | +0.002 | +0.077 | −0.093 | **+0.171** | +0.070 |
| e1 rule | +0.504 | +0.044 | −0.483 | −0.003 | +0.009 | +0.066 | −0.098 | **+0.040** | −0.071 |

- **Walk time is the biggest cost after Health**: −0.07 to −0.10, about 20 s of his clearing.
- **Out of lane pays it back**: +0.03 to +0.08.
- **Burn is tiny** (+0.002): most targets don't dash in the chase, and a dash counts 30 s at most.
- **Our laners joining** adds damage and makes a few kills.

## 6. The gank table re-run: what moved vs e1b, and why
| preset | called off: e1b → e2a | net (v2): e1b → e2a | net3 | kills: e1b → e2a | positive cells (of 36): e1b / e2a v2 / e2a v3 |
|---|---|---|---|---|---|
| human | 0.56 → **0.72** | +0.054 → +0.035 | +0.039 | 1.3% → 0.9% | 32 / 32 / 30 |
| passive | 0.74 → **0.85** | +0.063 → +0.036 | +0.019 | 1.1% → 0.7% | 36 / 36 / 25 |
| aggressive | 0.30 → **0.20** | +0.062 → +0.070 | **+0.171** | 4.1% → 4.1% | 22 / 22 / 31 |
| e1 rule | 0 → 0 | −0.071 → −0.071 | +0.040 | 2.6% → 2.6% | 8 / 8 / 23 |

### Why
- **Human and passive laners see more ganks** (72% / 85% called off, was 56% / 74%).
  - Smart spots on his jungle exits catch more than the old flat 50% / 70%.
  - Fewer ganks go in, so kills and values drop.
- **Aggressive laners see fewer** (20%, was 30%).
  - No ward before 3:30, so at L3 and L4 (2:35, 3:25) only Nissa's pet warns.
  - At L6 (6:32): 23-43%, with the ward up 60% of the time.
- **Under v3, aggressive ganks are worth 2.4x v2**: they go in, they deal damage, and the target loses lane time. The trade of Health is the same.
- **Under v3, the e1 rule turns positive** (+0.04 from −0.07): a gank that goes in pushes the target out of lane, and Health comes back on the walk out.
- **Under v3, passive ganks are worth less** (+0.019 from +0.036): 85% are called off, and each still costs his walk (about −0.07).

### Who ganks best
- **v2: Freia is best at L6 in every cell** (both pools, every preset), as in e1b.
- v2 before 6: unchanged from e1b, except bots + human preset L3/L4, where Basko and Freia now tie (+0.05).
- v3 at L6:
  - bots: Freia first in 3 of 4 presets. Human preset: Basko +0.08 = Freia +0.08.
  - human teams, human preset: Basko +0.10 = Freia +0.10.
  - human teams, e1 rule: **Basko +0.16** > Viridian +0.12 = Freia +0.12.
  - bots, aggressive: Freia +0.23, Viridian +0.22 (3rd under v2), Basko +0.20.
- Why Basko gains: his ganks are short (fast walk, short chase), so v3's time cost hurts him less. Freia's kills were already in v2.
- Petrus is still the worst ganker at L6 everywhere.

### Best target (L6)
- bots: Zeri 23 of 24 (e1b) → 22 under v3 (+ Vex 1, Amarynth 1).
- human teams: Dibs 8 / Mina 7 / Viyana 7 / Fenmore 2 → under v3 **Dibs 10** / Viyana 6 / Mina 5 / Fenmore 3.
- v3 raises every human-team target. The most: Viyana and Mikella (+0.09). The least: Mina (+0.03).

### What-ifs (human preset, both pools, every team): called off / net3
| change | Basko L3 | Basko L6 | Freia L3 | Freia L6 |
|---|---|---|---|---|
| default | 0.72 / +0.064 | 0.69 / +0.101 | 0.71 / +0.092 | 0.68 / +0.097 |
| notice 0.25/s | 0.50 / +0.150 | 0.48 / +0.200 | 0.49 / +0.196 | 0.47 / +0.188 |
| notice 1.0/s | 0.91 / −0.010 | 0.87 / +0.016 | 0.91 / +0.001 | 0.87 / +0.016 |
| Flask 25% | 0.79 / +0.038 | 0.77 / +0.065 | 0.78 / +0.059 | 0.76 / +0.062 |
| first ward 3:00 | **0.10 / +0.305** | 0.69 / +0.101 | **0.10 / +0.379** | 0.68 / +0.097 |

- **The first-ward time is the biggest lever**: a gank before the first ward is worth 3-4x one after it.
- **The laner's attention is the second**: notice 0.25 → 1.0 moves called-off ganks from 48% to 87-91%.
- Minute (Freia L6): 0.71 called off at 2:00 and 4:00; 0.68 at 8:00 and 12:00. After the first ward it is up 95% of the time, not 100%.

## UNSURE
- **Tall grass**: no grass map. Walls block a ward's sight; grass doesn't.
- **Ward ready at 0:00**: no file says. The presets set the first ward time.
- **First-ward times** (1:30 / 1:00 / 3:30): guesses from the wave timing. The biggest lever.
- **The laner's attention** (notice_rate_per_s 0.5 / 1.0 / 0.25): a guess per preset. The second biggest lever.
- **cooldown_use** (0.95 / 0.97 / 0.6) and **walk_off_lane_m** (20 / 10 / 25): guesses.
- **Flask chance** (0 / 25% / 0): guesses.
- **The laners know his ways in and pick the best pair**: that is a strong laner. A weaker one would take the game's own spots (bots) or one spot each.
- **He knows the smart spots** (the detour rule), though he can't see the wards. The 5 s is a guess (two auto-attacks of farming).
- **The ways in**: 16 points round the lane. More points could find a few more detours.
- **v3 prices**: XP at 0.5 Vim; a kill = 300 Vim + 55 s; a laner's second = 3.0 Vim + 5.6 XP; his = 1.9 Vim + 5.3 XP.
  - From the e1/e1b knobs and the bot logs. Not checked against human games.
- **Our laners join 30% of ganks for 30% of the target's Health**: a guess.
- **Burn**: dash only (summoners are not in the sim), at most 30 s, half a lane second per second.
- **Recall below 35% Health**: a guess.
- **Not counted**: Varion's flare, and the enemy jungler's wards (step e2b).
- **The detour doesn't change the fight**: he arrives the same way (the approach and the chase are e1b's).
- **The R policy (finisher / opener) is still picked by the v2 value**, so the v2 keys stay bit-identical.
- **The gank's minute comes from the level** (knob vision_time_by_level: the junglers' mean first reach of each level).
  - It is the same for every jungler. Step e2b's tree gives each jungler its own.
- **His own lane's exposure is not in the preset P(seen)**. That is the last 35.3 m, which the laner sees anyway.
  - A gank seen in the open is e1b's approach model, used only by the e1 rule.

## For step (e2b)
### The hooks
```
enemy_pools.gank_value(setup, level, comp=None, lane=None, preset=None,
                       start_health=None, pool=None, n=None, seed=1,
                       seeds=4, cache=None, minute=None, from_camp=None)
```
- `minute`: the game time of the gank (minutes). None = knob vision_time_by_level for `level`.
- `from_camp`: the camp he walks in from (it decides the lane and the walk). None = the route's last camp.
- New keys:
  - `vision` (vision.p_seen's dict) and `minute`;
  - `net3`, `ev3`, `sd3`;
  - the v3 parts `v3_dmg v3_kill v3_hp v3_death v3_burn v3_out v3_time`.
- `net` / `ev` are still the v2 value.

```
vision.p_seen(lane, camp, t, preset, speed_mps=None)
  -> {p, p_wards, p_flask, up, detour_s, via, metres, way_seen_m}
vision.p_knows_camp(camp, t, preset) -> {p, by}
vision.plan(lane, preset) -> {wards, camps, ways, entries, score, ...}
vision.minute_for_level(level) -> seconds
vision.up(t, preset) -> share of time a laner's ward is up
enemy_pools.v3_prices() -> {per_vim, lane_s, jungle_s}
enemy_pools.v3_run(run, ctx) -> the v3 parts of one run
```
- Knobs:
  - `vision_model`: "wards" | "flat";
  - `gank_value_version`: "v3" | "v2";
  - `v3_*`, each with its derivation in tools/knobs.py.
- For the first-clear tree: call gank_value with `minute=` and `from_camp=` per node. The first-ward time decides whether a level-2/3 gank is worth it.

## Proof old results are unchanged
- **e1b's review dump** (old-path clears, second loop, best_gank / run_gank, duels, every e1 kit gank and duel):
  - run with knobs `vision_model="flat"`, `gank_value_version="v2"`;
  - 781,163 bytes, sha256 80622a90…ca0f8, **old = new**.
- **Gank table v2 + gank_value dicts** (.scratch/dawngate-e2a/dump_table.py, made before any change):
  - flat + v2;
  - 195,268 bytes, sha256 7096fabe…eeaa, **old = new**.
- **Preset e1 rows under the new defaults** (wards + v3): all 576 old values are bit-identical with e1b's.
- **The mix of runs** equals e1b's `_pair_stats` bit for bit (test_mix_is_pair_stats_bit_for_bit).
- `test_gank_value_charges_vision_once` (e1b) now pins flat + v2, the path it was written for. Its wards version is `test_wards_drive_called_off`.
- Tests: **297 pass** (279 + 18 in tools/tests/test_vision.py).
