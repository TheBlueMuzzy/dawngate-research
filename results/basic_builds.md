# Basic builds for the six junglers (Sim 2.0 step g)

Made by `tools/basic_builds.py --report` from results/basic_builds/<goal>.json. Method and reading: notes/sim2/STEP_G.md.
Judge: duel 1, gank 1, reach 0.25. Tie threshold 0.04. 'mean' = the robustness grid's weighted mean score (0 = even with a shaper who spent the same vim on plain stats).
- **Search pick** = the two-stage search's robust pick. **Basic build** = the search pick after the swaps that win the whole grid by more than the tie (taken one at a time, re-tried after each).

| Jungler | Basic build (buy order, buy time) | grid mean | swaps taken | vs suggested | search pick |
|---|---|---|---|---|---|
| Basko | Conquest 8:38, Strife 12:03, Ambition 14:58, Judgement 17:53, Ruin 21:07, Justice 24:41 | +0.161 | 2: Fluidity -> Strife | +0.361 (beats it) | Conquest, Fluidity, Ambition, Judgement, Ruin, Justice |
| Petrus | Judgement 7:16, Conquest 11:40, Fluidity 14:03, Ambition 17:08, Rage 19:52, Faith 22:57 | +0.159 | none | +0.273 (beats it) | Judgement, Conquest, Fluidity, Ambition, Rage, Faith |
| Salous | Judgement 8:03, Strife 11:49, Conquest 14:47, Ambition 17:45, Rampancy 20:23, Justice 24:01 | +0.124 | none | +0.194 (beats it) | Judgement, Strife, Conquest, Ambition, Rampancy, Justice |
| Freia | Ambition 7:55, Strife 11:41, Equilibrium 14:40, Voracity 18:00, Judgement 21:00, Valor 24:20 | +0.066 | 2: Fluidity -> Strife | +0.215 (beats it) | Ambition, Fluidity, Equilibrium, Voracity, Judgement, Valor |
| Desecrator | Destruction 8:50, Decay 12:28, Faith 15:26, Order 17:44, Oppression 20:43, Conquest 23:41 | +0.171 | climbed from step (g)'s build (seed): none | +0.188 (beats it) | Conquest, Strife, Fluidity, Faith, Equilibrium, Judgement |
| Viridian | Conquest 8:24, Ambition 12:17, Creation 14:53, Subjugation 18:09, Betrayal 21:44, Equilibrium 24:40 | +0.157 | none | +0.175 (beats it) | Conquest, Ambition, Creation, Subjugation, Betrayal, Equilibrium |

## Basko

