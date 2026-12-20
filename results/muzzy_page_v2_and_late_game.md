# Muzzy's page v2, and a late-game check (Basko, Hunter)

Made by `tools/late_game.py`. Every number is the average of three time steps (0.05 / 0.025 / 0.0125 s); **≈** = not the same direction at all three (a tie).

## At a glance
- His v2 page rebuilds legally with exactly the in-game totals (Armor 6.7, Lifedrain % 2, Power 4.4; Hoplite + Ravager). Early it ties with improved b: 0.366 vs 0.370 (-0.004).
- **"Few stats, driven up": not supported.** In the sim stats simply add up: 6 Armor sparks + 6 Power sparks score the same as half of 12 Armor + half of 12 Power (the cross term is about 0). Returns per point stay flat or shrink a little as a stat grows; nothing rewards piling into one stat.
- **"Armor stays good, early Power falls off": supported, for a page's few points.** Per point, page Power is worth a lot at level 3 and almost nothing at 16 (items bring 250 Power, so 0.4 more is noise), while page Armor keeps about the same value. Lifedrain is worth the most at every level.
- **Late, the page that does best is the recommended Warden page.** The Warden shield (7% of max Health, up when he walks into a fight) is a big share of a 2-4 s late fight. Re-ranked on early + late (equal weight), Warden pages take the top 5 places (a tie among them); the first is Armor 10.6, Lifedrain % 4, Power 2.8, i.e. the recommended page with its Power square + CDR spark swapped for an Armor square + Power spark. On early alone the top is Muzzy compare: 4x Draining, any sockets Power. Muzzy's v2 is 11 of 26.

## His page v2
- Read from `images/loadout/muzzy/muzzy_page_hoplite_ravager_v2.png`: Armor wedge (red, 2.4) top left; Armor square (red, 1.3) top right; Hoplite turned, down the middle column; Ravager down the left; Draining L in the bottom right. Red sockets hold Armor sparks (3), every other socket Power (11).
- Totals: Armor 6.7, Lifedrain % 2, Power 4.4 — matches the game.
- Picture: `results/muzzy_page_v2.png`.
- Against improved b (b has a Health square with a Power spark where v2 has an Armor square with an Armor spark; b's Hoplite any-sockets hold Armor, v2's hold Power):

| Page | Score (range) | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | Totals |
|---|---|---|---|---|---|---|
| his v2 | 0.366 (0.361-0.369) | 221 | 790 | 65 | 27 | Armor 6.7, Lifedrain % 2, Power 4.4; hoplite, ravager |
| improved b | 0.370 (0.366-0.373) | 222 | 803 | 65 | 27 | Armor 7.8, Health 11, Lifedrain % 2, Power 3.6; hoplite, ravager |
| recommended | 0.382 (0.365-0.400) | 211 | 776 | 61 | 22 | Armor 9, CDR % 0.4, Lifedrain % 4, Power 3.2; warden |
| 4x Draining (Power) | 0.397 (0.396-0.399) | 206 | 823 | 63 | 26 | Lifedrain % 8, Power 6.4; no passive |

- v2 minus b: score -0.004, clear -1 s, Health left -13, gank dealt +0.4, lost +0.5.
- Additivity check: b minus v2 is Armor +1.1, Power -0.8, Health +11.0. Adding up straight-line per-point values measured on v2 predicts +0.0026; the sim gives +0.0043. Adding up the stats predicts the result within the noise.

## Claim 1: is concentrating a stat worth more than spreading it?
Starting from v2, add Armor in steps of 6 (six Armor sparks) and Power in steps of 2.4 (six Power sparks):

| Added | Early score | Level 16 duel (Health left, share) |
|---|---|---|
| nothing | 0.3660 | 0.0452 |
| +6 Armor | 0.3786 | 0.0614 |
| +12 Armor | 0.3875 | 0.0765 |
| +18 Armor | 0.3975 | 0.0908 |
| +2.4 Power | 0.3854 | 0.0457 |
| +4.8 Power | 0.4056 | 0.0462 |
| +7.2 Power | 0.4155 | 0.0467 |
| +6 Armor +2.4 Power | 0.3977 | 0.0619 |

