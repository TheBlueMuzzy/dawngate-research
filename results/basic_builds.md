# Basic builds for the six junglers (Sim 2.0 step g)

Made by `tools/basic_builds.py --report` from results/basic_builds/<goal>.json. Method and reading: notes/sim2/STEP_G.md.
Judge: duel 1, gank 1, reach 0.25. Tie threshold 0.04. 'mean' = the robustness grid's weighted mean score (0 = even with a shaper who spent the same vim on plain stats).
- **Search pick** = the two-stage search's robust pick. **Basic build** = the search pick after the swaps that win the whole grid by more than the tie (taken one at a time, re-tried after each).

| Jungler | Basic build (buy order, buy time) | grid mean | swaps taken | vs suggested | search pick |
|---|---|---|---|---|---|
| Basko | Conquest 8:37, Strife 12:03, Ambition 14:58, Judgement 17:53, Finesse 21:07, Justice 24:41 | +0.156 | 2: Fluidity -> Strife | +0.341 (beats it) | Conquest, Fluidity, Ambition, Judgement, Finesse, Justice |
| Petrus | Decay 7:16, Conquest 11:40, Fluidity 14:03, Faith 17:08, Order 19:32, Rampancy 22:16 | +0.156 | none | +0.281 (beats it) | Decay, Conquest, Fluidity, Faith, Order, Rampancy |
| Salous | Judgement 7:54, Conquest 12:03, Fluidity 14:22, Strife 17:02, Ambition 20:01, Justice 23:40 | +0.058 | none | +0.162 (beats it) | Judgement, Conquest, Fluidity, Strife, Ambition, Justice |
| Freia | Decay 7:56, Ambition 12:02, Faith 15:01, Strife 17:41, Equilibrium 20:41, Judgement 23:40 | +0.040 | 1: Fluidity -> Decay | +0.198 (beats it) | Fluidity, Ambition, Faith, Strife, Equilibrium, Judgement |
| Desecrator | Destruction 8:51, Decay 12:28, Faith 15:26, Order 17:45, Oppression 20:43, Conquest 23:41 | +0.152 | 2: Fluidity -> Decay | +0.186 (beats it) | Destruction, Fluidity, Faith, Order, Oppression, Conquest |
| Viridian | Conquest 8:24, Decay 12:17, Ambition 15:13, Equilibrium 18:09, Faith 21:05, Judgement 24:01 | +0.174 | 2: Fluidity -> Decay | +0.222 (beats it) | Conquest, Fluidity, Ambition, Equilibrium, Faith, Judgement |

## Basko