- Pool: 51 items (data/item_pools.json). First back: nothing (all into legendaries); curves from the tree: ['camp:buff-ugger-w', 'pigs'].
- **Basic build: Conquest 8:38, Strife 12:03, Ambition 14:58, Judgement 17:53, Ruin 21:07, Justice 24:41** (grid mean +0.161, worst -0.061).
- Suggested: Glory, Rebirth, Subjugation, Adamance, Betrayal, Faith (grid mean -0.200, worst -0.594). Basic build - suggested = +0.361 vs tie 0.04: **beats it**.
- Search pick: Conquest, Fluidity, Ambition, Judgement, Ruin, Justice (grid mean +0.066, top share 98%; vs suggested +0.266, beats it). Identity: on-hit assassin.
- Seed check (g review), this run's search pick: Conquest, Fluidity, Ambition, Judgement, Ruin, Justice plays the grid at +0.066, -0.095 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), step g pass 1 pick: Conquest, Fluidity, Ambition, Judgement, Finesse, Justice plays the grid at +0.080, -0.081 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), step g final (pass 2): Conquest, Strife, Ambition, Judgement, Finesse, Justice plays the grid at +0.170, +0.009 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), the game's suggested build (data/suggested_builds.json): Glory, Rebirth, Subjugation, Adamance, Betrayal, Faith plays the grid at -0.200, -0.361 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), live guide (guide_data.py sim_builds['basko'], basko_his_build.json): Justice, Ambition, Subjugation, Rebirth, Conquest, Momentum plays the grid at -0.094, -0.255 vs the build climbed from the search pick (inside the tie or behind: not used)
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 3544 of 14,400,000; rank correlation -0.12 (all judged), -0.134 (top N).
- Swap round 1 from Conquest, Fluidity, Ambition, Judgement, Ruin, Justice: 270 swaps, 41 win at the centre (7 beat the tie); best on the grid: slot 2 Fluidity -> Strife +0.0949 -> **taken**
- Swap round 2 from Conquest, Strife, Ambition, Judgement, Ruin, Justice: 270 swaps, 58 win at the centre (0 beat the tie); best on the grid: slot 5 Ruin -> Destruction +0.0123 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 2 | 11:44 lv9 | Fluidity -> Valor | +0.0773 | +0.1041 | yes | 78% of the grid (mean +0.067); mix=magic-heavy (three or more magic shapers) 89%, mix=mixed (two magic shapers) 82%, mix=physical-heavy (one magic shaper) 67%, enemy=0.85 67%, enemy=1.0 72%, enemy=1.15 96%, timing=0.85 92%, timing=1.0 100% |
| 2 | 11:44 lv9 | Fluidity -> Strife | +0.0750 | +0.1401 | yes | 94% of the grid (mean +0.095); mix=magic-heavy (three or more magic shapers) 96%, mix=mixed (two magic shapers) 93%, mix=physical-heavy (one magic shaper) 93%, enemy=0.85 89%, enemy=1.0 92%, enemy=1.15 100%, timing=0.85 100%, timing=1.0 100%, timing=1.15 81% |
| 2 | 11:44 lv9 | Fluidity -> Destruction | +0.0700 | +0.1157 | yes | 87% of the grid (mean +0.070); mix=magic-heavy (three or more magic shapers) 93%, mix=mixed (two magic shapers) 85%, mix=physical-heavy (one magic shaper) 85%, enemy=0.85 74%, enemy=1.0 87%, enemy=1.15 100%, timing=0.85 100%, timing=1.0 100%, timing=1.15 61% |
| 2 | 11:44 lv9 | Fluidity -> Decay | +0.0673 | +0.1054 | yes | 83% of the grid (mean +0.078); mix=magic-heavy (three or more magic shapers) 89%, mix=mixed (two magic shapers) 82%, mix=physical-heavy (one magic shaper) 82%, enemy=0.85 73%, enemy=1.0 92%, enemy=1.15 85%, timing=0.85 100%, timing=1.0 96%, timing=1.15 54% |
| 2 | 11:44 lv9 | Fluidity -> Vengeance | +0.0508 | +0.1060 | yes | 56% of the grid (mean +0.051); mix=physical-heavy (one magic shaper) 70%, enemy=1.0 59%, enemy=1.15 67%, timing=0.85 100%, timing=1.0 60% |
| 2 | 11:44 lv9 | Fluidity -> Finesse | +0.0478 | -0.0313 | yes | 63% of the grid (mean +0.043); mix=magic-heavy (three or more magic shapers) 70%, mix=mixed (two magic shapers) 59%, mix=physical-heavy (one magic shaper) 63%, enemy=0.85 56%, enemy=1.0 61%, enemy=1.15 73%, timing=0.85 100%, timing=1.0 62% |
| 2 | 11:44 lv9 | Fluidity -> Rampancy | +0.0464 | +0.0691 | yes | 59% of the grid (mean +0.049); mix=magic-heavy (three or more magic shapers) 59%, mix=mixed (two magic shapers) 59%, mix=physical-heavy (one magic shaper) 59%, enemy=1.0 61%, enemy=1.15 83%, timing=0.85 100%, timing=1.0 53% |
| 2 | 11:44 lv9 | Fluidity -> Passion | +0.0399 | +0.0199 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Supremacy | +0.0372 | +0.0897 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Hostility | +0.0281 | +0.0260 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Preservation | +0.0249 | +0.0537 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Voracity | +0.0238 | +0.0304 | no | - |
| 5 | 20:47 lv13 | Ruin -> Voracity | +0.0206 | +0.0661 | no | 0% of the grid (mean +0.007) |
| 2 | 11:44 lv9 | Fluidity -> Betrayal | +0.0174 | -0.0385 | no | - |
| 1 | 8:38 lv7 | Conquest -> Decay | +0.0172 | -0.2319 | no | 32% of the grid (mean +0.026); enemy=1.15 53%, timing=0.85 67% |
| 2 | 11:44 lv9 | Fluidity -> Adamance | +0.0162 | -0.0531 | no | - |
| 5 | 20:47 lv13 | Ruin -> Decay | +0.0142 | +0.0602 | no | 0% of the grid (mean +0.011) |
| 2 | 11:44 lv9 | Fluidity -> Equilibrium | +0.0139 | -0.0728 | no | - |
| 5 | 20:47 lv13 | Ruin -> Preservation | +0.0126 | +0.0520 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Assimilation | +0.0124 | +0.0186 | no | - |
| 5 | 20:47 lv13 | Ruin -> Faith | +0.0120 | +0.0284 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Dominance | +0.0114 | -0.0355 | no | - |
| 5 | 20:47 lv13 | Ruin -> Valor | +0.0111 | +0.0177 | no | - |
| 5 | 20:47 lv13 | Ruin -> Order | +0.0083 | +0.0389 | no | - |
| 5 | 20:47 lv13 | Ruin -> Zeal | +0.0083 | +0.0232 | no | - |
| 6 | 24:21 lv15 | Justice -> Destruction | +0.0079 | +0.0259 | no | 0% of the grid (mean -0.000) |
| 2 | 11:44 lv9 | Fluidity -> Wisdom | +0.0076 | -0.0741 | no | - |
| 6 | 24:21 lv15 | Justice -> Hope | +0.0075 | +0.0243 | no | 0% of the grid (mean +0.001) |
| 5 | 20:47 lv13 | Ruin -> Equilibrium | +0.0073 | +0.0117 | no | - |
| 5 | 20:47 lv13 | Ruin -> Assimilation | +0.0070 | +0.0413 | no | - |
| 5 | 20:47 lv13 | Ruin -> Hope | +0.0063 | +0.0146 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Pain | +0.0057 | +0.0015 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Subjugation | +0.0048 | -0.1266 | no | - |
| 5 | 20:47 lv13 | Ruin -> Finesse | +0.0046 | +0.0095 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Glory | +0.0042 | +0.0207 | no | - |
| 1 | 8:38 lv7 | Conquest -> Destruction | +0.0023 | -0.0647 | no | 16% of the grid (mean +0.023) |
| 5 | 20:47 lv13 | Ruin -> Hostility | +0.0017 | +0.0268 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Creation | +0.0016 | -0.0485 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Rage | +0.0010 | -0.0279 | no | - |
| 6 | 24:21 lv15 | Justice -> Subjugation | +0.0006 | -0.0004 | no | - |
| 5 | 20:47 lv13 | Ruin -> Passion | +0.0004 | -0.0040 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (8:38): Conquest -> Decay +0.0172; grid: 32% of the grid (mean +0.026); enemy=1.15 53%, timing=0.85 67%
- slot 2 (11:44): Fluidity -> Valor +0.0773; grid: 78% of the grid (mean +0.067); mix=magic-heavy (three or more magic shapers) 89%, mix=mixed (two magic shapers) 82%, mix=physical-heavy (one magic shaper) 67%, enemy=0.85 67%, enemy=1.0 72%, enemy=1.15 96%, timing=0.85 92%, timing=1.0 100%
- slot 3 (14:38): Ambition -> Passion -0.0138; grid: 0% of the grid (mean -0.024)
- slot 4 (17:33): Judgement -> Valor -0.0087; grid: 1% of the grid (mean -0.003)
- slot 5 (20:47): Ruin -> Voracity +0.0206; grid: 0% of the grid (mean +0.007)
- slot 6 (24:21): Justice -> Destruction +0.0079; grid: 0% of the grid (mean -0.000)