- Each extra 6 Armor (early): +0.0125, +0.0089, +0.0100. Each extra 2.4 Power: +0.0194, +0.0202, +0.0099. Flat or shrinking, never growing.
- Mixed vs pure, same 12 sparks: 12 Armor 0.3875, 6 + 6 0.3977, 12 Power 0.4056. The mix lands halfway: Power is simply worth more per spark early; no bonus for focus.
- Cross term (does Armor make Power worth more, or the other way?): early -0.0002, level 16 -0.0000. About zero, so the stats add up.
- The candidate mechanics, checked in the sim's rules:
  - **Hoplite**: Power = 10% of total Armor, a straight line. Every Armor point gives 0.1 Power no matter how much Armor he has. His total Armor is 32 / 60 / 77 at levels 3 / 11 / 16, so Hoplite gives +3.2 / +6.0 / +7.7 Power; the page's 6.7 Armor is +0.67 of that.
  - **% stones and sparks** multiply the whole stat (base + items + page), so they reward a big stat. None of these pages carry one; the best (Armor Growth spark, +0.7%) is about +0.5 Armor at level 16.
  - **Armor's curve**: damage taken × 100 / (100 + Armor). Each point cuts a smaller share of damage than the one before, but adds the same effective Health (1% of max Health per point). Not a reward for piling.
  - **Underdog** (+35% of one stat for 5 s) picks the stat with the most vim invested. In the sim only items count as vim (knob `underdog_mode`); Basko's items are Power-heavy, so it picks Power whatever the page. Even counting page stats as vim, 6.7 Armor ≈ 140 vim against Destruction's 60 Power ≈ 2280 vim.
  - **Real cross terms** (Lifedrain heals a share of damage; Health × Armor = effective Health) reward *mixing* damage with Lifedrain, or Health with Armor, if anything.

## Claim 2: the late game
**The check.** Basko duels one enemy shaper of his level, face to face, until it dies:
- Level 3 with his start (Hunger), level 11 with the core build (Destruction + Decay), level 16 with the full build (Destruction, Divinity, Justice, Resonance, Dominance, Judgement).
- The enemy is the roster average at that level, with the same vim in items as Basko, spent like the average legendary item (per 1000 vim: Health 53, Power 7.3, Armor 4.0, MR 2.4). It hits back with basic attacks (attack + Power) and the same again as magic damage (its abilities).
- **Even fight**: with those numbers Basko wins too easily, so the enemy's damage is scaled until Basko with an empty page ends the duel at exactly 0 Health. The page decides who wins an even fight. **Tank enemy**: the same with twice the Health, so the fight lasts about twice as long.
- Enemy by level (even fight): level 3: Health 672, Armor 25, MR 35, hits for 77 every 1.41 s (+ the same as magic); level 11: Health 1541, Armor 71, MR 52, hits for 426 every 1.20 s (+ the same as magic); level 16: Health 2621, Armor 141, MR 87, hits for 916 every 1.10 s (+ the same as magic).
- Score = Basko's Health left when the enemy dies, as a share of his max (empty page ≈ 0).

**Even fight** — Health left (share of max) and how long the fight lasted:

| Page | Level 3 | Level 11 | Level 16 |
|---|---|---|---|
| his v2 | +0.223 (8.0 s) | +0.102 (3.2 s) | +0.045 (2.1 s) |
| improved b | +0.239 (8.0 s) | +0.112 (3.2 s) | +0.053 (2.1 s) |
| recommended | +0.155 (9.5 s) | +0.142 (3.6 s) | +0.145 (2.1 s) |
| 4x Draining (Power) | +0.125 (9.3 s) | +0.128 (3.2 s) | +0.102 (2.1 s) |
| empty page | -0.000 (9.5 s) | +0.003 (3.6 s) | +0.006 (2.1 s) |

**Tank enemy (about twice as long)** — Health left (share of max) and how long the fight lasted:

| Page | Level 3 | Level 11 | Level 16 |
|---|---|---|---|
| his v2 | +0.286 (15.9 s) | +0.180 (8.0 s) | +0.074 (3.0 s) |
| improved b | +0.256 (17.0 s) | +0.181 (8.1 s) | +0.082 (3.0 s) |
| recommended | +0.190 (19.5 s) | +0.154 (9.1 s) | +0.132 (3.6 s) |
| 4x Draining (Power) | +0.247 (18.5 s) | +0.134 (8.9 s) | +0.139 (3.6 s) |
| empty page | +0.000 (20.4 s) | -0.001 (8.9 s) | -0.063 (3.6 s) |