- Pool: 51 items (data/item_pools.json). First back: nothing (all into legendaries); curves from the tree: ['camp:buff-ugger-w', 'pigs'].
- **Basic build: Conquest 8:37, Strife 12:03, Ambition 14:58, Judgement 17:53, Finesse 21:07, Justice 24:41** (grid mean +0.156, worst -0.087).
- Suggested: Glory, Rebirth, Subjugation, Adamance, Betrayal, Faith (grid mean -0.185, worst -0.587). Basic build - suggested = +0.341 vs tie 0.04: **beats it**.
- Search pick: Conquest, Fluidity, Ambition, Judgement, Finesse, Justice (grid mean +0.065, top share 100%; vs suggested +0.251, beats it). Identity: auto-attack assassin.
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 2078 of 14,400,000; rank correlation -0.232 (all judged), -0.218 (top N).
- Swap round 1 from Conquest, Fluidity, Ambition, Judgement, Finesse, Justice: 270 swaps, 42 win at the centre (9 beat the tie); best on the grid: slot 2 Fluidity -> Strife +0.0901 -> **taken**
- Swap round 2 from Conquest, Strife, Ambition, Judgement, Finesse, Justice: 270 swaps, 0 win at the centre (0 beat the tie); best on the grid: slot 6 Justice -> Order -0.0001 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 2 | 11:44 lv9 | Fluidity -> Strife | +0.0921 | +0.0835 | yes | 99% of the grid (mean +0.090); mix=magic-heavy (three or more magic shapers) 100%, mix=mixed (two magic shapers) 100%, mix=physical-heavy (one magic shaper) 96%, enemy=0.85 96%, enemy=1.0 100%, enemy=1.15 100%, timing=0.85 100%, timing=1.0 100%, timing=1.15 96% |
| 2 | 11:44 lv9 | Fluidity -> Valor | +0.0719 | -0.0395 | yes | 72% of the grid (mean +0.064); mix=magic-heavy (three or more magic shapers) 74%, mix=mixed (two magic shapers) 74%, mix=physical-heavy (one magic shaper) 67%, enemy=1.0 74%, enemy=1.15 100%, timing=0.85 100%, timing=1.0 74% |
| 2 | 11:44 lv9 | Fluidity -> Decay | +0.0650 | -0.0066 | yes | 78% of the grid (mean +0.070); mix=magic-heavy (three or more magic shapers) 78%, mix=mixed (two magic shapers) 78%, mix=physical-heavy (one magic shaper) 78%, enemy=0.85 56%, enemy=1.0 78%, enemy=1.15 100%, timing=0.85 100%, timing=1.0 82%, timing=1.15 51% |
| 2 | 11:44 lv9 | Fluidity -> Destruction | +0.0623 | -0.0278 | yes | 70% of the grid (mean +0.060); mix=magic-heavy (three or more magic shapers) 70%, mix=mixed (two magic shapers) 70%, mix=physical-heavy (one magic shaper) 70%, enemy=1.0 78%, enemy=1.15 100%, timing=0.85 100%, timing=1.0 67% |
| 2 | 11:44 lv9 | Fluidity -> Rampancy | +0.0548 | +0.0086 | yes | 72% of the grid (mean +0.050); mix=magic-heavy (three or more magic shapers) 70%, mix=mixed (two magic shapers) 74%, mix=physical-heavy (one magic shaper) 70%, enemy=1.0 75%, enemy=1.15 96%, timing=0.85 100%, timing=1.0 64%, timing=1.15 52% |
| 2 | 11:44 lv9 | Fluidity -> Passion | +0.0454 | -0.1173 | yes | 66% of the grid (mean +0.055); mix=mixed (two magic shapers) 59%, mix=physical-heavy (one magic shaper) 96%, enemy=0.85 68%, enemy=1.0 50%, enemy=1.15 79%, timing=0.85 83%, timing=1.15 66% |
| 2 | 11:44 lv9 | Fluidity -> Preservation | +0.0428 | -0.0471 | yes | 50% of the grid (mean +0.042); mix=mixed (two magic shapers) 52%, mix=physical-heavy (one magic shaper) 67%, enemy=1.15 69%, timing=0.85 92% |
| 2 | 11:44 lv9 | Fluidity -> Voracity | +0.0404 | -0.0888 | yes | 67% of the grid (mean +0.046); mix=magic-heavy (three or more magic shapers) 63%, mix=mixed (two magic shapers) 63%, mix=physical-heavy (one magic shaper) 74%, enemy=1.0 61%, enemy=1.15 100%, timing=0.85 100%, timing=1.15 51% |
| 2 | 11:44 lv9 | Fluidity -> Vengeance | +0.0403 | -0.0201 | yes | 56% of the grid (mean +0.047); mix=mixed (two magic shapers) 52%, mix=physical-heavy (one magic shaper) 70%, enemy=1.15 83%, timing=0.85 100% |
| 2 | 11:44 lv9 | Fluidity -> Supremacy | +0.0355 | -0.0304 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Hostility | +0.0320 | -0.0950 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Equilibrium | +0.0248 | -0.1223 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Assimilation | +0.0228 | -0.1014 | no | - |
| 1 | 8:37 lv7 | Conquest -> Destruction | +0.0212 | -0.0608 | no | 6% of the grid (mean +0.012) |
| 1 | 8:37 lv7 | Conquest -> Supremacy | +0.0180 | -0.0412 | no | 5% of the grid (mean +0.010) |
| 2 | 11:44 lv9 | Fluidity -> Pain | +0.0177 | -0.0477 | no | - |
| 6 | 24:21 lv15 | Justice -> Rage | +0.0176 | +0.0464 | no | 0% of the grid (mean +0.006) |
| 5 | 20:47 lv13 | Finesse -> Destruction | +0.0169 | +0.0422 | no | 1% of the grid (mean +0.005) |
| 5 | 20:47 lv13 | Finesse -> Rage | +0.0164 | +0.0500 | no | 0% of the grid (mean +0.006) |
| 2 | 11:44 lv9 | Fluidity -> Betrayal | +0.0152 | -0.1719 | no | - |
| 1 | 8:37 lv7 | Conquest -> Decay | +0.0148 | -0.2012 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Subjugation | +0.0147 | -0.1778 | no | - |
| 3 | 14:38 lv10 | Ambition -> Strife | +0.0131 | -0.0146 | no | 1% of the grid (mean -0.006) |
| 6 | 24:21 lv15 | Justice -> Pain | +0.0125 | +0.0301 | no | 0% of the grid (mean -0.001) |
| 2 | 11:44 lv9 | Fluidity -> Glory | +0.0119 | -0.0889 | no | - |
| 6 | 24:21 lv15 | Justice -> Hostility | +0.0110 | +0.0356 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Rage | +0.0097 | -0.0753 | no | - |
| 5 | 20:47 lv13 | Finesse -> Passion | +0.0076 | +0.0273 | no | - |
| 6 | 24:21 lv15 | Justice -> Supremacy | +0.0073 | +0.0174 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Ruin | +0.0067 | -0.1660 | no | - |
| 6 | 24:21 lv15 | Justice -> Wisdom | +0.0058 | +0.0169 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Faith | +0.0051 | -0.3333 | no | - |
| 5 | 20:47 lv13 | Finesse -> Valor | +0.0051 | +0.0152 | no | - |
| 6 | 24:21 lv15 | Justice -> Passion | +0.0048 | +0.0135 | no | - |
| 5 | 20:47 lv13 | Finesse -> Decay | +0.0045 | +0.0532 | no | - |
| 6 | 24:21 lv15 | Justice -> Destruction | +0.0045 | +0.0125 | no | - |
| 5 | 20:47 lv13 | Finesse -> Voracity | +0.0035 | +0.0652 | no | - |
| 4 | 17:33 lv12 | Judgement -> Valor | +0.0034 | +0.0514 | no | 0% of the grid (mean -0.007) |
| 2 | 11:44 lv9 | Fluidity -> Adamance | +0.0021 | -0.2172 | no | - |
| 2 | 11:44 lv9 | Fluidity -> Wisdom | +0.0021 | -0.1929 | no | - |
| 5 | 20:47 lv13 | Finesse -> Rampancy | +0.0008 | +0.0057 | no | - |
| 6 | 24:21 lv15 | Justice -> Valor | +0.0002 | -0.0032 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (8:37): Conquest -> Destruction +0.0212; grid: 6% of the grid (mean +0.012)
- slot 2 (11:44): Fluidity -> Strife +0.0921; grid: 99% of the grid (mean +0.090); mix=magic-heavy (three or more magic shapers) 100%, mix=mixed (two magic shapers) 100%, mix=physical-heavy (one magic shaper) 96%, enemy=0.85 96%, enemy=1.0 100%, enemy=1.15 100%, timing=0.85 100%, timing=1.0 100%, timing=1.15 96%
- slot 3 (14:38): Ambition -> Strife +0.0131; grid: 1% of the grid (mean -0.006)
- slot 4 (17:33): Judgement -> Valor +0.0034; grid: 0% of the grid (mean -0.007)
- slot 5 (20:47): Finesse -> Destruction +0.0169; grid: 1% of the grid (mean +0.005)
- slot 6 (24:21): Justice -> Rage +0.0176; grid: 0% of the grid (mean +0.006)

