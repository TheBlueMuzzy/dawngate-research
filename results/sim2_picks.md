# Sim 2.0 picks (step b): robust build per goal vs the live tab

Made by `tools/sim2_picks.py` (method `tools/search2.py`, goals `data/goals.json`). Raw: `results/sim2_picks.json`.
Nothing here is live: the site and `tools/guide_data.py` are unchanged.

- **Score** = power over time: the build is judged after every legendary buy, at the minute the vim curve says it is bought, against a shaper who spent the same vim on plain stats (0 = even). Each moment counts as long as it lasts (the last one until 30:00).
- **Grid** = 81 games: enemy damage 70/30, 50/50, 30/70 physical/magic x enemy behind / even / ahead (its vim x0.85 / 1 / 1.15) x our buys late / on time / early (our vim x0.85 / 1 / 1.15) x 3 time steps.
- **Top share** = % of the 81 where the build is within 0.04 (Muzzy's tie) of that game's best. Pick = highest top share, then highest mean.
- A slot is **confident** when one item is in that slot of a top build (within 0.04 of the best) in at least 70% of the games and no other item is (among builds with the pick's first 3 items). Shares can add up past 100%: two builds can tie in the same game.

## Armor Bruiser (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0}. First back for the vim curve: Might.
- **Robust pick:** Decay > Glory > Faith > Justice > Adamance > Defiance
  - mean +0.075, worst -0.156, top share 85%
- **Live tab:** Decay > Justice > Ambition > Adamance > Defiance > Subjugation
  - mean +0.060, worst -0.161, top share 49%
  - vs pick: different items; mean gap +0.015 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Justice** 98%, **Adamance** 100%, **Defiance** 100%; best other: Ambition 89%, Subjugation 42%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Justice, Ambition, Adamance): Justice tops 98%; Ambition tops 89% (10 builds with this core)
    - Justice wins most: no clear pattern (spread over the games)
    - Ambition wins most: our buys late (27/27), our buys early (27/27)
  - 5th: Adamance or Defiance or Justice: the order between them is a tie (each tops 100%)
  - 6th: Defiance or Adamance: the order between them is a tie (each tops 100%)
- Pick after each buy (on-time game): #1 7:46 lv7 +0.10, #2 11:58 lv9 +0.16, #3 14:59 lv10 +0.16, #4 18:39 lv12 +0.10, #5 22:00 lv14 +0.08, #6 25:20 lv16 +0.06
- Live after each buy: #1 7:46 lv7 +0.10, #2 12:38 lv10 +0.09, #3 15:39 lv11 +0.04, #4 18:59 lv12 -0.01, #5 22:20 lv14 +0.09, #6 25:40 lv16 +0.06
- Stage 1 vs stage 2: 514800 builds ranked; 190 judged by the full sim; rank correlation +0.53 over all judged, +0.36 inside the top 150; stage-2 winner was stage-1 rank 25 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 1.4, 'stage2': 42.3, 'grid': 159.2, 'total': 203.3}

| Finalist | Mean | Worst | Top share |
|---|---|---|---|
| Decay > Glory > Faith > Ambition > Adamance > Defiance | +0.076 | -0.140 | 78% |
| Decay > Glory > Faith > Justice > Adamance > Defiance | +0.075 | -0.156 | 85% |
| Decay > Faith > Ambition > Justice > Adamance > Defiance | +0.074 | -0.177 | 83% |
| Decay > Faith > Glory > Ambition > Adamance > Defiance | +0.072 | -0.168 | 70% |
| Decay > Faith > Glory > Justice > Adamance > Defiance | +0.071 | -0.182 | 74% |
| Decay > Strife > Ambition > Subjugation > Adamance > Defiance | +0.070 | -0.113 | 68% |
| Decay > Glory > Faith > Justice > Defiance > Adamance | +0.070 | -0.161 | 80% |
| Decay > Strife > Glory > Ambition > Adamance > Defiance | +0.064 | -0.166 | 58% |
| Decay > Justice > Ambition > Adamance > Defiance > Subjugation (live) | +0.060 | -0.161 | 49% |
| Decay > Faith > Glory > Adamance > Ambition > Defiance | +0.059 | -0.195 | 62% |
| Decay > Glory > Faith > Adamance > Justice > Defiance | +0.053 | -0.192 | 67% |
| Decay > Strife > Glory > Justice > Adamance > Defiance | +0.050 | -0.206 | 40% |
| Decay > Glory > Faith > Vengeance > Adamance > Defiance | +0.042 | -0.165 | 6% |
| Decay > Faith > Glory > Adamance > Subjugation > Defiance | +0.033 | -0.254 | 51% |

## Scaling (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0}. First back for the vim curve: Might, Life.
- **Robust pick:** Strife > Subjugation > Judgement > Decay > Faith > Rampancy
  - mean +0.061, worst -0.154, top share 100%
