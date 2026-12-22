# Sim 2.0 picks (step b): the pick per goal vs the live tab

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

## Armor Bruiser (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0, 'reach': 0.25}. First back for the vim curve: Might.
- **These 28 builds are equally good** (mean within 0.04 of the best):
  - Decay > Ambition > Justice > Faith > Adamance > Defiance: mean +0.071, worst -0.106, top share 96%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Ambition > Justice > Hope > Adamance > Defiance: mean +0.059, worst -0.117, top share 94%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Ambition > Justice > Adamance > Faith > Defiance: mean +0.061, worst -0.129, top share 87%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Glory > Ambition > Subjugation > Adamance > Defiance: mean +0.062, worst -0.138, top share 85%; ability-combo bruiser (34%); 0 flags
  - Decay > Ambition > Justice > Adamance > Hope > Defiance: mean +0.052, worst -0.138, top share 84%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Glory > Ambition > Adamance > Subjugation > Defiance: mean +0.062, worst -0.134, top share 83%; ability-combo bruiser (34%); 0 flags
  - Decay > Passion > Justice > Subjugation > Defiance > Adamance: mean +0.051, worst -0.159, top share 78%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Ambition > Glory > Adamance > Subjugation > Defiance: mean +0.056, worst -0.141, top share 74%; ability-combo bruiser (34%); 0 flags
  - Decay > Ambition > Glory > Subjugation > Adamance > Defiance: mean +0.055, worst -0.146, top share 74%; ability-combo bruiser (34%); 0 flags
  - Decay > Ambition > Justice > Defiance > Adamance > Faith: mean +0.054, worst -0.159, top share 74%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Ambition > Justice > Adamance > Subjugation > Defiance: mean +0.052, worst -0.145, top share 71%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Glory > Ambition > Justice > Adamance > Defiance: mean +0.051, worst -0.124, top share 71%; Reprimand (Q) skirmisher (37%); 0 flags
  - Decay > Glory > Ambition > Adamance > Defiance > Subjugation: mean +0.052, worst -0.137, top share 71%; ability-combo bruiser (34%); 0 flags
  - Decay > Ambition > Justice > Passion > Adamance > Defiance: mean +0.051, worst -0.159, top share 71%; Reprimand (Q) bruiser (38%); 0 flags
  - Decay > Glory > Ambition > Defiance > Adamance > Subjugation: mean +0.051, worst -0.117, top share 71%; ability-combo bruiser (34%); 0 flags
  - Decay > Ambition > Faith > Justice > Adamance > Defiance: mean +0.053, worst -0.138, top share 69%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Ambition > Justice > Faith > Defiance > Adamance: mean +0.051, worst -0.165, top share 63%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Faith > Equilibrium > Justice > Adamance > Defiance: mean +0.034, worst -0.188, top share 63%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Ambition > Justice > Defiance > Faith > Adamance: mean +0.044, worst -0.183, top share 60%; Reprimand (Q) bruiser (37%); 0 flags
  - Decay > Glory > Faith > Justice > Adamance > Defiance: mean +0.045, worst -0.163, top share 60%; ability-combo bruiser (35%); 0 flags
  - Decay > Ambition > Justice > Subjugation > Adamance > Defiance: mean +0.043, worst -0.174, top share 60%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Glory > Ambition > Vengeance > Adamance > Defiance: mean +0.041, worst -0.132, top share 52%; Reprimand (Q) bruiser (35%); 0 flags
  - Decay > Glory > Ambition > Subjugation > Defiance > Adamance: mean +0.039, worst -0.175, top share 49%; ability-combo bruiser (34%); 0 flags
  - Decay > Justice > Ambition > Adamance > Defiance > Subjugation: mean +0.039, worst -0.174, top share 48%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Glory > Ambition > Equilibrium > Adamance > Defiance: mean +0.043, worst -0.180, top share 47%; ability-combo bruiser (34%); 0 flags
  - Decay > Glory > Ambition > Passion > Adamance > Defiance: mean +0.041, worst -0.144, top share 44%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Faith > Glory > Justice > Adamance > Defiance: mean +0.035, worst -0.187, top share 43%; ability-combo bruiser (35%); 0 flags
  - Decay > Glory > Ambition > Faith > Adamance > Defiance: mean +0.059, worst -0.097, top share 82%; ability-combo tank (33%); 0 flags