## Petrus

- Pool: 44 items (data/item_pools.json). First back: ['Life', 'Might']; curves from the tree: ['pigs', 'camp:ugger-wnw', 'camp:buff-ugger-w', 'back'].
- **Basic build: Judgement 7:16, Conquest 11:40, Fluidity 14:03, Ambition 17:08, Rage 19:52, Faith 22:57** (grid mean +0.159, worst -0.095).
- Suggested: Adamance, Stability, Subjugation, Preservation, Judgement, Passion (grid mean -0.114, worst -0.389; holds items outside his pool). Basic build - suggested = +0.273 vs tie 0.04: **beats it**.
- Search pick: Judgement, Conquest, Fluidity, Ambition, Rage, Faith (grid mean +0.159, top share 100%; vs suggested +0.273, beats it). Identity: ability-combo assassin.
- Seed check (g review), step g pass 2 pick = final: Decay, Conquest, Fluidity, Faith, Order, Rampancy plays the grid at +0.168, +0.009 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), the game's suggested build (data/suggested_builds.json): Adamance, Stability, Subjugation, Conquest, Judgement, Passion plays the grid at -0.097, -0.256 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), live guide tab 'armor' (guide_data.py _tabs): Decay, Conquest, Ambition, Subjugation, Adamance, Defiance plays the grid at +0.134, -0.025 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), live guide tab 'scaling' (guide_data.py _tabs): Strife, Subjugation, Judgement, Decay, Faith, Rampancy plays the grid at +0.065, -0.094 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), live guide tab 'burst' (guide_data.py _tabs): Destruction, Judgement, Rage, Potency, Conquest, Divinity plays the grid at +0.143, -0.017 vs the build climbed from the search pick (inside the tie or behind: not used)
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 292 of 14,400,000; rank correlation -0.077 (all judged), -0.213 (top N).
- Swap round 1 from Judgement, Conquest, Fluidity, Ambition, Rage, Faith: 223 swaps, 0 win at the centre (0 beat the tie); best on the grid: slot 2 Conquest -> Decay +0.0215 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| - | - | no swap wins at the centre | - | - | - | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (7:16): Judgement -> Decay -0.0174; grid: 0% of the grid (mean -0.007)
- slot 2 (11:40): Conquest -> Decay -0.0065; grid: 33% of the grid (mean +0.021); timing=0.85 100%
- slot 3 (14:03): Fluidity -> Strife -0.0026; grid: 21% of the grid (mean +0.021); timing=0.85 63%
- slot 4 (17:08): Ambition -> Passion -0.0117; grid: 0% of the grid (mean +0.000)
- slot 5 (19:52): Rage -> Order -0.0056; grid: 0% of the grid (mean +0.001)
- slot 6 (22:57): Faith -> Order -0.0158; grid: 0% of the grid (mean -0.016)

