# Sim 2.0 picks (step b): robust build per goal vs the live tab

Made by `tools/sim2_picks.py` (method `tools/search2.py`, goals `data/goals.json`). Raw: `results/sim2_picks.json`.
Nothing here is live: the site and `tools/guide_data.py` are unchanged.

- **Score** = power over time: the build is judged after every legendary buy, at the minute the vim curve says it is bought, against a shaper who spent the same vim on plain stats (0 = even). Each moment counts as long as it lasts (the last one until 30:00).
- **Grid** = 81 games: enemy damage 70/30, 50/50, 30/70 physical/magic x enemy behind / even / ahead (its vim x0.85 / 1 / 1.15) x our buys late / on time / early (our vim x0.85 / 1 / 1.15) x 3 time steps.
- **Top share** = % of the 81 where the build is within 0.04 (Muzzy's tie) of that game's best. Pick = highest top share, then highest mean.
- A slot is **confident** when one item is in that slot of a top build (within 0.04 of the best) in at least 70% of the games and no other item is (among builds with the pick's first 3 items). Shares can add up past 100%: two builds can tie in the same game.
- **Haste model:** 'flat_pct' (cooldown cut capped at 40%). Each goal's finalists are also re-judged on the grid under the other model; the line says if the pick changes.
- **Plays as** = where its damage comes from in the even level-16 duel (one source >= 35%, else the family: ability-combo / item-proc / all-round), plus its body and tempo vs a shaper with the same vim in plain stats: tank = effective Health >= 1.2x, glass <= 0.9x; fast (assassin / skirmisher / juggernaut) = kills >= 1.25x faster; 'with sustain' = heals >= 25% of its Health in that duel. The % after it = share of damage from its single biggest source (clarity).
- **Power spikes** = the buys where its score jumps most against the field (the median of every build stage 2 judged, at that minute); 'best vs the field' = the minute it is furthest ahead.
- **Gap flags:** stacked_stat (one stat >= 50% of its stat vim and >= 2.5x the next); haste_past_cap (>= 15 Haste past the cooldown cap); lead_from_<x> (its lead over the field loses more than 50% when an UNSURE part is read the other way: the Haste model, Armor/MR vim rates x1.5 or /1.5, Rage piercing creatures); no_cc_enemy (lead mostly from the duel and >= 60% of its damage is attacks/spin, which CC would stop; the duel enemy has no CC); no_parasite (deals < 90% of the field's damage per second on a long single-target fight; the Parasite is not in the sim). Lead = centre score minus the field median (finalists + 30 stage-2 builds); leads under 0.02 count as none.
- **Tie-break:** builds within 10% top share and 0.04 mean of the robust pick are tied; among them the fewest gap flags win, then the clearer identity (only a clarity gap over 5% counts), then top share and mean.

## Armor Bruiser (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0}. First back for the vim curve: Might.
- **Robust pick:** Decay > Faith > Ambition > Justice > Adamance > Defiance
  - mean +0.077, worst -0.150, top share 91%
  - plays as: **Reprimand (Q) bruiser** (37% of its damage from one source)
  - power spikes: 22:00 (#5) +0.08; best vs the field at 18:39 (+0.25)
  - gap flags: none
  - under the other Haste model ('ratio'): robust pick the same
- **Live tab:** Decay > Justice > Ambition > Adamance > Defiance > Subjugation
  - mean +0.045, worst -0.202, top share 49%
  - vs pick: different items; mean gap +0.032 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Justice** 100%, **Adamance** 100%, **Defiance** 100%; best other: Glory 80%, Vengeance 57%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Justice, Glory): Justice tops 100%; Glory tops 80% (10 builds with this core)
    - Justice wins most: no clear pattern (spread over the games)
    - Glory wins most: our buys early (27/27)
  - 5th: **Adamance**, confident (tops 100% of games; 10 builds with this core in the grid)
  - 6th: **Defiance**, confident (tops 100% of games; 10 builds with this core in the grid)
- Pick after each buy (on-time game): #1 7:46 lv7 +0.13, #2 11:59 lv9 +0.15, #3 14:59 lv10 +0.06, #4 18:39 lv12 +0.04, #5 22:00 lv14 +0.14, #6 25:20 lv16 +0.07
- Live after each buy: #1 7:46 lv7 +0.13, #2 12:39 lv10 +0.07, #3 15:39 lv11 +0.03, #4 18:59 lv12 -0.04, #5 22:20 lv14 +0.07, #6 25:40 lv16 +0.06
- Stage 1 vs stage 2: 514800 builds ranked; 190 judged by the full sim; rank correlation +0.37 over all judged, +0.18 inside the top 150; stage-2 winner was stage-1 rank 17 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 1.3, 'stage2': 42.5, 'grid': 194.7, 'playstyle': 58.8, 'other_haste_model': 119.9, 'total': 417.6}

| Finalist | Mean | Worst | Top share | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|
| Decay > Faith > Ambition > Justice > Adamance > Defiance | +0.077 | -0.150 | 91% | Reprimand (Q) bruiser (37%) | 22:00 (#5) +0.08; best vs the field at 18:39 (+0.25) | - |
| Decay > Faith > Glory > Ambition > Adamance > Defiance | +0.065 | -0.175 | 74% | ability-combo tank (34%) | 21:20 (#5) +0.07, 24:40 (#6) +0.03; best vs the field at 17:59 (+0.17) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Glory > Justice > Adamance > Defiance | +0.064 | -0.189 | 78% | ability-combo bruiser (35%) | 14:59 (#3) +0.02; best vs the field at 18:39 (+0.27) | - |
| Decay > Faith > Ambition > Glory > Adamance > Defiance | +0.062 | -0.176 | 74% | ability-combo tank (34%) | 21:20 (#5) +0.07, 24:40 (#6) +0.03; best vs the field at 17:59 (+0.17) | lead_from_armor_mr_x1.5 |
| Decay > Passion > Justice > Subjugation > Defiance > Adamance | +0.060 | -0.177 | 65% | Reprimand (Q) bruiser (37%) | 19:19 (#4) +0.06, 22:40 (#5) +0.04; best vs the field at 15:59 (+0.22) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Glory > Justice > Defiance > Adamance | +0.058 | -0.193 | 74% | ability-combo bruiser (35%) | 14:59 (#3) +0.02, 25:20 (#6) +0.08; best vs the field at 18:39 (+0.27) | - |
| Decay > Faith > Ambition > Justice > Defiance > Adamance | +0.057 | -0.213 | 64% | Reprimand (Q) bruiser (37%) | 22:00 (#5) +0.01; best vs the field at 18:39 (+0.25) | - |
| Decay > Passion > Justice > Subjugation > Adamance > Defiance | +0.051 | -0.208 | 58% | Reprimand (Q) bruiser (37%) | 15:59 (#3) +0.04, 19:19 (#4) +0.06; best vs the field at 15:59 (+0.22) | lead_from_haste_ratio, lead_from_armor_mr_x1.5 |
| Faith > Decay > Glory > Justice > Adamance > Defiance | +0.050 | -0.232 | 51% | ability-combo bruiser (35%) | 11:59 (#2) +0.12, 14:59 (#3) +0.02; best vs the field at 18:39 (+0.27) | - |
| Decay > Faith > Ambition > Adamance > Justice > Defiance | +0.049 | -0.188 | 53% | Reprimand (Q) bruiser (37%) | 22:00 (#5) +0.23; best vs the field at 22:00 (+0.19) | lead_from_armor_mr_x1.5 |
| Decay > Justice > Ambition > Adamance > Defiance > Subjugation (live) | +0.045 | -0.202 | 49% | Reprimand (Q) bruiser (37%) | 15:39 (#3) +0.07, 22:20 (#5) +0.12; best vs the field at 22:20 (+0.13) | - |
| Decay > Faith > Ambition > Vengeance > Adamance > Defiance | +0.043 | -0.195 | 42% | ability-combo bruiser (35%) | 21:40 (#5) +0.13, 25:00 (#6) +0.05; best vs the field at 25:00 (+0.12) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Glory > Adamance > Justice > Defiance | +0.040 | -0.232 | 62% | ability-combo bruiser (35%) | 14:59 (#3) +0.02, 22:00 (#5) +0.06; best vs the field at 18:19 (+0.21) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Glory > Vengeance > Adamance > Defiance | +0.031 | -0.205 | 5% | ability-combo tank (33%) | 14:59 (#3) +0.02; best vs the field at 18:19 (+0.25) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Glory > Adamance > Equilibrium > Defiance | +0.026 | -0.259 | 48% | ability-combo tank (33%) | 14:59 (#3) +0.02, 21:20 (#5) +0.07; best vs the field at 18:19 (+0.21) | - |
| Decay > Faith > Glory > Adamance > Subjugation > Defiance | +0.026 | -0.268 | 48% | ability-combo tank (32%) | 21:40 (#5) +0.05, 25:00 (#6) +0.06; best vs the field at 18:19 (+0.21) | - |
| Decay > Faith > Glory > Equilibrium > Adamance > Defiance | +0.023 | -0.222 | 32% | ability-combo tank (33%) | 14:59 (#3) +0.02, 21:20 (#5) +0.21; best vs the field at 21:20 (+0.16) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Ambition > Passion > Adamance > Defiance | +0.020 | -0.235 | 22% | ability-combo bruiser (35%) | 21:40 (#5) +0.16, 25:00 (#6) +0.07; best vs the field at 25:00 (+0.15) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Glory > Subjugation > Adamance > Defiance | +0.019 | -0.250 | 28% | ability-combo tank (32%) | 21:40 (#5) +0.20, 25:00 (#6) +0.06; best vs the field at 25:00 (+0.15) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Glory > Adamance > Vengeance > Defiance | +0.017 | -0.235 | 2% | ability-combo tank (33%) | 14:59 (#3) +0.02; best vs the field at 18:19 (+0.21) | lead_from_armor_mr_x1.5 |
| Faith > Decay > Glory > Adamance > Subjugation > Defiance | +0.013 | -0.313 | 36% | ability-combo tank (32%) | 11:59 (#2) +0.12, 25:00 (#6) +0.06; best vs the field at 18:19 (+0.21) | lead_from_armor_mr_x1.5 |
| Decay > Faith > Ambition > Adamance > Defiance > Justice | +0.005 | -0.237 | 1% | Reprimand (Q) bruiser (37%) | 25:20 (#6) +0.23; best vs the field at 18:19 (+0.11) | - |
| Decay > Faith > Ambition > Defiance > Justice > Adamance | +0.004 | -0.265 | 0% | Reprimand (Q) bruiser (37%) | 22:00 (#5) +0.25; best vs the field at 22:00 (+0.13) | - |
| Decay > Faith > Ambition > Strife > Adamance > Defiance | -0.009 | -0.258 | 0% | Reprimand (Q) bruiser (37%) | 21:00 (#5) +0.08, 24:20 (#6) +0.13; best vs the field at 24:20 (+0.09) | - |
| Decay > Faith > Ambition > Defiance > Adamance > Justice | -0.017 | -0.251 | 0% | Reprimand (Q) bruiser (37%) | 21:40 (#5) +0.02, 25:20 (#6) +0.23; best vs the field at 25:20 (+0.09) | - |

## Scaling (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0}. First back for the vim curve: Might, Life.
- **Robust pick:** Strife > Subjugation > Judgement > Decay > Faith > Rebirth
  - mean +0.053, worst -0.159, top share 100%
  - plays as: **Reprimand (Q) bruiser** (39% of its damage from one source)
  - power spikes: 17:59 (#4) +0.07, 21:00 (#5) +0.06; best vs the field at 21:00 (+0.12)
  - gap flags: none
  - tie-break: picked over Strife > Subjugation > Judgement > Decay > Faith > Rampancy (tied; fewer gap flags, then the clearer identity)
  - under the other Haste model ('ratio'): robust pick the same
- **Live tab:** Strife > Subjugation > Justice > Decay > Rampancy > Faith
  - mean +0.006, worst -0.223, top share 31%
  - vs pick: different items; mean gap +0.047 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Decay** 100%, **Faith** 100%, **Rebirth** 100%; best other: Inevitability 100%, Justice 100%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Justice, Rampancy, Decay): Justice tops 100%; Rampancy tops 100% (14 builds with this core)
    - Justice wins most: no clear pattern (spread over the games)
    - Rampancy wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Faith, Decay, Rampancy, Justice): Faith tops 100%; Decay tops 100% (14 builds with this core)
    - Faith wins most: no clear pattern (spread over the games)
    - Decay wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Inevitability, Rebirth, Justice, Stability, Defiance, Faith, Vengeance, Rampancy, Decay): Inevitability tops 100%; Rebirth tops 100% (14 builds with this core)
    - Inevitability wins most: no clear pattern (spread over the games)
    - Rebirth wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 7:03 lv7 -0.11, #2 11:59 lv9 -0.08, #3 14:59 lv10 +0.03, #4 17:59 lv12 +0.11, #5 21:00 lv13 +0.17, #6 24:40 lv15 +0.15
- Live after each buy: #1 7:03 lv7 -0.11, #2 11:59 lv9 -0.08, #3 15:39 lv11 +0.02, #4 18:39 lv12 +0.04, #5 21:20 lv14 +0.09, #6 24:20 lv15 +0.16
- Stage 1 vs stage 2: 5712 builds ranked; 189 judged by the full sim; rank correlation +0.63 over all judged, +0.48 inside the top 150; stage-2 winner was stage-1 rank 179 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 0.0, 'stage2': 39.3, 'grid': 120.1, 'playstyle': 47.4, 'other_haste_model': 117.9, 'total': 325.0}

| Finalist | Mean | Worst | Top share | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|
| Strife > Subjugation > Judgement > Decay > Faith > Rampancy | +0.058 | -0.156 | 100% | ability-combo tank (30%) | 17:59 (#4) +0.07, 21:00 (#5) +0.06; best vs the field at 21:00 (+0.12) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Justice | +0.056 | -0.164 | 100% | ability-combo bruiser (30%) | 17:59 (#4) +0.07, 21:00 (#5) +0.06; best vs the field at 21:00 (+0.12) | - |
| Strife > Subjugation > Judgement > Decay > Rampancy > Faith | +0.054 | -0.157 | 100% | ability-combo tank (30%) | 17:59 (#4) +0.07, 23:40 (#6) +0.04; best vs the field at 20:40 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Rebirth | +0.053 | -0.159 | 100% | Reprimand (Q) bruiser (39%) | 17:59 (#4) +0.07, 21:00 (#5) +0.06; best vs the field at 21:00 (+0.12) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Stability | +0.052 | -0.170 | 100% | Reprimand (Q) tank (38%) | 17:59 (#4) +0.07, 21:00 (#5) +0.06; best vs the field at 21:00 (+0.12) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Vengeance | +0.052 | -0.161 | 100% | ability-combo tank (29%) | 17:59 (#4) +0.07, 21:00 (#5) +0.06; best vs the field at 21:00 (+0.12) | - |
| Strife > Subjugation > Judgement > Rampancy > Decay > Faith | +0.052 | -0.142 | 100% | ability-combo tank (30%) | 20:40 (#5) +0.07, 23:40 (#6) +0.04; best vs the field at 20:40 (+0.09) | - |
| Strife > Subjugation > Judgement > Rampancy > Faith > Decay | +0.050 | -0.140 | 100% | ability-combo tank (30%) | 17:39 (#4) +0.04, 23:40 (#6) +0.08; best vs the field at 23:40 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Defiance | +0.046 | -0.156 | 100% | ability-combo tank (28%) | 17:59 (#4) +0.07, 21:00 (#5) +0.06; best vs the field at 21:00 (+0.12) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Decay | +0.045 | -0.167 | 100% | ability-combo bruiser (30%) | 21:40 (#5) +0.09, 24:40 (#6) +0.01; best vs the field at 21:40 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Inevitability | +0.044 | -0.166 | 100% | ability-combo bruiser (28%) | 17:59 (#4) +0.07, 21:00 (#5) +0.06; best vs the field at 21:00 (+0.12) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Rampancy | +0.042 | -0.168 | 100% | ability-combo bruiser (30%) | 18:39 (#4) +0.01, 21:40 (#5) +0.09; best vs the field at 21:40 (+0.09) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Vengeance | +0.037 | -0.168 | 100% | ability-combo bruiser (30%) | 18:39 (#4) +0.01, 21:40 (#5) +0.09; best vs the field at 21:40 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Justice > Rampancy | +0.037 | -0.165 | 91% | ability-combo skirmisher (33%) | 17:59 (#4) +0.07; best vs the field at 17:59 (+0.07) | - |
| Strife > Subjugation > Justice > Decay > Rampancy > Faith (live) | +0.006 | -0.223 | 31% | ability-combo bruiser (32%) | 15:39 (#3) +0.10, 24:20 (#6) +0.05; best vs the field at 24:20 (+0.05) | - |

Tie group of the robust pick (top share within 10% and mean within 0.04), in tie-break order:
- Strife > Subjugation > Judgement > Decay > Faith > Rebirth: 0 flags, clarity 39%, top share 100%, mean +0.053
- Strife > Subjugation > Judgement > Decay > Faith > Stability: 0 flags, clarity 38%, top share 100%, mean +0.052
- Strife > Subjugation > Judgement > Decay > Faith > Rampancy: 0 flags, clarity 30%, top share 100%, mean +0.058
- Strife > Subjugation > Judgement > Decay > Faith > Justice: 0 flags, clarity 30%, top share 100%, mean +0.056
- Strife > Subjugation > Judgement > Decay > Rampancy > Faith: 0 flags, clarity 30%, top share 100%, mean +0.054
- Strife > Subjugation > Judgement > Decay > Faith > Vengeance: 0 flags, clarity 29%, top share 100%, mean +0.052
- Strife > Subjugation > Judgement > Rampancy > Decay > Faith: 0 flags, clarity 30%, top share 100%, mean +0.052
- Strife > Subjugation > Judgement > Rampancy > Faith > Decay: 0 flags, clarity 30%, top share 100%, mean +0.050
- Strife > Subjugation > Judgement > Decay > Faith > Defiance: 0 flags, clarity 28%, top share 100%, mean +0.046
- Strife > Subjugation > Judgement > Justice > Faith > Decay: 0 flags, clarity 30%, top share 100%, mean +0.045
- Strife > Subjugation > Judgement > Decay > Faith > Inevitability: 0 flags, clarity 28%, top share 100%, mean +0.044
- Strife > Subjugation > Judgement > Justice > Faith > Rampancy: 0 flags, clarity 30%, top share 100%, mean +0.042
- Strife > Subjugation > Judgement > Justice > Faith > Vengeance: 0 flags, clarity 30%, top share 100%, mean +0.037
- Strife > Subjugation > Judgement > Decay > Justice > Rampancy: 0 flags, clarity 33%, top share 91%, mean +0.037

## Burst (Petrus)

- Judge: {'kill': 1.0}. First back for the vim curve: Power, Time.
- **Robust pick:** Divinity > Destruction > Judgement > Rage > Potency > Wisdom
  - mean +1.215, worst +0.707, top share 96%
  - plays as: **ability-combo assassin** (30% of its damage from one source)
  - power spikes: 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90)
  - gap flags: stacks Power: 64% of its stat vim, 3.31x the next stat
  - under the other Haste model ('ratio'): robust pick the same
- **Live tab:** Potency > Destruction > Judgement > Conquest > Divinity > Rage
  - mean +0.750, worst +0.534, top share 0%
  - vs pick: different items; mean gap +0.466 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Rage** 100%, **Potency** 100%, **Wisdom** 96%; best other: Assimilation 85%, Supremacy 74%
- Slots 4-6 (exact position):
  - 4th: **Rage**, confident (tops 100% of games; 10 builds with this core in the grid)
  - 5th: Potency or Wisdom: the order between them is a tie (each tops 100%)
  - 6th: not confident (equal: Wisdom, Assimilation, Potency, Hostility, Supremacy): Wisdom tops 96%; Assimilation tops 85% (10 builds with this core)
    - Wisdom wins most: no clear pattern (spread over the games)
    - Assimilation wins most: enemy even (27/27), buys on time (27/27)
- Pick after each buy (on-time game): #1 9:14 lv8 +0.57, #2 12:59 lv10 +0.84, #3 15:59 lv11 +0.73, #4 18:40 lv12 +1.06, #5 22:00 lv14 +1.48, #6 25:20 lv16 +2.01
- Live after each buy: #1 8:31 lv8 +0.19, #2 12:39 lv10 +0.74, #3 15:39 lv11 +0.73, #4 18:40 lv12 +0.78, #5 22:20 lv14 +0.82, #6 25:00 lv16 +1.11
- Stage 1 vs stage 2: 1563120 builds ranked; 191 judged by the full sim; rank correlation +0.69 over all judged, +0.59 inside the top 150; stage-2 winner was stage-1 rank 107 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 4.6, 'stage2': 11.4, 'grid': 38.8, 'playstyle': 15.4, 'other_haste_model': 33.0, 'total': 104.2}

| Finalist | Mean | Worst | Top share | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|
| Divinity > Destruction > Judgement > Rage > Potency > Wisdom | +1.215 | +0.707 | 96% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | stacked_stat |
| Divinity > Destruction > Rage > Judgement > Potency > Wisdom | +1.209 | +0.708 | 96% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | stacked_stat |
| Divinity > Destruction > Judgement > Rage > Wisdom > Potency | +1.201 | +0.707 | 74% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | stacked_stat |
| Divinity > Destruction > Judgement > Rage > Potency > Assimilation | +1.169 | +0.707 | 85% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | stacked_stat |
| Divinity > Destruction > Rage > Judgement > Potency > Assimilation | +1.163 | +0.708 | 85% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | stacked_stat |
| Divinity > Destruction > Judgement > Rage > Assimilation > Potency | +1.155 | +0.707 | 63% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | stacked_stat |
| Divinity > Destruction > Judgement > Rage > Potency > Supremacy | +1.152 | +0.709 | 70% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:00 (#6) +0.53; best vs the field at 25:00 (+0.90) | stacked_stat |
| Divinity > Destruction > Rage > Judgement > Assimilation > Potency | +1.149 | +0.708 | 63% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | stacked_stat |
| Divinity > Destruction > Rage > Judgement > Potency > Supremacy | +1.146 | +0.710 | 70% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:00 (#6) +0.53; best vs the field at 25:00 (+0.90) | stacked_stat |
| Divinity > Destruction > Judgement > Rage > Potency > Hostility | +1.138 | +0.707 | 74% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | - |
| Divinity > Destruction > Rage > Judgement > Potency > Hostility | +1.132 | +0.708 | 74% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | - |
| Divinity > Destruction > Judgement > Rage > Supremacy > Potency | +1.125 | +0.709 | 48% | ability-combo assassin (30%) | 21:40 (#5) +0.42, 25:00 (#6) +0.53; best vs the field at 25:00 (+0.90) | stacked_stat |
| Divinity > Destruction > Rage > Judgement > Supremacy > Potency | +1.119 | +0.710 | 48% | ability-combo assassin (30%) | 21:40 (#5) +0.42, 25:00 (#6) +0.53; best vs the field at 25:00 (+0.90) | stacked_stat |
| Divinity > Destruction > Judgement > Rage > Potency > Dominance | +1.116 | +0.708 | 67% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 26:00 (#6) +0.53; best vs the field at 26:00 (+0.90) | - |
| Divinity > Destruction > Judgement > Rage > Hostility > Potency | +1.114 | +0.707 | 52% | ability-combo assassin (30%) | 22:00 (#5) +0.41, 25:20 (#6) +0.53; best vs the field at 25:20 (+0.90) | - |
| Divinity > Destruction > Judgement > Supremacy > Rage > Potency | +1.092 | +0.709 | 22% | ability-combo assassin (30%) | 21:40 (#5) +0.69, 25:00 (#6) +0.53; best vs the field at 25:00 (+0.90) | stacked_stat |
| Potency > Destruction > Judgement > Conquest > Divinity > Rage (live) | +0.750 | +0.534 | 0% | spin-to-win assassin (39%) | 12:39 (#2) +0.54, 25:00 (#6) +0.28; best vs the field at 12:39 (+0.16) | stacked_stat |

Tie group of the robust pick (top share within 10% and mean within 0.04), in tie-break order:
- Divinity > Destruction > Judgement > Rage > Potency > Wisdom: 1 flags, clarity 30%, top share 96%, mean +1.215
- Divinity > Destruction > Rage > Judgement > Potency > Wisdom: 1 flags, clarity 30%, top share 96%, mean +1.209

## On-hit sustain (example goal) (Freia)

- Judge: {'duel': 1.0, 'clear_hp': 1.0}. First back for the vim curve: Hunger, Clarity.
- **Robust pick:** Ambition > Creation > Voracity > Betrayal > Finesse > Ruin
  - mean +0.002, worst -0.272, top share 100%
  - plays as: **on-hit glass cannon with sustain** (84% of its damage from one source)
  - power spikes: 22:02 (#5) +0.01, 25:20 (#6) +0.05; best vs the field at 25:20 (+0.21)
  - gap flags: lead mostly from the duel (+0.064 of +0.063) and 84% of its damage is attacks/spin that CC would stop; the duel enemy has no CC
  - under the other Haste model ('ratio'): robust pick the same
- **Live tab:** Voracity > Ambition > Creation > Justice > Zeal > Rebirth (breaks this goal's rules)
  - mean -0.080, worst -0.306, top share 4%
  - vs pick: different items; mean gap +0.082 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Betrayal** 100%, **Finesse** 100%, **Ruin** 100%; best other: Resonance 100%, Furor 93%
- Slots 4-6 (exact position):
  - 4th: Finesse or Betrayal: the order between them is a tie (each tops 100%)
  - 5th: not confident (equal: Ruin, Finesse, Betrayal, Resonance): Ruin tops 100%; Finesse tops 100% (10 builds with this core)
    - Ruin wins most: no clear pattern (spread over the games)
    - Finesse wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Resonance, Finesse, Ruin, Betrayal, Furor, Zeal, Fate): Resonance tops 100%; Finesse tops 100% (10 builds with this core)
    - Resonance wins most: no clear pattern (spread over the games)
    - Finesse wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 8:03 lv7 +0.06, #2 11:49 lv9 -0.04, #3 15:06 lv11 +0.06, #4 18:44 lv12 +0.05, #5 22:02 lv14 +0.03, #6 25:20 lv16 +0.04
- Live after each buy: #1 8:49 lv8 -0.05, #2 12:28 lv9 -0.03, #3 15:06 lv11 +0.06, #4 18:44 lv12 -0.01, #5 21:42 lv14 -0.14, #6 25:20 lv16 -0.17
- Stage 1 vs stage 2: 514080 builds ranked; 188 judged by the full sim; rank correlation +0.77 over all judged, +0.65 inside the top 150; stage-2 winner was stage-1 rank 2 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 1.3, 'stage2': 45.9, 'grid': 128.3, 'playstyle': 53.2, 'other_haste_model': 113.2, 'total': 342.3}

| Finalist | Mean | Worst | Top share | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|
| Ambition > Creation > Voracity > Betrayal > Finesse > Ruin | +0.002 | -0.272 | 100% | on-hit glass cannon with sustain (84%) | 22:02 (#5) +0.01, 25:20 (#6) +0.05; best vs the field at 25:20 (+0.21) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Resonance | -0.001 | -0.281 | 100% | auto-attack glass cannon with sustain (83%) | 22:02 (#5) +0.01; best vs the field at 25:40 (+0.19) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Ruin | -0.002 | -0.271 | 100% | on-hit glass cannon with sustain (84%) | 22:02 (#5) +0.04, 25:20 (#6) +0.05; best vs the field at 25:20 (+0.21) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Ruin > Finesse | -0.005 | -0.282 | 100% | on-hit glass cannon with sustain (84%) | 25:20 (#6) +0.10; best vs the field at 25:20 (+0.21) | no_cc_enemy |
| Ambition > Creation > Betrayal > Voracity > Finesse > Ruin | -0.006 | -0.282 | 98% | on-hit glass cannon with sustain (84%) | 15:26 (#3) +0.08, 25:20 (#6) +0.05; best vs the field at 25:20 (+0.21) | no_cc_enemy |
| Ambition > Creation > Betrayal > Voracity > Finesse > Resonance | -0.009 | -0.290 | 95% | auto-attack glass cannon with sustain (83%) | 15:26 (#3) +0.08, 18:44 (#4) +0.01; best vs the field at 25:40 (+0.19) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Zeal | -0.010 | -0.272 | 90% | auto-attack glass cannon with sustain (82%) | 22:02 (#5) +0.01; best vs the field at 25:00 (+0.11) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Furor | -0.011 | -0.281 | 93% | auto-attack glass cannon with sustain (85%) | 22:02 (#5) +0.01; best vs the field at 25:20 (+0.15) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Ruin > Betrayal | -0.013 | -0.270 | 94% | on-hit glass cannon with sustain (84%) | 25:20 (#6) +0.11; best vs the field at 25:20 (+0.21) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Resonance > Finesse | -0.014 | -0.289 | 89% | auto-attack glass cannon with sustain (83%) | 25:40 (#6) +0.06; best vs the field at 25:40 (+0.19) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Fate | -0.014 | -0.281 | 88% | auto-attack glass cannon with sustain (84%) | 22:02 (#5) +0.01; best vs the field at 25:20 (+0.12) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Furor | -0.016 | -0.281 | 84% | auto-attack glass cannon with sustain (85%) | 22:02 (#5) +0.04; best vs the field at 25:20 (+0.15) | no_cc_enemy |
| Ambition > Creation > Betrayal > Voracity > Finesse > Furor | -0.019 | -0.291 | 84% | auto-attack glass cannon with sustain (85%) | 15:26 (#3) +0.08, 18:44 (#4) +0.01; best vs the field at 25:20 (+0.15) | no_cc_enemy |
| Voracity > Ambition > Creation > Justice > Zeal > Rebirth (live) | -0.080 | -0.306 | 4% | auto-attack glass cannon with sustain (82%) | 12:28 (#2) +0.02, 25:20 (#6) +0.01; best vs the field at 12:28 (+0.01) | - |

Tie group of the robust pick (top share within 10% and mean within 0.04), in tie-break order:
- Ambition > Creation > Voracity > Betrayal > Finesse > Ruin: 1 flags, clarity 84%, top share 100%, mean +0.002
- Ambition > Creation > Voracity > Betrayal > Finesse > Resonance: 1 flags, clarity 83%, top share 100%, mean -0.001
- Ambition > Creation > Voracity > Finesse > Betrayal > Ruin: 1 flags, clarity 84%, top share 100%, mean -0.002
- Ambition > Creation > Voracity > Betrayal > Ruin > Finesse: 1 flags, clarity 84%, top share 100%, mean -0.005
- Ambition > Creation > Betrayal > Voracity > Finesse > Ruin: 1 flags, clarity 84%, top share 98%, mean -0.006
- Ambition > Creation > Betrayal > Voracity > Finesse > Resonance: 1 flags, clarity 83%, top share 95%, mean -0.009
- Ambition > Creation > Voracity > Finesse > Ruin > Betrayal: 1 flags, clarity 84%, top share 94%, mean -0.013
- Ambition > Creation > Voracity > Betrayal > Finesse > Furor: 1 flags, clarity 85%, top share 93%, mean -0.011
- Ambition > Creation > Voracity > Betrayal > Finesse > Zeal: 1 flags, clarity 82%, top share 90%, mean -0.010

