# Sim 2.0 picks (step b): the pick per goal vs the live tab

**Step (f): the curves start from the first-clear tree** (reading 'default', cell human / human2014): each goal's 'curves_from' in the json has the policy, its first back and Vim vs the fixed route's, and any tied policy that would move them. The fixed-route picks: results/sim2_picks.md.

Made by `tools/sim2_picks.py` (method `tools/search2.py`, goals `data/goals.json`). Raw: `results/sim2_picks.json`.
Nothing here is live: the site and `tools/guide_data.py` are unchanged. The same inputs always give the same pick (nothing in the sim is random).

- **Score** = power over time: the build is judged after every legendary buy, at the minute the vim curve says it is bought, against a shaper who spent the same vim on plain stats (0 = even). Each moment counts as long as it lasts (the last one until 30:00).
- **Judges** (whole item: every stat and passive can earn): duel (Health left in a 1v1), gank (walk in unseen, catch, trade, escape; move speed counts), kill (kill time), clear_hp (lowest Health in a clear), reach (how much sooner it reaches a fight). Each goal's weights and their why: data/goals.json.
- **Grid** = enemy damage mixes from data/damage_mix.json (75% physical (physical-heavy (one magic shaper), weight 35%), 55% physical (mixed (two magic shapers), weight 40%), 45% physical (magic-heavy (three or more magic shapers), weight 25%)) x enemy behind / even / ahead (its vim x0.85 / 1 / 1.15) x our buys late / on time / early (our vim x0.85 / 1 / 1.15) x 3 time steps. Means and shares are weighted by the mix weights.
- **Top share** = (weighted) share of the games where the build is within 0.04 (Muzzy's tie) of that game's best.
- **Tie group** = every finalist whose mean is within 0.04 of the best mean: equally good. **The pick** comes from it: fewest gap flags, then the clearer identity (more of its damage from one source; only a gap over 5% counts), then top share, then mean.
- A slot is **confident** when one item is in that slot of a top build (within 0.04 of the best) in at least 70% of the games and no other item is (among builds with the pick's first 3 items). Shares can add up past 100%: two builds can tie in the same game.
- **Vim curve:** an item's worth = its stats at the vim rates + its passive's measured worth for this shaper and goal; / its price: over the curve above 1.10, under below 0.90. A build's efficiency = the same for all six items together.
- **Haste model:** 'ratio' (no cooldown cap, attack speed one sum), the engine's. Each goal's best finalists are also re-judged on the grid under the other model; the line says if the pick changes.
- **Plays as** = where its damage comes from in the even level-16 duel (one source >= 35%, else the family: ability-combo / item-proc / all-round), plus its body and tempo vs a shaper with the same vim in plain stats: tank = effective Health >= 1.2x, glass <= 0.9x; fast (assassin / skirmisher / juggernaut) = kills >= 1.25x faster; 'with sustain' = heals >= 25% of its Health in that duel. The % after it = share of damage from its single biggest source (clarity).
- **Power spikes** = the buys where its score jumps most against the field (the median of every build stage 2 judged, at that minute); 'best vs the field' = the minute it is furthest ahead.
- **Gap flags:** stacked_stat (one stat >= 50% of its stat vim and >= 2.5x the next); haste_past_cap (>= 15 Haste past the cooldown cap); lead_from_<x> (its lead over the field loses more than 50% when an UNSURE part is read the other way: the Haste model, Armor/MR vim rates x1.5 or /1.5, Rage piercing creatures); no_cc_enemy (lead mostly from the duel and >= 60% of its damage is attacks/spin, which CC would stop; the duel enemy has no CC); no_parasite (deals < 90% of the field's damage per second on a long single-target fight; the Parasite is not in the sim). Lead = centre score minus the field median (finalists + 30 stage-2 builds); leads under 0.02 count as none.

## Armor Bruiser (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0, 'reach': 0.25}. First back for the vim curve: Might.
- **These 13 builds are equally good** (mean within 0.04 of the best):
  - Decay > Vengeance > Ambition > Justice > Adamance > Defiance: mean +0.091, worst -0.105, top share 96%; ability-combo bruiser (35%); 0 flags
  - Decay > Vengeance > Ambition > Glory > Adamance > Defiance: mean +0.092, worst -0.119, top share 93%; ability-combo bruiser (34%); 0 flags
  - Decay > Ambition > Justice > Faith > Adamance > Defiance: mean +0.100, worst -0.085, top share 91%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Vengeance > Ambition > Equilibrium > Adamance > Defiance: mean +0.094, worst -0.127, top share 87%; ability-combo bruiser (34%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Passion > Defiance: mean +0.089, worst -0.139, top share 83%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Glory > Defiance: mean +0.087, worst -0.135, top share 83%; ability-combo bruiser (34%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Equilibrium > Defiance: mean +0.088, worst -0.148, top share 80%; ability-combo bruiser (34%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Justice > Defiance: mean +0.079, worst -0.137, top share 68%; ability-combo bruiser (35%); 0 flags
  - Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance: mean +0.108, worst -0.082, top share 100%; ability-combo bruiser (30%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Subjugation > Defiance: mean +0.099, worst -0.122, top share 94%; ability-combo bruiser (30%); 0 flags
  - Decay > Glory > Ambition > Adamance > Subjugation > Defiance: mean +0.086, worst -0.102, top share 66%; all-round bruiser (23%); 0 flags
  - Decay > Strife > Glory > Subjugation > Adamance > Defiance: mean +0.072, worst -0.141, top share 37%; all-round tank (24%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Strife > Defiance: mean +0.075, worst -0.137, top share 56%; Reprimand (Q) bruiser (38%); 1 flags
- **Pick:** Decay > Vengeance > Ambition > Justice > Adamance > Defiance, because fewer gap flags (0) than 1 of the 12 others; a clearer identity ('ability-combo bruiser', 35% of its damage from one source) than 4 others (at most 30%); the highest top share (96%) of the 8 equally clear ones
  - mean +0.091, worst -0.105, top share 96%; build efficiency 0.83 (vim curve)
  - plays as: **ability-combo bruiser** (35% of its damage from one source)
  - power spikes: 7:16 (#1) +0.03, 12:00 (#2) +0.28; best vs the field at 12:00 (+0.28)
  - gap flags: none
  - the old rule (highest top share) would pick Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance
  - under the other Haste model ('old'): pick the same
  - judge weights: the pick stays under 5 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x2 -> Decay > Ambition > Justice > Faith > Adamance > Defiance; gank x0.5 -> Decay > Ambition > Justice > Faith > Adamance > Defiance; gank off -> Decay > Faith > Equilibrium > Justice > Adamance > Defiance (our pick leaves the tie group); reach x2 -> Decay > Ambition > Justice > Faith > Adamance > Defiance
- **Glory: with vs without** (whole grid; 5 finalists with it, 12 without)
  - best with Glory: Decay > Vengeance > Ambition > Glory > Adamance > Defiance: mean +0.092, worst -0.119, top share 93%; ability-combo bruiser; flags none
  - best without: Decay > Vengeance > Ambition > Justice > Adamance > Defiance: mean +0.091, worst -0.105, top share 96%; ability-combo bruiser; flags none
  - mean gap +0.002 (a tie); the best with Glory beats the best without in 8% of games (clearly, by more than 0.04: 0%; clearly loses: 2%); where it sits when it wins: slot 2 68%, slot 3 32%
- **Vim curve check:** under the curve in the pick: Decay, Vengeance, Justice, Adamance, Defiance; over the curve, not in the pick: none
- **Live tab:** Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance
  - mean +0.108, worst -0.082, top share 100%
  - vs pick: different items; mean gap -0.018 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Justice** 100%, **Adamance** 100%, **Defiance** 100%; best other: Glory 100%, Subjugation 100%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Justice, Glory, Subjugation, Adamance, Equilibrium): Justice tops 100%; Glory tops 100% (10 builds with this core)
    - Justice wins most: no clear pattern (spread over the games)
    - Glory wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Adamance, Subjugation, Glory, Equilibrium, Passion, Justice, Strife): Adamance tops 100%; Subjugation tops 99% (10 builds with this core)
    - Adamance wins most: no clear pattern (spread over the games)
    - Subjugation wins most: no clear pattern (spread over the games)
  - 6th: **Defiance**, confident (tops 100% of games; 10 builds with this core in the grid)
- Pick after each buy (on-time game): #1 7:16 lv7 +0.08, #2 12:00 lv9 +0.36, #3 15:05 lv11 +0.09, #4 18:51 lv12 +0.04, #5 22:16 lv14 +0.05, #6 25:41 lv16 +0.02
- Live after each buy: #1 7:16 lv7 +0.08, #2 12:00 lv9 +0.36, #3 15:05 lv11 +0.09, #4 18:30 lv12 +0.01, #5 21:55 lv14 +0.09, #6 25:21 lv16 +0.05
- Stage 1 vs stage 2: 514800 builds ranked; 1084 judged by the full sim; rank correlation +0.78 over all judged, +0.78 inside the top 1043; stage-2 winner was stage-1 rank 3453 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 2.3, 'stage2': 620.7, 'grid': 470.5, 'playstyle': 147.2, 'other_haste_model': 264.1, 'total': 1543.0}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance (live) | +0.108 | -0.082 | 100% | 0.83 | ability-combo bruiser (30%) | 12:00 (#2) +0.28, 21:55 (#5) +0.09; best vs the field at 12:00 (+0.28) | - |
| Decay > Ambition > Justice > Faith > Adamance > Defiance | +0.100 | -0.085 | 91% | 0.83 | Reprimand (Q) bruiser (36%) | 11:40 (#2) +0.09, 21:55 (#5) +0.09; best vs the field at 21:55 (+0.20) | - |
| Decay > Vengeance > Ambition > Adamance > Subjugation > Defiance | +0.099 | -0.122 | 94% | 0.83 | ability-combo bruiser (30%) | 12:00 (#2) +0.28, 21:55 (#5) +0.07; best vs the field at 12:00 (+0.28) | - |
| Decay > Vengeance > Ambition > Equilibrium > Adamance > Defiance | +0.094 | -0.127 | 87% | 0.85 | ability-combo bruiser (34%) | 12:00 (#2) +0.28, 21:35 (#5) +0.03; best vs the field at 12:00 (+0.28) | - |
| Decay > Vengeance > Ambition > Glory > Adamance > Defiance | +0.092 | -0.119 | 93% | 0.84 | ability-combo bruiser (34%) | 12:00 (#2) +0.28, 18:10 (#4) +0.04; best vs the field at 12:00 (+0.28) | - |
| Decay > Vengeance > Ambition > Justice > Adamance > Defiance | +0.091 | -0.105 | 96% | 0.83 | ability-combo bruiser (35%) | 7:16 (#1) +0.03, 12:00 (#2) +0.28; best vs the field at 12:00 (+0.28) | - |
| Decay > Vengeance > Ambition > Adamance > Passion > Defiance | +0.089 | -0.139 | 83% | 0.85 | Reprimand (Q) bruiser (36%) | 12:00 (#2) +0.28, 21:55 (#5) +0.05; best vs the field at 12:00 (+0.28) | - |
| Decay > Vengeance > Ambition > Adamance > Equilibrium > Defiance | +0.088 | -0.148 | 80% | 0.85 | ability-combo bruiser (34%) | 12:00 (#2) +0.28, 21:35 (#5) +0.03; best vs the field at 12:00 (+0.28) | - |
| Decay > Vengeance > Ambition > Adamance > Glory > Defiance | +0.087 | -0.135 | 83% | 0.84 | ability-combo bruiser (34%) | 12:00 (#2) +0.28, 21:35 (#5) +0.04; best vs the field at 12:00 (+0.28) | - |
| Decay > Glory > Ambition > Adamance > Subjugation > Defiance | +0.086 | -0.102 | 66% | 0.83 | all-round bruiser (23%) | 11:40 (#2) +0.10, 21:35 (#5) +0.07; best vs the field at 21:35 (+0.18) | - |
| Decay > Vengeance > Ambition > Adamance > Justice > Defiance | +0.079 | -0.137 | 68% | 0.83 | ability-combo bruiser (35%) | 12:00 (#2) +0.28, 22:16 (#5) +0.03; best vs the field at 12:00 (+0.28) | - |
| Decay > Vengeance > Ambition > Adamance > Strife > Defiance | +0.075 | -0.137 | 56% | 0.80 | Reprimand (Q) bruiser (38%) | 7:16 (#1) +0.03, 12:00 (#2) +0.28; best vs the field at 12:00 (+0.28) | lead_from_haste_old |
| Decay > Strife > Glory > Subjugation > Adamance > Defiance | +0.072 | -0.141 | 37% | 0.77 | all-round tank (24%) | 14:24 (#3) +0.23, 21:14 (#5) +0.04; best vs the field at 14:24 (+0.22) | - |
| Decay > Faith > Equilibrium > Justice > Adamance > Defiance | +0.067 | -0.149 | 52% | 0.82 | ability-combo bruiser (33%) | 11:40 (#2) +0.10, 21:55 (#5) +0.05; best vs the field at 21:55 (+0.21) | - |
| Glory > Strife > Decay > Subjugation > Adamance > Defiance | +0.064 | -0.165 | 41% | 0.77 | all-round tank (24%) | 11:19 (#2) +0.06, 14:24 (#3) +0.21; best vs the field at 14:24 (+0.22) | - |
| Decay > Equilibrium > Faith > Justice > Adamance > Defiance | +0.059 | -0.179 | 33% | 0.82 | ability-combo bruiser (33%) | 11:40 (#2) +0.03, 21:55 (#5) +0.05; best vs the field at 21:55 (+0.21) | - |
| Decay > Vengeance > Strife > Subjugation > Adamance > Defiance | +0.057 | -0.166 | 35% | 0.77 | ability-combo tank (33%) | 12:00 (#2) +0.28, 21:35 (#5) +0.04; best vs the field at 12:00 (+0.28) | - |

Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):

| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |
|---|---|---|---|---|---|
| Ambition | 2700 | 2325 | +306 | 0.97 | on |
| Equilibrium | 2700 | 2100 | +386 | 0.92 | on |
| Passion | 3000 | 2250 | +424 | 0.89 | under |
| Rampancy | 2400 | 1100 | +1014 | 0.88 | under |
| Vengeance | 3000 | 1850 | +746 | 0.87 | under |
| Decay | 2700 | 1700 | +638 | 0.87 | under |
| Preservation | 2700 | 1650 | +653 | 0.85 | under |
| Glory | 2700 | 1400 | +881 | 0.84 | under |
| Order | 2100 | 1350 | +423 | 0.84 | under |
| Faith | 2700 | 1150 | +1096 | 0.83 | under |
| Justice | 3300 | 2500 | +183 | 0.81 | under |
| Subjugation | 3000 | 1925 | +414 | 0.78 | under |
| Adamance | 3000 | 1950 | +320 | 0.76 | under |
| Defiance | 3000 | 1800 | +457 | 0.75 | under |
| Inevitability | 3000 | 1900 | +0 | 0.63 | under |
| Hope | 3000 | 1300 | +462 | 0.59 | under |
| Strife | 2400 | 1400 | +0 | 0.58 | under |
| Prosperity | 3300 | 1350 | +24 | 0.42 | under |

## Scaling (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0, 'reach': 0.25}. First back for the vim curve: Might, Life.
- **These 13 builds are equally good** (mean within 0.04 of the best):
  - Strife > Subjugation > Judgement > Decay > Faith > Justice: mean +0.066, worst -0.126, top share 100%; ability-combo bruiser (31%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Rampancy: mean +0.065, worst -0.123, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Vengeance: mean +0.064, worst -0.122, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Rampancy > Faith: mean +0.062, worst -0.124, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Rebirth: mean +0.060, worst -0.122, top share 100%; ability-combo bruiser (28%); 0 flags
  - Strife > Subjugation > Judgement > Rampancy > Decay > Faith: mean +0.060, worst -0.125, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Justice > Faith: mean +0.060, worst -0.129, top share 100%; ability-combo bruiser (31%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Vengeance > Faith: mean +0.058, worst -0.120, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Faith > Rampancy: mean +0.053, worst -0.139, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Rampancy > Vengeance: mean +0.053, worst -0.129, top share 100%; ability-combo skirmisher (31%); 0 flags
  - Strife > Subjugation > Decay > Judgement > Faith > Vengeance: mean +0.049, worst -0.160, top share 70%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Decay > Judgement > Faith > Rampancy: mean +0.050, worst -0.163, top share 67%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Decay > Judgement > Rampancy > Faith: mean +0.047, worst -0.164, top share 67%; ability-combo tank (29%); 0 flags
- **Pick:** Strife > Subjugation > Judgement > Decay > Faith > Justice, because the highest mean (+0.066) of the equally clear ones with the top share (100%)
  - mean +0.066, worst -0.126, top share 100%; build efficiency 0.82 (vim curve)
  - plays as: **ability-combo bruiser** (31% of its damage from one source)
  - power spikes: 14:44 (#3) +0.04, 20:54 (#5) +0.05; best vs the field at 20:54 (+0.11)
  - gap flags: none
  - under the other Haste model ('old'): pick **changes** to Strife > Subjugation > Judgement > Decay > Faith > Rampancy (mean +0.053, top share 100%)
  - judge weights: the pick stays under 5 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x2 -> Strife > Subjugation > Judgement > Decay > Faith > Rampancy; duel off -> Strife > Subjugation > Judgement > Justice > Faith > Rampancy; gank x0.5 -> Strife > Subjugation > Judgement > Decay > Faith > Rampancy; gank off -> Strife > Subjugation > Judgement > Decay > Faith > Rampancy
- **Vim curve check:** under the curve in the pick: Strife, Subjugation, Decay, Faith, Justice; over the curve, not in the pick: none
- **Live tab:** Strife > Subjugation > Judgement > Decay > Faith > Rampancy
  - mean +0.065, worst -0.123, top share 100%
  - vs pick: different items; mean gap +0.001 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Decay** 100%, **Faith** 100%, **Justice** 100%; best other: Rebirth 100%, Vengeance 100%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Rampancy, Justice, Decay): Rampancy tops 100%; Justice tops 100% (10 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Justice wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Justice, Decay, Vengeance, Faith, Rampancy): Justice tops 100%; Decay tops 100% (10 builds with this core)
    - Justice wins most: no clear pattern (spread over the games)
    - Decay wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Rebirth, Justice, Faith, Vengeance, Rampancy): Rebirth tops 100%; Justice tops 100% (10 builds with this core)
    - Rebirth wins most: no clear pattern (spread over the games)
    - Justice wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 6:37 lv7 -0.04, #2 11:40 lv9 -0.03, #3 14:44 lv10 +0.09, #4 17:49 lv12 +0.11, #5 20:54 lv13 +0.17, #6 24:39 lv15 +0.14
- Live after each buy: #1 6:37 lv7 -0.04, #2 11:40 lv9 -0.03, #3 14:44 lv10 +0.09, #4 17:49 lv12 +0.11, #5 20:54 lv13 +0.17, #6 23:38 lv15 +0.16
- Stage 1 vs stage 2: 5712 builds ranked; 605 judged by the full sim; rank correlation +0.63 over all judged, +0.61 inside the top 567; stage-2 winner was stage-1 rank 256 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 0.0, 'stage2': 278.3, 'grid': 361.3, 'playstyle': 137.4, 'other_haste_model': 263.8, 'total': 1048.1}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Strife > Subjugation > Judgement > Decay > Faith > Justice | +0.066 | -0.126 | 100% | 0.82 | ability-combo bruiser (31%) | 14:44 (#3) +0.04, 20:54 (#5) +0.05; best vs the field at 20:54 (+0.11) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Rampancy (live) | +0.065 | -0.123 | 100% | 0.83 | ability-combo tank (29%) | 14:44 (#3) +0.04, 20:54 (#5) +0.05; best vs the field at 20:54 (+0.11) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Vengeance | +0.064 | -0.122 | 100% | 0.83 | ability-combo tank (29%) | 14:44 (#3) +0.04, 20:54 (#5) +0.05; best vs the field at 20:54 (+0.11) | - |
| Strife > Subjugation > Judgement > Decay > Rampancy > Faith | +0.062 | -0.124 | 100% | 0.83 | ability-combo tank (29%) | 14:44 (#3) +0.04, 20:33 (#5) +0.03; best vs the field at 20:33 (+0.10) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Rebirth | +0.060 | -0.122 | 100% | 0.84 | ability-combo bruiser (28%) | 14:44 (#3) +0.04, 20:54 (#5) +0.05; best vs the field at 20:54 (+0.11) | - |
| Strife > Subjugation > Judgement > Rampancy > Decay > Faith | +0.060 | -0.125 | 100% | 0.83 | ability-combo tank (29%) | 14:44 (#3) +0.04, 20:33 (#5) +0.05; best vs the field at 20:33 (+0.10) | - |
| Strife > Subjugation > Judgement > Decay > Justice > Faith | +0.060 | -0.129 | 100% | 0.82 | ability-combo bruiser (31%) | 14:44 (#3) +0.04, 17:49 (#4) +0.02; best vs the field at 17:49 (+0.07) | - |
| Strife > Subjugation > Judgement > Decay > Vengeance > Faith | +0.058 | -0.120 | 100% | 0.83 | ability-combo tank (29%) | 14:44 (#3) +0.04, 17:49 (#4) +0.02; best vs the field at 17:49 (+0.07) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Rampancy | +0.053 | -0.139 | 100% | 0.82 | ability-combo bruiser (30%) | 14:44 (#3) +0.04, 21:35 (#5) +0.07; best vs the field at 21:35 (+0.07) | - |
| Strife > Subjugation > Judgement > Decay > Rampancy > Vengeance | +0.053 | -0.129 | 100% | 0.84 | ability-combo skirmisher (31%) | 14:44 (#3) +0.04, 20:33 (#5) +0.03; best vs the field at 20:33 (+0.10) | - |
| Strife > Subjugation > Decay > Judgement > Faith > Rampancy | +0.050 | -0.163 | 67% | 0.83 | ability-combo tank (29%) | 17:49 (#4) +0.07, 20:54 (#5) +0.05; best vs the field at 20:54 (+0.11) | - |
| Strife > Subjugation > Decay > Judgement > Faith > Vengeance | +0.049 | -0.160 | 70% | 0.83 | ability-combo tank (29%) | 17:49 (#4) +0.07, 20:54 (#5) +0.05; best vs the field at 20:54 (+0.11) | - |
| Strife > Subjugation > Decay > Judgement > Rampancy > Faith | +0.047 | -0.164 | 67% | 0.83 | ability-combo tank (29%) | 17:49 (#4) +0.07, 20:33 (#5) +0.03; best vs the field at 20:33 (+0.10) | - |

Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):

| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |
|---|---|---|---|---|---|
| Judgement | 2700 | 2300 | +513 | 1.04 | on |
| Rebirth | 3300 | 2300 | +756 | 0.93 | on |
| Rampancy | 2400 | 1100 | +1014 | 0.88 | under |
| Decay | 2700 | 1700 | +638 | 0.87 | under |
| Vengeance | 3000 | 1850 | +746 | 0.87 | under |
| Faith | 2700 | 1150 | +1096 | 0.83 | under |
| Justice | 3300 | 2500 | +183 | 0.81 | under |
| Subjugation | 3000 | 1925 | +414 | 0.78 | under |
| Defiance | 3000 | 1800 | +457 | 0.75 | under |
| Inevitability | 3000 | 1900 | +0 | 0.63 | under |
| Stability | 2400 | 1500 | +0 | 0.62 | under |
| Strife | 2400 | 1400 | +0 | 0.58 | under |
| Prosperity | 3300 | 1350 | +24 | 0.42 | under |

## Burst (Petrus)

- Judge: {'kill': 1.0, 'gank': 0.5, 'duel': 0.25, 'reach': 0.25}. First back for the vim curve: Power, Time.
- **These 5 builds are equally good** (mean within 0.04 of the best):
  - Destruction > Judgement > Divinity > Rage > Potency > Pain: mean +0.959, worst +0.394, top share 56%; ability-combo assassin (30%); 0 flags
  - Destruction > Judgement > Divinity > Rage > Potency > Justice: mean +0.994, worst +0.416, top share 54%; ability-combo assassin (32%); 0 flags
  - Destruction > Judgement > Rage > Divinity > Potency > Justice: mean +0.992, worst +0.391, top share 51%; ability-combo assassin (32%); 0 flags
  - Destruction > Judgement > Rage > Potency > Divinity > Justice: mean +0.960, worst +0.381, top share 39%; ability-combo assassin (32%); 0 flags
  - Destruction > Judgement > Divinity > Rage > Potency > Conquest: mean +0.998, worst +0.428, top share 81%; auto-attack assassin (35%); 1 flags
- **Pick:** Destruction > Judgement > Divinity > Rage > Potency > Pain, because fewer gap flags (0) than 1 of the 4 others; the highest top share (56%) of the 4 equally clear ones
  - mean +0.959, worst +0.394, top share 56%; build efficiency 1.25 (vim curve)
  - plays as: **ability-combo assassin** (30% of its damage from one source)
  - power spikes: 18:30 (#4) +0.46, 21:55 (#5) +0.46; best vs the field at 24:39 (+1.42)
  - gap flags: none
  - the old rule (highest top share) would pick Destruction > Judgement > Divinity > Rage > Potency > Conquest
  - under the other Haste model ('old'): pick **changes** to Destruction > Judgement > Rage > Potency > Conquest > Divinity (mean +0.979, top share 67%)
  - judge weights: the pick stays under 2 of 12 what-ifs (each judge x0.5, x2, off); it changes under: kill x0.5 -> Destruction > Judgement > Divinity > Rage > Potency > Justice; kill x2 -> Destruction > Judgement > Divinity > Rage > Potency > Justice (our pick leaves the tie group); kill off -> Destruction > Judgement > Divinity > Potency > Rage > Justice (our pick leaves the tie group); gank x0.5 -> Destruction > Judgement > Divinity > Rage > Potency > Justice (our pick leaves the tie group); gank x2 -> Destruction > Judgement > Rage > Divinity > Potency > Justice; gank off -> Destruction > Judgement > Rage > Divinity > Potency > Justice (our pick leaves the tie group); duel x0.5 -> Destruction > Judgement > Divinity > Rage > Potency > Justice (our pick leaves the tie group); duel off -> Destruction > Judgement > Divinity > Rage > Potency > Justice (our pick leaves the tie group); reach x0.5 -> Destruction > Judgement > Divinity > Rage > Potency > Justice (our pick leaves the tie group); reach off -> Destruction > Judgement > Divinity > Rage > Potency > Justice (our pick leaves the tie group)
- **Conquest: with vs without** (whole grid; 7 finalists with it, 14 without)
  - best with Conquest: Destruction > Judgement > Divinity > Rage > Potency > Conquest: mean +0.998, worst +0.428, top share 81%; auto-attack assassin; flags ['stacked_stat']
  - best without: Destruction > Judgement > Divinity > Rage > Potency > Pain: mean +0.959, worst +0.394, top share 56%; ability-combo assassin; flags none
  - mean gap +0.039 (a tie); the best with Conquest beats the best without in 44% of games (clearly, by more than 0.04: 12%; clearly loses: 11%); where it sits when it wins: slot 2 17%, slot 6 83%
- **Vim curve check:** under the curve in the pick: none (tested its least efficient item instead: Pain); over the curve, not in the pick: Preservation, Conquest, Hostility, Wisdom
  - Pain (1.00) kept over Preservation (1.39): swapping changes the centre score by -0.092; synergy: Pain works with the rest of the build (+-6021 vim of pair value vs -6546 for Preservation)
  - Pain (1.00) kept over Conquest (1.35): swapping changes the centre score by +0.146; the swap scores about the same or better in the full sim: the pick's item is not needed (a tie or a judge gap)
- **Live tab:** Destruction > Judgement > Rage > Potency > Conquest > Divinity
  - mean +0.942, worst +0.364, top share 16%
  - vs pick: different items; mean gap +0.017 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Rage** 100%, **Potency** 100%, **Pain** 63%; best other: Conquest 89%, Justice 56%
- Slots 4-6 (exact position):
  - 4th: **Rage**, confident (tops 100% of games; 10 builds with this core in the grid)
  - 5th: **Potency**, confident (tops 100% of games; 10 builds with this core in the grid)
  - 6th: **Conquest**, confident (tops 89% of games; 10 builds with this core in the grid)
- Pick after each buy (on-time game): #1 7:56 lv7 +0.43, #2 12:00 lv9 +0.46, #3 15:46 lv11 +0.47, #4 18:30 lv12 +0.92, #5 21:55 lv14 +1.41, #6 24:39 lv15 +1.81
- Live after each buy: #1 7:56 lv7 +0.43, #2 12:00 lv9 +0.46, #3 14:44 lv10 +0.45, #4 18:10 lv12 +0.66, #5 21:14 lv14 +1.00, #6 25:00 lv16 +2.48
- Stage 1 vs stage 2: 1563120 builds ranked; 2540 judged by the full sim; rank correlation +0.56 over all judged, +0.56 inside the top 2501; stage-2 winner was stage-1 rank 7860 (inside the cut).
- Run time: {'pairs': 0.5, 'stage1': 7.5, 'stage2': 867.1, 'grid': 564.2, 'playstyle': 157.3, 'other_haste_model': 272.3, 'total': 1877.7}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Destruction > Judgement > Divinity > Rage > Potency > Conquest | +0.998 | +0.428 | 81% | 1.30 | auto-attack assassin (35%) | 21:55 (#5) +0.46, 25:00 (#6) +1.06; best vs the field at 25:00 (+2.08) | stacked_stat |
| Destruction > Judgement > Divinity > Rage > Potency > Justice | +0.994 | +0.416 | 54% | 1.21 | ability-combo assassin (32%) | 21:55 (#5) +0.46, 25:41 (#6) +1.06; best vs the field at 25:41 (+2.06) | - |
| Destruction > Judgement > Rage > Divinity > Potency > Justice | +0.992 | +0.391 | 51% | 1.21 | ability-combo assassin (32%) | 18:30 (#4) +0.47, 25:41 (#6) +1.06; best vs the field at 25:41 (+2.06) | - |
| Destruction > Judgement > Rage > Potency > Divinity > Justice | +0.960 | +0.381 | 39% | 1.21 | ability-combo assassin (32%) | 21:55 (#5) +0.72, 25:41 (#6) +1.06; best vs the field at 25:41 (+2.06) | - |
| Destruction > Judgement > Divinity > Rage > Potency > Pain | +0.959 | +0.394 | 56% | 1.25 | ability-combo assassin (30%) | 18:30 (#4) +0.46, 21:55 (#5) +0.46; best vs the field at 24:39 (+1.42) | - |
| Destruction > Judgement > Rage > Conquest > Divinity > Potency | +0.943 | +0.379 | 19% | 1.30 | auto-attack assassin (35%) | 21:35 (#5) +0.43, 25:00 (#6) +1.29; best vs the field at 25:00 (+2.08) | stacked_stat |
| Destruction > Judgement > Divinity > Rage > Potency > Supremacy | +0.943 | +0.392 | 48% | 1.25 | ability-combo assassin (27%) | 18:30 (#4) +0.46, 21:55 (#5) +0.46; best vs the field at 25:00 (+1.35) | stacked_stat |
| Destruction > Judgement > Rage > Conquest > Potency > Divinity | +0.943 | +0.368 | 22% | 1.30 | auto-attack assassin (35%) | 17:49 (#4) +0.34, 25:00 (#6) +1.47; best vs the field at 25:00 (+2.08) | stacked_stat |
| Destruction > Judgement > Divinity > Potency > Rage > Justice | +0.942 | +0.423 | 22% | 1.21 | ability-combo assassin (32%) | 21:55 (#5) +0.96, 25:41 (#6) +1.06; best vs the field at 25:41 (+2.06) | - |
| Destruction > Judgement > Rage > Potency > Conquest > Divinity (live) | +0.942 | +0.364 | 16% | 1.30 | auto-attack assassin (35%) | 21:14 (#5) +0.33, 25:00 (#6) +1.47; best vs the field at 25:00 (+2.08) | stacked_stat |
| Destruction > Judgement > Divinity > Rage > Potency > Assimilation | +0.939 | +0.393 | 41% | 1.20 | ability-combo assassin (28%) | 18:30 (#4) +0.46, 21:55 (#5) +0.46; best vs the field at 25:21 (+1.36) | stacked_stat |
| Destruction > Judgement > Conquest > Rage > Divinity > Potency | +0.938 | +0.380 | 19% | 1.30 | auto-attack assassin (35%) | 21:35 (#5) +0.43, 25:00 (#6) +1.29; best vs the field at 25:00 (+2.08) | stacked_stat |
| Destruction > Conquest > Judgement > Rage > Divinity > Potency | +0.936 | +0.378 | 19% | 1.30 | auto-attack assassin (35%) | 21:35 (#5) +0.43, 25:00 (#6) +1.29; best vs the field at 25:00 (+2.08) | stacked_stat |
| Destruction > Conquest > Judgement > Rage > Potency > Divinity | +0.935 | +0.368 | 22% | 1.30 | auto-attack assassin (35%) | 17:49 (#4) +0.41, 25:00 (#6) +1.47; best vs the field at 25:00 (+2.08) | stacked_stat |
| Destruction > Judgement > Divinity > Rage > Justice > Potency | +0.930 | +0.393 | 15% | 1.21 | ability-combo assassin (32%) | 18:30 (#4) +0.46, 25:41 (#6) +1.34; best vs the field at 25:41 (+2.06) | - |
| Destruction > Judgement > Divinity > Rage > Potency > Ruin | +0.921 | +0.399 | 26% | 1.23 | ability-combo assassin (30%) | 21:55 (#5) +0.46, 25:21 (#6) +0.49; best vs the field at 25:21 (+1.49) | stacked_stat |
| Destruction > Divinity > Judgement > Rage > Justice > Potency | +0.915 | +0.364 | 7% | 1.21 | ability-combo assassin (32%) | 18:30 (#4) +0.46, 25:41 (#6) +1.34; best vs the field at 25:41 (+2.06) | - |
| Destruction > Judgement > Rage > Potency > Divinity > Wisdom | +0.906 | +0.357 | 11% | 1.27 | ability-combo assassin (27%) | 21:55 (#5) +0.72, 25:21 (#6) +0.34; best vs the field at 25:21 (+1.34) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Divinity > Hostility | +0.882 | +0.358 | 5% | 1.29 | ability-combo assassin (28%) | 21:55 (#5) +0.72, 25:21 (#6) +0.35; best vs the field at 25:21 (+1.36) | - |
| Destruction > Judgement > Divinity > Rage > Potency > Pursuit | +0.879 | +0.402 | 31% | 1.21 | ability-combo assassin (28%) | 21:55 (#5) +0.46, 25:00 (#6) +0.48; best vs the field at 25:00 (+1.50) | stacked_stat |
| Destruction > Judgement > Divinity > Rage > Potency > Finesse | +0.874 | +0.400 | 30% | 1.23 | ability-combo assassin (28%) | 21:55 (#5) +0.46, 25:21 (#6) +0.49; best vs the field at 25:21 (+1.49) | stacked_stat |

Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):

| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |
|---|---|---|---|---|---|
| Destruction | 3000 | 1800 | +2920 | 1.57 | over |
| Preservation | 2700 | 1650 | +2113 | 1.39 | over |
| Conquest | 2700 | 1950 | +1690 | 1.35 | over |
| Rage | 2400 | 1200 | +1899 | 1.29 | over |
| Hostility | 3000 | 1920 | +1860 | 1.26 | over |
| Judgement | 2700 | 2300 | +1088 | 1.25 | over |
| Potency | 3000 | 2400 | +1125 | 1.18 | over |
| Divinity | 3300 | 2850 | +1016 | 1.17 | over |
| Wisdom | 3000 | 1800 | +1688 | 1.16 | over |
| Dominance | 3600 | 3000 | +776 | 1.05 | on |
| Supremacy | 2700 | 2700 | +0 | 1.00 | on |
| Pain | 2400 | 2400 | +0 | 1.00 | on |
| Ruin | 3000 | 1800 | +971 | 0.92 | on |
| Finesse | 3000 | 1800 | +923 | 0.91 | on |
| Corruption | 2100 | 1800 | +0 | 0.86 | under |
| Justice | 3300 | 2500 | +296 | 0.85 | under |
| Adamance | 3000 | 1950 | +562 | 0.84 | under |
| Assimilation | 3000 | 2350 | +0 | 0.78 | under |
| Pursuit | 2700 | 2100 | +0 | 0.78 | under |

## On-hit sustain (example goal) (Freia)

- Judge: {'duel': 1.0, 'clear_hp': 1.0, 'reach': 0.25}. First back for the vim curve: Hunger, Clarity.
- **These 19 builds are equally good** (mean within 0.04 of the best):
  - Ambition > Creation > Ruin > Voracity > Betrayal > Finesse: mean -0.018, worst -0.208, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Ruin > Voracity > Finesse > Betrayal: mean -0.019, worst -0.190, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Ruin > Finesse > Voracity > Betrayal: mean -0.027, worst -0.203, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Resonance > Finesse > Betrayal: mean -0.026, worst -0.214, top share 96%; auto-attack glass cannon with sustain (83%); 1 flags
  - Creation > Ambition > Voracity > Finesse > Betrayal > Ruin: mean -0.024, worst -0.203, top share 96%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Ruin > Finesse > Betrayal > Voracity: mean -0.034, worst -0.205, top share 95%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Ruin > Betrayal > Voracity > Finesse: mean -0.027, worst -0.224, top share 94%; on-hit glass cannon with sustain (84%); 1 flags
  - Creation > Ambition > Voracity > Finesse > Ruin > Betrayal: mean -0.031, worst -0.205, top share 92%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Ruin > Betrayal > Finesse > Voracity: mean -0.034, worst -0.208, top share 92%; on-hit glass cannon with sustain (84%); 1 flags
  - Creation > Ambition > Voracity > Ruin > Finesse > Betrayal: mean -0.035, worst -0.211, top share 91%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Ruin > Voracity > Betrayal > Resonance: mean -0.027, worst -0.224, top share 89%; on-hit glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Ruin > Duress: mean -0.033, worst -0.204, top share 84%; auto-attack glass cannon with sustain (84%); 1 flags
  - Creation > Ambition > Betrayal > Voracity > Ruin > Finesse: mean -0.036, worst -0.247, top share 79%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Ruin > Voracity > Betrayal > Fate: mean -0.036, worst -0.223, top share 78%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Ruin > Voracity > Betrayal > Furor: mean -0.037, worst -0.224, top share 77%; on-hit glass cannon with sustain (85%); 1 flags
  - Ambition > Creation > Ruin > Voracity > Resonance > Finesse: mean -0.043, worst -0.239, top share 66%; on-hit glass cannon with sustain (83%); 1 flags
  - Ambition > Voracity > Betrayal > Finesse > Ruin > Furor: mean -0.052, worst -0.263, top share 48%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Betrayal > Voracity > Finesse > Ruin > Furor: mean -0.052, worst -0.273, top share 46%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Voracity > Betrayal > Resonance > Finesse > Ruin: mean -0.057, worst -0.288, top share 35%; on-hit glass cannon with sustain (82%); 1 flags
- **Pick:** Ambition > Creation > Ruin > Voracity > Betrayal > Finesse, because the highest mean (-0.018) of the equally clear ones with the top share (100%)
  - mean -0.018, worst -0.208, top share 100%; build efficiency 0.88 (vim curve)
  - plays as: **on-hit glass cannon with sustain** (84% of its damage from one source)
  - power spikes: 7:55 (#1) +0.17, 25:20 (#6) +0.11; best vs the field at 25:20 (+0.29)
  - gap flags: lead mostly from the duel (+0.079 of +0.078) and 84% of its damage is attacks/spin that CC would stop; the duel enemy has no CC
  - under the other Haste model ('old'): pick **changes** to Ambition > Creation > Ruin > Voracity > Finesse > Betrayal (mean -0.027, top share 99%)
  - judge weights: the pick stays under 7 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x2 -> Ambition > Creation > Ruin > Voracity > Finesse > Betrayal; duel off -> Creation > Ambition > Voracity > Ruin > Finesse > Betrayal
- **Vim curve check:** under the curve in the pick: Ruin, Voracity, Betrayal, Finesse; over the curve, not in the pick: none
- **Live tab:** Voracity > Ambition > Creation > Justice > Zeal > Rebirth (breaks this goal's rules)
  - mean -0.056, worst -0.256, top share 41%
  - vs pick: different items; mean gap +0.038 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Voracity** 100%, **Betrayal** 100%, **Finesse** 100%; best other: Resonance 93%, Furor 80%
- Slots 4-6 (exact position):
  - 4th: Voracity or Finesse or Betrayal: the order between them is a tie (each tops 100%)
  - 5th: not confident (equal: Betrayal, Finesse, Voracity, Resonance): Betrayal tops 100%; Finesse tops 100% (10 builds with this core)
    - Betrayal wins most: no clear pattern (spread over the games)
    - Finesse wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Finesse, Betrayal, Voracity, Resonance, Furor, Fate): Finesse tops 100%; Betrayal tops 100% (10 builds with this core)
    - Finesse wins most: no clear pattern (spread over the games)
    - Betrayal wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 7:55 lv7 +0.03, #2 11:41 lv9 -0.01, #3 15:00 lv11 -0.00, #4 18:20 lv12 -0.04, #5 22:00 lv14 -0.05, #6 25:20 lv16 +0.04
- Live after each buy: #1 8:37 lv7 -0.06, #2 12:21 lv9 -0.03, #3 15:00 lv11 +0.05, #4 18:40 lv12 -0.01, #5 21:40 lv14 -0.11, #6 25:20 lv16 -0.06
- Stage 1 vs stage 2: 514080 builds ranked; 940 judged by the full sim; rank correlation +0.44 over all judged, +0.41 inside the top 900; stage-2 winner was stage-1 rank 348 (OUTSIDE the cut); cut widened 2x.
- Run time: {'pairs': 0.6, 'stage1': 6.1, 'stage2': 223.2, 'grid': 371.0, 'playstyle': 117.3, 'other_haste_model': 219.1, 'total': 949.1}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Ambition > Creation > Ruin > Voracity > Betrayal > Finesse | -0.018 | -0.208 | 100% | 0.88 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 25:20 (#6) +0.11; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Ambition > Creation > Ruin > Voracity > Finesse > Betrayal | -0.019 | -0.190 | 100% | 0.88 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 21:40 (#5) +0.06; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Creation > Ambition > Voracity > Finesse > Betrayal > Ruin | -0.024 | -0.203 | 96% | 0.88 | on-hit glass cannon with sustain (84%) | 15:00 (#3) +0.09, 25:20 (#6) +0.04; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Ambition > Creation > Voracity > Resonance > Finesse > Betrayal | -0.026 | -0.214 | 96% | 0.88 | auto-attack glass cannon with sustain (83%) | 7:55 (#1) +0.17, 22:00 (#5) +0.10; best vs the field at 25:40 (+0.26) | no_cc_enemy |
| Ambition > Creation > Ruin > Voracity > Betrayal > Resonance | -0.027 | -0.224 | 89% | 0.89 | on-hit glass cannon with sustain (83%) | 7:55 (#1) +0.17, 15:00 (#3) +0.04; best vs the field at 7:55 (+0.17) | no_cc_enemy |
| Ambition > Creation > Ruin > Betrayal > Voracity > Finesse | -0.027 | -0.224 | 94% | 0.88 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 25:20 (#6) +0.11; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Ambition > Creation > Ruin > Finesse > Voracity > Betrayal | -0.027 | -0.203 | 100% | 0.88 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 21:40 (#5) +0.10; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Creation > Ambition > Voracity > Finesse > Ruin > Betrayal | -0.031 | -0.205 | 92% | 0.88 | on-hit glass cannon with sustain (84%) | 15:00 (#3) +0.09, 25:20 (#6) +0.04; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Ruin > Duress | -0.033 | -0.204 | 84% | 0.82 | auto-attack glass cannon with sustain (84%) | 7:55 (#1) +0.17, 15:00 (#3) +0.09; best vs the field at 21:40 (+0.19) | no_cc_enemy |
| Ambition > Creation > Ruin > Betrayal > Finesse > Voracity | -0.034 | -0.208 | 92% | 0.88 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 22:00 (#5) +0.12; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Ambition > Creation > Ruin > Finesse > Betrayal > Voracity | -0.034 | -0.205 | 95% | 0.88 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 25:20 (#6) +0.09; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Creation > Ambition > Voracity > Ruin > Finesse > Betrayal | -0.035 | -0.211 | 91% | 0.88 | on-hit glass cannon with sustain (84%) | 15:00 (#3) +0.09, 21:40 (#5) +0.06; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Creation > Ambition > Betrayal > Voracity > Ruin > Finesse | -0.036 | -0.247 | 79% | 0.88 | on-hit glass cannon with sustain (84%) | 15:20 (#3) +0.08, 25:20 (#6) +0.11; best vs the field at 25:20 (+0.29) | no_cc_enemy |
| Ambition > Creation > Ruin > Voracity > Betrayal > Fate | -0.036 | -0.223 | 78% | 0.80 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 15:00 (#3) +0.04; best vs the field at 7:55 (+0.17) | no_cc_enemy |
| Ambition > Creation > Ruin > Voracity > Betrayal > Furor | -0.037 | -0.224 | 77% | 0.82 | on-hit glass cannon with sustain (85%) | 7:55 (#1) +0.17, 15:00 (#3) +0.04; best vs the field at 7:55 (+0.17) | no_cc_enemy |
| Ambition > Creation > Ruin > Voracity > Resonance > Finesse | -0.043 | -0.239 | 66% | 0.90 | on-hit glass cannon with sustain (83%) | 7:55 (#1) +0.17, 25:20 (#6) +0.14; best vs the field at 25:20 (+0.23) | no_cc_enemy |
| Ambition > Betrayal > Voracity > Finesse > Ruin > Furor | -0.052 | -0.273 | 46% | 0.81 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 16:00 (#3) +0.07; best vs the field at 26:00 (+0.18) | no_cc_enemy |
| Ambition > Voracity > Betrayal > Finesse > Ruin > Furor | -0.052 | -0.263 | 48% | 0.81 | on-hit glass cannon with sustain (84%) | 7:55 (#1) +0.17, 16:00 (#3) +0.08; best vs the field at 26:00 (+0.18) | no_cc_enemy |
| Voracity > Ambition > Creation > Justice > Zeal > Rebirth (live) | -0.056 | -0.256 | 41% | 0.87 | auto-attack glass cannon with sustain (82%) | 8:37 (#1) +0.09, 15:00 (#3) +0.12; best vs the field at 25:20 (+0.18) | no_cc_enemy, no_parasite |
| Ambition > Voracity > Betrayal > Resonance > Finesse > Ruin | -0.057 | -0.288 | 35% | 0.88 | on-hit glass cannon with sustain (82%) | 7:55 (#1) +0.17, 16:00 (#3) +0.08; best vs the field at 7:55 (+0.17) | no_cc_enemy |

Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):

| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |
|---|---|---|---|---|---|
| Ambition | 2700 | 2325 | +479 | 1.04 | on |
| Creation | 2400 | 2040 | +259 | 0.96 | on |
| Resonance | 3300 | 2850 | +110 | 0.90 | under |
| Ruin | 3000 | 1800 | +885 | 0.90 | under |
| Finesse | 3000 | 1800 | +859 | 0.89 | under |
| Betrayal | 3300 | 1850 | +785 | 0.80 | under |
| Voracity | 3000 | 1950 | +348 | 0.77 | under |
| Zeal | 2700 | 1600 | +354 | 0.72 | under |
| Furor | 3000 | 1150 | +428 | 0.53 | under |
| Insight | 3300 | 1050 | +440 | 0.45 | under |
| Fate | 3000 | 1900 | -710 | 0.40 | under |
| Duress | 2700 | 1050 | +0 | 0.39 | under |