- **Live tab:** Strife > Subjugation > Justice > Decay > Rampancy > Faith
  - mean +0.005, worst -0.228, top share 16%
  - vs pick: different items; mean gap +0.056 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Decay** 100%, **Faith** 100%, **Rampancy** 100%; best other: Stability 100%, Vengeance 100%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Rampancy, Justice, Decay): Rampancy tops 100%; Justice tops 100% (15 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Justice wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Rampancy, Faith, Decay, Justice): Rampancy tops 100%; Faith tops 100% (15 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Faith wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Rampancy, Faith, Decay, Stability, Vengeance, Rebirth, Justice): Rampancy tops 100%; Faith tops 100% (15 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Faith wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 7:03 lv7 -0.11, #2 11:58 lv9 -0.07, #3 14:59 lv10 +0.07, #4 17:59 lv12 +0.12, #5 20:59 lv13 +0.16, #6 23:40 lv15 +0.20
- Live after each buy: #1 7:03 lv7 -0.11, #2 11:58 lv9 -0.07, #3 15:39 lv11 +0.00, #4 18:39 lv12 +0.07, #5 21:20 lv14 +0.10, #6 24:20 lv15 +0.17
- Stage 1 vs stage 2: 5712 builds ranked; 186 judged by the full sim; rank correlation +0.47 over all judged, +0.27 inside the top 150; stage-2 winner was stage-1 rank 281 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 0.0, 'stage2': 38.6, 'grid': 126.3, 'total': 165.1}

| Finalist | Mean | Worst | Top share |
|---|---|---|---|
| Strife > Subjugation > Judgement > Decay > Faith > Rampancy | +0.061 | -0.154 | 100% |
| Strife > Subjugation > Judgement > Decay > Faith > Justice | +0.061 | -0.168 | 100% |
| Strife > Subjugation > Judgement > Decay > Rampancy > Faith | +0.059 | -0.153 | 100% |
| Strife > Subjugation > Judgement > Decay > Faith > Stability | +0.056 | -0.159 | 100% |
| Strife > Subjugation > Judgement > Rampancy > Decay > Faith | +0.054 | -0.147 | 100% |
| Strife > Subjugation > Judgement > Decay > Faith > Rebirth | +0.054 | -0.160 | 100% |
| Strife > Subjugation > Judgement > Rampancy > Faith > Decay | +0.053 | -0.159 | 100% |
| Strife > Subjugation > Judgement > Decay > Faith > Vengeance | +0.053 | -0.166 | 100% |
| Strife > Subjugation > Judgement > Decay > Justice > Faith | +0.051 | -0.180 | 98% |
| Strife > Subjugation > Judgement > Justice > Faith > Decay | +0.048 | -0.185 | 100% |
| Strife > Subjugation > Judgement > Decay > Rampancy > Stability | +0.043 | -0.160 | 89% |
| Strife > Subjugation > Judgement > Justice > Decay > Faith | +0.042 | -0.189 | 90% |
| Strife > Subjugation > Judgement > Justice > Faith > Rampancy | +0.042 | -0.186 | 95% |
| Strife > Subjugation > Judgement > Decay > Justice > Rampancy | +0.039 | -0.182 | 81% |

## Burst (Petrus)

- Judge: {'kill': 1.0}. First back for the vim curve: Power, Time.
- **Robust pick:** Divinity > Destruction > Judgement > Rage > Potency > Wisdom
  - mean +1.280, worst +0.736, top share 85%
- **Live tab:** Potency > Destruction > Judgement > Conquest > Divinity > Rage
  - mean +0.809, worst +0.553, top share 0%
  - vs pick: different items; mean gap +0.472 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Rage** 100%, **Potency** 100%, **Wisdom** 89%; best other: Supremacy 67%, Hostility 67%
- Slots 4-6 (exact position):
  - 4th: **Rage**, confident (tops 96% of games; 10 builds with this core in the grid)
  - 5th: **Potency**, confident (tops 89% of games; 10 builds with this core in the grid)
  - 6th: Wisdom or Potency: the order between them is a tie (each tops 89%)
- Pick after each buy (on-time game): #1 9:14 lv8 +0.57, #2 12:59 lv10 +0.82, #3 15:59 lv11 +0.68, #4 18:40 lv12 +1.12, #5 22:00 lv14 +1.42, #6 25:20 lv16 +2.22
- Live after each buy: #1 8:31 lv8 +0.18, #2 12:39 lv10 +0.74, #3 15:39 lv11 +0.68, #4 18:40 lv12 +0.83, #5 22:20 lv14 +0.85, #6 25:00 lv16 +1.26
- Stage 1 vs stage 2: 1563120 builds ranked; 191 judged by the full sim; rank correlation +0.73 over all judged, +0.69 inside the top 150; stage-2 winner was stage-1 rank 227 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 4.3, 'stage2': 10.1, 'grid': 36.7, 'total': 52.1}

