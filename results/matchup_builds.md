# Matchup builds: what each jungler buys against each enemy team (Sim 2.0 step h)

Made by `tools/matchup_builds.py --report` from results/matchup_builds/cells/. Method, calls and limits: notes/sim2/STEP_H.md.
- A cell = one jungler x one enemy team archetype x one weighting. **CHANGE** = the matchup build beats his basic build (step g) by more than the tie (0.04) on the same 27-state grid against that team; **TIE** = keep the basic build.
- Weights: default = duel 1, gank 1, reach 0.25 (the basic goals'); duel-heavy = duel 1.5 (junglers duel more than most).

## The enemy team archetypes (from the step e1b sampler's 40 comps)

| Archetype | rule | comps | physical share | duel kits (weight) | kits cover |
|---|---|---|---|---|---|
| physical_heavy | 4 or more of the 5 deal mostly physical damage | 15 | 87% | Freia 0.22, Nissa 0.16, Vex 0.15, Mikella 0.13, Cerulean 0.10, Renzo 0.10, Raina 0.07, Desecrator 0.06 | 91% |
| magic_heavy | 3 or more of the 5 deal mostly magic damage | 8 | 45% | Desecrator 0.29, Amarynth 0.11, Dibs 0.11, Faris 0.11, Mikella 0.11, Mina 0.11, Nissa 0.11, Fenmore 0.07 | 70% |
| burst_heavy | 3 or more of the 5 are burst kits | 8 | 58% | Nissa 0.16, Amarynth 0.13, Faris 0.13, Mikella 0.13, Mina 0.13, Raina 0.13, Desecrator 0.10, Viyana 0.10 | 78% |
| cc_heavy | 3 or more of the 5 are heavy crowd control kits | 7 | 83% | Freia 0.20, Mikella 0.17, Nissa 0.14, Desecrator 0.11, Renzo 0.11, Raina 0.09, Vex 0.09, Zeri 0.09 | 100% |
| tanky | 2 or more tanks / bruisers (and every enemy stacks its resists harder, see 'reaction') | 8 | 92% | Freia 0.20, Mikella 0.17, Nissa 0.12, Renzo 0.12, Cerulean 0.10, Desecrator 0.10, Vex 0.10, Raina 0.07 | 100% |
| balanced | none of the above | 12 | 63% | Amarynth 0.14, Fenmore 0.14, Renzo 0.14, Dibs 0.11, Freia 0.11, Mikella 0.11, Nissa 0.11, Varion 0.11 | 58% |

## In one look

| Jungler | physical_heavy | magic_heavy | burst_heavy | cc_heavy | tanky | balanced |
|---|---|---|---|---|---|---|
| Basko | **CHANGE +0.052** / **CHANGE +0.100** | TIE +0.007 / **CHANGE +0.129** | **CHANGE +0.072** / **CHANGE +0.113** | **CHANGE +0.046** / TIE +0.027 | **CHANGE +0.051** / **CHANGE +0.060** | **CHANGE +0.053** / **CHANGE +0.085** |
| Petrus | **CHANGE +0.155** / **CHANGE +0.221** | **CHANGE +0.104** / **CHANGE +0.178** | **CHANGE +0.087** / **CHANGE +0.174** | **CHANGE +0.126** / **CHANGE +0.198** | **CHANGE +0.152** / **CHANGE +0.201** | **CHANGE +0.087** / **CHANGE +0.195** |
| Salous | **CHANGE +0.049** / **CHANGE +0.051** | TIE +0.004 | not run | not run | not run | not run |

Each cell: default weights / duel-heavy. The gain is the best build found minus his basic build (grid mean).

## Basko

- Basic build (step g): Conquest, Strife, Ambition, Judgement, Ruin, Justice.
- **vs physical_heavy (default)**: CHANGE, gain +0.052 (basic +0.126 -> best found +0.177); best found wins 85% of the grid by more than the tie.
  - build: Conquest, Strife, Ambition, Judgement, Equilibrium, Justice
    - slot 5 (21:04): **Ruin -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; vs physical kits (threat table, 15:00 duel): Equilibrium +1262 vim, Ruin -54 vim over their average; at that buy (centre): duel +0.255, gank +0.037, reach -0.002
  - pierce Judgement: slot 4 now; best slot vs this team 5, vs the average enemy 3; grid mean by slot 1: +0.141, 2: +0.154, 3: +0.181, 4: +0.177, 5: +0.188, 6: +0.183
- **vs physical_heavy (duel_heavy)**: CHANGE, gain +0.100 (basic +0.117 -> best found +0.217); best found wins 100% of the grid by more than the tie.
  - build: Conquest, Strife, Equilibrium, Ambition, Passion, Creation
    - slot 3 (14:51): **Ambition -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs physical kits (threat table, 15:00 duel): Equilibrium +1262 vim, Ambition +38 vim over their average; at that buy (centre): duel +0.179, gank -0.002, reach +0.005
    - slot 4 (17:48): **Judgement -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs physical kits (threat table, 15:00 duel): Ambition +38 vim, Judgement +64 vim over their average; at that buy (centre): duel +0.097, gank +0.010, reach +0.029
    - slot 5 (21:04): **Ruin -> Passion**. Passion = 50 Armor, 35 Power, 10 Lifedrain_pct [ability-hit, sustain]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; vs physical kits (threat table, 15:00 duel): Passion +141 vim, Ruin -54 vim over their average; at that buy (centre): duel +0.276, gank +0.008, reach -0.005
    - slot 6 (24:40): **Justice -> Creation**. Creation = 300 Health, 30 HealthRegen_per5, 30 Haste [sustain]; Justice = 200 Health, 30 Power, 20 Haste, 10 Mastery [after-cast, mobility]; vs physical kits (threat table, 15:00 duel): Creation -302 vim, Justice +45 vim over their average; at that buy (centre): duel +0.190, gank +0.002, reach +0.013
- **vs magic_heavy (default)**: TIE, gain +0.007 (basic +0.012 -> best found +0.018); best found wins 22% of the grid by more than the tie.
  - best found (inside the tie: not used): Conquest, Faith, Fluidity, Judgement, Decay, Ambition
    - changes: slot 2 Strife -> Faith; slot 3 Ambition -> Fluidity; slot 5 Ruin -> Decay; slot 6 Justice -> Ambition
  - pierce Judgement: slot 4 now; best slot vs this team 3, vs the average enemy 3; grid mean by slot 1: -0.021, 2: -0.016, 3: +0.020, 4: +0.012, 5: -0.003, 6: -0.008
- **vs magic_heavy (duel_heavy)**: CHANGE, gain +0.129 (basic -0.023 -> best found +0.105); best found wins 100% of the grid by more than the tie.
  - build: Conquest, Strife, Hope, Valor, Ambition, Subjugation
    - slot 3 (14:51): **Ambition -> Hope**. Hope = 60 Armor, 40 MagicResist [damage-reduction, low-health]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs magic kits (threat table, 15:00 duel): Hope -1283 vim, Ambition -114 vim over their average; at that buy (centre): duel +0.097, gank -0.079, reach -0.028
    - slot 4 (17:48): **Judgement -> Valor**. Valor = 40 MagicResist, 30 Power [low-health, mr-shred, shield, shred]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs magic kits (threat table, 15:00 duel): Valor +708 vim, Judgement -667 vim over their average; at that buy (centre): duel +0.365, gank -0.061, reach -0.030
    - slot 5 (21:04): **Ruin -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; vs magic kits (threat table, 15:00 duel): Ambition -114 vim, Ruin -842 vim over their average; at that buy (centre): duel +0.549, gank -0.032, reach -0.035
    - slot 6 (24:40): **Justice -> Subjugation**. Subjugation = 55 Armor, 35 MagicResist, 25 Haste [weaken]; Justice = 200 Health, 30 Power, 20 Haste, 10 Mastery [after-cast, mobility]; vs magic kits (threat table, 15:00 duel): Subjugation -131 vim, Justice -663 vim over their average; at that buy (centre): duel +0.490, gank -0.028, reach -0.027
  - pierce Valor: slot 4 now; best slot vs this team 3; grid mean by slot 1: +0.093, 2: +0.105, 3: +0.117, 4: +0.105, 5: +0.101, 6: +0.091
- **vs burst_heavy (default)**: CHANGE, gain +0.072 (basic +0.023 -> best found +0.095); best found wins 100% of the grid by more than the tie.
  - build: Conquest, Strife, Judgement, Faith, Equilibrium, Impulse
    - slot 3 (14:51): **Ambition -> Judgement**. Judgement = 250 Health, 40 Power, 15 Penetration [shred]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs burst kits (threat table, 15:00 duel): Judgement +75 vim, Ambition -168 vim over their average; at that buy (centre): duel +0.070, gank -0.003, reach -0.025
    - slot 4 (17:48): **Judgement -> Faith**. Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs burst kits (threat table, 15:00 duel): Faith +615 vim, Judgement +75 vim over their average; at that buy (centre): duel +0.100, gank +0.043, reach -0.024
    - slot 5 (21:04): **Ruin -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; vs burst kits (threat table, 15:00 duel): Equilibrium -419 vim, Ruin +78 vim over their average; at that buy (centre): duel +0.436, gank +0.012, reach -0.025
    - slot 6 (24:40): **Justice -> Impulse**. Impulse = 30 Haste, 10 Power, 5 MoveSpeed_pct [mobility, shaper-fights]; Justice = 200 Health, 30 Power, 20 Haste, 10 Mastery [after-cast, mobility]; vs burst kits (threat table, 15:00 duel): Impulse -175 vim, Justice +34 vim over their average; at that buy (centre): duel +0.214, gank +0.031, reach +0.031
  - pierce Judgement: slot 3 now; best slot vs this team 5, vs the average enemy 3; grid mean by slot 1: +0.052, 2: +0.059, 3: +0.095, 4: +0.098, 5: +0.103, 6: +0.092
- **vs burst_heavy (duel_heavy)**: CHANGE, gain +0.113 (basic -0.010 -> best found +0.103); best found wins 93% of the grid by more than the tie.
  - build: Conquest, Strife, Valor, Order, Subjugation, Rebirth
    - slot 3 (14:51): **Ambition -> Valor**. Valor = 40 MagicResist, 30 Power [low-health, mr-shred, shield, shred]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs burst kits (threat table, 15:00 duel): Valor +91 vim, Ambition -168 vim over their average; at that buy (centre): duel +0.071, gank -0.106, reach -0.028
    - slot 4 (17:48): **Judgement -> Order**. Order = 90 Armor [damage-reduction]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs burst kits (threat table, 15:00 duel): Order -510 vim, Judgement +75 vim over their average; at that buy (centre): duel +0.304, gank -0.027, reach -0.021
    - slot 5 (21:04): **Ruin -> Subjugation**. Subjugation = 55 Armor, 35 MagicResist, 25 Haste [weaken]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; vs burst kits (threat table, 15:00 duel): Subjugation -101 vim, Ruin +78 vim over their average; at that buy (centre): duel +0.483, gank -0.007, reach -0.030
    - slot 6 (24:40): **Justice -> Rebirth**. Rebirth = 400 Health, 25 HealthRegen_per5, 35 Haste [low-health, sustain]; Justice = 200 Health, 30 Power, 20 Haste, 10 Mastery [after-cast, mobility]; vs burst kits (threat table, 15:00 duel): Rebirth -104 vim, Justice +34 vim over their average; at that buy (centre): duel +0.396, gank -0.030, reach -0.015
  - pierce Valor: slot 3 now; best slot vs this team 3; grid mean by slot 1: +0.066, 2: +0.086, 3: +0.103, 4: +0.095, 5: +0.080, 6: +0.074
- **vs cc_heavy (default)**: CHANGE, gain +0.046 (basic +0.096 -> best found +0.142); best found wins 70% of the grid by more than the tie.
  - build: Conquest, Strife, Ambition, Judgement, Equilibrium, Justice
    - slot 5 (21:04): **Ruin -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; vs cc_heavy kits (threat table, 15:00 duel): Equilibrium +80 vim, Ruin +285 vim over their average; at that buy (centre): duel +0.232, gank +0.036, reach -0.002
  - pierce Judgement: slot 4 now; best slot vs this team 5, vs the average enemy 3; grid mean by slot 1: +0.107, 2: +0.116, 3: +0.145, 4: +0.142, 5: +0.150, 6: +0.145
- **vs cc_heavy (duel_heavy)**: TIE, gain +0.027 (basic +0.080 -> best found +0.107); best found wins 30% of the grid by more than the tie.
  - best found (inside the tie: not used): Conquest, Decay, Order, Valor, Adamance, Ambition
    - changes: slot 2 Strife -> Decay; slot 3 Ambition -> Order; slot 4 Judgement -> Valor; slot 5 Ruin -> Adamance; slot 6 Justice -> Ambition
  - pierce Judgement: slot 4 now; best slot vs this team 3, vs the average enemy 3; grid mean by slot 1: +0.047, 2: +0.048, 3: +0.084, 4: +0.080, 5: +0.060, 6: +0.052
- **vs tanky (default)**: CHANGE, gain +0.051 (basic +0.129 -> best found +0.179); best found wins 85% of the grid by more than the tie.
  - build: Conquest, Strife, Ambition, Judgement, Equilibrium, Justice
    - slot 5 (21:04): **Ruin -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; vs sustained kits (threat table, 15:00 duel): Equilibrium +893 vim, Ruin +51 vim over their average; at that buy (centre): duel +0.256, gank +0.040, reach -0.002
  - pierce Judgement: slot 4 now; best slot vs this team 5, vs the average enemy 3; grid mean by slot 1: +0.143, 2: +0.155, 3: +0.181, 4: +0.179, 5: +0.189, 6: +0.184
- **vs tanky (duel_heavy)**: CHANGE, gain +0.060 (basic +0.120 -> best found +0.181); best found wins 96% of the grid by more than the tie.
  - build: Conquest, Strife, Ambition, Judgement, Equilibrium, Justice
    - slot 5 (21:04): **Ruin -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; vs sustained kits (threat table, 15:00 duel): Equilibrium +893 vim, Ruin +51 vim over their average; at that buy (centre): duel +0.256, gank +0.040, reach -0.002
  - pierce Judgement: slot 4 now; best slot vs this team 5, vs the average enemy 3; grid mean by slot 1: +0.151, 2: +0.155, 3: +0.183, 4: +0.181, 5: +0.192, 6: +0.185
- **vs balanced (default)**: CHANGE, gain +0.053 (basic +0.047 -> best found +0.100); best found wins 78% of the grid by more than the tie.
  - build: Conquest, Strife, Ambition, Judgement, Hope, Justice
    - slot 5 (21:04): **Ruin -> Hope**. Hope = 60 Armor, 40 MagicResist [damage-reduction, low-health]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; at that buy (centre): duel +0.310, gank -0.001, reach -0.033
  - pierce Judgement: slot 4 now; best slot vs this team 5, vs the average enemy 3; grid mean by slot 1: +0.065, 2: +0.070, 3: +0.105, 4: +0.100, 5: +0.106, 6: +0.100
- **vs balanced (duel_heavy)**: CHANGE, gain +0.085 (basic +0.021 -> best found +0.106); best found wins 100% of the grid by more than the tie.
  - build: Conquest, Strife, Judgement, Hope, Ambition, Preservation
    - slot 3 (14:51): **Ambition -> Judgement**. Judgement = 250 Health, 40 Power, 15 Penetration [shred]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; at that buy (centre): duel +0.058, gank -0.004, reach -0.025
    - slot 4 (17:48): **Judgement -> Hope**. Hope = 60 Armor, 40 MagicResist [damage-reduction, low-health]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; at that buy (centre): duel +0.167, gank -0.004, reach -0.027
    - slot 5 (21:04): **Ruin -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Ruin = 35 Haste, 25 Power [anti-tank, on-hit]; at that buy (centre): duel +0.310, gank -0.001, reach -0.033
    - slot 6 (24:40): **Justice -> Preservation**. Preservation = 40 Armor, 35 Power [ability-hit, damage-reduction, shaper-fights, stat-boost]; Justice = 200 Health, 30 Power, 20 Haste, 10 Mastery [after-cast, mobility]; at that buy (centre): duel +0.340, gank -0.022, reach -0.044
  - pierce Judgement: slot 3 now; best slot vs this team 3, vs the average enemy 3; grid mean by slot 1: +0.072, 2: +0.066, 3: +0.106, 4: +0.100, 5: +0.097, 6: +0.092

### Basko: does the team change the build? (every answer on every team's grid)

**default**: how much each build loses against each team, vs that team's own answer (0 = as good; - = better):

| build \ team | physical_heavy | magic_heavy | burst_heavy | cc_heavy | tanky | balanced |
|---|---|---|---|---|---|---|
| basic | +0.052 | +0.000 | +0.072 | +0.046 | +0.051 | +0.053 |
| physical_heavy | +0.000 | -0.018 | +0.045 | +0.000 | +0.000 | +0.018 |
| magic_heavy | +0.052 | +0.000 | +0.072 | +0.046 | +0.051 | +0.053 |
| burst_heavy | +0.063 | -0.090 | +0.000 | +0.035 | +0.068 | +0.006 |
| cc_heavy | +0.000 | -0.018 | +0.045 | +0.000 | +0.000 | +0.018 |
| tanky | +0.000 | -0.018 | +0.045 | +0.000 | +0.000 | +0.018 |
| balanced | +0.029 | -0.069 | +0.012 | +0.011 | +0.030 | +0.000 |

- Team effect (the balanced team's answer used against each other team, mean loss): **+0.003** (worst +0.030); kit-duel effect (balanced answer - basic build, balanced grid): **+0.053**. Tie 0.04.
- A build from another cell beats a team's own answer by more than the tie: magic_heavy: magic_heavy/duel_heavy +0.100.

**duel_heavy**: how much each build loses against each team, vs that team's own answer (0 = as good; - = better):

| build \ team | physical_heavy | magic_heavy | burst_heavy | cc_heavy | tanky | balanced |
|---|---|---|---|---|---|---|
| basic | +0.100 | +0.129 | +0.113 | +0.000 | +0.060 | +0.085 |
| physical_heavy | +0.000 | +0.138 | +0.089 | -0.082 | -0.032 | +0.045 |
| magic_heavy | +0.101 | +0.000 | -0.001 | -0.029 | +0.071 | +0.012 |
| burst_heavy | +0.094 | +0.008 | +0.000 | -0.032 | +0.057 | +0.013 |
| cc_heavy | +0.100 | +0.129 | +0.113 | +0.000 | +0.060 | +0.085 |
| tanky | +0.039 | +0.107 | +0.082 | -0.055 | +0.000 | +0.044 |
| balanced | +0.061 | +0.015 | +0.011 | -0.056 | +0.028 | +0.000 |

- Team effect (the balanced team's answer used against each other team, mean loss): **+0.012** (worst +0.061); kit-duel effect (balanced answer - basic build, balanced grid): **+0.085**. Tie 0.04.
- A build from another cell beats a team's own answer by more than the tie: cc_heavy: physical_heavy/duel_heavy +0.082.

## Petrus

- Basic build (step g): Judgement, Conquest, Fluidity, Ambition, Rage, Faith.
- **vs physical_heavy (default)**: CHANGE, gain +0.155 (basic -0.024 -> best found +0.132); best found wins 100% of the grid by more than the tie.
  - build: Destruction, Strife, Ambition, Glory, Equilibrium, Rage
    - slot 1 (7:16): **Judgement -> Destruction**. Destruction = 60 Power [shred]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs physical kits (threat table, 15:00 duel): Destruction +366 vim, Judgement +219 vim over their average; at that buy (centre): duel -0.248, gank +0.592, reach -0.004
    - slot 2 (11:40): **Conquest -> Strife**. Strife = 250 Health, 30 Power [scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs physical kits (threat table, 15:00 duel): Strife +7 vim, Conquest +329 vim over their average; at that buy (centre): duel +0.168, gank -0.250, reach -0.073
    - slot 3 (14:03): **Fluidity -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs physical kits (threat table, 15:00 duel): Ambition -74 vim, Fluidity -44 vim over their average; at that buy (centre): duel +0.368, gank -0.093, reach -0.161
    - slot 4 (17:08): **Ambition -> Glory**. Glory = 400 Health, 40 Armor [aoe, dot, health-scaling]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs physical kits (threat table, 15:00 duel): Glory +413 vim, Ambition -74 vim over their average; at that buy (centre): duel +0.664, gank -0.108, reach -0.183
    - slot 5 (19:52): **Rage -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Rage = 40 Power [shred]; vs physical kits (threat table, 15:00 duel): Equilibrium +1127 vim, Rage +354 vim over their average; at that buy (centre): duel +0.782, gank -0.139, reach -0.151
    - slot 6 (22:57): **Faith -> Rage**. Rage = 40 Power [shred]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs physical kits (threat table, 15:00 duel): Rage +354 vim, Faith -3530 vim over their average; at that buy (centre): duel +0.676, gank -0.109, reach -0.144
  - pierce Destruction: slot 1 now; best slot vs this team 1; grid mean by slot 1: +0.132, 2: +0.109, 3: +0.069, 4: +0.044, 5: +0.032, 6: +0.035
  - pierce Rage: slot 6 now; best slot vs this team 6, vs the average enemy 6; grid mean by slot 1: -0.012, 2: +0.067, 3: +0.099, 4: +0.105, 5: +0.120, 6: +0.132
- **vs physical_heavy (duel_heavy)**: CHANGE, gain +0.221 (basic -0.062 -> best found +0.159); best found wins 100% of the grid by more than the tie.
  - build: Glory, Strife, Conquest, Order, Ambition, Equilibrium
    - slot 1 (7:16): **Judgement -> Glory**. Glory = 400 Health, 40 Armor [aoe, dot, health-scaling]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs physical kits (threat table, 15:00 duel): Glory +413 vim, Judgement +219 vim over their average; at that buy (centre): duel +0.119, gank -0.015, reach +0.000
    - slot 2 (11:40): **Conquest -> Strife**. Strife = 250 Health, 30 Power [scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs physical kits (threat table, 15:00 duel): Strife +7 vim, Conquest +329 vim over their average; at that buy (centre): duel +0.374, gank -0.823, reach -0.070
    - slot 3 (14:03): **Fluidity -> Conquest**. Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs physical kits (threat table, 15:00 duel): Conquest +329 vim, Fluidity -44 vim over their average; at that buy (centre): duel +0.527, gank -0.064, reach -0.116
    - slot 4 (17:08): **Ambition -> Order**. Order = 90 Armor [damage-reduction]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs physical kits (threat table, 15:00 duel): Order +882 vim, Ambition -74 vim over their average; at that buy (centre): duel +0.736, gank -0.092, reach -0.134
    - slot 5 (19:52): **Rage -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Rage = 40 Power [shred]; vs physical kits (threat table, 15:00 duel): Ambition -74 vim, Rage +354 vim over their average; at that buy (centre): duel +0.728, gank -0.093, reach -0.110
    - slot 6 (22:57): **Faith -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs physical kits (threat table, 15:00 duel): Equilibrium +1127 vim, Faith -3530 vim over their average; at that buy (centre): duel +0.718, gank -0.091, reach -0.080
- **vs magic_heavy (default)**: CHANGE, gain +0.104 (basic -0.006 -> best found +0.098); best found wins 96% of the grid by more than the tie.
  - build: Destruction, Judgement, Rage, Potency, Conquest, Divinity
    - slot 1 (7:16): **Judgement -> Destruction**. Destruction = 60 Power [shred]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs magic kits (threat table, 15:00 duel): Destruction -715 vim, Judgement -655 vim over their average; at that buy (centre): duel -0.193, gank +0.599, reach -0.004
    - slot 2 (11:40): **Conquest -> Judgement**. Judgement = 250 Health, 40 Power, 15 Penetration [shred]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs magic kits (threat table, 15:00 duel): Judgement -655 vim, Conquest -520 vim over their average; at that buy (centre): duel +0.221, gank -0.238, reach -0.076
    - slot 3 (14:03): **Fluidity -> Rage**. Rage = 40 Power [shred]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs magic kits (threat table, 15:00 duel): Rage -879 vim, Fluidity -135 vim over their average; at that buy (centre): duel +0.378, gank -0.430, reach -0.190
    - slot 4 (17:08): **Ambition -> Potency**. Potency = 30 Haste, 20 Mastery, 10 Power [ability-hit, anti-tank, burst]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs magic kits (threat table, 15:00 duel): Potency -683 vim, Ambition -348 vim over their average; at that buy (centre): duel +0.553, gank -0.169, reach -0.180
    - slot 5 (19:52): **Rage -> Conquest**. Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; Rage = 40 Power [shred]; vs magic kits (threat table, 15:00 duel): Conquest -520 vim, Rage -879 vim over their average; at that buy (centre): duel +0.562, gank -0.136, reach -0.117
    - slot 6 (22:57): **Faith -> Divinity**. Divinity = 55 Power, 20 Mastery [ability-hit, burst]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs magic kits (threat table, 15:00 duel): Divinity -717 vim, Faith +4468 vim over their average; at that buy (centre): duel +0.636, gank -0.174, reach -0.119
  - pierce Destruction: slot 1 now; best slot vs this team 1; grid mean by slot 1: +0.098, 2: +0.076, 3: +0.026, 4: -0.013, 5: -0.028, 6: -0.047
  - pierce Judgement: slot 2 now; best slot vs this team 2, vs the average enemy 1; grid mean by slot 1: +0.076, 2: +0.098, 3: +0.074, 4: +0.053, 5: +0.043, 6: +0.025
  - pierce Rage: slot 3 now; best slot vs this team 4, vs the average enemy 6; grid mean by slot 1: -0.005, 2: +0.074, 3: +0.098, 4: +0.098, 5: +0.095, 6: +0.080
- **vs magic_heavy (duel_heavy)**: CHANGE, gain +0.178 (basic -0.043 -> best found +0.136); best found wins 100% of the grid by more than the tie.
  - build: Judgement, Decay, Faith, Equilibrium, Valor, Glory
    - slot 2 (11:40): **Conquest -> Decay**. Decay = 200 Health, 30 Power, 10 Penetration [ability-hit, anti-tank, dot, scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs magic kits (threat table, 15:00 duel): Decay -355 vim, Conquest -520 vim over their average; at that buy (centre): duel +0.381, gank -0.228, reach -0.073
    - slot 3 (14:03): **Fluidity -> Faith**. Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs magic kits (threat table, 15:00 duel): Faith +4468 vim, Fluidity -135 vim over their average; at that buy (centre): duel +0.769, gank -0.301, reach -0.190
    - slot 4 (17:08): **Ambition -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs magic kits (threat table, 15:00 duel): Equilibrium -708 vim, Ambition -348 vim over their average; at that buy (centre): duel +0.744, gank -0.120, reach -0.177
    - slot 5 (19:52): **Rage -> Valor**. Valor = 40 MagicResist, 30 Power [low-health, mr-shred, shield, shred]; Rage = 40 Power [shred]; vs magic kits (threat table, 15:00 duel): Valor +750 vim, Rage -879 vim over their average; at that buy (centre): duel +0.734, gank -0.169, reach -0.178
    - slot 6 (22:57): **Faith -> Glory**. Glory = 400 Health, 40 Armor [aoe, dot, health-scaling]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs magic kits (threat table, 15:00 duel): Glory -442 vim, Faith +4468 vim over their average; at that buy (centre): duel +0.388, gank -0.152, reach -0.173
  - pierce Judgement: slot 1 now; best slot vs this team 2, vs the average enemy 1; grid mean by slot 1: +0.136, 2: +0.138, 3: +0.120, 4: +0.088, 5: +0.061, 6: +0.039
  - pierce Decay: slot 2 now; best slot vs this team 1; grid mean by slot 1: +0.138, 2: +0.136, 3: +0.114, 4: +0.079, 5: +0.051, 6: +0.029
  - pierce Valor: slot 5 now; best slot vs this team 6; grid mean by slot 1: +0.080, 2: +0.073, 3: +0.104, 4: +0.131, 5: +0.136, 6: +0.139
- **vs burst_heavy (default)**: CHANGE, gain +0.087 (basic -0.026 -> best found +0.061); best found wins 100% of the grid by more than the tie.
  - build: Decay, Conquest, Glory, Hope, Strife, Rampancy
    - slot 1 (7:16): **Judgement -> Decay**. Decay = 200 Health, 30 Power, 10 Penetration [ability-hit, anti-tank, dot, scaling]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs burst kits (threat table, 15:00 duel): Decay -270 vim, Judgement -390 vim over their average; at that buy (centre): duel +0.016, gank +0.007, reach +0.000
    - slot 3 (14:03): **Fluidity -> Glory**. Glory = 400 Health, 40 Armor [aoe, dot, health-scaling]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs burst kits (threat table, 15:00 duel): Glory -97 vim, Fluidity +39 vim over their average; at that buy (centre): duel +0.504, gank -0.213, reach -0.119
    - slot 4 (17:08): **Ambition -> Hope**. Hope = 60 Armor, 40 MagicResist [damage-reduction, low-health]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs burst kits (threat table, 15:00 duel): Hope -495 vim, Ambition +82 vim over their average; at that buy (centre): duel +0.556, gank -0.173, reach -0.145
    - slot 5 (19:52): **Rage -> Strife**. Strife = 250 Health, 30 Power [scaling]; Rage = 40 Power [shred]; vs burst kits (threat table, 15:00 duel): Strife +27 vim, Rage -585 vim over their average; at that buy (centre): duel +0.543, gank -0.196, reach -0.142
    - slot 6 (22:57): **Faith -> Rampancy**. Rampancy = 550 Health [health-scaling, sustain]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs burst kits (threat table, 15:00 duel): Rampancy +356 vim, Faith +1709 vim over their average; at that buy (centre): duel +0.419, gank -0.167, reach -0.135
  - pierce Decay: slot 1 now; best slot vs this team 1; grid mean by slot 1: +0.061, 2: +0.034, 3: +0.002, 4: -0.056, 5: -0.069, 6: -0.075
- **vs burst_heavy (duel_heavy)**: CHANGE, gain +0.174 (basic -0.067 -> best found +0.107); best found wins 100% of the grid by more than the tie.
  - build: Glory, Strife, Conquest, Faith, Rampancy, Subjugation
    - slot 1 (7:16): **Judgement -> Glory**. Glory = 400 Health, 40 Armor [aoe, dot, health-scaling]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs burst kits (threat table, 15:00 duel): Glory -97 vim, Judgement -390 vim over their average; at that buy (centre): duel +0.128, gank -0.047, reach +0.000
    - slot 2 (11:40): **Conquest -> Strife**. Strife = 250 Health, 30 Power [scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs burst kits (threat table, 15:00 duel): Strife +27 vim, Conquest -359 vim over their average; at that buy (centre): duel +0.420, gank -0.856, reach -0.070
    - slot 3 (14:03): **Fluidity -> Conquest**. Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs burst kits (threat table, 15:00 duel): Conquest -359 vim, Fluidity +39 vim over their average; at that buy (centre): duel +0.549, gank -0.083, reach -0.116
    - slot 4 (17:08): **Ambition -> Faith**. Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs burst kits (threat table, 15:00 duel): Faith +1709 vim, Ambition +82 vim over their average; at that buy (centre): duel +0.629, gank -0.090, reach -0.140
    - slot 5 (19:52): **Rage -> Rampancy**. Rampancy = 550 Health [health-scaling, sustain]; Rage = 40 Power [shred]; vs burst kits (threat table, 15:00 duel): Rampancy +356 vim, Rage -585 vim over their average; at that buy (centre): duel +0.649, gank -0.118, reach -0.136
    - slot 6 (22:57): **Faith -> Subjugation**. Subjugation = 55 Armor, 35 MagicResist, 25 Haste [weaken]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs burst kits (threat table, 15:00 duel): Subjugation -630 vim, Faith +1709 vim over their average; at that buy (centre): duel +0.559, gank -0.093, reach -0.113
- **vs cc_heavy (default)**: CHANGE, gain +0.126 (basic -0.019 -> best found +0.107); best found wins 100% of the grid by more than the tie.
  - build: Destruction, Strife, Ambition, Judgement, Equilibrium, Influence
    - slot 1 (7:16): **Judgement -> Destruction**. Destruction = 60 Power [shred]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs cc_heavy kits (threat table, 15:00 duel): Destruction +938 vim, Judgement +707 vim over their average; at that buy (centre): duel -0.295, gank +0.593, reach -0.004
    - slot 2 (11:40): **Conquest -> Strife**. Strife = 250 Health, 30 Power [scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs cc_heavy kits (threat table, 15:00 duel): Strife -211 vim, Conquest +408 vim over their average; at that buy (centre): duel +0.240, gank -0.252, reach -0.073
    - slot 3 (14:03): **Fluidity -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs cc_heavy kits (threat table, 15:00 duel): Ambition -8 vim, Fluidity +53 vim over their average; at that buy (centre): duel +0.337, gank -0.095, reach -0.161
    - slot 4 (17:08): **Ambition -> Judgement**. Judgement = 250 Health, 40 Power, 15 Penetration [shred]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs cc_heavy kits (threat table, 15:00 duel): Judgement +707 vim, Ambition -8 vim over their average; at that buy (centre): duel +0.463, gank -0.106, reach -0.183
    - slot 5 (19:52): **Rage -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Rage = 40 Power [shred]; vs cc_heavy kits (threat table, 15:00 duel): Equilibrium +155 vim, Rage +918 vim over their average; at that buy (centre): duel +0.684, gank -0.143, reach -0.151
    - slot 6 (22:57): **Faith -> Influence**. Influence = 335 Health, 35 Haste, 5 MoveSpeed_pct [anti-cc, for-allies-only, team]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs cc_heavy kits (threat table, 15:00 duel): Influence +151 vim, Faith -1146 vim over their average; at that buy (centre): duel +0.484, gank -0.034, reach -0.079
  - pierce Destruction: slot 1 now; best slot vs this team 1; grid mean by slot 1: +0.107, 2: +0.088, 3: +0.045, 4: +0.046, 5: +0.062, 6: +0.047
  - pierce Judgement: slot 4 now; best slot vs this team 3, vs the average enemy 1; grid mean by slot 1: +0.089, 2: +0.103, 3: +0.119, 4: +0.107, 5: +0.116, 6: +0.108
- **vs cc_heavy (duel_heavy)**: CHANGE, gain +0.198 (basic -0.057 -> best found +0.141); best found wins 100% of the grid by more than the tie.
  - build: Glory, Strife, Conquest, Rampancy, Equilibrium, Passion
    - slot 1 (7:16): **Judgement -> Glory**. Glory = 400 Health, 40 Armor [aoe, dot, health-scaling]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs cc_heavy kits (threat table, 15:00 duel): Glory +1 vim, Judgement +707 vim over their average; at that buy (centre): duel +0.103, gank -0.019, reach +0.000
    - slot 2 (11:40): **Conquest -> Strife**. Strife = 250 Health, 30 Power [scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs cc_heavy kits (threat table, 15:00 duel): Strife -211 vim, Conquest +408 vim over their average; at that buy (centre): duel +0.429, gank -0.827, reach -0.070
    - slot 3 (14:03): **Fluidity -> Conquest**. Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs cc_heavy kits (threat table, 15:00 duel): Conquest +408 vim, Fluidity +53 vim over their average; at that buy (centre): duel +0.531, gank -0.067, reach -0.116
    - slot 4 (17:08): **Ambition -> Rampancy**. Rampancy = 550 Health [health-scaling, sustain]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs cc_heavy kits (threat table, 15:00 duel): Rampancy -497 vim, Ambition -8 vim over their average; at that buy (centre): duel +0.661, gank -0.138, reach -0.137
    - slot 5 (19:52): **Rage -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Rage = 40 Power [shred]; vs cc_heavy kits (threat table, 15:00 duel): Equilibrium +155 vim, Rage +918 vim over their average; at that buy (centre): duel +0.742, gank -0.134, reach -0.108
    - slot 6 (22:57): **Faith -> Passion**. Passion = 50 Armor, 35 Power, 10 Lifedrain_pct [ability-hit, sustain]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs cc_heavy kits (threat table, 15:00 duel): Passion -435 vim, Faith -1146 vim over their average; at that buy (centre): duel +0.612, gank -0.065, reach -0.108
- **vs tanky (default)**: CHANGE, gain +0.152 (basic -0.010 -> best found +0.142); best found wins 100% of the grid by more than the tie.
  - build: Judgement, Decay, Fluidity, Order, Ambition, Equilibrium
    - slot 2 (11:40): **Conquest -> Decay**. Decay = 200 Health, 30 Power, 10 Penetration [ability-hit, anti-tank, dot, scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs sustained kits (threat table, 15:00 duel): Decay +441 vim, Conquest +570 vim over their average; at that buy (centre): duel +0.354, gank -0.206, reach -0.073
    - slot 4 (17:08): **Ambition -> Order**. Order = 90 Armor [damage-reduction]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs sustained kits (threat table, 15:00 duel): Order +586 vim, Ambition -46 vim over their average; at that buy (centre): duel +0.570, gank -0.044, reach -0.084
    - slot 5 (19:52): **Rage -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Rage = 40 Power [shred]; vs sustained kits (threat table, 15:00 duel): Ambition -46 vim, Rage +536 vim over their average; at that buy (centre): duel +0.572, gank -0.041, reach -0.060
    - slot 6 (22:57): **Faith -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs sustained kits (threat table, 15:00 duel): Equilibrium +988 vim, Faith -3184 vim over their average; at that buy (centre): duel +0.614, gank +0.003, reach -0.030
  - pierce Judgement: slot 1 now; best slot vs this team 2, vs the average enemy 1; grid mean by slot 1: +0.142, 2: +0.144, 3: +0.098, 4: +0.086, 5: +0.073, 6: +0.038
  - pierce Decay: slot 2 now; best slot vs this team 1; grid mean by slot 1: +0.144, 2: +0.142, 3: +0.090, 4: +0.075, 5: +0.061, 6: +0.026
- **vs tanky (duel_heavy)**: CHANGE, gain +0.201 (basic -0.045 -> best found +0.155); best found wins 100% of the grid by more than the tie.
  - build: Equilibrium, Strife, Conquest, Passion, Ambition, Order
    - slot 1 (7:16): **Judgement -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs sustained kits (threat table, 15:00 duel): Equilibrium +988 vim, Judgement +306 vim over their average; at that buy (centre): duel +0.018, gank -0.142, reach +0.037
    - slot 2 (11:40): **Conquest -> Strife**. Strife = 250 Health, 30 Power [scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs sustained kits (threat table, 15:00 duel): Strife -36 vim, Conquest +570 vim over their average; at that buy (centre): duel +0.309, gank -0.919, reach -0.034
    - slot 3 (14:03): **Fluidity -> Conquest**. Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; vs sustained kits (threat table, 15:00 duel): Conquest +570 vim, Fluidity -107 vim over their average; at that buy (centre): duel +0.542, gank -0.220, reach -0.087
    - slot 4 (17:08): **Ambition -> Passion**. Passion = 50 Armor, 35 Power, 10 Lifedrain_pct [ability-hit, sustain]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs sustained kits (threat table, 15:00 duel): Passion -671 vim, Ambition -46 vim over their average; at that buy (centre): duel +0.719, gank -0.029, reach -0.114
    - slot 5 (19:52): **Rage -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Rage = 40 Power [shred]; vs sustained kits (threat table, 15:00 duel): Ambition -46 vim, Rage +536 vim over their average; at that buy (centre): duel +0.826, gank -0.098, reach -0.090
    - slot 6 (22:57): **Faith -> Order**. Order = 90 Armor [damage-reduction]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; vs sustained kits (threat table, 15:00 duel): Order +586 vim, Faith -3184 vim over their average; at that buy (centre): duel +0.668, gank -0.041, reach -0.083
- **vs balanced (default)**: CHANGE, gain +0.087 (basic -0.021 -> best found +0.066); best found wins 96% of the grid by more than the tie.
  - build: Glory, Conquest, Strife, Defiance, Judgement, Fluidity
    - slot 1 (7:16): **Judgement -> Glory**. Glory = 400 Health, 40 Armor [aoe, dot, health-scaling]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; at that buy (centre): duel +0.225, gank -0.042, reach +0.000
    - slot 3 (14:03): **Fluidity -> Strife**. Strife = 250 Health, 30 Power [scaling]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; at that buy (centre): duel +0.457, gank -0.193, reach -0.116
    - slot 4 (17:08): **Ambition -> Defiance**. Defiance = 900 Health [cooldown, low-health, sustain]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; at that buy (centre): duel +0.637, gank -0.167, reach -0.142
    - slot 5 (19:52): **Rage -> Judgement**. Judgement = 250 Health, 40 Power, 15 Penetration [shred]; Rage = 40 Power [shred]; at that buy (centre): duel +0.670, gank -0.146, reach -0.142
    - slot 6 (22:57): **Faith -> Fluidity**. Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; at that buy (centre): duel +0.367, gank -0.049, reach -0.028
  - pierce Judgement: slot 5 now; best slot vs this team 2, vs the average enemy 1; grid mean by slot 1: +0.062, 2: +0.077, 3: +0.062, 4: +0.074, 5: +0.066, 6: +0.064
- **vs balanced (duel_heavy)**: CHANGE, gain +0.195 (basic -0.061 -> best found +0.134); best found wins 100% of the grid by more than the tie.
  - build: Glory, Strife, Conquest, Equilibrium, Rampancy, Subjugation
    - slot 1 (7:16): **Judgement -> Glory**. Glory = 400 Health, 40 Armor [aoe, dot, health-scaling]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; at that buy (centre): duel +0.225, gank -0.042, reach +0.000
    - slot 2 (11:40): **Conquest -> Strife**. Strife = 250 Health, 30 Power [scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; at that buy (centre): duel +0.398, gank -0.851, reach -0.070
    - slot 3 (14:03): **Fluidity -> Conquest**. Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; Fluidity = 35 Haste, 15 Power, 10 MoveSpeed_pct [mobility]; at that buy (centre): duel +0.518, gank -0.080, reach -0.116
    - slot 4 (17:08): **Ambition -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; at that buy (centre): duel +0.673, gank -0.143, reach -0.111
    - slot 5 (19:52): **Rage -> Rampancy**. Rampancy = 550 Health [health-scaling, sustain]; Rage = 40 Power [shred]; at that buy (centre): duel +0.731, gank -0.134, reach -0.108
    - slot 6 (22:57): **Faith -> Subjugation**. Subjugation = 55 Armor, 35 MagicResist, 25 Haste [weaken]; Faith = 325 Health, 50 MagicResist [anti-magic, shaper-fights, shield, sustain]; at that buy (centre): duel +0.555, gank -0.113, reach -0.085

### Petrus: does the team change the build? (every answer on every team's grid)

**default**: how much each build loses against each team, vs that team's own answer (0 = as good; - = better):

| build \ team | physical_heavy | magic_heavy | burst_heavy | cc_heavy | tanky | balanced |
|---|---|---|---|---|---|---|
| basic | +0.156 | +0.104 | +0.087 | +0.126 | +0.152 | +0.087 |
| physical_heavy | +0.000 | +0.076 | +0.022 | -0.006 | +0.010 | -0.007 |
| magic_heavy | +0.069 | +0.000 | -0.016 | +0.057 | +0.095 | -0.012 |
| burst_heavy | +0.042 | +0.046 | +0.000 | +0.022 | +0.048 | -0.006 |
| cc_heavy | +0.009 | +0.074 | +0.023 | +0.000 | +0.020 | -0.001 |
| tanky | -0.012 | +0.114 | +0.044 | -0.010 | +0.000 | +0.015 |
| balanced | +0.055 | +0.070 | +0.028 | +0.037 | +0.068 | +0.000 |

- Team effect (the balanced team's answer used against each other team, mean loss): **+0.052** (worst +0.070); kit-duel effect (balanced answer - basic build, balanced grid): **+0.087**. Tie 0.04.
- A build from another cell beats a team's own answer by more than the tie: balanced: balanced/duel_heavy +0.046.

**duel_heavy**: how much each build loses against each team, vs that team's own answer (0 = as good; - = better):

| build \ team | physical_heavy | magic_heavy | burst_heavy | cc_heavy | tanky | balanced |
|---|---|---|---|---|---|---|
| basic | +0.221 | +0.178 | +0.174 | +0.198 | +0.201 | +0.195 |
| physical_heavy | +0.000 | +0.148 | +0.087 | +0.008 | -0.003 | +0.045 |
| magic_heavy | +0.072 | +0.000 | -0.009 | +0.044 | +0.068 | +0.037 |
| burst_heavy | +0.073 | +0.020 | +0.000 | +0.052 | +0.068 | +0.019 |
| cc_heavy | -0.001 | +0.078 | +0.026 | +0.000 | -0.004 | +0.008 |
| tanky | +0.000 | +0.233 | +0.159 | +0.033 | +0.000 | +0.109 |
| balanced | -0.006 | +0.064 | +0.012 | -0.006 | -0.011 | +0.000 |

- Team effect (the balanced team's answer used against each other team, mean loss): **+0.011** (worst +0.064); kit-duel effect (balanced answer - basic build, balanced grid): **+0.195**. Tie 0.04.
- A build from another cell beats a team's own answer by more than the tie: none.

## Salous

- Basic build (step g): Judgement, Strife, Conquest, Ambition, Rampancy, Justice.
- **vs physical_heavy (default)**: CHANGE, gain +0.049 (basic +0.093 -> best found +0.142); best found wins 63% of the grid by more than the tie.
  - build: Judgement, Strife, Conquest, Equilibrium, Rampancy, Justice
    - slot 4 (17:45): **Ambition -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs physical kits (threat table, 15:00 duel): Equilibrium +905 vim, Ambition +34 vim over their average; at that buy (centre): duel +0.274, gank -0.039, reach +0.005
  - pierce Judgement: slot 1 now; best slot vs this team 1; grid mean by slot 1: +0.142, 2: +0.087, 3: +0.082, 4: +0.095, 5: +0.094, 6: +0.088
- **vs physical_heavy (duel_heavy)**: CHANGE, gain +0.051 (basic +0.090 -> best found +0.141); best found wins 52% of the grid by more than the tie.
  - build: Equilibrium, Judgement, Decay, Order, Conquest, Ambition
    - slot 1 (8:03): **Judgement -> Equilibrium**. Equilibrium = 80 Armor, 30 Haste [cc, weaken]; Judgement = 250 Health, 40 Power, 15 Penetration [shred]; vs physical kits (threat table, 15:00 duel): Equilibrium +905 vim, Judgement +234 vim over their average; at that buy (centre): duel +0.119, gank -0.849, reach +0.037
    - slot 2 (11:49): **Strife -> Judgement**. Judgement = 250 Health, 40 Power, 15 Penetration [shred]; Strife = 250 Health, 30 Power [scaling]; vs physical kits (threat table, 15:00 duel): Judgement +234 vim, Strife +0 vim over their average; at that buy (centre): duel +0.318, gank -0.349, reach +0.033
    - slot 3 (14:47): **Conquest -> Decay**. Decay = 200 Health, 30 Power, 10 Penetration [ability-hit, anti-tank, dot, scaling]; Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; vs physical kits (threat table, 15:00 duel): Decay +106 vim, Conquest +293 vim over their average; at that buy (centre): duel +0.158, gank -0.037, reach -0.039
    - slot 4 (17:45): **Ambition -> Order**. Order = 90 Armor [damage-reduction]; Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; vs physical kits (threat table, 15:00 duel): Order +1135 vim, Ambition +34 vim over their average; at that buy (centre): duel +0.318, gank -0.062, reach -0.056
    - slot 5 (20:23): **Rampancy -> Conquest**. Conquest = 30 Power, 25 Haste, 5 MoveSpeed_pct [after-cast, burst, on-hit]; Rampancy = 550 Health [health-scaling, sustain]; vs physical kits (threat table, 15:00 duel): Conquest +293 vim, Rampancy -226 vim over their average; at that buy (centre): duel +0.223, gank -0.018, reach +0.005
    - slot 6 (24:01): **Justice -> Ambition**. Ambition = 25 Power, 25 Haste, 25 Armor, 10 Lifedrain_pct [low-health, sustain]; Justice = 200 Health, 30 Power, 20 Haste, 10 Mastery [after-cast, mobility]; vs physical kits (threat table, 15:00 duel): Ambition +34 vim, Justice +243 vim over their average; at that buy (centre): duel +0.219, gank +0.013, reach +0.015
  - pierce Judgement: slot 2 now; best slot vs this team 1; grid mean by slot 1: +0.179, 2: +0.141, 3: +0.144, 4: +0.125, 5: +0.119, 6: +0.117
  - pierce Decay: slot 3 now; best slot vs this team 1; grid mean by slot 1: +0.175, 2: +0.144, 3: +0.141, 4: +0.123, 5: +0.117, 6: +0.116
- **vs magic_heavy (default)**: TIE, gain +0.004 (basic +0.080 -> best found +0.085); best found wins 4% of the grid by more than the tie.
  - best found (inside the tie: not used): Conquest, Strife, Fluidity, Faith, Order, Judgement
    - changes: slot 1 Judgement -> Conquest; slot 3 Conquest -> Fluidity; slot 4 Ambition -> Faith; slot 5 Rampancy -> Order; slot 6 Justice -> Judgement
  - pierce Judgement: slot 1 now; best slot vs this team 1; grid mean by slot 1: +0.080, 2: +0.028, 3: +0.021, 4: +0.014, 5: +0.015, 6: +0.011