## Petrus

- Pool: 44 items (data/item_pools.json). First back: ['Life', 'Might']; curves from the tree: ['pigs', 'camp:ugger-wnw', 'camp:buff-ugger-w', 'back'].
- **Basic build: Decay 7:16, Conquest 11:40, Fluidity 14:03, Faith 17:08, Order 19:32, Rampancy 22:16** (grid mean +0.156, worst -0.075).
- Suggested: Adamance, Stability, Subjugation, Preservation, Judgement, Passion (grid mean -0.126, worst -0.416; holds items outside his pool). Basic build - suggested = +0.281 vs tie 0.04: **beats it**.
- Search pick: Decay, Conquest, Fluidity, Faith, Order, Rampancy (grid mean +0.156, top share 100%; vs suggested +0.281, beats it). Identity: on-hit bruiser.
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 2585 of 14,400,000; rank correlation 0.076 (all judged), 0.017 (top N).
- Swap round 1 from Decay, Conquest, Fluidity, Faith, Order, Rampancy: 213 swaps, 8 win at the centre (0 beat the tie); best on the grid: slot 3 Fluidity -> Judgement +0.0350 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 3 | 14:03 lv10 | Fluidity -> Judgement | +0.0335 | -0.0387 | no | 40% of the grid (mean +0.035); enemy=1.15 78%, timing=0.85 75% |
| 6 | 22:16 lv14 | Rampancy -> Judgement | +0.0082 | +0.0272 | no | 0% of the grid (mean +0.013) |
| 2 | 11:40 lv9 | Conquest -> Judgement | +0.0042 | -0.0750 | no | 33% of the grid (mean +0.018); timing=0.85 100% |
| 5 | 19:32 lv13 | Order -> Judgement | +0.0039 | +0.0098 | no | 0% of the grid (mean -0.004) |
| 6 | 22:16 lv14 | Rampancy -> Destruction | +0.0035 | +0.0156 | no | 0% of the grid (mean +0.004) |
| 1 | 7:16 lv7 | Decay -> Judgement | +0.0021 | -0.0096 | no | 0% of the grid (mean -0.006) |
| 3 | 14:03 lv10 | Fluidity -> Preservation | +0.0004 | -0.0610 | no | 0% of the grid (mean +0.002) |
| 3 | 14:03 lv10 | Fluidity -> Glory | +0.0001 | -0.0186 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (7:16): Decay -> Judgement +0.0021; grid: 0% of the grid (mean -0.006)
- slot 2 (11:40): Conquest -> Judgement +0.0042; grid: 33% of the grid (mean +0.018); timing=0.85 100%
- slot 3 (14:03): Fluidity -> Judgement +0.0335; grid: 40% of the grid (mean +0.035); enemy=1.15 78%, timing=0.85 75%
- slot 4 (17:08): Faith -> Judgement -0.0110; grid: 0% of the grid (mean -0.015)
- slot 5 (19:32): Order -> Judgement +0.0039; grid: 0% of the grid (mean -0.004)
- slot 6 (22:16): Rampancy -> Judgement +0.0082; grid: 0% of the grid (mean +0.013)