| Finalist | Mean | Worst | Top share |
|---|---|---|---|
| Divinity > Destruction > Judgement > Rage > Potency > Wisdom | +1.280 | +0.736 | 85% |
| Divinity > Destruction > Judgement > Rage > Wisdom > Potency | +1.266 | +0.729 | 63% |
| Divinity > Destruction > Rage > Judgement > Potency > Assimilation | +1.226 | +0.738 | 78% |
| Divinity > Destruction > Judgement > Rage > Potency > Supremacy | +1.219 | +0.739 | 56% |
| Divinity > Destruction > Judgement > Rage > Assimilation > Potency | +1.219 | +0.729 | 52% |
| Divinity > Destruction > Rage > Judgement > Potency > Supremacy | +1.212 | +0.741 | 56% |
| Divinity > Destruction > Rage > Judgement > Assimilation > Potency | +1.212 | +0.727 | 56% |
| Divinity > Destruction > Judgement > Rage > Potency > Hostility | +1.201 | +0.736 | 67% |
| Divinity > Destruction > Judgement > Rage > Supremacy > Potency | +1.194 | +0.737 | 33% |
| Divinity > Destruction > Rage > Judgement > Supremacy > Potency | +1.187 | +0.735 | 41% |
| Divinity > Destruction > Judgement > Potency > Rage > Supremacy | +1.183 | +0.779 | 22% |
| Divinity > Destruction > Judgement > Rage > Hostility > Potency | +1.175 | +0.729 | 44% |
| Divinity > Destruction > Judgement > Rage > Dominance > Potency | +1.167 | +0.723 | 41% |
| Divinity > Destruction > Judgement > Supremacy > Rage > Potency | +1.163 | +0.735 | 22% |

## On-hit sustain (example goal) (Freia)

- Judge: {'duel': 1.0, 'clear_hp': 1.0}. First back for the vim curve: Hunger, Clarity.
- **Robust pick:** Ambition > Creation > Voracity > Betrayal > Finesse > Ruin
  - mean -0.002, worst -0.287, top share 100%
- **Live tab:** Voracity > Ambition > Creation > Justice > Zeal > Rebirth (breaks this goal's rules)
  - mean -0.083, worst -0.332, top share 2%
  - vs pick: different items; mean gap +0.081 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Betrayal** 100%, **Finesse** 100%, **Ruin** 100%; best other: Resonance 100%, Insight 93%
- Slots 4-6 (exact position):
  - 4th: Betrayal or Finesse or Ruin: the order between them is a tie (each tops 100%)
  - 5th: not confident (equal: Betrayal, Finesse, Ruin, Resonance): Betrayal tops 100%; Finesse tops 100% (10 builds with this core)
    - Betrayal wins most: no clear pattern (spread over the games)
    - Finesse wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Resonance, Ruin, Finesse, Betrayal, Insight, Furor, Fate): Resonance tops 100%; Ruin tops 100% (10 builds with this core)
    - Resonance wins most: no clear pattern (spread over the games)
    - Ruin wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 8:03 lv7 +0.06, #2 11:49 lv9 -0.04, #3 15:06 lv11 +0.06, #4 18:44 lv12 +0.04, #5 22:02 lv14 +0.06, #6 25:20 lv16 +0.03
- Live after each buy: #1 8:50 lv8 -0.05, #2 12:28 lv9 -0.03, #3 15:06 lv11 +0.06, #4 18:44 lv12 -0.02, #5 21:42 lv14 -0.14, #6 25:20 lv16 -0.14
- Stage 1 vs stage 2: 514080 builds ranked; 191 judged by the full sim; rank correlation +0.81 over all judged, +0.75 inside the top 150; stage-2 winner was stage-1 rank 3 (inside the cut).
- Run time: {'pairs': 11.5, 'stage1': 1.3, 'stage2': 43.7, 'grid': 124.4, 'total': 181.4}

| Finalist | Mean | Worst | Top share |
|---|---|---|---|
| Ambition > Creation > Voracity > Betrayal > Finesse > Ruin | -0.002 | -0.287 | 100% |
| Ambition > Creation > Voracity > Finesse > Betrayal > Ruin | -0.006 | -0.285 | 100% |
| Ambition > Creation > Voracity > Betrayal > Finesse > Resonance | -0.006 | -0.296 | 100% |
| Ambition > Creation > Betrayal > Voracity > Finesse > Ruin | -0.008 | -0.284 | 98% |
| Ambition > Creation > Voracity > Betrayal > Ruin > Finesse | -0.009 | -0.297 | 100% |
| Ambition > Creation > Voracity > Betrayal > Finesse > Furor | -0.013 | -0.291 | 93% |
| Ambition > Creation > Betrayal > Voracity > Finesse > Resonance | -0.013 | -0.293 | 94% |
| Ambition > Creation > Voracity > Betrayal > Finesse > Insight | -0.015 | -0.297 | 93% |
| Ambition > Creation > Voracity > Betrayal > Finesse > Fate | -0.016 | -0.294 | 91% |
| Ambition > Creation > Voracity > Ruin > Betrayal > Finesse | -0.017 | -0.313 | 95% |
| Ambition > Creation > Voracity > Finesse > Ruin > Betrayal | -0.018 | -0.295 | 93% |
| Ambition > Creation > Voracity > Betrayal > Resonance > Finesse | -0.019 | -0.300 | 88% |
| Ambition > Creation > Betrayal > Voracity > Finesse > Furor | -0.020 | -0.288 | 89% |
| Voracity > Ambition > Creation > Justice > Zeal > Rebirth (live) | -0.083 | -0.332 | 2% |

