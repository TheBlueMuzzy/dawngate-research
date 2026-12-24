# Sim 2.0 picks (step b): the pick per goal vs the live tab

> **OLD HASTE (g review 2026-12-23): made on the step b-g Haste formula (flat_pct + 40% cap + attack speed as a product), not the engine's. Kept as it was; re-run on the engine formula before /deliver (results/OLD_HASTE.md). Reproduce byte for byte with env DG_HASTE=old.**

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
- **Haste model:** 'flat_pct' (cooldown cut capped at 40%). Each goal's best finalists are also re-judged on the grid under the other model; the line says if the pick changes.
- **Plays as** = where its damage comes from in the even level-16 duel (one source >= 35%, else the family: ability-combo / item-proc / all-round), plus its body and tempo vs a shaper with the same vim in plain stats: tank = effective Health >= 1.2x, glass <= 0.9x; fast (assassin / skirmisher / juggernaut) = kills >= 1.25x faster; 'with sustain' = heals >= 25% of its Health in that duel. The % after it = share of damage from its single biggest source (clarity).
- **Power spikes** = the buys where its score jumps most against the field (the median of every build stage 2 judged, at that minute); 'best vs the field' = the minute it is furthest ahead.
- **Gap flags:** stacked_stat (one stat >= 50% of its stat vim and >= 2.5x the next); haste_past_cap (>= 15 Haste past the cooldown cap); lead_from_<x> (its lead over the field loses more than 50% when an UNSURE part is read the other way: the Haste model, Armor/MR vim rates x1.5 or /1.5, Rage piercing creatures); no_cc_enemy (lead mostly from the duel and >= 60% of its damage is attacks/spin, which CC would stop; the duel enemy has no CC); no_parasite (deals < 90% of the field's damage per second on a long single-target fight; the Parasite is not in the sim). Lead = centre score minus the field median (finalists + 30 stage-2 builds); leads under 0.02 count as none.

## Armor Bruiser (Petrus)

- Judge: {'duel': 1.0, 'gank': 1.0, 'reach': 0.25}. First back for the vim curve: Might.
- **These 15 builds are equally good** (mean within 0.04 of the best):
  - Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance: mean +0.099, worst -0.104, top share 100%; ability-combo bruiser (33%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Subjugation > Defiance: mean +0.086, worst -0.143, top share 96%; ability-combo bruiser (33%); 0 flags
  - Decay > Ambition > Justice > Faith > Adamance > Defiance: mean +0.088, worst -0.098, top share 88%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Vengeance > Ambition > Equilibrium > Adamance > Defiance: mean +0.081, worst -0.152, top share 88%; ability-combo bruiser (35%); 0 flags
  - Decay > Vengeance > Ambition > Glory > Adamance > Defiance: mean +0.074, worst -0.139, top share 87%; ability-combo bruiser (34%); 0 flags
  - Decay > Vengeance > Ambition > Passion > Adamance > Defiance: mean +0.076, worst -0.144, top share 83%; Reprimand (Q) bruiser (36%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Defiance > Subjugation: mean +0.075, worst -0.154, top share 79%; ability-combo bruiser (33%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Hope > Defiance: mean +0.072, worst -0.140, top share 77%; ability-combo bruiser (35%); 0 flags
  - Decay > Vengeance > Ambition > Faith > Adamance > Defiance: mean +0.075, worst -0.111, top share 73%; ability-combo bruiser (34%); 0 flags
  - Decay > Vengeance > Ambition > Adamance > Equilibrium > Defiance: mean +0.074, worst -0.174, top share 73%; ability-combo bruiser (35%); 0 flags
  - Decay > Glory > Ambition > Subjugation > Adamance > Defiance: mean +0.074, worst -0.128, top share 71%; ability-combo bruiser (34%); 0 flags
  - Decay > Ambition > Glory > Subjugation > Adamance > Defiance: mean +0.071, worst -0.132, top share 62%; ability-combo bruiser (34%); 0 flags
  - Decay > Vengeance > Ambition > Justice > Adamance > Defiance: mean +0.075, worst -0.134, top share 91%; ability-combo bruiser (25%); 0 flags
  - Decay > Glory > Ambition > Adamance > Subjugation > Defiance: mean +0.076, worst -0.124, top share 69%; ability-combo bruiser (34%); 1 flags
  - Decay > Ambition > Glory > Adamance > Subjugation > Defiance: mean +0.073, worst -0.129, top share 67%; ability-combo bruiser (34%); 1 flags
- **Pick:** Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance, because fewer gap flags (0) than 2 of the 14 others; a clearer identity ('ability-combo bruiser', 33% of its damage from one source) than 1 others (at most 25%); the highest top share (100%) of the 12 equally clear ones
  - mean +0.099, worst -0.104, top share 100%; build efficiency 0.84 (vim curve)
  - plays as: **ability-combo bruiser** (33% of its damage from one source)
  - power spikes: 12:00 (#2) +0.18, 21:55 (#5) +0.06; best vs the field at 12:00 (+0.24)
  - gap flags: none
  - under the other Haste model ('ratio'): pick the same
  - judge weights: the pick stays under 8 of 9 what-ifs (each judge x0.5, x2, off); it changes under: gank off -> Decay > Faith > Equilibrium > Justice > Adamance > Defiance
- **Glory: with vs without** (whole grid; 5 finalists with it, 12 without)
  - best with Glory: Decay > Vengeance > Ambition > Glory > Adamance > Defiance: mean +0.074, worst -0.139, top share 87%; ability-combo bruiser; flags none
  - best without: Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance: mean +0.099, worst -0.104, top share 100%; ability-combo bruiser; flags none
  - mean gap -0.025 (a tie); the best with Glory beats the best without in 9% of games (clearly, by more than 0.04: 0%; clearly loses: 1%); where it sits when it wins: slot 2 100%
- **Vim curve check:** under the curve in the pick: Subjugation, Adamance, Defiance; over the curve, not in the pick: none
- **Live tab:** Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance
  - mean +0.099, worst -0.104, top share 100%
  - vs pick: same build; mean gap +0.000 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Subjugation** 100%, **Adamance** 100%, **Defiance** 100%; best other: Justice 97%, Equilibrium 94%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Subjugation, Adamance, Justice, Equilibrium, Glory, Passion, Faith): Subjugation tops 100%; Adamance tops 98% (10 builds with this core)
    - Subjugation wins most: no clear pattern (spread over the games)
    - Adamance wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Adamance, Subjugation, Defiance, Hope, Equilibrium): Adamance tops 100%; Subjugation tops 98% (10 builds with this core)
    - Adamance wins most: no clear pattern (spread over the games)
    - Subjugation wins most: no clear pattern (spread over the games)
  - 6th: Defiance or Subjugation: the order between them is a tie (each tops 100%)
- Pick after each buy (on-time game): #1 7:16 lv7 +0.12, #2 12:00 lv9 +0.30, #3 15:05 lv11 +0.05, #4 18:30 lv12 +0.02, #5 21:55 lv14 +0.09, #6 25:21 lv16 +0.08
- Live after each buy: #1 7:16 lv7 +0.12, #2 12:00 lv9 +0.30, #3 15:05 lv11 +0.05, #4 18:30 lv12 +0.02, #5 21:55 lv14 +0.09, #6 25:21 lv16 +0.08
- Stage 1 vs stage 2: 514800 builds ranked; 1611 judged by the full sim; rank correlation +0.70 over all judged, +0.70 inside the top 1571; stage-2 winner was stage-1 rank 2113 (OUTSIDE the cut); cut widened 2x.
- Run time: {'pairs': 0.0, 'stage1': 2.0, 'stage2': 465.1, 'grid': 342.1, 'playstyle': 191.5, 'other_haste_model': 414.5, 'total': 1443.5}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Decay > Vengeance > Ambition > Subjugation > Adamance > Defiance (live) | +0.099 | -0.104 | 100% | 0.84 | ability-combo bruiser (33%) | 12:00 (#2) +0.18, 21:55 (#5) +0.06; best vs the field at 12:00 (+0.24) | - |
| Decay > Ambition > Justice > Faith > Adamance > Defiance | +0.088 | -0.098 | 88% | 0.85 | Reprimand (Q) bruiser (36%) | 7:16 (#1) +0.06, 21:55 (#5) +0.07; best vs the field at 21:55 (+0.21) | - |
| Decay > Vengeance > Ambition > Adamance > Subjugation > Defiance | +0.086 | -0.143 | 96% | 0.84 | ability-combo bruiser (33%) | 12:00 (#2) +0.18, 21:55 (#5) +0.07; best vs the field at 12:00 (+0.24) | - |
| Decay > Vengeance > Ambition > Equilibrium > Adamance > Defiance | +0.081 | -0.152 | 88% | 0.87 | ability-combo bruiser (35%) | 7:16 (#1) +0.06, 12:00 (#2) +0.18; best vs the field at 12:00 (+0.24) | - |
| Decay > Vengeance > Ambition > Passion > Adamance > Defiance | +0.076 | -0.144 | 83% | 0.87 | Reprimand (Q) bruiser (36%) | 7:16 (#1) +0.06, 12:00 (#2) +0.18; best vs the field at 12:00 (+0.24) | - |
| Decay > Glory > Ambition > Adamance > Subjugation > Defiance | +0.076 | -0.124 | 69% | 0.83 | ability-combo bruiser (34%) | 7:16 (#1) +0.06, 21:35 (#5) +0.07; best vs the field at 21:35 (+0.18) | lead_from_armor_mr_x1.5 |
| Decay > Vengeance > Ambition > Faith > Adamance > Defiance | +0.075 | -0.111 | 73% | 0.85 | ability-combo bruiser (34%) | 12:00 (#2) +0.18, 21:35 (#5) +0.13; best vs the field at 12:00 (+0.24) | - |
| Decay > Vengeance > Ambition > Adamance > Defiance > Subjugation | +0.075 | -0.154 | 79% | 0.84 | ability-combo bruiser (33%) | 12:00 (#2) +0.18, 25:21 (#6) +0.10; best vs the field at 12:00 (+0.24) | - |
| Decay > Vengeance > Ambition > Justice > Adamance > Defiance | +0.075 | -0.134 | 91% | 0.85 | ability-combo bruiser (25%) | 7:16 (#1) +0.06, 12:00 (#2) +0.18; best vs the field at 12:00 (+0.24) | - |
| Decay > Glory > Ambition > Subjugation > Adamance > Defiance | +0.074 | -0.128 | 71% | 0.83 | ability-combo bruiser (34%) | 7:16 (#1) +0.06, 21:35 (#5) +0.04; best vs the field at 18:10 (+0.20) | - |
| Decay > Vengeance > Ambition > Glory > Adamance > Defiance | +0.074 | -0.139 | 87% | 0.85 | ability-combo bruiser (34%) | 7:16 (#1) +0.06, 12:00 (#2) +0.18; best vs the field at 12:00 (+0.24) | - |
| Decay > Vengeance > Ambition > Adamance > Equilibrium > Defiance | +0.074 | -0.174 | 73% | 0.87 | ability-combo bruiser (35%) | 7:16 (#1) +0.06, 12:00 (#2) +0.18; best vs the field at 12:00 (+0.24) | - |
| Decay > Ambition > Glory > Adamance > Subjugation > Defiance | +0.073 | -0.129 | 67% | 0.83 | ability-combo bruiser (34%) | 7:16 (#1) +0.06, 21:35 (#5) +0.07; best vs the field at 21:35 (+0.18) | lead_from_armor_mr_x1.5 |
| Decay > Vengeance > Ambition > Adamance > Hope > Defiance | +0.072 | -0.140 | 77% | 0.81 | ability-combo bruiser (35%) | 7:16 (#1) +0.06, 12:00 (#2) +0.18; best vs the field at 12:00 (+0.24) | - |
| Decay > Ambition > Glory > Subjugation > Adamance > Defiance | +0.071 | -0.132 | 62% | 0.83 | ability-combo bruiser (34%) | 7:16 (#1) +0.06, 21:35 (#5) +0.04; best vs the field at 18:10 (+0.20) | - |
| Decay > Faith > Equilibrium > Justice > Adamance > Defiance | +0.050 | -0.184 | 46% | 0.84 | ability-combo bruiser (33%) | 7:16 (#1) +0.06, 18:30 (#4) +0.03; best vs the field at 18:30 (+0.23) | - |
| Decay > Ambition > Equilibrium > Passion > Adamance > Defiance | +0.044 | -0.260 | 37% | 0.87 | Reprimand (Q) bruiser (36%) | 7:16 (#1) +0.06, 18:10 (#4) +0.03; best vs the field at 18:10 (+0.23) | - |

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
- **These 12 builds are equally good** (mean within 0.04 of the best):
  - Strife > Subjugation > Judgement > Decay > Faith > Rampancy: mean +0.054, worst -0.129, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Justice: mean +0.054, worst -0.135, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Rampancy > Faith: mean +0.052, worst -0.129, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Rebirth: mean +0.052, worst -0.131, top share 100%; ability-combo bruiser (28%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Vengeance: mean +0.051, worst -0.132, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Rampancy > Decay > Faith: mean +0.050, worst -0.122, top share 100%; ability-combo tank (29%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Faith > Stability: mean +0.049, worst -0.137, top share 100%; ability-combo tank (28%); 0 flags
  - Strife > Subjugation > Judgement > Decay > Justice > Faith: mean +0.049, worst -0.135, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Rampancy > Justice > Faith: mean +0.046, worst -0.127, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Faith > Decay: mean +0.046, worst -0.144, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Judgement > Justice > Faith > Rampancy: mean +0.044, worst -0.144, top share 100%; ability-combo bruiser (30%); 0 flags
  - Strife > Subjugation > Decay > Judgement > Faith > Rampancy: mean +0.041, worst -0.159, top share 89%; ability-combo tank (29%); 0 flags
- **Pick:** Strife > Subjugation > Judgement > Decay > Faith > Rampancy, because the highest mean (+0.054) of the equally clear ones with the top share (100%)
  - mean +0.054, worst -0.129, top share 100%; build efficiency 0.86 (vim curve)
  - plays as: **ability-combo tank** (29% of its damage from one source)
  - power spikes: 14:44 (#3) +0.04, 17:49 (#4) +0.04; best vs the field at 20:54 (+0.09)
  - gap flags: none
  - under the other Haste model ('ratio'): pick **changes** to Strife > Subjugation > Judgement > Decay > Faith > Justice (mean +0.054, top share 100%)
  - judge weights: the pick stays under 5 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x0.5 -> Strife > Subjugation > Judgement > Decay > Faith > Justice; duel off -> Strife > Subjugation > Judgement > Justice > Faith > Rampancy; gank x2 -> Strife > Subjugation > Judgement > Decay > Faith > Justice; reach x2 -> Strife > Subjugation > Judgement > Decay > Faith > Justice
- **Vim curve check:** under the curve in the pick: Strife, Subjugation, Faith; over the curve, not in the pick: none
- **Live tab:** Strife > Subjugation > Judgement > Decay > Faith > Rampancy
  - mean +0.054, worst -0.129, top share 100%
  - vs pick: same build; mean gap +0.000 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Decay** 100%, **Faith** 100%, **Rampancy** 100%; best other: Stability 100%, Rebirth 100%
- Slots 4-6 (exact position):
  - 4th: not confident (equal: Rampancy, Justice, Decay): Rampancy tops 100%; Justice tops 100% (11 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Justice wins most: no clear pattern (spread over the games)
  - 5th: not confident (equal: Rampancy, Justice, Faith, Decay): Rampancy tops 100%; Justice tops 100% (11 builds with this core)
    - Rampancy wins most: no clear pattern (spread over the games)
    - Justice wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Stability, Rebirth, Justice, Decay, Vengeance, Faith, Rampancy): Stability tops 100%; Rebirth tops 100% (11 builds with this core)
    - Stability wins most: no clear pattern (spread over the games)
    - Rebirth wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 6:36 lv7 -0.04, #2 11:40 lv9 -0.06, #3 14:44 lv10 +0.05, #4 17:49 lv12 +0.09, #5 20:54 lv13 +0.13, #6 23:38 lv15 +0.14
- Live after each buy: #1 6:36 lv7 -0.04, #2 11:40 lv9 -0.06, #3 14:44 lv10 +0.05, #4 17:49 lv12 +0.09, #5 20:54 lv13 +0.13, #6 23:38 lv15 +0.14
- Stage 1 vs stage 2: 5712 builds ranked; 601 judged by the full sim; rank correlation +0.42 over all judged, +0.40 inside the top 564; stage-2 winner was stage-1 rank 459 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 0.0, 'stage2': 394.1, 'grid': 520.0, 'playstyle': 265.5, 'other_haste_model': 527.7, 'total': 1720.1}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Strife > Subjugation > Judgement > Decay > Faith > Rampancy (live) | +0.054 | -0.129 | 100% | 0.86 | ability-combo tank (29%) | 14:44 (#3) +0.04, 17:49 (#4) +0.04; best vs the field at 20:54 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Justice | +0.054 | -0.135 | 100% | 0.86 | ability-combo bruiser (30%) | 14:44 (#3) +0.04, 17:49 (#4) +0.04; best vs the field at 20:54 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Rampancy > Faith | +0.052 | -0.129 | 100% | 0.86 | ability-combo tank (29%) | 14:44 (#3) +0.04, 17:49 (#4) +0.04; best vs the field at 20:33 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Rebirth | +0.052 | -0.131 | 100% | 0.87 | ability-combo bruiser (28%) | 14:44 (#3) +0.04, 17:49 (#4) +0.04; best vs the field at 20:54 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Vengeance | +0.051 | -0.132 | 100% | 0.86 | ability-combo tank (29%) | 14:44 (#3) +0.04, 17:49 (#4) +0.04; best vs the field at 20:54 (+0.09) | - |
| Strife > Subjugation > Judgement > Rampancy > Decay > Faith | +0.050 | -0.122 | 100% | 0.86 | ability-combo tank (29%) | 14:44 (#3) +0.04, 20:33 (#5) +0.04; best vs the field at 20:33 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Faith > Stability | +0.049 | -0.137 | 100% | 0.82 | ability-combo tank (28%) | 14:44 (#3) +0.04, 17:49 (#4) +0.04; best vs the field at 20:54 (+0.09) | - |
| Strife > Subjugation > Judgement > Decay > Justice > Faith | +0.049 | -0.135 | 100% | 0.86 | ability-combo bruiser (30%) | 14:44 (#3) +0.04, 24:39 (#6) +0.04; best vs the field at 17:49 (+0.08) | - |
| Strife > Subjugation > Judgement > Rampancy > Justice > Faith | +0.046 | -0.127 | 100% | 0.86 | ability-combo bruiser (30%) | 14:44 (#3) +0.04, 24:19 (#6) +0.02; best vs the field at 17:29 (+0.06) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Decay | +0.046 | -0.144 | 100% | 0.86 | ability-combo bruiser (30%) | 14:44 (#3) +0.04, 21:35 (#5) +0.07; best vs the field at 21:35 (+0.07) | - |
| Strife > Subjugation > Judgement > Justice > Faith > Rampancy | +0.044 | -0.144 | 100% | 0.86 | ability-combo bruiser (30%) | 14:44 (#3) +0.04, 21:35 (#5) +0.07; best vs the field at 21:35 (+0.07) | - |
| Strife > Subjugation > Decay > Judgement > Faith > Rampancy | +0.041 | -0.159 | 89% | 0.86 | ability-combo tank (29%) | 17:49 (#4) +0.08, 20:54 (#5) +0.03; best vs the field at 20:54 (+0.09) | - |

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
- **These 11 builds are equally good** (mean within 0.04 of the best):
  - Destruction > Judgement > Rage > Potency > Conquest > Divinity: mean +0.979, worst +0.342, top share 81%; auto-attack assassin (35%); 1 flags
  - Destruction > Judgement > Rage > Conquest > Potency > Divinity: mean +0.968, worst +0.345, top share 70%; auto-attack assassin (35%); 1 flags
  - Destruction > Judgement > Rage > Potency > Conquest > Wisdom: mean +0.963, worst +0.325, top share 70%; on-hit assassin (40%); 1 flags
  - Destruction > Judgement > Rage > Potency > Conquest > Dominance: mean +0.966, worst +0.331, top share 67%; auto-attack assassin (39%); 1 flags
  - Destruction > Judgement > Potency > Rage > Conquest > Wisdom: mean +0.958, worst +0.332, top share 63%; on-hit assassin (40%); 1 flags
  - Destruction > Rage > Judgement > Potency > Conquest > Wisdom: mean +0.952, worst +0.324, top share 63%; on-hit assassin (40%); 1 flags
  - Destruction > Judgement > Rage > Conquest > Potency > Wisdom: mean +0.952, worst +0.328, top share 63%; on-hit assassin (40%); 1 flags
  - Destruction > Conquest > Judgement > Rage > Potency > Wisdom: mean +0.944, worst +0.325, top share 61%; on-hit assassin (40%); 1 flags
  - Destruction > Judgement > Conquest > Rage > Potency > Wisdom: mean +0.946, worst +0.327, top share 59%; on-hit assassin (40%); 1 flags
  - Destruction > Rage > Judgement > Conquest > Potency > Wisdom: mean +0.940, worst +0.327, top share 59%; on-hit assassin (40%); 1 flags
  - Destruction > Judgement > Rage > Conquest > Potency > Dominance: mean +0.954, worst +0.334, top share 56%; auto-attack assassin (39%); 1 flags
- **Pick:** Destruction > Judgement > Rage > Potency > Conquest > Divinity, because the highest top share (81%) of the 11 equally clear ones
  - mean +0.979, worst +0.342, top share 81%; build efficiency 1.27 (vim curve)
  - plays as: **auto-attack assassin** (35% of its damage from one source)
  - power spikes: 18:10 (#4) +0.45, 25:00 (#6) +1.12; best vs the field at 25:00 (+1.97)
  - gap flags: stacks Power: 56% of its stat vim, 2.94x the next stat
  - under the other Haste model ('ratio'): pick the same
  - judge weights: the pick stays under 9 of 12 what-ifs (each judge x0.5, x2, off); it changes under: kill x0.5 -> Destruction > Judgement > Rage > Divinity > Potency > Justice; kill off -> Destruction > Judgement > Rage > Potency > Justice > Divinity; gank off -> Destruction > Judgement > Rage > Conquest > Potency > Divinity
- **Conquest: with vs without** (whole grid; 15 finalists with it, 6 without)
  - best with Conquest: Destruction > Judgement > Rage > Potency > Conquest > Divinity: mean +0.979, worst +0.342, top share 81%; auto-attack assassin; flags ['stacked_stat']
  - best without: Destruction > Judgement > Rage > Potency > Divinity > Justice: mean +0.914, worst +0.324, top share 33%; ability-combo assassin; flags none
  - mean gap +0.065 (not a tie); the best with Conquest beats the best without in 74% of games (clearly, by more than 0.04: 56%; clearly loses: 11%); where it sits when it wins: slot 3 30%, slot 4 40%, slot 5 20%, slot 6 10%
- **Vim curve check:** under the curve in the pick: none (tested its least efficient item instead: Potency); over the curve, not in the pick: Hostility, Preservation, Dominance
- **Live tab:** Destruction > Judgement > Rage > Potency > Conquest > Divinity
  - mean +0.979, worst +0.342, top share 81%
  - vs pick: same build; mean gap +0.000 (a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Potency** 100%, **Conquest** 89%, **Divinity** 100%; best other: Wisdom 93%, Dominance 67%
- Slots 4-6 (exact position):
  - 4th: Potency or Conquest: the order between them is a tie (each tops 100%)
  - 5th: Potency or Conquest: the order between them is a tie (each tops 81%)
  - 6th: not confident (equal: Wisdom, Divinity): Wisdom tops 93%; Divinity tops 81% (14 builds with this core)
    - Wisdom wins most: no clear pattern (spread over the games)
    - Divinity wins most: our buys early (27/27)
- Pick after each buy (on-time game): #1 7:56 lv7 +0.43, #2 12:01 lv9 +0.38, #3 14:45 lv10 +0.33, #4 18:10 lv12 +0.80, #5 21:14 lv14 +1.26, #6 25:00 lv16 +2.38
- Live after each buy: #1 7:56 lv7 +0.43, #2 12:01 lv9 +0.38, #3 14:45 lv10 +0.33, #4 18:10 lv12 +0.80, #5 21:14 lv14 +1.26, #6 25:00 lv16 +2.38
- Stage 1 vs stage 2: 1563120 builds ranked; 2541 judged by the full sim; rank correlation +0.89 over all judged, +0.89 inside the top 2500; stage-2 winner was stage-1 rank 998 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 21.1, 'stage2': 1982.5, 'grid': 867.7, 'playstyle': 180.6, 'other_haste_model': 331.1, 'total': 3445.0}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Destruction > Judgement > Rage > Potency > Conquest > Divinity (live) | +0.979 | +0.342 | 81% | 1.27 | auto-attack assassin (35%) | 18:10 (#4) +0.45, 25:00 (#6) +1.12; best vs the field at 25:00 (+1.97) | stacked_stat |
| Destruction > Judgement > Rage > Conquest > Potency > Divinity | +0.968 | +0.345 | 70% | 1.27 | auto-attack assassin (35%) | 21:14 (#5) +0.57, 25:00 (#6) +1.12; best vs the field at 25:00 (+1.97) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Conquest > Dominance | +0.966 | +0.331 | 67% | 1.24 | auto-attack assassin (39%) | 18:10 (#4) +0.45, 25:21 (#6) +1.09; best vs the field at 25:21 (+1.94) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Conquest > Wisdom | +0.963 | +0.325 | 70% | 1.24 | on-hit assassin (40%) | 18:10 (#4) +0.45, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Judgement > Potency > Rage > Conquest > Wisdom | +0.958 | +0.332 | 63% | 1.24 | on-hit assassin (40%) | 18:10 (#4) +0.54, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Judgement > Rage > Conquest > Potency > Dominance | +0.954 | +0.334 | 56% | 1.24 | auto-attack assassin (39%) | 21:14 (#5) +0.57, 25:21 (#6) +1.09; best vs the field at 25:21 (+1.94) | stacked_stat |
| Destruction > Rage > Judgement > Potency > Conquest > Wisdom | +0.952 | +0.324 | 63% | 1.24 | on-hit assassin (40%) | 18:10 (#4) +0.45, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Judgement > Rage > Conquest > Potency > Wisdom | +0.952 | +0.328 | 63% | 1.24 | on-hit assassin (40%) | 21:14 (#5) +0.57, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Judgement > Conquest > Rage > Potency > Wisdom | +0.946 | +0.327 | 59% | 1.24 | on-hit assassin (40%) | 21:14 (#5) +0.57, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Conquest > Judgement > Rage > Potency > Wisdom | +0.944 | +0.325 | 61% | 1.24 | on-hit assassin (40%) | 21:14 (#5) +0.57, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Rage > Judgement > Conquest > Potency > Wisdom | +0.940 | +0.327 | 59% | 1.24 | on-hit assassin (40%) | 21:14 (#5) +0.57, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Potency > Judgement > Rage > Conquest > Wisdom | +0.937 | +0.283 | 30% | 1.24 | on-hit assassin (40%) | 18:10 (#4) +0.54, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Judgement > Rage > Divinity > Potency > Justice | +0.930 | +0.335 | 19% | 1.20 | ability-combo assassin (32%) | 18:30 (#4) +0.56, 25:41 (#6) +1.10; best vs the field at 25:41 (+1.94) | - |
| Destruction > Judgement > Rage > Conquest > Divinity > Potency | +0.923 | +0.321 | 30% | 1.27 | auto-attack assassin (35%) | 21:35 (#5) +0.60, 25:00 (#6) +1.09; best vs the field at 25:00 (+1.97) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Wisdom > Conquest | +0.921 | +0.295 | 24% | 1.24 | on-hit assassin (40%) | 18:10 (#4) +0.45, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Rage > Judgement > Divinity > Potency > Justice | +0.919 | +0.332 | 15% | 1.20 | ability-combo assassin (32%) | 18:30 (#4) +0.56, 25:41 (#6) +1.10; best vs the field at 25:41 (+1.94) | - |
| Destruction > Judgement > Rage > Potency > Divinity > Justice | +0.914 | +0.324 | 33% | 1.20 | ability-combo assassin (32%) | 18:10 (#4) +0.45, 25:41 (#6) +1.10; best vs the field at 25:41 (+1.94) | - |
| Destruction > Judgement > Rage > Potency > Justice > Divinity | +0.910 | +0.312 | 7% | 1.20 | ability-combo assassin (32%) | 18:10 (#4) +0.45, 25:41 (#6) +1.12; best vs the field at 25:41 (+1.94) | - |
| Destruction > Judgement > Rage > Wisdom > Potency > Conquest | +0.897 | +0.292 | 12% | 1.24 | on-hit assassin (40%) | 21:35 (#5) +0.61, 24:39 (#6) +1.13; best vs the field at 24:39 (+1.97) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Divinity > Wisdom | +0.878 | +0.310 | 33% | 1.21 | ability-combo assassin (27%) | 18:10 (#4) +0.45, 25:21 (#6) +0.41; best vs the field at 25:21 (+1.25) | stacked_stat |
| Destruction > Judgement > Rage > Potency > Divinity > Hostility | +0.853 | +0.311 | 33% | 1.24 | ability-combo assassin (28%) | 18:10 (#4) +0.45, 25:21 (#6) +0.43; best vs the field at 25:21 (+1.26) | - |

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
  - Ambition > Creation > Voracity > Betrayal > Finesse > Ruin: mean -0.005, worst -0.236, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Ruin: mean -0.006, worst -0.232, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Resonance: mean -0.008, worst -0.244, top share 100%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Resonance: mean -0.009, worst -0.241, top share 100%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Ruin > Betrayal: mean -0.012, worst -0.226, top share 100%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Ruin > Finesse: mean -0.012, worst -0.243, top share 99%; on-hit glass cannon with sustain (84%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Zeal: mean -0.017, worst -0.231, top share 95%; auto-attack glass cannon with sustain (82%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Furor: mean -0.018, worst -0.244, top share 92%; auto-attack glass cannon with sustain (85%); 1 flags
  - Ambition > Creation > Voracity > Finesse > Betrayal > Furor: mean -0.019, worst -0.240, top share 90%; auto-attack glass cannon with sustain (85%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Zeal: mean -0.016, worst -0.235, top share 89%; auto-attack glass cannon with sustain (82%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Resonance > Finesse: mean -0.020, worst -0.250, top share 88%; auto-attack glass cannon with sustain (83%); 1 flags
  - Ambition > Creation > Voracity > Betrayal > Finesse > Fate: mean -0.020, worst -0.243, top share 85%; auto-attack glass cannon with sustain (84%); 1 flags
- **Pick:** Ambition > Creation > Voracity > Betrayal > Finesse > Ruin, because the highest mean (-0.005) of the equally clear ones with the top share (100%)
  - mean -0.005, worst -0.236, top share 100%; build efficiency 0.87 (vim curve)
  - plays as: **on-hit glass cannon with sustain** (84% of its damage from one source)
  - power spikes: 15:01 (#3) +0.08, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20)
  - gap flags: lead mostly from the duel (+0.071 of +0.070) and 84% of its damage is attacks/spin that CC would stop; the duel enemy has no CC
  - under the other Haste model ('ratio'): pick the same
  - judge weights: the pick stays under 4 of 9 what-ifs (each judge x0.5, x2, off); it changes under: duel x2 -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; duel off -> Ambition > Creation > Voracity > Betrayal > Resonance > Finesse; clear_hp x0.5 -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; clear_hp off -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin; reach off -> Ambition > Creation > Voracity > Finesse > Betrayal > Ruin
- **Vim curve check:** under the curve in the pick: Voracity, Betrayal, Finesse, Ruin; over the curve, not in the pick: none
- **Live tab:** Voracity > Ambition > Creation > Justice > Zeal > Rebirth (breaks this goal's rules)
  - mean -0.077, worst -0.279, top share 1%
  - vs pick: different items; mean gap +0.072 (not a tie)
- Items 4-6, any order (share of games where the item is in slots 4-6 of a top build): **Betrayal** 100%, **Finesse** 100%, **Ruin** 100%; best other: Resonance 100%, Zeal 95%
- Slots 4-6 (exact position):
  - 4th: Betrayal or Finesse: the order between them is a tie (each tops 100%)
  - 5th: not confident (equal: Ruin, Betrayal, Finesse, Resonance): Ruin tops 100%; Betrayal tops 100% (12 builds with this core)
    - Ruin wins most: no clear pattern (spread over the games)
    - Betrayal wins most: no clear pattern (spread over the games)
  - 6th: not confident (equal: Ruin, Resonance, Betrayal, Finesse, Zeal, Furor, Fate): Ruin tops 100%; Resonance tops 100% (12 builds with this core)
    - Ruin wins most: no clear pattern (spread over the games)
    - Resonance wins most: no clear pattern (spread over the games)
- Pick after each buy (on-time game): #1 7:56 lv7 +0.04, #2 11:42 lv9 -0.04, #3 15:01 lv11 +0.05, #4 18:41 lv12 -0.01, #5 22:00 lv14 +0.00, #6 25:20 lv16 +0.01
- Live after each buy: #1 8:39 lv7 -0.07, #2 12:21 lv9 -0.03, #3 15:01 lv11 +0.05, #4 18:41 lv12 -0.02, #5 21:40 lv14 -0.14, #6 25:20 lv16 -0.16
- Stage 1 vs stage 2: 514080 builds ranked; 191 judged by the full sim; rank correlation +0.75 over all judged, +0.66 inside the top 150; stage-2 winner was stage-1 rank 7 (inside the cut).
- Run time: {'pairs': 0.0, 'stage1': 3.2, 'stage2': 206.7, 'grid': 358.5, 'playstyle': 133.6, 'other_haste_model': 269.7, 'total': 984.6}

| Finalist | Mean | Worst | Top share | Efficiency | Plays as | Spikes | Gap flags |
|---|---|---|---|---|---|---|---|
| Ambition > Creation > Voracity > Betrayal > Finesse > Ruin | -0.005 | -0.236 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 15:01 (#3) +0.08, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Ruin | -0.006 | -0.232 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 15:01 (#3) +0.08, 25:20 (#6) +0.06; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Resonance | -0.008 | -0.244 | 100% | 0.87 | auto-attack glass cannon with sustain (83%) | 15:01 (#3) +0.08, 22:00 (#5) +0.03; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Resonance | -0.009 | -0.241 | 100% | 0.87 | auto-attack glass cannon with sustain (83%) | 15:01 (#3) +0.08, 18:21 (#4) +0.06; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Ruin > Finesse | -0.012 | -0.243 | 99% | 0.87 | on-hit glass cannon with sustain (84%) | 15:01 (#3) +0.08, 25:20 (#6) +0.10; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Ruin > Betrayal | -0.012 | -0.226 | 100% | 0.87 | on-hit glass cannon with sustain (84%) | 15:01 (#3) +0.08, 25:20 (#6) +0.09; best vs the field at 25:20 (+0.20) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Zeal | -0.016 | -0.235 | 89% | 0.84 | auto-attack glass cannon with sustain (82%) | 15:01 (#3) +0.08, 22:00 (#5) +0.03; best vs the field at 18:41 (+0.12) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Zeal | -0.017 | -0.231 | 95% | 0.84 | auto-attack glass cannon with sustain (82%) | 15:01 (#3) +0.08, 18:21 (#4) +0.06; best vs the field at 18:21 (+0.13) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Furor | -0.018 | -0.244 | 92% | 0.80 | auto-attack glass cannon with sustain (85%) | 15:01 (#3) +0.08, 22:00 (#5) +0.03; best vs the field at 25:20 (+0.14) | no_cc_enemy |
| Ambition > Creation > Voracity > Finesse > Betrayal > Furor | -0.019 | -0.240 | 90% | 0.80 | auto-attack glass cannon with sustain (85%) | 15:01 (#3) +0.08, 18:21 (#4) +0.06; best vs the field at 25:20 (+0.14) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Finesse > Fate | -0.020 | -0.243 | 85% | 0.80 | auto-attack glass cannon with sustain (84%) | 15:01 (#3) +0.08, 22:00 (#5) +0.03; best vs the field at 25:20 (+0.12) | no_cc_enemy |
| Ambition > Creation > Voracity > Betrayal > Resonance > Finesse | -0.020 | -0.250 | 88% | 0.87 | auto-attack glass cannon with sustain (83%) | 15:01 (#3) +0.08, 25:40 (#6) +0.07; best vs the field at 25:40 (+0.20) | no_cc_enemy |
| Voracity > Ambition > Creation > Justice > Zeal > Rebirth (live) | -0.077 | -0.279 | 1% | 0.84 | auto-attack glass cannon with sustain (82%) | 12:21 (#2) +0.04, 15:01 (#3) +0.07; best vs the field at 18:41 (+0.11) | - |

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