## Salous

- Pool: 51 items (data/item_pools.json). First back: nothing (all into legendaries); curves from the tree: ['route:buff-fish-s,fish-se,fish-s,fungus-ssw,buff-fungus-sw,fungus-wsw,fungus-w,ugger-w,ugger-wnw,buff-ugger-w', 'camp:fungus-w', 'camp:buff-ugger-w', 'pigs', 'back'].
- **Basic build: Judgement 7:54, Conquest 12:03, Fluidity 14:22, Strife 17:02, Ambition 20:01, Justice 23:40** (grid mean +0.058, worst -0.225).
- Suggested: Vengeance, Passion, Betrayal, Ambition, Adamance, Preservation (grid mean -0.104, worst -0.392; holds items outside his pool). Basic build - suggested = +0.162 vs tie 0.04: **beats it**.
- Search pick: Judgement, Conquest, Fluidity, Strife, Ambition, Justice (grid mean +0.058, top share 100%; vs suggested +0.162, beats it). Identity: auto-attack assassin.
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 72475 of 14,400,000; rank correlation -0.032 (all judged), -0.033 (top N).
- Swap round 1 from Judgement, Conquest, Fluidity, Strife, Ambition, Justice: 270 swaps, 11 win at the centre (0 beat the tie); best on the grid: slot 3 Fluidity -> Destruction +0.0328 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 3 | 14:22 lv10 | Fluidity -> Destruction | +0.0234 | +0.0975 | no | 25% of the grid (mean +0.033) |
| 3 | 14:22 lv10 | Fluidity -> Subjugation | +0.0119 | +0.0370 | no | 29% of the grid (mean +0.028); timing=0.85 79% |
| 3 | 14:22 lv10 | Fluidity -> Valor | +0.0097 | +0.0419 | no | - |
| 3 | 14:22 lv10 | Fluidity -> Rampancy | +0.0095 | +0.0733 | no | - |
| 3 | 14:22 lv10 | Fluidity -> Equilibrium | +0.0066 | +0.0355 | no | - |
| 3 | 14:22 lv10 | Fluidity -> Faith | +0.0066 | +0.0607 | no | - |
| 6 | 23:40 lv15 | Justice -> Faith | +0.0057 | +0.0146 | no | 0% of the grid (mean +0.009) |
| 6 | 23:40 lv15 | Justice -> Valor | +0.0046 | +0.0135 | no | 0% of the grid (mean +0.007) |
| 6 | 23:40 lv15 | Justice -> Subjugation | +0.0036 | +0.0101 | no | - |
| 3 | 14:22 lv10 | Fluidity -> Order | +0.0027 | +0.0118 | no | - |
| 6 | 23:40 lv15 | Justice -> Hope | +0.0013 | +0.0026 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (7:54): Judgement -> Supremacy -0.0653; grid: 0% of the grid (mean -0.069)
- slot 2 (12:03): Conquest -> Destruction -0.0113; grid: 0% of the grid (mean +0.002)
- slot 3 (14:22): Fluidity -> Destruction +0.0234; grid: 25% of the grid (mean +0.033)
- slot 4 (17:02): Strife -> Rampancy -0.0084; grid: 0% of the grid (mean -0.009)
- slot 5 (20:01): Ambition -> Rampancy -0.0130; grid: 0% of the grid (mean -0.011)
- slot 6 (23:40): Justice -> Faith +0.0057; grid: 0% of the grid (mean +0.009)

## Freia