## Salous

- Pool: 51 items (data/item_pools.json). First back: nothing (all into legendaries); curves from the tree: ['route:buff-fish-s,fish-se,fish-s,fungus-ssw,buff-fungus-sw,fungus-wsw,fungus-w,ugger-w,ugger-wnw,buff-ugger-w', 'camp:fungus-w', 'camp:buff-ugger-w', 'pigs', 'back'].
- **Basic build: Judgement 8:03, Strife 11:49, Conquest 14:47, Ambition 17:45, Rampancy 20:23, Justice 24:01** (grid mean +0.124, worst -0.124).
- Suggested: Vengeance, Passion, Betrayal, Ambition, Adamance, Preservation (grid mean -0.069, worst -0.356; holds items outside his pool). Basic build - suggested = +0.194 vs tie 0.04: **beats it**.
- Search pick: Judgement, Strife, Conquest, Ambition, Rampancy, Justice (grid mean +0.124, top share 99%; vs suggested +0.194, beats it). Identity: auto-attack assassin.
- Seed check (g review), step g pass 1 / 2 pick = final: Judgement, Conquest, Fluidity, Strife, Ambition, Justice plays the grid at +0.055, -0.069 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), the game's suggested build (data/suggested_builds.json): Vengeance, Passion, Betrayal, Ambition, Adamance, Conquest plays the grid at -0.066, -0.191 vs the build climbed from the search pick (inside the tie or behind: not used)
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 567441 of 14,400,000; rank correlation -0.001 (all judged), -0.013 (top N).
- Swap round 1 from Judgement, Strife, Conquest, Ambition, Rampancy, Justice: 260 swaps, 38 win at the centre (0 beat the tie); best on the grid: slot 6 Justice -> Faith +0.0064 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 5 | 20:23 lv13 | Rampancy -> Zeal | +0.0137 | +0.0245 | no | 0% of the grid (mean +0.004) |
| 6 | 24:01 lv15 | Justice -> Subjugation | +0.0131 | +0.0452 | no | 0% of the grid (mean +0.005) |
| 5 | 20:23 lv13 | Rampancy -> Subjugation | +0.0125 | +0.0105 | no | 0% of the grid (mean +0.006) |
| 5 | 20:23 lv13 | Rampancy -> Faith | +0.0124 | +0.0243 | no | - |
| 6 | 24:01 lv15 | Justice -> Faith | +0.0109 | +0.0352 | no | 0% of the grid (mean +0.006) |
| 6 | 24:01 lv15 | Justice -> Equilibrium | +0.0107 | +0.0347 | no | - |
| 6 | 24:01 lv15 | Justice -> Valor | +0.0100 | +0.0343 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Valor | +0.0098 | +0.0319 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Destruction | +0.0098 | +0.0201 | no | - |
| 6 | 24:01 lv15 | Justice -> Hope | +0.0083 | +0.0286 | no | - |
| 6 | 24:01 lv15 | Justice -> Pain | +0.0082 | +0.0246 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Hope | +0.0077 | +0.0155 | no | - |
| 6 | 24:01 lv15 | Justice -> Destruction | +0.0074 | +0.0252 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Equilibrium | +0.0072 | +0.0172 | no | - |
| 6 | 24:01 lv15 | Justice -> Hostility | +0.0071 | +0.0243 | no | - |
| 6 | 24:01 lv15 | Justice -> Zeal | +0.0071 | +0.0228 | no | - |
| 4 | 17:45 lv12 | Ambition -> Destruction | +0.0066 | +0.0155 | no | 0% of the grid (mean -0.002) |
| 6 | 24:01 lv15 | Justice -> Rage | +0.0066 | +0.0197 | no | - |
| 6 | 24:01 lv15 | Justice -> Glory | +0.0063 | +0.0202 | no | - |
| 6 | 24:01 lv15 | Justice -> Potency | +0.0059 | +0.0202 | no | - |
| 6 | 24:01 lv15 | Justice -> Supremacy | +0.0058 | +0.0185 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Order | +0.0057 | +0.0099 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Hostility | +0.0057 | +0.0460 | no | - |
| 3 | 14:47 lv10 | Conquest -> Destruction | +0.0049 | +0.0063 | no | 0% of the grid (mean -0.004) |
| 4 | 17:45 lv12 | Ambition -> Subjugation | +0.0049 | -0.0101 | no | 0% of the grid (mean -0.002) |
| 6 | 24:01 lv15 | Justice -> Wisdom | +0.0038 | +0.0128 | no | - |
| 4 | 17:45 lv12 | Ambition -> Equilibrium | +0.0026 | -0.0115 | no | - |
| 4 | 17:45 lv12 | Ambition -> Zeal | +0.0021 | -0.0329 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Potency | +0.0018 | +0.0054 | no | - |
| 6 | 24:01 lv15 | Justice -> Order | +0.0018 | +0.0041 | no | - |
| 6 | 24:01 lv15 | Justice -> Vengeance | +0.0015 | +0.0048 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Rage | +0.0012 | +0.0032 | no | - |
| 6 | 24:01 lv15 | Justice -> Rebirth | +0.0012 | +0.0043 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Fluidity | +0.0009 | -0.0269 | no | - |
| 6 | 24:01 lv15 | Justice -> Creation | +0.0004 | +0.0003 | no | - |
| 6 | 24:01 lv15 | Justice -> Passion | +0.0004 | +0.0009 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Wisdom | +0.0002 | +0.0151 | no | - |
| 5 | 20:23 lv13 | Rampancy -> Passion | +0.0000 | +0.0076 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (8:03): Judgement -> Supremacy -0.0432; grid: 0% of the grid (mean -0.056)
- slot 2 (11:49): Strife -> Decay -0.0110; grid: 0% of the grid (mean -0.013)
- slot 3 (14:47): Conquest -> Destruction +0.0049; grid: 0% of the grid (mean -0.004)
- slot 4 (17:45): Ambition -> Destruction +0.0066; grid: 0% of the grid (mean -0.002)
- slot 5 (20:23): Rampancy -> Zeal +0.0137; grid: 0% of the grid (mean +0.004)
- slot 6 (24:01): Justice -> Subjugation +0.0131; grid: 0% of the grid (mean +0.005)