- **Pick:** Decay > Ambition > Justice > Faith > Adamance > Defiance, because a clearer identity ('Reprimand (Q) bruiser', 37% of its damage from one source) than 1 others (at most 33%); the highest top share (96%) of the 27 equally clear ones
  - mean +0.071, worst -0.106, top share 96%; build efficiency 0.85 (vim curve)
  - plays as: **Reprimand (Q) bruiser** (37% of its damage from one source)
  - power spikes: 11:59 (#2) +0.00, 22:00 (#5) +0.09; best vs the field at 22:00 (+0.13)
  - gap flags: none
  - under the other Haste model ('ratio'): pick **changes** to Decay > Ambition > Justice > Hope > Adamance > Defiance (mean +0.055, top share 93%)
  - judge weights: the pick stays under 5 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x2 -> Decay > Glory > Ambition > Subjugation > Adamance > Defiance; gank x0.5 -> Decay > Glory > Ambition > Subjugation > Adamance > Defiance; gank off -> Decay > Faith > Equilibrium > Justice > Adamance > Defiance (our pick leaves the tie group); reach x2 -> Decay > Ambition > Justice > Hope > Adamance > Defiance
- **Glory: with vs without** (whole grid; 14 finalists with it, 14 without)
  - best with Glory: Decay > Glory > Ambition > Subjugation > Adamance > Defiance: mean +0.062, worst -0.138, top share 85%; ability-combo bruiser; flags none
  - best without: Decay > Ambition > Justice > Faith > Adamance > Defiance: mean +0.071, worst -0.106, top share 96%; Reprimand (Q) bruiser; flags none
  - mean gap -0.010 (a tie); the best with Glory beats the best without in 59% of games (clearly, by more than 0.04: 0%; clearly loses: 0%); where it sits when it wins: slot 2 94%, slot 3 6%
- **Vim curve check:** under the curve in the pick: Justice, Faith, Adamance, Defiance; over the curve, not in the pick: none
- **Live tab:** Decay > Justice > Ambition > Adamance > Defiance > Subjugation
  - mean +0.039, worst -0.174, top share 48%
  - vs pick: different items; mean gap +0.032 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Faith** 100%, **Adamance** 100%, **Defiance** 100%; best other: Hope 97%, Subjugation 93%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Faith, Adamance, Hope, Defiance, Passion): Faith tops 100%; Adamance tops 100% (10 builds with this core)
    - Faith wins most: no clear pattern (spread over the games)
    - Adamance wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Faith, Adamance, Hope, Subjugation): Faith tops 100%; Adamance tops 100% (10 builds with this core)
    - Faith wins most: no clear pattern (spread over the games)
    - Adamance wins most: no clear pattern (spread over the games)
  - 6th: Defiance or Faith: the order between them is a tie (each tops 100%)