- Pool: 51 items (data/item_pools.json). First back: ['Hunger', 'Clarity']; curves from the tree: ['camp:buff-ugger-w', 'pigs'].
- **Basic build: Decay 7:56, Ambition 12:02, Faith 15:01, Strife 17:41, Equilibrium 20:41, Judgement 23:40** (grid mean +0.040, worst -0.160).
- Suggested: Adamance, Ambition, Ruin, Betrayal, Finesse, Rebirth (grid mean -0.159, worst -0.442). Basic build - suggested = +0.198 vs tie 0.04: **beats it**.
- Search pick: Fluidity, Ambition, Faith, Strife, Equilibrium, Judgement (grid mean -0.006, top share 100%; vs suggested +0.152, beats it). Identity: auto-attack bruiser.
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 168 of 14,400,000; rank correlation 0.148 (all judged), -0.091 (top N).
- Swap round 1 from Fluidity, Ambition, Faith, Strife, Equilibrium, Judgement: 265 swaps, 18 win at the centre (2 beat the tie); best on the grid: slot 1 Fluidity -> Decay +0.0462 -> **taken**
- Swap round 2 from Decay, Ambition, Faith, Strife, Equilibrium, Judgement: 265 swaps, 24 win at the centre (0 beat the tie); best on the grid: slot 4 Strife -> Rampancy +0.0204 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 1 | 6:31 lv6 | Fluidity -> Conquest | +0.0554 | +0.2257 | yes | 55% of the grid (mean +0.043); mix=magic-heavy (three or more magic shapers) 52%, mix=mixed (two magic shapers) 56%, mix=physical-heavy (one magic shaper) 56%, enemy=0.85 64%, enemy=1.0 52%, timing=0.85 82%, timing=1.0 53% |
| 1 | 6:31 lv6 | Fluidity -> Decay | +0.0502 | +0.2512 | yes | 57% of the grid (mean +0.046); mix=magic-heavy (three or more magic shapers) 56%, mix=mixed (two magic shapers) 56%, mix=physical-heavy (one magic shaper) 59%, enemy=1.0 56%, enemy=1.15 67%, timing=0.85 93%, timing=1.0 59% |
| 1 | 6:31 lv6 | Fluidity -> Finesse | +0.0354 | +0.1430 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Destruction | +0.0351 | +0.1615 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Valor | +0.0304 | +0.1143 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Preservation | +0.0253 | +0.1907 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Glory | +0.0233 | +0.1803 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Vengeance | +0.0174 | +0.1472 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Supremacy | +0.0151 | +0.1683 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Assimilation | +0.0148 | +0.1275 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Rampancy | +0.0134 | +0.0568 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Voracity | +0.0133 | +0.0413 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Hostility | +0.0089 | +0.1606 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Ruin | +0.0086 | +0.1264 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Justice | +0.0072 | +0.1067 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Betrayal | +0.0035 | +0.0417 | no | - |
| 1 | 6:31 lv6 | Fluidity -> Corruption | +0.0017 | +0.1030 | no | - |
| 6 | 23:00 lv15 | Judgement -> Valor | +0.0001 | +0.0022 | no | 0% of the grid (mean -0.009) |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (6:31): Fluidity -> Conquest +0.0554; grid: 55% of the grid (mean +0.043); mix=magic-heavy (three or more magic shapers) 52%, mix=mixed (two magic shapers) 56%, mix=physical-heavy (one magic shaper) 56%, enemy=0.85 64%, enemy=1.0 52%, timing=0.85 82%, timing=1.0 53%
- slot 2 (11:22): Ambition -> Rampancy -0.0326; grid: 0% of the grid (mean -0.041)
- slot 3 (14:21): Faith -> Valor -0.0077; grid: 3% of the grid (mean -0.005)
- slot 4 (17:01): Strife -> Rampancy -0.0008; grid: 0% of the grid (mean -0.008)
- slot 5 (20:01): Equilibrium -> Order -0.0053; grid: 0% of the grid (mean -0.001)
- slot 6 (23:00): Judgement -> Valor +0.0001; grid: 0% of the grid (mean -0.009)

## Desecrator

