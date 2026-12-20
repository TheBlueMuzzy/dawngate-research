# Recommended page vs Haste and Armor pages (Basko, Hunter)

Made by `tools/compare_haste_armor.py`. Every number is the full sim (clear of one side, then walk to a lane; level 3 and 6 lane ganks as a chase with the lane partner hitting back), at the finer time step (0.025 s). Same start (Hunger + 1 potion), order (Q > E > W > Q > Q) and yardstick as `results/basko_hunter.md`.

## The six pages
- **a. max Haste**: Haste 22.4; no passive. Stones: bar4_haste, bar4_haste, bar4_haste, bar4_haste.
- **b. max Armor**: Armor 36.8; no passive. Stones: Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square), Spiritstone of Armor (Square).
- **c. best Haste + Armor mix**: Armor 33.2, Haste 9.6; no passive. Stones: j4_armor_haste, j4_armor_haste, j4_armor_haste, j4_armor_haste.
- **d. Warden + Haste/Armor**: Armor 25.9, Haste 4.8; Warden. Stones: Spiritstone of Armor (Square), j4_armor_haste, j4_armor_haste, Warden.
- **e. recommended**: Armor 9, CDR % 0.4, Lifedrain % 4, Power 3.2; Warden.
- **f. 4x Draining**: Lifedrain % 8, Power 6.4; no passive.

## Head-to-head
Noise floor (change at a time step half as long): score 0.056, clear 2.0 s, Health 117, gank dealt 1.4 / lost 2.5 points. Differences marked ≈ are inside it.

| Page | Score | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | vs recommended: clear / Health / dealt / lost |
|---|---|---|---|---|---|---|
| e. recommended | 0.400 | 211 | 823 | 61 | 21 | — |
| f. 4x Draining | 0.397 ≈ | 205 | 823 | 63 | 25 | -5.5 s / +0.0 ≈ / +1.9 / +4.0 |
| d. Warden + Haste/Armor | 0.333 | 240 | 804 | 60 | 21 | +29.3 s / -19.5 ≈ / -1.9 / +0.5 ≈ |
| c. best Haste + Armor mix | 0.292 | 236 | 754 | 60 | 26 | +25.3 s / -68.7 ≈ / -1.9 / +5.4 |
| b. max Armor | 0.291 | 245 | 762 | 60 | 25 | +34.6 s / -60.7 ≈ / -1.9 / +3.7 |
| a. max Haste | 0.100 | 223 | 270 | 61 | 30 | +12.8 s / -552.7 / -0.5 ≈ / +9.6 |

- Best: **e. recommended** (0.400); last: a. max Haste (0.100).

## Lifedrain against Armor
- 4% Lifedrain (recommended page) gives back **579 Health** over the clear (Health actually gained, not counting overheal). 8% (page f) gives back 1116.
- Damage Basko takes over the clear (after Armor, before shields): recommended 2526; max Armor page (b, Armor 36.8) 1967; so b's Armor saves 559 against the recommended page's Armor 9.
- Net: the recommended page ends with +61 Health against page b, and clears -35 s faster (Lifedrain stones also carry 3 green sockets each, which take Power sparks; Armor stones do not add damage).
- Why Lifedrain pays on a jungler: it heals from damage dealt, and the clear is almost all dealing damage to big Health pools. Armor only cuts creature basic attacks, which are a small part of a fight's numbers.

### Value of one point, on the recommended page (whole clear, levels 1-5, and the level 3 / 6 ganks)
| Stat | Score ×1000 | Clear (s) | Health left | Gank dealt (pts) | Gank lost (pts) |
|---|---|---|---|---|---|
| Power | 7.62 | -1.61 | +3.3 | +0.59 | -0.09 |
| Lifedrain % | 1.69 | +0.19 | +0.0 | +0.00 | -0.36 |
| Armor | 0.47 | +0.13 | +0.0 | +0.00 | -0.12 |
| CDR % | 0.36 | -1.13 | -1.1 | +0.00 | +0.17 |
| Haste | 0.06 | -0.78 | -1.2 | +0.00 | +0.12 |
- What the stones give per stone, so the table compares like with like: Draining = 2% Lifedrain + 3 green sockets (Power sparks 0.4 each) + 1 any socket; an Armor stone or spark = about 1-4 Armor; a Haste spark = 0.4 Haste.

## The blue socket on the Power square
The recommended page's Power square has one blue-only socket, so it takes a blue spark. Every blue spark, and every other stone that fits in that one cell:

| In that cell | Score | Clear (s) | Health left | Gank dealt % | Gank lost % |
|---|---|---|---|---|---|
| Spiritstone of Health (Square) (green) + Green Spark of Power | 0.403 | 212 | 834 | 61 | 20 |
| Spiritstone of Health (Square) (red) + Red Spark of Armor | 0.400 | 213 | 832 | 61 | 20 |
| Power square + Blue Spark of Celerity | 0.400 | 211 | 823 | 61 | 21 |
| Spiritstone of Power (Square) (blue) + Blue Spark of Celerity | 0.400 | 211 | 823 | 61 | 21 |
| Spiritstone of Power (Square) (green) + Green Spark of Power | 0.399 | 212 | 823 | 62 | 21 |
| Spiritstone of Power (Square) (red) + Red Spark of Armor | 0.399 | 212 | 823 | 61 | 21 |
| Power square + Blue Spark of Fortune | 0.398 | 212 | 823 | 61 | 21 |
| Power square + Blue Spark of Haste Growth | 0.398 | 212 | 823 | 61 | 21 |
| Power square + Blue Spark of Haste | 0.398 | 212 | 823 | 61 | 21 |
| Spiritstone of Armor (Square) (green) + Green Spark of Power | 0.398 | 212 | 823 | 61 | 21 |
| Spiritstone of Resistance (Square) (green) + Green Spark of Power | 0.397 | 212 | 823 | 61 | 21 |
| Spiritstone of Armor (Square) (red) + Red Spark of Armor | 0.396 | 213 | 823 | 61 | 21 |
| Spiritstone of Resistance (Square) (red) + Red Spark of Armor | 0.395 | 213 | 823 | 61 | 21 |
| Spiritstone of Haste (Square) (red) + Red Spark of Armor | 0.395 | 212 | 823 | 61 | 21 |
| cell left empty | 0.394 | 213 | 823 | 61 | 21 |
| Spiritstone of Haste (Square) (green) + Green Spark of Power | 0.393 | 210 | 808 | 61 | 21 |
| Spiritstone of Health (Square) (blue) + Blue Spark of Celerity | 0.391 | 211 | 806 | 61 | 21 |
| Spiritstone of Armor (Square) (blue) + Blue Spark of Celerity | 0.387 | 212 | 803 | 61 | 21 |
| Spiritstone of Resistance (Square) (blue) + Blue Spark of Celerity | 0.384 | 211 | 791 | 61 | 21 |
| Spiritstone of Haste (Square) (blue) + Blue Spark of Celerity | 0.346 | 239 | 805 | 61 | 21 |

- The whole spread across every option for that cell is 0.057, against a noise floor of 0.056. That cell barely matters; the solver picked the Power square + Celerity because, by the measured per-point values, Power 0.8 + CDR 0.4% was worth a hair more than the alternatives. It is a tie, not a finding.
- Blue sparks: Celerity 0.4% CDR, Haste 0.4, Fortune 0.1 vim/5 s, Haste Growth 1% Haste. 0.4% CDR shortens a 3 s Q by 0.012 s; 0.4 Haste shortens it by about the same (100 / (100 + 0.6 × 0.4) ≈ 0.24%). Haste Growth multiplies Basko's Haste, which is 0 with no Haste items, so it does nothing. Vim does nothing in a clear.

## Does Haste speed up the clear?
| Extra Haste | Clear + walk (s) | Fighting (s) | Walking (s) | Q / W / E cooldown at level 3 (s) | Attack every (s) | Casts Q / W / E | Score |
|---|---|---|---|---|---|---|---|
| +0 | 211 | 146 | 65 | 2.99 / 13.9 / 10.0 | 1.41 | 58 / 9 / 32 | 0.400 |
| +5 | 208 | 144 | 64 | 2.90 / 13.5 / 9.7 | 1.37 | 57 / 9 / 31 | 0.398 |
| +10 | 202 | 138 | 64 | 2.82 / 13.2 / 9.4 | 1.33 | 58 / 9 / 32 | 0.408 |
| +20 | 194 | 131 | 63 | 2.67 / 12.4 / 8.9 | 1.26 | 57 / 9 / 31 | 0.427 |
| +40 | 180 | 118 | 62 | 2.41 / 11.2 / 8.0 | 1.14 | 54 / 9 / 32 | 0.449 |

- Where the damage comes from (recommended page): basic attacks 51%, abilities 49%, items 0%.
- Haste works in the sim: each point cuts ability cooldowns by about 0.6% and speeds basic attacks by 0.6% (Basko's numbers from the shaper file).
- Why it is weak per point:
  - Revolt (Q) is only strong when empowered, and it is empowered only within 3 s of another ability. W (14 s) and E (10 s) set that rhythm, so a faster Q mostly adds weak Q's.
  - A Haste spark is 0.4 Haste, about 0.24% shorter cooldowns. A Power spark is 0.4 Power, which adds to every hit, basic attacks included, and those are half the damage.
  - About 65 s of the 211 s is walking, which Haste does not touch (0.5 movement per point).
  - The longest fight is buff-fish-s (33 s, level 1, 1950 creature Health): there, damage per hit matters more than how often W and E come back.