## Freia

- Pool: 51 items (data/item_pools.json). First back: ['Hunger', 'Clarity']; curves from the tree: ['camp:buff-ugger-w', 'pigs'].
- **Basic build: Ambition 7:55, Strife 11:41, Equilibrium 14:40, Voracity 18:00, Judgement 21:00, Valor 24:20** (grid mean +0.066, worst -0.149).
- Suggested: Adamance, Ambition, Ruin, Betrayal, Finesse, Rebirth (grid mean -0.149, worst -0.415). Basic build - suggested = +0.215 vs tie 0.04: **beats it**.
- Search pick: Ambition, Fluidity, Equilibrium, Voracity, Judgement, Valor (grid mean +0.024, top share 100%; vs suggested +0.174, beats it). Identity: auto-attack glass cannon with sustain.
- Seed check (g review), this run's search pick: Ambition, Fluidity, Equilibrium, Voracity, Judgement, Valor plays the grid at +0.024, -0.041 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), step g pass 1 / 2 pick: Fluidity, Ambition, Faith, Strife, Equilibrium, Judgement plays the grid at -0.011, -0.077 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), step g final (pass 2): Decay, Ambition, Faith, Strife, Equilibrium, Judgement plays the grid at +0.042, -0.024 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), the game's suggested build (data/suggested_builds.json): Adamance, Ambition, Ruin, Betrayal, Finesse, Rebirth plays the grid at -0.149, -0.215 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), live guide (guide_data.py sim_builds['freia'], freia_last_slot.json): Voracity, Ambition, Creation, Justice, Zeal, Rebirth plays the grid at -0.077, -0.143 vs the build climbed from the search pick (inside the tie or behind: not used)
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 761373 of 14,400,000; rank correlation 0.058 (all judged), 0.011 (top N).
- Swap round 1 from Ambition, Fluidity, Equilibrium, Voracity, Judgement, Valor: 265 swaps, 14 win at the centre (0 beat the tie); best on the grid: slot 2 Fluidity -> Strife +0.0414 -> **taken**
- Swap round 2 from Ambition, Strife, Equilibrium, Voracity, Judgement, Valor: 265 swaps, 15 win at the centre (0 beat the tie); best on the grid: slot 6 Valor -> Faith +0.0099 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 2 | 11:21 lv9 | Fluidity -> Strife | +0.0362 | +0.0313 | no | 43% of the grid (mean +0.041); mix=magic-heavy (three or more magic shapers) 56%, enemy=1.15 57%, timing=0.85 92% |
| 2 | 11:21 lv9 | Fluidity -> Decay | +0.0190 | +0.1142 | no | 18% of the grid (mean +0.026); timing=0.85 54% |
| 4 | 17:40 lv12 | Voracity -> Faith | +0.0151 | +0.0051 | no | 3% of the grid (mean +0.003) |
| 2 | 11:21 lv9 | Fluidity -> Rampancy | +0.0126 | +0.0428 | no | - |
| 2 | 11:21 lv9 | Fluidity -> Faith | +0.0067 | -0.1675 | no | - |
| 4 | 17:40 lv12 | Voracity -> Strife | +0.0058 | +0.0066 | no | 0% of the grid (mean -0.005) |
| 2 | 11:21 lv9 | Fluidity -> Conquest | +0.0036 | +0.0553 | no | - |
| 3 | 14:20 lv10 | Equilibrium -> Strife | +0.0033 | +0.0429 | no | 10% of the grid (mean -0.005) |
| 3 | 14:20 lv10 | Equilibrium -> Decay | +0.0033 | +0.0848 | no | 4% of the grid (mean -0.015) |
| 2 | 11:21 lv9 | Fluidity -> Creation | +0.0030 | -0.0303 | no | - |
| 5 | 20:40 lv13 | Judgement -> Creation | +0.0022 | -0.0127 | no | 0% of the grid (mean -0.013) |
| 6 | 24:00 lv15 | Valor -> Faith | +0.0020 | +0.0043 | no | 0% of the grid (mean +0.001) |
| 4 | 17:40 lv12 | Voracity -> Rampancy | +0.0004 | -0.0166 | no | - |
| 4 | 17:40 lv12 | Voracity -> Decay | +0.0004 | -0.0060 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (7:55): Ambition -> Decay -0.0386; grid: 4% of the grid (mean -0.030)
- slot 2 (11:21): Fluidity -> Strife +0.0362; grid: 43% of the grid (mean +0.041); mix=magic-heavy (three or more magic shapers) 56%, enemy=1.15 57%, timing=0.85 92%
- slot 3 (14:20): Equilibrium -> Strife +0.0033; grid: 10% of the grid (mean -0.005)
- slot 4 (17:40): Voracity -> Faith +0.0151; grid: 3% of the grid (mean +0.003)
- slot 5 (20:40): Judgement -> Creation +0.0022; grid: 0% of the grid (mean -0.013)
- slot 6 (24:00): Valor -> Faith +0.0020; grid: 0% of the grid (mean +0.001)

