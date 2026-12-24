# Sim 2.0 picks (step b): the pick per goal vs the live tab

> **OLD HASTE (g review 2026-12-23): made on the step b-g Haste formula (flat_pct + 40% cap + attack speed as a product), not the engine's. Kept as it was; re-run on the engine formula before /deliver (results/OLD_HASTE.md). Reproduce byte for byte with env DG_HASTE=old.**

**Step (f): the curves start from the first-clear tree** (reading 'solo_parasite', cell human / human2014): each goal's 'curves_from' in the json has the policy, its first back and Vim vs the fixed route's, and any tied policy that would move them. The fixed-route picks: results/sim2_picks.md.

Made by `tools/sim2_picks.py` (method `tools/search2.py`, goals `data/goals.json`). Raw: `results/sim2_picks.json`.
Nothing here is live: the site and `tools/guide_data.py` are unchanged. The same inputs always give the same pick (nothing in the sim is random).

- **Score** = power over time: the build is judged after every legendary buy, at the minute the vim curve says it is bought, against a shaper who spent the same vim on plain stats (0 = even). Each moment counts as long as it lasts (the last one until 30:00).
- **Judges** (whole item: every stat and passive can earn): duel (Health left in a 1v1), gank (walk in unseen, catch, trade, escape; move speed counts), kill (kill time), clear_hp (lowest Health in a clear), reach (how much sooner it reaches a fight). Each goal's weights and their why: data/goals.json.
- **Grid** = enemy damage mixes from data/damage_mix.json (75% physical (physical-heavy (one magic shaper), weight 35%), 55% physical (mixed (two magic shapers), weight 40%), 45% physical (magic-heavy (three or more magic shapers), weight 25%)) x enemy behind / even / ahead (its vim x0.85 / 1 / 1.15) x our buys late / on time / early (our vim x0.85 / 1 / 1.15) x 3 time steps. Means and shares are weighted by the mix weights.
- **Top share** = (weighted) share of the games where the build is within 0.04 (Muzzy's tie) of that game's best.
- **Tie group** = every finalist whose mean is within 0.04 of the best mean: equally good. **The pick** comes from it: fewest gap flags, then the clearer identity (more of its damage from one source; only a gap over 5% counts), then top share, then mean.
- A slot is **confident** when one item is in that slot of a top build (within 0.04 of the best) in at least 70% of the games and no other item is (among builds with the pick's first 3 items). Shares can add up past 100%: two builds can tie in the same game.
- **Vim curve:** an item's worth = its stats at the vim rates + its passive's measured worth for this shaper and goal; / its price: over the curve above 1.10, under below 0.90. A build's efficiency = the same for all six items together.
- **Haste model:** 'flat_pct' (cooldown cut capped at 40%). Each goal's best finalists are also re-judged on the grid under the other model; the line says if the pick changes.
- **Plays as** = where its damage comes from in the even level-16 duel (one source >= 35%, else the family: ability-combo / item-proc / all-round), plus its body and tempo vs a shaper with the same vim in plain stats: tank = effective Health >= 1.2x, glass <= 0.9x; fast (assassin / skirmisher / juggernaut) = kills >= 1.25x faster; 'with sustain' = heals >= 25% of its Health in that duel. The % after it = share of damage from its single biggest source (clarity).
- **Power spikes** = the buys where its score jumps most against the field (the median of every build stage 2 judged, at that minute); 'best vs the field' = the minute it is furthest ahead.
- **Gap flags:** stacked_stat (one stat >= 50% of its stat vim and >= 2.5x the next); haste_past_cap (>= 15 Haste past the cooldown cap); lead_from_<x> (its lead over the field loses more than 50% when an UNSURE part is read the other way: the Haste model, Armor/MR vim rates x1.5 or /1.5, Rage piercing creatures); no_cc_enemy (lead mostly from the duel and >= 60% of its damage is attacks/spin, which CC would stop; the duel enemy has no CC); no_parasite (deals < 90% of the field's damage per second on a long single-target fight; the Parasite is not in the sim). Lead = centre score minus the field median (finalists + 30 stage-2 builds); leads under 0.02 count as none.

## Scaling (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0, 'reach': 0.25}. First back for the vim curve: Might, Life.
- **These 12 builds are equally good** (mean within 0.04 of the best):
  - Strife > Subjugation > Judgement > Decay > Faith > Rampancy: mean +0.061, worst -0.124, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Justice: mean +0.060, worst -0.130, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Rampancy > Faith: mean +0.058, worst -0.125, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Rebirth: mean +0.058, worst -0.126, top share 100%; ability-combo bruiser (28%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Vengeance: mean +0.057, worst -0.127, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Rampancy > Decay > Faith: mean +0.057, worst -0.118, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Justice > Faith: mean +0.055, worst -0.131, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Rampancy > Justice > Faith: mean +0.054, worst -0.122, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Faith > Decay: mean +0.053, worst -0.139, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Faith > Rampancy: mean +0.052, worst -0.140, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Rampancy > Faith: mean +0.051, worst -0.135, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Decay > Judgement > Faith > Rampancy: mean +0.047, worst -0.155, top share 91%; ability-combo tank (29%); 0 flags
- **Pick:** Strife > Subjugation > Judgement > Decay > Faith > Rampancy, because the highest mean (+0.061) of the equally clear ones with the top share (100%)
  - mean +0.061, worst -0.124, top share 100%; build efficiency 0.86 (vim curve)
  - plays as: **ability-combo tank** (29% of its damage from one source)
  - power spikes: 17:58 (#4) +0.03, 20:59 (#5) +0.04; best vs the field at 20:59 (+0.09)
  - gap flags: none
  - under the other Haste model ('ratio'): pick the same
  - judge weights: the pick stays under 5 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x0.5 -> Strife > Subjugation > Judgement > Decay > Faith > Justice; duel off -> Strife > Subjugation > Judgement > Justice > Faith > Rampancy; gank x2 -> Strife > Subjugation > Judgement > Decay > Faith > Justice; reach x2 -> Strife > Subjugation > Judgement > Decay > Faith > Justice
- **Vim curve check:** under the curve in the pick: Strife, Subjugation, Faith; over the curve, not in the pick: none
- **Live tab:** Strife > Subjugation > Judgement > Decay > Faith > Rampancy
  - mean +0.061, worst -0.124, top share 100%
  - vs pick: same build; mean gap +0.000 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Decay** 100%, **Faith** 100%, **Rampancy** 100%; best other: Rebirth 100%, Justice 100%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Rampancy, Justice, Decay): Rampancy tops 100%; Justice tops 100% (11 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Justice wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Rampancy, Justice, Faith, Decay): Rampancy tops 100%; Justice tops 100% (11 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Justice wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Rebirth, Justice, Decay, Vengeance, Faith, Rampancy): Rebirth tops 100%; Justice tops 100% (11 builds with this core)
    - Rebirth wins most: no clear pattern (spread over the games)
    - Justice wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 6:55 lv7 -0.03, #2 11:57 lv9 -0.05, #3 14:58 lv10 +0.06, #4 17:58 lv12 +0.10, #5 20:59 lv13 +0.13, #6 23:40 lv15 +0.14
- Live after each buy: #1 6:55 lv7 -0.03, #2 11:57 lv9 -0.05, #3 14:58 lv10 +0.06, #4 17:58 lv12 +0.10, #5 20:59 lv13 +0.13, #6 23:40 lv15 +0.14
- Stage 1 vs stage 2: 5712 builds ranked; 604 judged by the full sim; rank correlation +0.42 over all judged, +0.39 inside the top 565; stage-2 winner was stage-1 rank 64 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 0.0, 'stage2': 355.3, 'grid': 485.9, 'playstyle': 171.8, 'other_haste_model': 407.5, 'total': 1463.0}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Strife > Subjugation > Judgement > Decay > Faith > Rampancy (live) | +0.061 | -0.124 | 100% | 0.86 | ability-combo tank (29%) | 17:58 (#4) +0.03, 20:59 (#5) +0.04; best vs the field at 20:59 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Justice | +0.060 | -0.130 | 100% | 0.86 | ability-combo bruiser (30%) | 17:58 (#4) +0.03, 20:59 (#5) +0.04; best vs the field at 20:59 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Rampancy > Faith | +0.058 | -0.125 | 100% | 0.86 | ability-combo tank (29%) | 14:58 (#3) +0.03, 17:58 (#4) +0.03; best vs the field at 20:39 (+0.08) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Rebirth | +0.058 | -0.126 | 100% | 0.87 | ability-combo bruiser (28%) | 17:58 (#4) +0.03, 20:59 (#5) +0.04; best vs the field at 20:59 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Vengeance | +0.057 | -0.127 | 100% | 0.86 | ability-combo tank (29%) | 17:58 (#4) +0.03, 20:59 (#5) +0.04; best vs the field at 20:59 (+0.09) | - |
| Strife > Subjugation > Judgement > Rampancy > Decay > Faith | +0.057 | -0.118 | 100% | 0.86 | ability-combo tank (29%) | 14:58 (#3) +0.03, 20:39 (#5) +0.04; best vs the field at 20:39 (+0.08) | - |
| Strife > Subjugation > Judgement > Decay > Justice > Faith | +0.055 | -0.131 | 100% | 0.86 | ability-combo bruiser (30%) | 17:58 (#4) +0.03, 24:40 (#6) +0.04; best vs the field at 17:58 (+0.06) | - |
| Strife > Subjugation > Judgement > Rampancy > Justice > Faith | +0.054 | -0.122 | 100% | 0.86 | ability-combo bruiser (30%) | 14:58 (#3) +0.03, 21:19 (#5) +0.02; best vs the field at 24:20 (+0.06) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Decay | +0.053 | -0.139 | 100% | 0.86 | ability-combo bruiser (30%) | 14:58 (#3) +0.03, 21:39 (#5) +0.05; best vs the field at 21:39 (+0.06) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Rampancy | +0.052 | -0.140 | 100% | 0.86 | ability-combo bruiser (30%) | 14:58 (#3) +0.03, 21:39 (#5) +0.05; best vs the field at 21:39 (+0.06) | - |
| Strife > Subjugation > Judgement > Justice > Rampancy > Faith | +0.051 | -0.135 | 100% | 0.86 | ability-combo bruiser (30%) | 14:58 (#3) +0.03, 21:19 (#5) +0.03; best vs the field at 24:20 (+0.06) | - |
| Strife > Subjugation > Decay > Judgement > Faith > Rampancy | +0.047 | -0.155 | 91% | 0.86 | ability-combo tank (29%) | 17:58 (#4) +0.06, 20:59 (#5) +0.04; best vs the field at 20:59 (+0.09) | - |

Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):

| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |
|---|---|---|---|---|---|
| Judgement | 2700 | 2300 | +694 | 1.11 | over |
| Rebirth | 3300 | 2300 | +747 | 0.92 | on |
| Rampancy | 2400 | 1100 | +1105 | 0.92 | on |
| Decay | 2700 | 1700 | +762 | 0.91 | on |
| Vengeance | 3000 | 1850 | +850 | 0.90 | on |
| Justice | 3300 | 2500 | +375 | 0.87 | under |
| Faith | 2700 | 1150 | +1138 | 0.85 | under |
| Subjugation | 3000 | 1925 | +453 | 0.79 | under |
| Defiance | 3000 | 1800 | +376 | 0.72 | under |
| Inevitability | 3000 | 1900 | +0 | 0.63 | under |
| Stability | 2400 | 1500 | +0 | 0.62 | under |
| Strife | 2400 | 1400 | +1 | 0.58 | under |
| Prosperity | 3300 | 1350 | +30 | 0.42 | under |

## On-hit sustain (example goal) (Freia)

- Judge: {'duel': 1.0, 'clear_hp': 1.0, 'reach': 0.25}. First back for the vim curve: Hunger, Clarity.
- **These 12 builds are equally good** (mean within 0.04 of the best):
  - Ambition > Creation > Voracity > Betrayal > Finesse > Ruin: mean -0.010, worst -0.257, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Ruin: mean -0.011, worst -0.254, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Resonance: mean -0.012, worst -0.265, top share 100%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Resonance: mean -0.013, worst -0.262, top share 100%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Ruin > Finesse: mean -0.016, worst -0.265, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Ruin > Betrayal: mean -0.017, worst -0.247, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Zeal: mean -0.022, worst -0.252, top share 95%; auto-attack glass cannon with sustain (82%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Furor: mean -0.022, worst -0.265, top share 92%; auto-attack glass cannon with sustain (85%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Furor: mean -0.023, worst -0.261, top share 91%; auto-attack glass cannon with sustain (85%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Zeal: mean -0.021, worst -0.256, top share 91%; auto-attack glass cannon with sustain (82%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Resonance > Finesse: mean -0.024, worst -0.271, top share 88%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Betrayal > Voracity > Finesse > Furor: mean -0.032, worst -0.290, top share 77%; auto-attack glass cannon with sustain (85%); 1 flags
- **Pick:** Ambition > Creation > Voracity > Betrayal > Finesse > Ruin, because the highest mean (-0.010) of the equally clear ones with the top share (100%)
  - mean -0.010, worst -0.257, top share 100%; build efficiency 0.87 (vim curve)
  - plays as: **on-hit glass cannon with sustain** (84% of its damage from one source)
  - power spikes: 21:58 (#5) +0.01, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20)
  - gap flags: lead mostly from the duel (+0.071 of +0.070) and 84% of its damage is attacks/spin that CC would stop; the duel enemy has no CC
  - under the other Haste model ('ratio'): pick the same
  - judge weights: the pick stays under 4 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x2 -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; duel off -> Ambition > Creation > Voracity > Betrayal > Resonance > Finesse; clear_hp x0.5 -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; clear_hp off -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; reach off -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin
- **Vim curve check:** under the curve in the pick: Voracity, Betrayal, Finesse, Ruin; over the curve, not in the pick: none
- **Live tab:** Voracity > Ambition > Creation > Justice > Zeal > Rebirth (breaks this goal's rules)
  - mean -0.078, worst -0.277, top share 7%
  - vs pick: different items; mean gap +0.068 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Betrayal** 100%, **Finesse** 100%, **Ruin** 100%; best other: Resonance 100%, Zeal 95%
- Slots 4-6 (exact position):
  - 4th: Betrayal or Finesse: the order between them is a tie (each tops 100%)
  - 5th: not confident (equal: Ruin, Betrayal, Finesse, Resonance): Ruin tops 100%; Betrayal tops 100% (11 builds with this core)
    - Ruin wins most: no clear pattern (spread over the games)
    - Betrayal wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Finesse, Ruin, Resonance, Betrayal, Zeal, Furor): Finesse tops 100%; Ruin tops 100% (11 builds with this core)
    - Finesse wins most: no clear pattern (spread over the games)
    - Ruin wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 7:37 lv7 +0.04, #2 11:31 lv9 -0.04, #3 14:53 lv10 +0.04, #4 18:36 lv12 -0.01, #5 21:58 lv14 +0.00, #6 25:20 lv16 +0.01
- Live after each buy: #1 8:17 lv7 -0.08, #2 12:11 lv9 -0.03, #3 14:53 lv10 +0.04, #4 18:36 lv12 -0.02, #5 21:38 lv14 -0.14, #6 25:20 lv16 -0.16
- Stage 1 vs stage 2: 514080 builds ranked; 189 judged by the full sim; rank correlation +0.68 over all judged, +0.63 inside the top 150; stage-2 winner was stage-1 rank 7 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 4.0, 'stage2': 198.8, 'grid': 428.1, 'playstyle': 184.2, 'other_haste_model': 369.1, 'total': 1194.6}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Ambition > Creation > Voracity > Betrayal > Finesse > Ruin | -0.010 | -0.257 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 21:58 (#5) +0.01, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Ruin | -0.011 | -0.254 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 18:15 (#4) +0.12, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Resonance | -0.012 | -0.265 | 100% | 0.87 | auto-attack glass cannon with sustain (83%) | 21:58 (#5) +0.01, 25:40 (#6) +0.02; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Resonance | -0.013 | -0.262 | 100% | 0.87 | auto-attack glass cannon with sustain (83%) | 18:15 (#4) +0.12, 25:40 (#6) +0.02; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Ruin > Finesse | -0.016 | -0.265 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 25:20 (#6) +0.10; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Ruin > Betrayal | -0.017 | -0.247 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 18:15 (#4) +0.12, 25:20 (#6) +0.09; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Zeal | -0.021 | -0.256 | 91% | 0.84 | auto-attack glass cannon with sustain (82%) | 21:58 (#5) +0.01; best vs the field at 18:36 (+0.12) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Zeal | -0.022 | -0.252 | 95% | 0.84 | auto-attack glass cannon with sustain (82%) | 18:15 (#4) +0.12, 21:58 (#5) +0.00; best vs the field at 18:15 (+0.13) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Furor | -0.022 | -0.265 | 92% | 0.80 | auto-attack glass cannon with sustain (85%) | 21:58 (#5) +0.01, 25:20 (#6) +0.00; best vs the field at 25:20 (+0.14) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Furor | -0.023 | -0.261 | 91% | 0.80 | auto-attack glass cannon with sustain (85%) | 18:15 (#4) +0.12, 21:58 (#5) +0.00; best vs the field at 25:20 (+0.14) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Resonance > Finesse | -0.024 | -0.271 | 88% | 0.87 | auto-attack glass cannon with sustain (83%) | 25:40 (#6) +0.07; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Ambition > Creation > Betrayal > Voracity > Finesse > Furor | -0.032 | -0.290 | 77% | 0.80 | auto-attack glass cannon with sustain (85%) | 15:13 (#3) +0.06, 21:58 (#5) +0.01; best vs the field at 25:20 (+0.14) | no_cc_enemy |
| Voracity > Ambition > Creation > Justice > Zeal > Rebirth (live) | -0.078 | -0.277 | 7% | 0.84 | auto-attack glass cannon with sustain (82%) | 12:11 (#2) +0.05, 25:20 (#6) +0.02; best vs the field at 18:36 (+0.11) | - |

Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):

| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |
|---|---|---|---|---|---|
| Ambition | 2700 | 2325 | +394 | 1.01 | on |
| Creation | 2400 | 2040 | +215 | 0.94 | on |
| Finesse | 3000 | 1800 | +846 | 0.88 | under |
| Resonance | 3300 | 2850 | +58 | 0.88 | under |
| Ruin | 3000 | 1800 | +806 | 0.87 | under |
| Betrayal | 3300 | 1850 | +766 | 0.79 | under |
| Voracity | 3000 | 1950 | +335 | 0.76 | under |
| Zeal | 2700 | 1600 | +170 | 0.66 | under |
| Fate | 3000 | 1900 | -461 | 0.48 | under |
| Furor | 3000 | 1150 | +271 | 0.47 | under |
| Insight | 3300 | 1050 | +416 | 0.44 | under |
| Duress | 2700 | 1050 | +0 | 0.39 | under |