- Pool: 52 items (data/item_pools.json). First back: nothing (all into legendaries); curves from the tree: ['camp:fungus-w', 'pigs', 'back'].
- **Basic build: Destruction 8:51, Decay 12:28, Faith 15:26, Order 17:45, Oppression 20:43, Conquest 23:41** (grid mean +0.152, worst -0.040).
- Suggested: Equilibrium, Oppression, Decay, Chaos, Adamance, Subjugation (grid mean -0.034, worst -0.286; holds items outside his pool). Basic build - suggested = +0.186 vs tie 0.04: **beats it**.
- Search pick: Destruction, Fluidity, Faith, Order, Oppression, Conquest (grid mean +0.084, top share 95%; vs suggested +0.118, beats it). Identity: auto-attack glass cannon.
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 20 of 14,400,000; rank correlation 0.239 (all judged), 0.109 (top N).
- Swap round 1 from Destruction, Fluidity, Faith, Order, Oppression, Conquest: 261 swaps, 20 win at the centre (2 beat the tie); best on the grid: slot 2 Fluidity -> Decay +0.0679 -> **taken**
- Swap round 2 from Destruction, Decay, Faith, Order, Oppression, Conquest: 261 swaps, 1 win at the centre (0 beat the tie); best on the grid: slot 6 Conquest -> Equilibrium +0.0022 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 2 | 11:49 lv9 | Fluidity -> Decay | +0.0690 | +0.1756 | yes | 84% of the grid (mean +0.068); mix=magic-heavy (three or more magic shapers) 78%, mix=mixed (two magic shapers) 82%, mix=physical-heavy (one magic shaper) 93%, enemy=0.85 71%, enemy=1.0 86%, enemy=1.15 97%, timing=0.85 100%, timing=1.0 100%, timing=1.15 53% |
| 2 | 11:49 lv9 | Fluidity -> Strife | +0.0514 | +0.0871 | yes | 69% of the grid (mean +0.051); mix=magic-heavy (three or more magic shapers) 67%, mix=mixed (two magic shapers) 67%, mix=physical-heavy (one magic shaper) 74%, enemy=1.0 67%, enemy=1.15 100%, timing=1.0 100%, timing=1.15 71% |
| 2 | 11:49 lv9 | Fluidity -> Equilibrium | +0.0372 | +0.0820 | no | - |
| 2 | 11:49 lv9 | Fluidity -> Judgement | +0.0367 | +0.1061 | no | - |
| 2 | 11:49 lv9 | Fluidity -> Glory | +0.0316 | +0.1418 | no | - |
| 2 | 11:49 lv9 | Fluidity -> Rampancy | +0.0261 | +0.1434 | no | - |
| 2 | 11:49 lv9 | Fluidity -> Subjugation | +0.0202 | +0.0495 | no | - |
| 6 | 23:01 lv15 | Conquest -> Decay | +0.0119 | +0.0360 | no | 0% of the grid (mean +0.017) |
| 2 | 11:49 lv9 | Fluidity -> Ambition | +0.0102 | +0.0438 | no | - |
| 2 | 11:49 lv9 | Fluidity -> Vengeance | +0.0095 | +0.0759 | no | - |
| 2 | 11:49 lv9 | Fluidity -> Creation | +0.0079 | +0.0986 | no | - |
| 6 | 23:01 lv15 | Conquest -> Judgement | +0.0075 | +0.0228 | no | 0% of the grid (mean +0.008) |
| 2 | 11:49 lv9 | Fluidity -> Zeal | +0.0072 | -0.0188 | no | - |
| 6 | 23:01 lv15 | Conquest -> Equilibrium | +0.0049 | +0.0149 | no | - |
| 6 | 23:01 lv15 | Conquest -> Vengeance | +0.0017 | +0.0064 | no | - |
| 6 | 23:01 lv15 | Conquest -> Ambition | +0.0008 | +0.0023 | no | - |
| 6 | 23:01 lv15 | Conquest -> Subjugation | +0.0007 | +0.0033 | no | - |
| 2 | 11:49 lv9 | Fluidity -> Vibrance | +0.0004 | +0.0862 | no | - |
| 6 | 23:01 lv15 | Conquest -> Glory | +0.0002 | +0.0005 | no | - |
| 6 | 23:01 lv15 | Conquest -> Zeal | +0.0001 | +0.0002 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (8:51): Destruction -> Decay -0.0457; grid: 0% of the grid (mean -0.047)
- slot 2 (11:49): Fluidity -> Decay +0.0690; grid: 84% of the grid (mean +0.068); mix=magic-heavy (three or more magic shapers) 78%, mix=mixed (two magic shapers) 82%, mix=physical-heavy (one magic shaper) 93%, enemy=0.85 71%, enemy=1.0 86%, enemy=1.15 97%, timing=0.85 100%, timing=1.0 100%, timing=1.15 53%
- slot 3 (14:47): Faith -> Defiance -0.0164; grid: 16% of the grid (mean +0.001)
- slot 4 (17:05): Order -> Equilibrium -0.0116; grid: 0% of the grid (mean -0.006)
- slot 5 (20:03): Oppression -> Decay -0.0003; grid: 0% of the grid (mean +0.003)
- slot 6 (23:01): Conquest -> Decay +0.0119; grid: 0% of the grid (mean +0.017)

## Viridian

- Pool: 51 items (data/item_pools.json). First back: nothing (all into legendaries); curves from the tree: ['camp:fungus-w', 'camp:buff-ugger-w', 'pigs', 'back'].
- **Basic build: Conquest 8:24, Decay 12:17, Ambition 15:13, Equilibrium 18:09, Faith 21:05, Judgement 24:01** (grid mean +0.174, worst -0.127).
- Suggested: Conquest, Passion, Divinity, Rage, Adamance, Subjugation (grid mean -0.047, worst -0.493). Basic build - suggested = +0.222 vs tie 0.04: **beats it**.
- Search pick: Conquest, Fluidity, Ambition, Equilibrium, Faith, Judgement (grid mean +0.091, top share 100%; vs suggested +0.138, beats it). Identity: auto-attack glass cannon.
- Stage 1 -> 2: the stage-2 winner's stage-1 rank 447 of 14,400,000; rank correlation 0.35 (all judged), 0.075 (top N).
- Swap round 1 from Conquest, Fluidity, Ambition, Equilibrium, Faith, Judgement: 265 swaps, 57 win at the centre (8 beat the tie); best on the grid: slot 2 Fluidity -> Decay +0.0834 -> **taken**
- Swap round 2 from Conquest, Decay, Ambition, Equilibrium, Faith, Judgement: 265 swaps, 12 win at the centre (0 beat the tie); best on the grid: slot 1 Conquest -> Destruction +0.0110 -> not taken (inside the tie)