## Desecrator

- Pool: 52 items (data/item_pools.json). First back: nothing (all into legendaries); curves from the tree: ['camp:fungus-w', 'pigs', 'back'].
- **Basic build: Destruction 8:50, Decay 12:28, Faith 15:26, Order 17:44, Oppression 20:43, Conquest 23:41** (grid mean +0.171, worst -0.010).
- Suggested: Equilibrium, Oppression, Decay, Chaos, Adamance, Subjugation (grid mean -0.018, worst -0.240; holds items outside his pool). Basic build - suggested = +0.188 vs tie 0.04: **beats it**.
- Search pick: Conquest, Strife, Fluidity, Faith, Equilibrium, Judgement (grid mean +0.082, top share 91%; vs suggested +0.099, beats it). Identity: auto-attack bruiser.
- Seed check (g review), step g pass 2 pick: Destruction, Fluidity, Faith, Order, Oppression, Conquest plays the grid at +0.098, +0.017 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), step g final (pass 2): Destruction, Decay, Faith, Order, Oppression, Conquest plays the grid at +0.171, +0.089 vs the build climbed from the search pick -> **beats the tie: the climb ran from it**
- Seed check (g review), the game's suggested build (data/suggested_builds.json): Equilibrium, Oppression, Decay, Destruction, Adamance, Subjugation plays the grid at +0.012, -0.070 vs the build climbed from the search pick (inside the tie or behind: not used)
  - taken: the climb from it ends at Destruction, Decay, Faith, Order, Oppression, Conquest (+0.171); it replaces Conquest, Strife, Fluidity, Faith, Equilibrium, Judgement (+0.082)
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 2874 of 14,400,000; rank correlation 0.248 (all judged), 0.214 (top N).
- Swap round 1 from Destruction, Decay, Faith, Order, Oppression, Conquest: 261 swaps, 3 win at the centre (0 beat the tie); best on the grid: slot 6 Conquest -> Equilibrium +0.0031 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 3 | 14:07 lv10 | Fluidity -> Order | +0.0435 | +0.1108 | yes | 38% of the grid (mean +0.034); mix=physical-heavy (one magic shaper) 100% |
| 1 | 8:05 lv7 | Conquest -> Decay | +0.0321 | +0.1249 | no | 33% of the grid (mean +0.030); enemy=1.15 67%, timing=0.85 67% |
| 3 | 14:07 lv10 | Fluidity -> Destruction | +0.0244 | -0.1317 | no | 41% of the grid (mean +0.037); enemy=1.15 53%, timing=0.85 100% |
| 3 | 14:07 lv10 | Fluidity -> Glory | +0.0242 | -0.0607 | no | - |
| 1 | 8:05 lv7 | Conquest -> Preservation | +0.0178 | +0.0415 | no | 13% of the grid (mean +0.010) |
| 3 | 14:07 lv10 | Fluidity -> Rampancy | +0.0161 | -0.1024 | no | - |
| 3 | 14:07 lv10 | Fluidity -> Oppression | +0.0149 | -0.1108 | no | - |
| 5 | 20:03 lv13 | Equilibrium -> Order | +0.0130 | +0.0418 | no | 0% of the grid (mean +0.004) |
| 1 | 8:05 lv7 | Conquest -> Destruction | +0.0127 | +0.1411 | no | - |
| 3 | 14:07 lv10 | Fluidity -> Valor | +0.0087 | -0.1565 | no | - |
| 1 | 8:05 lv7 | Conquest -> Glory | +0.0073 | +0.1399 | no | - |
| 3 | 14:07 lv10 | Fluidity -> Vengeance | +0.0072 | -0.1418 | no | - |
| 3 | 14:07 lv10 | Fluidity -> Decay | +0.0072 | -0.1586 | no | - |
| 3 | 14:07 lv10 | Fluidity -> Subjugation | +0.0059 | -0.1715 | no | - |
| 3 | 14:07 lv10 | Fluidity -> Ambition | +0.0049 | -0.1512 | no | - |
| 6 | 23:01 lv15 | Judgement -> Valor | +0.0041 | +0.0149 | no | 0% of the grid (mean -0.004) |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (8:05): Conquest -> Decay +0.0321; grid: 33% of the grid (mean +0.030); enemy=1.15 67%, timing=0.85 67%
- slot 2 (11:48): Strife -> Decay -0.0348; grid: 0% of the grid (mean -0.024)
- slot 3 (14:07): Fluidity -> Order +0.0435; grid: 38% of the grid (mean +0.034); mix=physical-heavy (one magic shaper) 100%
- slot 4 (17:05): Faith -> Valor -0.0180; grid: 0% of the grid (mean -0.024)
- slot 5 (20:03): Equilibrium -> Order +0.0130; grid: 0% of the grid (mean +0.004)
- slot 6 (23:01): Judgement -> Valor +0.0041; grid: 0% of the grid (mean -0.004)