- Pick after each buy (on-time game): #1 7:46 lv7 +0.11, #2 11:59 lv9 +0.12, #3 15:39 lv11 +0.03, #4 18:39 lv12 +0.02, #5 22:00 lv14 +0.11, #6 25:20 lv16 +0.05
- Live after each buy: #1 7:46 lv7 +0.11, #2 12:39 lv10 +0.05, #3 15:39 lv11 +0.03, #4 18:59 lv12 -0.02, #5 22:20 lv14 +0.06, #6 25:40 lv16 +0.05
- Stage 1 vs stage 2: 514800 builds ranked; 190 judged by the full sim; rank correlation +0.61 over all judged, +0.46 inside the top 150; stage-2 winner was stage-1 rank 352 (inside the cut).
- Run time: {'pairs': 23.1, 'stage1': 1.3, 'stage2': 40.8, 'grid': 211.5, 'playstyle': 56.7, 'other_haste_model': 80.4, 'total': 414.4}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Decay > Ambition > Justice > Faith > Adamance > Defiance | +0.071 | -0.106 | 96% | 0.85 | Reprimand (Q) bruiser (37%) | 11:59 (#2) +0.00, 22:00 (#5) +0.09; best vs the field at 22:00 (+0.13) | - |
| Decay > Glory > Ambition > Adamance > Subjugation > Defiance | +0.062 | -0.134 | 83% | 0.83 | ability-combo bruiser (34%) | 11:59 (#2) +0.03, 21:40 (#5) +0.11; best vs the field at 21:40 (+0.11) | - |
| Decay > Glory > Ambition > Subjugation > Adamance > Defiance | +0.062 | -0.138 | 85% | 0.83 | ability-combo bruiser (34%) | 11:59 (#2) +0.03, 21:40 (#5) +0.04; best vs the field at 21:40 (+0.11) | - |
| Decay > Ambition > Justice > Adamance > Faith > Defiance | +0.061 | -0.129 | 87% | 0.85 | Reprimand (Q) bruiser (37%) | 11:59 (#2) +0.00, 22:00 (#5) +0.13; best vs the field at 22:00 (+0.13) | - |
| Decay > Ambition > Justice > Hope > Adamance > Defiance | +0.059 | -0.117 | 94% | 0.80 | Reprimand (Q) bruiser (37%) | 11:59 (#2) +0.00, 22:20 (#5) +0.05; best vs the field at 22:20 (+0.08) | - |
| Decay > Glory > Ambition > Faith > Adamance > Defiance | +0.059 | -0.097 | 82% | 0.84 | ability-combo tank (33%) | 11:59 (#2) +0.03, 21:20 (#5) +0.09; best vs the field at 21:20 (+0.05) | - |
| Decay > Ambition > Glory > Adamance > Subjugation > Defiance | +0.056 | -0.141 | 74% | 0.83 | ability-combo bruiser (34%) | 11:59 (#2) +0.00, 21:40 (#5) +0.11; best vs the field at 21:40 (+0.11) | - |
| Decay > Ambition > Glory > Subjugation > Adamance > Defiance | +0.055 | -0.146 | 74% | 0.83 | ability-combo bruiser (34%) | 18:19 (#4) +0.01, 21:40 (#5) +0.04; best vs the field at 21:40 (+0.11) | - |
| Decay > Ambition > Justice > Defiance > Adamance > Faith | +0.054 | -0.159 | 74% | 0.85 | Reprimand (Q) bruiser (37%) | 11:59 (#2) +0.00, 18:59 (#4) +0.04; best vs the field at 18:59 (+0.09) | - |
| Decay > Ambition > Faith > Justice > Adamance > Defiance | +0.053 | -0.138 | 69% | 0.85 | Reprimand (Q) bruiser (37%) | 11:59 (#2) +0.00, 22:00 (#5) +0.09; best vs the field at 22:00 (+0.13) | - |
| Decay > Ambition > Justice > Adamance > Hope > Defiance | +0.052 | -0.138 | 84% | 0.80 | Reprimand (Q) bruiser (37%) | 11:59 (#2) +0.00, 22:20 (#5) +0.08; best vs the field at 22:20 (+0.08) | - |
| Decay > Ambition > Justice > Adamance > Subjugation > Defiance | +0.052 | -0.145 | 71% | 0.84 | Reprimand (Q) bruiser (36%) | 11:59 (#2) +0.00, 22:20 (#5) +0.07; best vs the field at 22:20 (+0.07) | - |
| Decay > Glory > Ambition > Adamance > Defiance > Subjugation | +0.052 | -0.137 | 71% | 0.83 | ability-combo bruiser (34%) | 11:59 (#2) +0.03, 25:00 (#6) +0.10; best vs the field at 25:00 (+0.07) | - |
| Decay > Glory > Ambition > Defiance > Adamance > Subjugation | +0.051 | -0.117 | 71% | 0.83 | ability-combo bruiser (34%) | 21:40 (#5) +0.06, 25:00 (#6) +0.10; best vs the field at 25:00 (+0.07) | - |
| Decay > Ambition > Justice > Faith > Defiance > Adamance | +0.051 | -0.165 | 63% | 0.85 | Reprimand (Q) bruiser (37%) | 11:59 (#2) +0.00, 22:00 (#5) +0.03; best vs the field at 22:00 (+0.07) | - |
| Decay > Passion > Justice > Subjugation > Defiance > Adamance | +0.051 | -0.159 | 78% | 0.83 | Reprimand (Q) bruiser (37%) | 19:19 (#4) +0.05, 22:40 (#5) +0.02; best vs the field at 22:40 (+0.08) | - |
| Decay > Glory > Ambition > Justice > Adamance > Defiance | +0.051 | -0.124 | 71% | 0.85 | Reprimand (Q) skirmisher (37%) | 11:59 (#2) +0.03; best vs the field at 18:39 (+0.05) | - |
| Decay > Ambition > Justice > Passion > Adamance > Defiance | +0.051 | -0.159 | 71% | 0.86 | Reprimand (Q) bruiser (38%) | 11:59 (#2) +0.00, 22:20 (#5) +0.02; best vs the field at 22:20 (+0.06) | - |
| Decay > Glory > Faith > Justice > Adamance > Defiance | +0.045 | -0.163 | 60% | 0.83 | ability-combo bruiser (35%) | 11:59 (#2) +0.03, 22:00 (#5) +0.01; best vs the field at 22:00 (+0.07) | - |
| Decay > Ambition > Justice > Defiance > Faith > Adamance | +0.044 | -0.183 | 60% | 0.85 | Reprimand (Q) bruiser (37%) | 11:59 (#2) +0.00, 18:59 (#4) +0.04; best vs the field at 18:59 (+0.09) | - |
| Decay > Ambition > Justice > Subjugation > Adamance > Defiance | +0.043 | -0.174 | 60% | 0.84 | Reprimand (Q) bruiser (36%) | 11:59 (#2) +0.00, 22:20 (#5) +0.06; best vs the field at 22:20 (+0.07) | - |
| Decay > Glory > Ambition > Equilibrium > Adamance > Defiance | +0.043 | -0.180 | 47% | 0.86 | ability-combo bruiser (34%) | 11:59 (#2) +0.03, 21:20 (#5) +0.04; best vs the field at 21:20 (+0.08) | - |
| Decay > Glory > Ambition > Vengeance > Adamance > Defiance | +0.041 | -0.132 | 52% | 0.85 | Reprimand (Q) bruiser (35%) | 11:59 (#2) +0.03, 25:00 (#6) +0.01; best vs the field at 11:59 (+0.03) | - |
| Decay > Glory > Ambition > Passion > Adamance > Defiance | +0.041 | -0.144 | 44% | 0.86 | Reprimand (Q) bruiser (36%) | 11:59 (#2) +0.03, 25:00 (#6) +0.06; best vs the field at 25:00 (+0.05) | - |
| Decay > Justice > Ambition > Adamance > Defiance > Subjugation (live) | +0.039 | -0.174 | 48% | 0.84 | Reprimand (Q) bruiser (36%) | 15:39 (#3) +0.01, 22:20 (#5) +0.07; best vs the field at 22:20 (+0.07) | - |
| Decay > Glory > Ambition > Subjugation > Defiance > Adamance | +0.039 | -0.175 | 49% | 0.83 | ability-combo bruiser (34%) | 11:59 (#2) +0.03, 25:00 (#6) +0.21; best vs the field at 25:00 (+0.07) | - |
| Decay > Faith > Glory > Justice > Adamance > Defiance | +0.035 | -0.187 | 43% | 0.83 | ability-combo bruiser (35%) | 14:59 (#3) +0.03, 22:00 (#5) +0.01; best vs the field at 22:00 (+0.07) | - |
| Decay > Faith > Equilibrium > Justice > Adamance > Defiance | +0.034 | -0.188 | 63% | 0.84 | Reprimand (Q) bruiser (36%) | 14:59 (#3) +0.00, 18:39 (#4) +0.05; best vs the field at 18:39 (+0.12) | - |

Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):

| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |
|---|---|---|---|---|---|
| Ambition | 2700 | 2325 | +288 | 0.97 | on |
| Equilibrium | 2700 | 2100 | +450 | 0.94 | on |
| Passion | 3000 | 2250 | +561 | 0.94 | on |
| Rampancy | 2400 | 1100 | +1105 | 0.92 | on |
| Decay | 2700 | 1700 | +762 | 0.91 | on |
| Vengeance | 3000 | 1850 | +850 | 0.90 | on |
| Order | 2100 | 1350 | +486 | 0.88 | under |
| Preservation | 2700 | 1650 | +706 | 0.87 | under |
| Justice | 3300 | 2500 | +375 | 0.87 | under |
| Glory | 2700 | 1400 | +899 | 0.85 | under |
| Faith | 2700 | 1150 | +1138 | 0.85 | under |
| Subjugation | 3000 | 1925 | +453 | 0.79 | under |
| Adamance | 3000 | 1950 | +352 | 0.77 | under |
| Defiance | 3000 | 1800 | +376 | 0.72 | under |
| Inevitability | 3000 | 1900 | +0 | 0.63 | under |
| Hope | 3000 | 1300 | +507 | 0.60 | under |
| Strife | 2400 | 1400 | +1 | 0.58 | under |
| Prosperity | 3300 | 1350 | +30 | 0.42 | under |

## Scaling (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0, 'reach': 0.25}. First back for the vim curve: Might, Life.
- **These 13 builds are equally good** (mean within 0.04 of the best):
  - Strife > Subjugation > Judgement > Decay > Faith > Rebirth: mean +0.031, worst -0.157, top share 100%; Reprimand (Q) bruiser (39%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Stability: mean +0.028, worst -0.168, top share 100%; Reprimand (Q) tank (38%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Rebirth > Faith: mean +0.027, worst -0.148, top share 100%; Reprimand (Q) bruiser (39%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Justice: mean +0.033, worst -0.161, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Rampancy > Faith: mean +0.033, worst -0.153, top share 100%; ability-combo tank (30%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Justice > Faith: mean +0.028, worst -0.163, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Faith > Decay: mean +0.025, worst -0.162, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Faith > Rampancy: mean +0.022, worst -0.162, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Decay > Faith: mean +0.022, worst -0.160, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Justice > Rampancy: mean +0.022, worst -0.158, top share 100%; ability-combo skirmisher (33%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Rampancy > Faith: mean +0.019, worst -0.161, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Faith > Vengeance: mean +0.019, worst -0.162, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Justice > Stability: mean +0.017, worst -0.174, top share 100%; ability-combo bruiser (30%); 0 flags
- **Pick:** Strife > Subjugation > Judgement > Decay > Faith > Rebirth, because a clearer identity ('Reprimand (Q) bruiser', 39% of its damage from one source) than 10 others (at most 33%); the highest mean (+0.031) of the equally clear ones with the top share (100%)
  - mean +0.031, worst -0.157, top share 100%; build efficiency 0.87 (vim curve)
  - plays as: **Reprimand (Q) bruiser** (39% of its damage from one source)
  - power spikes: 17:59 (#4) +0.07, 21:00 (#5) +0.04; best vs the field at 21:00 (+0.08)
  - gap flags: none
  - the old rule (highest top share) would pick Strife > Subjugation > Judgement > Decay > Faith > Justice
  - under the other Haste model ('ratio'): pick **changes** to Strife > Subjugation > Judgement > Decay > Faith > Stability (mean +0.026, top share 100%)
  - judge weights: the pick stays under 8 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel off -> Strife > Subjugation > Judgement > Decay > Rebirth > Faith
- **Vim curve check:** under the curve in the pick: Strife, Subjugation, Faith; over the curve, not in the pick: none
- **Live tab:** Strife > Subjugation > Justice > Decay > Rampancy > Faith
  - mean -0.007, worst -0.209, top share 46%
  - vs pick: different items; mean gap +0.038 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Decay** 100%, **Faith** 100%, **Rebirth** 100%; best other: Vengeance 100%, Rampancy 100%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Justice, Decay): Justice tops 100%; Decay tops 100% (13 builds with this core)
    - Justice wins most: no clear pattern (spread over the games)
    - Decay wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Rampancy, Faith, Rebirth, Decay, Justice): Rampancy tops 100%; Faith tops 100% (13 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Faith wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Vengeance, Rampancy, Faith, Rebirth, Decay, Stability, Justice): Vengeance tops 100%; Rampancy tops 100% (13 builds with this core)
    - Vengeance wins most: no clear pattern (spread over the games)
    - Rampancy wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 7:03 lv7 -0.11, #2 11:59 lv9 -0.07, #3 14:59 lv10 +0.02, #4 17:59 lv12 +0.08, #5 21:00 lv13 +0.12, #6 24:40 lv15 +0.11
- Live after each buy: #1 7:03 lv7 -0.11, #2 11:59 lv9 -0.07, #3 15:39 lv11 +0.01, #4 18:39 lv12 +0.03, #5 21:20 lv14 +0.07, #6 24:20 lv15 +0.11
- Stage 1 vs stage 2: 5712 builds ranked; 187 judged by the full sim; rank correlation +0.57 over all judged, +0.43 inside the top 150; stage-2 winner was stage-1 rank 28 (inside the cut).
- Run time: {'pairs': 9.0, 'stage1': 0.0, 'stage2': 37.5, 'grid': 113.6, 'playstyle': 43.8, 'other_haste_model': 81.6, 'total': 285.8}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Strife > Subjugation > Judgement > Decay > Faith > Justice | +0.033 | -0.161 | 100% | 0.86 | ability-combo bruiser (30%) | 17:59 (#4) +0.07, 21:00 (#5) +0.04; best vs the field at 21:00 (+0.08) | - |
| Strife > Subjugation > Judgement > Decay > Rampancy > Faith | +0.033 | -0.153 | 100% | 0.86 | ability-combo tank (30%) | 17:59 (#4) +0.07, 20:40 (#5) +0.02; best vs the field at 20:40 (+0.07) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Rebirth | +0.031 | -0.157 | 100% | 0.87 | Reprimand (Q) bruiser (39%) | 17:59 (#4) +0.07, 21:00 (#5) +0.04; best vs the field at 21:00 (+0.08) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Stability | +0.028 | -0.168 | 100% | 0.82 | Reprimand (Q) tank (38%) | 17:59 (#4) +0.07, 21:00 (#5) +0.04; best vs the field at 21:00 (+0.08) | - |
| Strife > Subjugation > Judgement > Decay > Justice > Faith | +0.028 | -0.163 | 100% | 0.86 | ability-combo bruiser (30%) | 17:59 (#4) +0.07, 24:40 (#6) +0.03; best vs the field at 17:59 (+0.07) | - |
| Strife > Subjugation > Judgement > Decay > Rebirth > Faith | +0.027 | -0.148 | 100% | 0.87 | Reprimand (Q) bruiser (39%) | 17:59 (#4) +0.07, 21:40 (#5) +0.02; best vs the field at 17:59 (+0.07) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Decay | +0.025 | -0.162 | 100% | 0.86 | ability-combo bruiser (30%) | 21:40 (#5) +0.10; best vs the field at 21:40 (+0.10) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Rampancy | +0.022 | -0.162 | 100% | 0.86 | ability-combo bruiser (30%) | 21:40 (#5) +0.10; best vs the field at 21:40 (+0.10) | - |
| Strife > Subjugation > Judgement > Justice > Decay > Faith | +0.022 | -0.160 | 100% | 0.86 | ability-combo bruiser (30%) | 21:40 (#5) +0.06, 24:40 (#6) +0.03; best vs the field at 24:40 (+0.06) | - |
| Strife > Subjugation > Judgement > Decay > Justice > Rampancy | +0.022 | -0.158 | 100% | 0.87 | ability-combo skirmisher (33%) | 17:59 (#4) +0.07, 21:40 (#5) +0.02; best vs the field at 17:59 (+0.07) | - |
| Strife > Subjugation > Judgement > Justice > Rampancy > Faith | +0.019 | -0.161 | 100% | 0.86 | ability-combo bruiser (30%) | 21:20 (#5) +0.03, 24:20 (#6) +0.06; best vs the field at 24:20 (+0.06) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Vengeance | +0.019 | -0.162 | 100% | 0.86 | ability-combo bruiser (30%) | 21:40 (#5) +0.10; best vs the field at 21:40 (+0.10) | - |
| Strife > Subjugation > Judgement > Decay > Justice > Stability | +0.017 | -0.174 | 100% | 0.82 | ability-combo bruiser (30%) | 17:59 (#4) +0.07, 21:40 (#5) +0.02; best vs the field at 17:59 (+0.07) | - |
| Strife > Subjugation > Justice > Decay > Rampancy > Faith (live) | -0.007 | -0.209 | 46% | 0.82 | ability-combo bruiser (32%) | 15:39 (#3) +0.08, 24:20 (#6) +0.04; best vs the field at 24:20 (+0.04) | - |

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

## Burst (Petrus)

- Judge: {'kill': 1.0, 'gank': 0.5, 'duel': 0.25, 'reach': 0.25}. First back for the vim curve: Power, Time.
- **These 8 builds are equally good** (mean within 0.04 of the best):
  - Destruction > Judgement > Rage > Potency > Divinity > Hostility: mean +0.577, worst +0.334, top share 78%; ability-combo assassin (30%); 0 flags
  - Destruction > Judgement > Rage > Potency > Divinity > Wisdom: mean +0.612, worst +0.332, top share 100%; ability-combo assassin (30%); 1 flags
  - Destruction > Judgement > Rage > Divinity > Potency > Assimilation: mean +0.596, worst +0.331, top share 89%; ability-combo assassin (30%); 1 flags
  - Destruction > Judgement > Rage > Potency > Divinity > Assimilation: mean +0.593, worst +0.334, top share 89%; ability-combo assassin (30%); 1 flags
  - Destruction > Rage > Judgement > Potency > Divinity > Assimilation: mean +0.588, worst +0.328, top share 89%; ability-combo assassin (30%); 1 flags
  - Destruction > Judgement > Rage > Potency > Divinity > Supremacy: mean +0.581, worst +0.333, top share 74%; ability-combo assassin (30%); 1 flags
  - Destruction > Judgement > Rage > Potency > Assimilation > Divinity: mean +0.577, worst +0.338, top share 74%; ability-combo assassin (30%); 1 flags
  - Destruction > Judgement > Rage > Divinity > Assimilation > Potency: mean +0.589, worst +0.329, top share 70%; ability-combo assassin (30%); 1 flags
- **Pick:** Destruction > Judgement > Rage > Potency > Divinity > Hostility, because fewer gap flags (0) than 7 of the 7 others
  - mean +0.577, worst +0.334, top share 78%; build efficiency 1.24 (vim curve)
  - plays as: **ability-combo assassin** (30% of its damage from one source)
  - power spikes: 22:00 (#5) +0.17, 25:20 (#6) +0.16; best vs the field at 25:20 (+0.49)
  - gap flags: none
  - the old rule (highest top share) would pick Destruction > Judgement > Rage > Potency > Divinity > Wisdom
  - under the other Haste model ('ratio'): pick the same
  - judge weights: the pick stays under 6 of 12 what-ifs (each judge x0.5, x2, off); it changes under: kill x2 -> Destruction > Judgement > Rage > Potency > Divinity > Wisdom (our pick leaves the tie group); kill off -> Destruction > Judgement > Potency > Rage > Divinity > Dominance; gank x0.5 -> Destruction > Judgement > Rage > Potency > Divinity > Wisdom (our pick leaves the tie group); gank off -> Destruction > Judgement > Rage > Potency > Divinity > Wisdom (our pick leaves the tie group); duel off -> Destruction > Judgement > Rage > Potency > Divinity > Wisdom (our pick leaves the tie group); reach off -> Destruction > Judgement > Rage > Potency > Divinity > Wisdom (our pick leaves the tie group)
- **Conquest: with vs without** (whole grid; 5 finalists with it, 13 without)
  - best with Conquest: Destruction > Judgement > Rage > Conquest > Potency > Divinity: mean +0.451, worst +0.309, top share 15%; spin-to-win assassin; flags ['stacked_stat']
  - best without: Destruction > Judgement > Rage > Potency > Divinity > Hostility: mean +0.577, worst +0.334, top share 78%; ability-combo assassin; flags none
  - mean gap -0.125 (not a tie); the best with Conquest beats the best without in 7% of games (clearly, by more than 0.04: 0%; clearly loses: 85%); where it sits when it wins: slot 4 100%
- **Vim curve check:** under the curve in the pick: none (tested its least efficient item instead: Potency); over the curve, not in the pick: Conquest, Preservation, Dominance
- **Live tab:** Potency > Destruction > Judgement > Conquest > Divinity > Rage
  - mean +0.348, worst +0.166, top share 0%
  - vs pick: different items; mean gap +0.229 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Potency** 100%, **Divinity** 100%, **Hostility** 78%; best other: Wisdom 100%, Assimilation 89%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Potency, Divinity, Assimilation): Potency tops 100%; Divinity tops 89% (13 builds with this core)
    - Potency wins most: no clear pattern (spread over the games)
    - Divinity wins most: our buys late (27/27), enemy even (27/27), enemy ahead (27/27)
  - 5th: not confident (equal: Divinity, Potency, Assimilation): Divinity tops 100%; Potency tops 89% (13 builds with this core)
    - Divinity wins most: no clear pattern (spread over the games)
    - Potency wins most: our buys late (27/27), enemy even (27/27), enemy ahead (27/27)
  - 6th: not confident (equal: Wisdom, Assimilation, Divinity, Hostility, Potency, Supremacy): Wisdom tops 100%; Assimilation tops 89% (13 builds with this core)
    - Wisdom wins most: no clear pattern (spread over the games)
    - Assimilation wins most: our buys late (27/27), enemy even (27/27), enemy ahead (27/27)
- Pick after each buy (on-time game): #1 8:31 lv8 +0.31, #2 12:19 lv9 +0.42, #3 14:59 lv10 +0.44, #4 18:20 lv12 +0.50, #5 22:00 lv14 +0.71, #6 25:20 lv16 +0.98
- Live after each buy: #1 8:31 lv8 +0.03, #2 12:39 lv10 +0.35, #3 15:39 lv11 +0.34, #4 18:40 lv12 +0.36, #5 22:20 lv14 +0.37, #6 25:00 lv16 +0.50
- Stage 1 vs stage 2: 1563120 builds ranked; 191 judged by the full sim; rank correlation +0.34 over all judged, +0.02 inside the top 150; stage-2 winner was stage-1 rank 775 (inside the cut).
- Run time: {'pairs': 21.0, 'stage1': 4.4, 'stage2': 34.3, 'grid': 126.2, 'playstyle': 42.3, 'other_haste_model': 69.8, 'total': 299.0}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Destruction > Judgement > Rage > Potency > Divinity > Wisdom | +0.612 | +0.332 | 100% | 1.21 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 25:20 (#6) +0.14; best vs the field at 25:20 (+0.47) | stacked_stat |
| Destruction > Judgement > Rage > Divinity > Potency > Assimilation | +0.596 | +0.331 | 89% | 1.17 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 25:20 (#6) +0.16; best vs the field at 25:20 (+0.49) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Divinity > Assimilation | +0.593 | +0.334 | 89% | 1.17 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 25:20 (#6) +0.16; best vs the field at 25:20 (+0.49) | stacked_stat |
| Destruction > Judgement > Rage > Divinity > Assimilation > Potency | +0.589 | +0.329 | 70% | 1.17 | ability-combo assassin (30%) | 22:00 (#5) +0.18, 25:20 (#6) +0.15; best vs the field at 25:20 (+0.49) | stacked_stat |
| Destruction > Rage > Judgement > Potency > Divinity > Assimilation | +0.588 | +0.328 | 89% | 1.17 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 25:20 (#6) +0.16; best vs the field at 25:20 (+0.49) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Divinity > Supremacy | +0.581 | +0.333 | 74% | 1.21 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 25:00 (#6) +0.24; best vs the field at 25:00 (+0.57) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Assimilation > Divinity | +0.577 | +0.338 | 74% | 1.17 | ability-combo assassin (30%) | 18:20 (#4) +0.06, 25:20 (#6) +0.33; best vs the field at 25:20 (+0.49) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Divinity > Hostility | +0.577 | +0.334 | 78% | 1.24 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 25:20 (#6) +0.16; best vs the field at 25:20 (+0.49) | - |
| Destruction > Judgement > Rage > Assimilation > Divinity > Potency | +0.568 | +0.331 | 74% | 1.17 | ability-combo assassin (30%) | 22:00 (#5) +0.33, 25:20 (#6) +0.15; best vs the field at 25:20 (+0.49) | stacked_stat |
| Destruction > Judgement > Potency > Rage > Divinity > Dominance | +0.563 | +0.331 | 48% | 1.22 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 26:00 (#6) +0.25; best vs the field at 26:00 (+0.47) | - |
| Destruction > Judgement > Rage > Potency > Divinity > Dominance | +0.562 | +0.330 | 67% | 1.22 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 26:00 (#6) +0.25; best vs the field at 26:00 (+0.47) | - |
| Destruction > Judgement > Rage > Potency > Supremacy > Divinity | +0.558 | +0.335 | 48% | 1.21 | ability-combo assassin (30%) | 18:20 (#4) +0.06, 25:00 (#6) +0.45; best vs the field at 25:00 (+0.57) | stacked_stat |
| Destruction > Rage > Judgement > Potency > Divinity > Dominance | +0.557 | +0.324 | 63% | 1.22 | ability-combo assassin (30%) | 22:00 (#5) +0.17, 26:00 (#6) +0.25; best vs the field at 26:00 (+0.47) | - |
| Destruction > Judgement > Rage > Conquest > Potency > Divinity | +0.451 | +0.309 | 15% | 1.27 | spin-to-win assassin (39%) | 25:00 (#6) +0.13; best vs the field at 25:00 (+0.12) | stacked_stat |
| Destruction > Judgement > Rage > Conquest > Potency > Wisdom | +0.432 | +0.298 | 15% | 1.24 | spin-to-win assassin (41%) | 24:40 (#6) +0.13; best vs the field at 24:40 (+0.12) | stacked_stat |
| Destruction > Judgement > Rage > Conquest > Potency > Dominance | +0.430 | +0.297 | 15% | 1.24 | spin-to-win assassin (39%) | 25:20 (#6) +0.02; best vs the field at 25:20 (+0.00) | stacked_stat |
| Destruction > Conquest > Judgement > Rage > Potency > Wisdom | +0.427 | +0.307 | 15% | 1.24 | spin-to-win assassin (41%) | 17:59 (#4) +0.08, 24:40 (#6) +0.13; best vs the field at 24:40 (+0.12) | stacked_stat |
| Potency > Destruction > Judgement > Conquest > Divinity > Rage (live) | +0.348 | +0.166 | 0% | 1.27 | spin-to-win assassin (39%) | 12:39 (#2) +0.32, 25:00 (#6) +0.13; best vs the field at 25:00 (+0.12) | stacked_stat |

Vim curve, this goal's pool (worth = stats at vim rates + measured passive; / price):

| Item | Price | Stats at vim rates | Passive worth (measured) | Efficiency | Curve |
|---|---|---|---|---|---|
| Destruction | 3000 | 1800 | +2795 | 1.53 | over |
| Conquest | 2700 | 1950 | +1762 | 1.38 | over |
| Rage | 2400 | 1200 | +1836 | 1.26 | over |
| Divinity | 3300 | 2850 | +1230 | 1.24 | over |
| Judgement | 2700 | 2300 | +965 | 1.21 | over |
| Hostility | 3000 | 1920 | +1647 | 1.19 | over |
| Preservation | 2700 | 1650 | +1544 | 1.18 | over |
| Dominance | 3600 | 3000 | +1012 | 1.11 | over |
| Wisdom | 3000 | 1800 | +1341 | 1.05 | on |
| Justice | 3300 | 2500 | +833 | 1.01 | on |
| Supremacy | 2700 | 2700 | +0 | 1.00 | on |
| Pain | 2400 | 2400 | +0 | 1.00 | on |
| Potency | 3000 | 2400 | +598 | 1.00 | on |
| Ruin | 3000 | 1800 | +1172 | 0.99 | on |
| Finesse | 3000 | 1800 | +1036 | 0.94 | on |
| Adamance | 3000 | 1950 | +703 | 0.88 | under |
| Corruption | 2100 | 1800 | +0 | 0.86 | under |
| Assimilation | 3000 | 2350 | +0 | 0.78 | under |
| Pursuit | 2700 | 2100 | +0 | 0.78 | under |

## On-hit sustain (example goal) (Freia)

- Judge: {'duel': 1.0, 'clear_hp': 1.0, 'reach': 0.25}. First back for the vim curve: Hunger, Clarity.
- **These 12 builds are equally good** (mean within 0.04 of the best):
  - Ambition > Creation > Voracity > Betrayal > Finesse > Ruin: mean -0.010, worst -0.260, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Ruin: mean -0.011, worst -0.256, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Resonance: mean -0.013, worst -0.268, top share 100%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Resonance: mean -0.014, worst -0.265, top share 100%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Ruin > Betrayal: mean -0.017, worst -0.250, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Ruin > Finesse: mean -0.017, worst -0.268, top share 99%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Zeal: mean -0.022, worst -0.255, top share 95%; auto-attack glass cannon with sustain (82%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Furor: mean -0.024, worst -0.265, top share 91%; auto-attack glass cannon with sustain (85%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Furor: mean -0.023, worst -0.268, top share 90%; auto-attack glass cannon with sustain (85%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Zeal: mean -0.022, worst -0.259, top share 89%; auto-attack glass cannon with sustain (82%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Resonance > Finesse: mean -0.025, worst -0.274, top share 88%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Fate: mean -0.025, worst -0.268, top share 85%; auto-attack glass cannon with sustain (84%); 1 flags
- **Pick:** Ambition > Creation > Voracity > Betrayal > Finesse > Ruin, because the highest mean (-0.010) of the equally clear ones with the top share (100%)
  - mean -0.010, worst -0.260, top share 100%; build efficiency 0.87 (vim curve)
  - plays as: **on-hit glass cannon with sustain** (84% of its damage from one source)
  - power spikes: 22:02 (#5) +0.03, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20)
  - gap flags: lead mostly from the duel (+0.073 of +0.072) and 84% of its damage is attacks/spin that CC would stop; the duel enemy has no CC
  - under the other Haste model ('ratio'): pick the same
  - judge weights: the pick stays under 4 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x2 -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; duel off -> Ambition > Creation > Voracity > Betrayal > Resonance > Finesse; clear_hp x0.5 -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; clear_hp off -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; reach off -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin
- **Vim curve check:** under the curve in the pick: Voracity, Betrayal, Finesse, Ruin; over the curve, not in the pick: none
- **Live tab:** Voracity > Ambition > Creation > Justice > Zeal > Rebirth (breaks this goal's rules)
  - mean -0.078, worst -0.280, top share 7%
  - vs pick: different items; mean gap +0.068 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Betrayal** 100%, **Finesse** 100%, **Ruin** 100%; best other: Resonance 100%, Zeal 95%
- Slots 4-6 (exact position):
  - 4th: Betrayal or Finesse: the order between them is a tie (each tops 100%)
  - 5th: not confident (equal: Ruin, Finesse, Betrayal, Resonance): Ruin tops 100%; Finesse tops 100% (12 builds with this core)
    - Ruin wins most: no clear pattern (spread over the games)
    - Finesse wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Ruin, Betrayal, Resonance, Finesse, Zeal, Furor, Fate): Ruin tops 100%; Betrayal tops 100% (12 builds with this core)
    - Ruin wins most: no clear pattern (spread over the games)
    - Betrayal wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 8:03 lv7 +0.04, #2 11:49 lv9 -0.04, #3 15:06 lv11 +0.05, #4 18:44 lv12 -0.01, #5 22:02 lv14 +0.00, #6 25:20 lv16 +0.01
- Live after each buy: #1 8:49 lv8 -0.05, #2 12:28 lv9 -0.03, #3 15:06 lv11 +0.05, #4 18:44 lv12 -0.02, #5 21:42 lv14 -0.14, #6 25:20 lv16 -0.16
- Stage 1 vs stage 2: 514080 builds ranked; 190 judged by the full sim; rank correlation +0.76 over all judged, +0.67 inside the top 150; stage-2 winner was stage-1 rank 7 (inside the cut).
- Run time: {'pairs': 12.0, 'stage1': 1.3, 'stage2': 45.6, 'grid': 121.0, 'playstyle': 49.6, 'other_haste_model': 91.0, 'total': 321.0}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Ambition > Creation > Voracity > Betrayal > Finesse > Ruin | -0.010 | -0.260 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 22:02 (#5) +0.03, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Ruin | -0.011 | -0.256 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 18:24 (#4) +0.11, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Resonance | -0.013 | -0.268 | 100% | 0.87 | auto-attack glass cannon with sustain (83%) | 22:02 (#5) +0.03, 25:40 (#6) +0.01; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Resonance | -0.014 | -0.265 | 100% | 0.87 | auto-attack glass cannon with sustain (83%) | 18:24 (#4) +0.11, 22:02 (#5) +0.01; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Ruin > Finesse | -0.017 | -0.268 | 99% | 0.87 | on-hit glass cannon with sustain (84%) | 25:20 (#6) +0.10; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Ruin > Betrayal | -0.017 | -0.250 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 18:24 (#4) +0.11, 25:20 (#6) +0.09; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Zeal | -0.022 | -0.259 | 89% | 0.84 | auto-attack glass cannon with sustain (82%) | 22:02 (#5) +0.03; best vs the field at 18:44 (+0.12) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Zeal | -0.022 | -0.255 | 95% | 0.84 | auto-attack glass cannon with sustain (82%) | 18:24 (#4) +0.11, 22:02 (#5) +0.01; best vs the field at 18:24 (+0.13) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Furor | -0.023 | -0.268 | 90% | 0.80 | auto-attack glass cannon with sustain (85%) | 22:02 (#5) +0.03, 25:20 (#6) +0.00; best vs the field at 25:20 (+0.15) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Furor | -0.024 | -0.265 | 91% | 0.80 | auto-attack glass cannon with sustain (85%) | 18:24 (#4) +0.11, 22:02 (#5) +0.01; best vs the field at 25:20 (+0.15) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Resonance > Finesse | -0.025 | -0.274 | 88% | 0.87 | auto-attack glass cannon with sustain (83%) | 25:40 (#6) +0.07; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Fate | -0.025 | -0.268 | 85% | 0.80 | auto-attack glass cannon with sustain (84%) | 22:02 (#5) +0.03; best vs the field at 25:20 (+0.13) | no_cc_enemy |
| Voracity > Ambition > Creation > Justice > Zeal > Rebirth (live) | -0.078 | -0.280 | 7% | 0.84 | auto-attack glass cannon with sustain (82%) | 12:28 (#2) +0.03, 25:20 (#6) +0.03; best vs the field at 18:44 (+0.11) | - |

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