- Ties: the duel numbers move by about 0.01-0.03 between time steps (more at level 3 and for the tank enemy), so gaps under ~0.03 are not reliable.
- Why the order flips from early to late:
  - Level 3: the Hoplite + Ravager pages win the duel. An 8-16 s fight lets Ravager build up, and page Power is a big share of his Power.
  - Levels 11-16 even fight (2-4 s): the recommended page wins. The Warden shield (7% of max Health) is already up when he walks in, and the fight is too short for Ravager (10 s to build up).
  - Tank enemy at 11: Ravager has time again and the Hoplite + Ravager pages catch up or lead; at 16 the fight is still only 3-4 s and Warden / Lifedrain lead.

### Per point, level by level (duel, Health left ×1000 per point)
| Page / enemy | Level | Armor | Power | Lifedrain % | Armor spark (1) | Power spark (0.4) |
|---|---|---|---|---|---|---|
| his v2 | 3 | 3.34 | 13.45 | 9.00 | 3.34 | 5.38 |
| his v2 | 11 | 2.67 | 0.41 | 8.66 | 2.67 | 0.17 |
| his v2 | 16 | 2.39 | 1.83 | 13.13 | 2.39 | 0.73 |
| recommended | 3 | 3.54 | 16.03 | 9.59 | 3.54 | 6.41 |
| recommended | 11 | 2.34 | 3.49 | 9.88 | 2.34 | 1.40 |
| recommended | 16 | 2.31 | 0.27 | 12.79 | 2.31 | 0.11 |
| his v2 (tank enemy) | 3 | 3.62 | 7.25 | 9.91 | 3.62 | 2.90 |
| his v2 (tank enemy) | 11 | 2.79 | 1.43 | 12.45 | 2.79 | 0.57 |
| his v2 (tank enemy) | 16 | 3.03 | 1.16 | 22.37 | 3.03 | 0.47 |

- His page, even fight: an Armor spark is worth 3.3 at level 3 and 2.4 at 16; a Power spark 5.4 → 0.7. So late, flat Armor beats flat Power per spark for Basko. He is right about the direction.
- Why Power falls off: his items bring about 94 Power at level 11 and 250 at 16, so a page's 4 Power is 1-4% more damage. Late fights end on the same ability hit with or without it.
- Why Armor holds: each point still cuts about 0.5-0.6% of the damage he takes, and the enemy hits much harder late. Hoplite's conversion (0.1 Power per Armor) adds almost nothing late, because Power itself is worth so little there.
- Lifedrain is the best per point at every level, and grows late. It heals from his big late damage.
- But a page holds few points: 6.7 Armor is about +0.016 Health share at level 16, under the Warden shield's 0.07.

## Claim 3: early + late re-rank
New knob `early_late_weights` = {'early': 1.0, 'late': 1.0} (equal by default). Late = duel Health left above the empty page, averaged over levels 11 and 16 and the even and tank enemies. The main pipeline still optimises the early score; this re-ranks every page we have built so far.