## Viridian

- Pool: 51 items (data/item_pools.json). First back: nothing (all into legendaries); curves from the tree: ['camp:fungus-w', 'camp:buff-ugger-w', 'pigs', 'back'].
- **Basic build: Conquest 8:24, Ambition 12:17, Creation 14:53, Subjugation 18:09, Betrayal 21:44, Equilibrium 24:40** (grid mean +0.157, worst -0.148).
- Suggested: Conquest, Passion, Divinity, Rage, Adamance, Subjugation (grid mean -0.019, worst -0.479). Basic build - suggested = +0.175 vs tie 0.04: **beats it**.
- Search pick: Conquest, Ambition, Creation, Subjugation, Betrayal, Equilibrium (grid mean +0.157, top share 91%; vs suggested +0.175, beats it). Identity: auto-attack glass cannon with sustain.
- Seed check (g review), step g pass 2 pick: Conquest, Fluidity, Ambition, Equilibrium, Faith, Judgement plays the grid at +0.127, -0.030 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), step g final (pass 2): Conquest, Decay, Ambition, Equilibrium, Faith, Judgement plays the grid at +0.191, +0.034 vs the build climbed from the search pick (inside the tie or behind: not used)
- Seed check (g review), the game's suggested build (data/suggested_builds.json): Conquest, Passion, Divinity, Rage, Adamance, Subjugation plays the grid at -0.019, -0.175 vs the build climbed from the search pick (inside the tie or behind: not used)
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 12421 of 14,400,000; rank correlation 0.254 (all judged), 0.203 (top N).
- Swap round 1 from Conquest, Ambition, Creation, Subjugation, Betrayal, Equilibrium: 265 swaps, 21 win at the centre (0 beat the tie); best on the grid: slot 5 Betrayal -> Voracity +0.0179 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 5 | 21:44 lv14 | Betrayal -> Valor | +0.0207 | +0.0733 | no | 0% of the grid (mean +0.011) |
| 5 | 21:44 lv14 | Betrayal -> Voracity | +0.0194 | +0.0465 | no | 3% of the grid (mean +0.018) |
| 6 | 24:40 lv15 | Equilibrium -> Passion | +0.0188 | +0.0843 | no | 1% of the grid (mean +0.007) |
| 4 | 18:09 lv12 | Subjugation -> Passion | +0.0173 | -0.0108 | no | 1% of the grid (mean +0.005) |
| 5 | 21:44 lv14 | Betrayal -> Passion | +0.0168 | +0.0400 | no | - |
| 3 | 14:53 lv10 | Creation -> Passion | +0.0129 | +0.0009 | no | 1% of the grid (mean -0.004) |
| 5 | 21:44 lv14 | Betrayal -> Decay | +0.0126 | +0.0123 | no | - |
| 4 | 18:09 lv12 | Subjugation -> Rebirth | +0.0121 | -0.0166 | no | 0% of the grid (mean -0.014) |
| 5 | 21:44 lv14 | Betrayal -> Rebirth | +0.0104 | -0.0438 | no | - |
| 5 | 21:44 lv14 | Betrayal -> Judgement | +0.0103 | +0.0024 | no | - |
| 4 | 18:09 lv12 | Subjugation -> Faith | +0.0081 | -0.0058 | no | - |
| 5 | 21:44 lv14 | Betrayal -> Finesse | +0.0075 | -0.0068 | no | - |
| 3 | 14:53 lv10 | Creation -> Faith | +0.0069 | -0.0244 | no | 1% of the grid (mean +0.004) |
| 5 | 21:44 lv14 | Betrayal -> Supremacy | +0.0061 | -0.0029 | no | - |
| 6 | 24:40 lv15 | Equilibrium -> Order | +0.0059 | +0.0159 | no | 0% of the grid (mean -0.002) |
| 4 | 18:09 lv12 | Subjugation -> Order | +0.0055 | -0.0258 | no | - |
| 6 | 24:40 lv15 | Equilibrium -> Voracity | +0.0051 | +0.0252 | no | - |
| 6 | 24:40 lv15 | Equilibrium -> Adamance | +0.0036 | +0.0187 | no | - |
| 5 | 21:44 lv14 | Betrayal -> Rampancy | +0.0032 | +0.0206 | no | - |
| 3 | 14:53 lv10 | Creation -> Rebirth | +0.0009 | -0.0376 | no | - |
| 5 | 21:44 lv14 | Betrayal -> Vengeance | +0.0006 | +0.0024 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (8:24): Conquest -> Destruction -0.0140; grid: 11% of the grid (mean +0.013)
- slot 2 (12:17): Ambition -> Decay -0.0194; grid: 0% of the grid (mean -0.021)
- slot 3 (14:53): Creation -> Passion +0.0129; grid: 1% of the grid (mean -0.004)
- slot 4 (18:09): Subjugation -> Passion +0.0173; grid: 1% of the grid (mean +0.005)
- slot 5 (21:44): Betrayal -> Valor +0.0207; grid: 0% of the grid (mean +0.011)
- slot 6 (24:40): Equilibrium -> Passion +0.0188; grid: 1% of the grid (mean +0.007)