Every swap that wins at the centre, from the search pick:

| slot | buy | old -> new | margin (whole game) | at that buy | beats tie? | on the grid: wins where |
|---|---|---|---|---|---|---|
| 2 | 11:38 lv8 | Fluidity -> Decay | +0.0808 | +0.0953 | yes | 78% of the grid (mean +0.083); mix=magic-heavy (three or more magic shapers) 82%, mix=mixed (two magic shapers) 82%, mix=physical-heavy (one magic shaper) 70%, enemy=0.85 67%, enemy=1.0 74%, enemy=1.15 92%, timing=0.85 100%, timing=1.0 100% |
| 2 | 11:38 lv8 | Fluidity -> Strife | +0.0793 | +0.0327 | yes | 79% of the grid (mean +0.079); mix=magic-heavy (three or more magic shapers) 82%, mix=mixed (two magic shapers) 78%, mix=physical-heavy (one magic shaper) 78%, enemy=0.85 67%, enemy=1.0 69%, enemy=1.15 100%, timing=0.85 100%, timing=1.0 100% |
| 2 | 11:38 lv8 | Fluidity -> Vengeance | +0.0622 | -0.0025 | yes | 67% of the grid (mean +0.050); mix=magic-heavy (three or more magic shapers) 67%, mix=mixed (two magic shapers) 67%, mix=physical-heavy (one magic shaper) 67%, enemy=0.85 67%, enemy=1.0 67%, enemy=1.15 67%, timing=0.85 100%, timing=1.0 100% |
| 2 | 11:38 lv8 | Fluidity -> Valor | +0.0531 | -0.1497 | yes | 51% of the grid (mean +0.041); mix=magic-heavy (three or more magic shapers) 82%, mix=mixed (two magic shapers) 70%, enemy=1.15 64%, timing=0.85 73%, timing=1.0 65% |
| 2 | 11:38 lv8 | Fluidity -> Destruction | +0.0525 | +0.0121 | yes | 50% of the grid (mean +0.042); mix=magic-heavy (three or more magic shapers) 63%, mix=mixed (two magic shapers) 56%, enemy=1.0 55%, enemy=1.15 52%, timing=0.85 84%, timing=1.0 64% |
| 2 | 11:38 lv8 | Fluidity -> Betrayal | +0.0512 | -0.1025 | yes | 43% of the grid (mean +0.028); mix=magic-heavy (three or more magic shapers) 67%, mix=mixed (two magic shapers) 67%, timing=0.85 65%, timing=1.0 65% |
| 2 | 11:38 lv8 | Fluidity -> Creation | +0.0508 | -0.0487 | yes | 41% of the grid (mean +0.031); enemy=1.0 55%, timing=0.85 92% |
| 2 | 11:38 lv8 | Fluidity -> Voracity | +0.0467 | -0.0732 | yes | 40% of the grid (mean +0.038); mix=magic-heavy (three or more magic shapers) 56%, timing=0.85 53%, timing=1.0 65% |
| 2 | 11:38 lv8 | Fluidity -> Rampancy | +0.0386 | -0.0607 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Finesse | +0.0378 | -0.1082 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Glory | +0.0359 | -0.1011 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Hostility | +0.0317 | -0.0749 | no | - |
| 6 | 23:22 lv15 | Judgement -> Valor | +0.0275 | +0.0933 | no | 0% of the grid (mean +0.003) |
| 2 | 11:38 lv8 | Fluidity -> Subjugation | +0.0257 | -0.1905 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Passion | +0.0255 | -0.2038 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Rebirth | +0.0249 | -0.1822 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Assimilation | +0.0240 | -0.0768 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Supremacy | +0.0237 | -0.0418 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Preservation | +0.0227 | -0.0587 | no | - |
| 6 | 23:22 lv15 | Judgement -> Voracity | +0.0224 | +0.0760 | no | 0% of the grid (mean +0.004) |
| 3 | 14:34 lv10 | Ambition -> Decay | +0.0188 | -0.0208 | no | 7% of the grid (mean +0.017) |
| 2 | 11:38 lv8 | Fluidity -> Ruin | +0.0185 | -0.1849 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Justice | +0.0183 | -0.1240 | no | - |
| 6 | 23:22 lv15 | Judgement -> Rampancy | +0.0155 | +0.0488 | no | - |
| 4 | 17:30 lv12 | Equilibrium -> Order | +0.0150 | +0.0153 | no | 0% of the grid (mean +0.004) |
| 6 | 23:22 lv15 | Judgement -> Betrayal | +0.0142 | +0.0496 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Pain | +0.0138 | -0.0190 | no | - |
| 3 | 14:34 lv10 | Ambition -> Strife | +0.0134 | -0.0813 | no | 7% of the grid (mean +0.007) |
| 6 | 23:22 lv15 | Judgement -> Strife | +0.0127 | +0.0401 | no | - |
| 6 | 23:22 lv15 | Judgement -> Subjugation | +0.0118 | +0.0397 | no | - |
| 6 | 23:22 lv15 | Judgement -> Vengeance | +0.0114 | +0.0381 | no | - |
| 3 | 14:34 lv10 | Ambition -> Vengeance | +0.0112 | -0.0301 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Stability | +0.0108 | -0.1430 | no | - |
| 3 | 14:34 lv10 | Ambition -> Valor | +0.0101 | -0.1142 | no | - |
| 6 | 23:22 lv15 | Judgement -> Creation | +0.0101 | +0.0323 | no | - |
| 6 | 23:22 lv15 | Judgement -> Passion | +0.0099 | +0.0331 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Dominance | +0.0098 | -0.1287 | no | - |
| 6 | 23:22 lv15 | Judgement -> Rebirth | +0.0098 | +0.0336 | no | - |
| 6 | 23:22 lv15 | Judgement -> Ruin | +0.0088 | +0.0293 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Divinity | +0.0083 | -0.0752 | no | - |
| 2 | 11:38 lv8 | Fluidity -> Wisdom | +0.0080 | -0.0959 | no | - |
| 4 | 17:30 lv12 | Equilibrium -> Defiance | +0.0075 | +0.0824 | no | 3% of the grid (mean -0.025) |
| 6 | 23:22 lv15 | Judgement -> Assimilation | +0.0071 | +0.0235 | no | - |
| 6 | 23:22 lv15 | Judgement -> Hope | +0.0066 | +0.0219 | no | - |
| 6 | 23:22 lv15 | Judgement -> Zeal | +0.0064 | +0.0208 | no | - |
| 6 | 23:22 lv15 | Judgement -> Glory | +0.0063 | +0.0204 | no | - |
| 6 | 23:22 lv15 | Judgement -> Preservation | +0.0063 | +0.0205 | no | - |
| 3 | 14:34 lv10 | Ambition -> Glory | +0.0056 | -0.0236 | no | - |
| 6 | 23:22 lv15 | Judgement -> Decay | +0.0048 | +0.0156 | no | - |
| 6 | 23:22 lv15 | Judgement -> Corruption | +0.0043 | +0.0141 | no | - |
| 6 | 23:22 lv15 | Judgement -> Hostility | +0.0033 | +0.0104 | no | - |
| 6 | 23:22 lv15 | Judgement -> Justice | +0.0030 | +0.0091 | no | - |
| 6 | 23:22 lv15 | Judgement -> Momentum | +0.0030 | +0.0097 | no | - |
| 6 | 23:22 lv15 | Judgement -> Adamance | +0.0027 | +0.0085 | no | - |
| 6 | 23:22 lv15 | Judgement -> Finesse | +0.0018 | +0.0054 | no | - |
| 5 | 20:26 lv13 | Faith -> Valor | +0.0016 | -0.0130 | no | 0% of the grid (mean -0.005) |
| 6 | 23:22 lv15 | Judgement -> Pain | +0.0008 | +0.0031 | no | - |

Best swap per slot from the search pick (wins or not), and where it wins on the grid:

- slot 1 (8:24): Conquest -> Destruction -0.0004; grid: 22% of the grid (mean +0.015); timing=0.85 66%
- slot 2 (11:38): Fluidity -> Decay +0.0808; grid: 78% of the grid (mean +0.083); mix=magic-heavy (three or more magic shapers) 82%, mix=mixed (two magic shapers) 82%, mix=physical-heavy (one magic shaper) 70%, enemy=0.85 67%, enemy=1.0 74%, enemy=1.15 92%, timing=0.85 100%, timing=1.0 100%
- slot 3 (14:34): Ambition -> Decay +0.0188; grid: 7% of the grid (mean +0.017)
- slot 4 (17:30): Equilibrium -> Order +0.0150; grid: 0% of the grid (mean +0.004)
- slot 5 (20:26): Faith -> Valor +0.0016; grid: 0% of the grid (mean -0.005)
- slot 6 (23:22): Judgement -> Valor +0.0275; grid: 0% of the grid (mean +0.003)