| Rank | Page | Early (range) | Late | Early + late | Totals |
|---|---|---|---|---|---|
| 1 | main top 4 | 0.397 (0.394-0.398) | +0.163 | 0.280 | Armor 10.6, Lifedrain % 4, Power 2.8; warden |
| 2 | main top 7 | 0.394 (0.388-0.398) | +0.165 | 0.279 | Armor 11.3, Lifedrain % 4, Power 2.4; warden |
| 3 | main top 2 | 0.397 (0.392-0.399) | +0.159 | 0.278 | Armor 9, Lifedrain % 4, Power 3.5; warden |
| 4 | main top 3 | 0.392 (0.377-0.399) | +0.161 | 0.277 | Armor 10, Lifedrain % 4, Power 3.2; warden |
| 5 | Muzzy compare: recommended | 0.382 (0.365-0.400) | +0.157 | 0.269 | Armor 9, CDR % 0.4, Lifedrain % 4, Power 3.2; warden |
| 6 | Muzzy compare: 4x Draining, any sockets Power | 0.397 (0.396-0.399) | +0.139 | 0.268 | Lifedrain % 8, Power 6.4; no passive |
| 7 | Muzzy compare: 4x Draining, any sockets Armor (his) | 0.389 (0.387-0.391) | +0.144 | 0.267 | Armor 4, Lifedrain % 8, Power 4.8; no passive |
| 8 | best with passives: brawler | 0.364 (0.364-0.365) | +0.129 | 0.247 | Health 37.7, Lifedrain % 4, Power 6; brawler |
| 9 | Muzzy compare: improved b: passives free to move | 0.370 (0.366-0.373) | +0.121 | 0.245 | Armor 7.8, Health 11, Lifedrain % 2, Power 3.6; hoplite, ravager |
| 10 | best with passives: berserker | 0.354 (0.353-0.356) | +0.129 | 0.242 | Health 18.8, Lifedrain % 4, Power 6.4; berserker |
| 11 | his v2 | 0.366 (0.361-0.369) | +0.114 | 0.240 | Armor 6.7, Lifedrain % 2, Power 4.4; hoplite, ravager |
| 12 | main top 8 | 0.381 (0.381-0.382) | +0.096 | 0.239 | CDR % 0.4, Health 19.3, Lifedrain % 4, Power 7.1; ravager |
| 13 | best with passives: rogue | 0.362 (0.360-0.364) | +0.096 | 0.229 | Health 22, Lifedrain % 4, Power 6.4; rogue |
| 14 | best with passives: outrider | 0.365 (0.362-0.369) | +0.092 | 0.229 | Health 32.8, Lifedrain % 4, Power 7.6; outrider |

- On early alone the top is Muzzy compare: 4x Draining, any sockets Power (0.397). Early + late puts **main top 4** first (0.280), then main top 7 (0.279).
- main top 4 is the recommended page with ONE cell changed: the 1-cell Power square + CDR spark becomes an Armor square (green) + Power spark. The same swap already topped the CDR-cell table in `results/compare_haste_armor.md`.
- The Warden-only pages are all within 0.011 of each other on early + late: a tie among them. What separates them from 4× Draining is the late part (Warden pages +0.157 to +0.165, 4× Draining +0.14).
- Muzzy compare: improved b: passives free to move: rank 9 of 26 (early 0.370, late +0.121).
- his v2: rank 11 of 26 (early 0.366, late +0.114).
- Limits: the late check is one duel model with assumed enemy items, and a page that would be best for early + late may not be in this list (the solver has only searched for the early score). The equal weight is a choice: early and late are in different units.

## Best page for early + late
The page solver run with early + late as its goal ({'early': 1.0, 'late': 1.0}): every page it scored got the early sim plus the four late duels (levels 11 and 16, even and tank enemy), so the per-point values in its loop include late play. 181 pages checked; its best 10, plus main top 4, the recommended page and 4× Draining, re-scored at three time steps:

| Rank | Page | Early | Late | Early + late (range) | Clear (s) | Health left | Gank dealt / lost % | Totals |
|---|---|---|---|---|---|---|---|---|
| 1 | solver early+late #5 | 0.395 | +0.166 | 0.280 (0.274-0.284) | 214 | 819 | 61 / 21 | Armor 10, Health 9.2, Lifedrain % 4, Power 2.4; warden |
| 2 | main top 4 | 0.397 | +0.163 | 0.280 (0.278-0.281) | 213 | 818 | 61 / 22 | Armor 10.6, Lifedrain % 4, Power 2.8; warden |
| 3 | solver early+late #4 | 0.394 | +0.165 | 0.279 (0.276-0.281) | 214 | 817 | 61 / 22 | Armor 11.3, Lifedrain % 4, Power 2.4; warden |
| 4 | solver early+late #6 | 0.390 | +0.166 | 0.278 (0.272-0.282) | 214 | 809 | 61 / 22 | Armor 10, Lifedrain % 4, MR 1.3, Power 2.4; warden |
| 5 | solver early+late #3 | 0.397 | +0.159 | 0.278 (0.275-0.279) | 211 | 808 | 61 / 22 | Armor 9, Lifedrain % 4, Power 3.5; warden |
| 6 | solver early+late #1 | 0.392 | +0.164 | 0.278 (0.267-0.283) | 212 | 800 | 61 / 22 | Armor 9, Health 11, Lifedrain % 4, Power 2.8; warden |
| 7 | solver early+late #2 | 0.392 | +0.161 | 0.277 (0.269-0.280) | 212 | 799 | 61 / 22 | Armor 10, Lifedrain % 4, Power 3.2; warden |
| 8 | recommended | 0.382 | +0.157 | 0.269 (0.262-0.277) | 211 | 776 | 61 / 22 | Armor 9, CDR % 0.4, Lifedrain % 4, Power 3.2; warden |
| 9 | 4x Draining (Power) | 0.397 | +0.139 | 0.268 (0.268-0.269) | 206 | 823 | 63 / 26 | Lifedrain % 8, Power 6.4; no passive |
| 10 | solver early+late #7 | 0.389 | +0.144 | 0.267 (0.265-0.268) | 209 | 823 | 62 / 25 | Armor 4, Lifedrain % 8, Power 4.8; no passive |
| 11 | solver early+late #8 | 0.374 | +0.156 | 0.265 (0.256-0.274) | 211 | 761 | 61 / 22 | Armor 9, Haste 0.8, Lifedrain % 4, Power 2.8; warden |
| 12 | solver early+late #9 | 0.377 | +0.120 | 0.248 (0.241-0.254) | 224 | 840 | 64 / 26 | Armor 3, Health 23.4, Lifedrain % 4, Mastery 0.8, Power 4.8; ravager |
| 13 | solver early+late #10 | 0.374 | +0.122 | 0.248 (0.239-0.255) | 222 | 822 | 64 / 27 | Armor 6, Lifedrain % 4, Penetration 1.2, Power 5.2; ravager |

- **Winner: solver early+late #5** — Armor 10, Health 9.2, Lifedrain % 4, Power 2.4; warden. Picture: `results/basko_page_early_late.png`.
- Against main top 4 (0.280): +0.001 ≈ (a tie: not the same way at all three steps).
- Tied with the winner (not lower at every step): main top 4, solver early+late #4, solver early+late #3, solver early+late #1, solver early+late #2.
- The winner and main top 4 are the same page except: Spiritstone of Health (Square) (red) at (3, 0) with Red Spark of Armor in place of Spiritstone of Armor (Square) (green) with Green Spark of Power. Both are the recommended layout with only the 1-cell spot changed; either is fine.

**Winner: every stone, turn, spot and spark** (turns are quarter turns clockwise; spot = the top-left corner of the stone's box, column then row, 0-3 from the top left):

| # | Stone | Version | Stats | Turn | Spot (col, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 1 | (0, 1) | green: Green Power, green: Green Power, any: Red Armor, green: Green Power |
| 2 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 1 | (2, 1) | green: Green Power, green: Green Power, any: Red Armor, green: Green Power |
| 3 | Spiritstone of Health (Square) | red | Health 9.2 | 0 | (3, 0) | red: Red Armor |
| 4 | Spiritstone of the Warden | passive | passive | 3 | (0, 0) | red: Red Armor, red: Red Armor, any: Red Armor, red: Red Armor, red: Red Armor, red: Red Armor, any: Red Armor |

**Main top 4: every stone, turn, spot and spark** (turns are quarter turns clockwise; spot = the top-left corner of the stone's box, column then row, 0-3 from the top left):

| # | Stone | Version | Stats | Turn | Spot (col, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Armor (Square) | green | Armor 1.6 | 0 | (3, 0) | green: Green Power |
| 2 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 1 | (0, 1) | green: Green Power, green: Green Power, any: Red Armor, green: Green Power |
| 3 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 1 | (2, 1) | green: Green Power, green: Green Power, any: Red Armor, green: Green Power |
| 4 | Spiritstone of the Warden | passive | passive | 3 | (0, 0) | red: Red Armor, red: Red Armor, any: Red Armor, red: Red Armor, red: Red Armor, red: Red Armor, any: Red Armor |

- Picture of main top 4: `results/basko_page_main_top4.png` (the recommended page with its 1-cell Power square + CDR spark swapped for an Armor square + Power spark, rebuilt from the recommended layout).

