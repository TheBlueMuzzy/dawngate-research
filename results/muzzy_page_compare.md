# Muzzy's pages, scored and improved (Basko, Hunter)

Made by `tools/muzzy_page_compare.py`. Full sim (clear one side + walk to lane, level 3 / 6 lane ganks), same start, order and yardstick as `results/basko_hunter.md`. Every number is the average of three time steps (0.05 / 0.025 / 0.0125 s); **≈** = the difference does not point the same way at all three steps, so treat it as a tie.

## His Hoplite + Ravager page, rebuilt
- Rebuilt cell by cell: it is legal, and the totals match the game: Armor 9.6, CDR % 2, Regen /5 s 2.4, Power 1.6.
- Wedges: the two Regeneration wedges are the wedge_b shape at (3,1)-(3,2) and (2,2)-(2,3); the Armor wedge is wedge_a at (2,3)-(3,3). Each spot fits only that shape.
- Picture: `results/muzzy_page_his.png`.

## Scores
| Page | Score (range) | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | Pulls | Page totals |
|---|---|---|---|---|---|---|---|
| 4x Draining, any sockets Power | 0.397 (0.396-0.399) | 206 | 823 | 63 | 26 | whole camp | Lifedrain % 8, Power 6.4; no passive |
| 4x Draining, any sockets Armor (his) | 0.389 (0.387-0.391) | 209 | 823 | 62 | 25 | whole camp | Armor 4, Lifedrain % 8, Power 4.8; no passive |
| recommended | 0.382 (0.365-0.400) | 211 | 776 | 61 | 22 | whole camp | Armor 9, CDR % 0.4, Lifedrain % 4, Power 3.2; Warden |
| improved b: passives free to move | 0.370 (0.366-0.373) | 222 | 803 | 65 | 27 | one at a time | Armor 7.8, Health 11, Lifedrain % 2, Power 3.6; Hoplite, Ravager |
| improved a: passives where he put them | 0.329 (0.324-0.332) | 221 | 707 | 65 | 28 | one at a time | Armor 6, Regen /5 s 4.2, Power 4.4; Hoplite, Ravager |
| his page (Hoplite + Ravager) | 0.290 (0.270-0.303) | 222 | 638 | 64 | 28 | one at a time | Armor 9.6, CDR % 2, Regen /5 s 2.4, Power 1.6; Hoplite, Ravager |

His page against the others (other minus his; ≈ = tie):

| Page | Score | Clear (s) | Health left | Gank dealt | Gank lost |
|---|---|---|---|---|---|
| improved a: passives where he put them | +0.039 | -2 | +69 | +1.4 | -0.1 ≈ |
| improved b: passives free to move | +0.081 | -1 | +165 | +1.1 | -1.2 |
| recommended | +0.092 | -11 | +138 | -2.5 | -5.8 |
| 4x Draining, any sockets Power | +0.107 | -16 | +185 | -0.6 | -2.0 |
| 4x Draining, any sockets Armor (his) | +0.099 | -13 | +185 | -1.5 | -2.4 |

- How his page clears: one creature at a time. Whole camp would be 196 s with 227 Health left; one at a time 221 s with 654 (step 0.025 s).

## What Hoplite and Ravager really give on his page
Same stones and sparks, passive effect switched off (score / clear s / Health left / gank dealt / gank lost):

| Passives on | Score | Clear (s) | Health left | Gank dealt % | Gank lost % |
|---|---|---|---|---|---|
| both | 0.290 | 222 | 638 | 64 | 28 |
| Hoplite only | 0.216 | 231 | 505 | 63 | 28 |
| Ravager only | 0.225 | 231 | 549 | 61 | 28 |
| neither | 0.171 | 238 | 459 | 60 | 28 |

- **Hoplite** (Power = 10% of total Armor): his total Armor is 29 / 35 / 46 at levels 1 / 3 / 6, so Hoplite gives **+2.9 / +3.5 / +4.6 Power**. Most of that Armor is Basko's own; the page's 9.6 Armor is worth +1.0 Power through Hoplite. Worth on the page: score +0.064.
- **Ravager** (up to +7 / +9.0 / +12.0 Power at levels 1 / 3 / 6, building up over 10 s of fighting): camp fights on his page last 16 s on average (10-30 s), so it is at full strength for most of each fight. In a gank the fight is about 5 s, so it reaches half at most. Worth on the page: score +0.073, clear -8 s.

## Improving it
### Improved a: Hoplite + Ravager stay exactly where he put them; everything else is re-chosen
- Picture: `results/muzzy_page_improved_a.png`.
- Stones: 2× Spiritstone of Power (Square) (red), 3× Spiritstone of Regeneration (green), Spiritstone of the Hoplite (passive), Spiritstone of the Ravager (passive).
- Sparks: 7× Green Power, 6× Red Armor.
- Totals: Armor 6, Regen /5 s 4.2, Power 4.4 (his: Armor 9.6, CDR % 2, Regen /5 s 2.4, Power 1.6).
- Score 0.329 vs his 0.290 (+0.039); clear -2 s; Health left +69; gank dealt +1.4, lost -0.1 ≈ points.

### Improved b: Hoplite + Ravager stay on the page; everything can move
- Picture: `results/muzzy_page_improved_b.png`.
- Stones: Spiritstone of Draining (one version), Spiritstone of Health (Square) (green), (unnamed) Armor (green), Spiritstone of the Hoplite (passive), Spiritstone of the Ravager (passive).
- Sparks: 9× Green Power, 5× Red Armor.
- Totals: Armor 7.8, Health 11, Lifedrain % 2, Power 3.6 (his: Armor 9.6, CDR % 2, Regen /5 s 2.4, Power 1.6).
- Score 0.370 vs his 0.290 (+0.081); clear -1 s; Health left +165; gank dealt +1.1, lost -1.2 points.

- His sparks: 5× Blue Celerity, 4× Green Power, 4× Red Armor. His stones: Spiritstone of the Ravager (passive), Spiritstone of the Hoplite (passive), 2× Spiritstone of Regeneration (red), (unnamed) Armor (red), 2× Spiritstone of Armor (Square) (blue).

### What changed, and why
- **The 5 Celerity sparks go.** 0.4% CDR is worth 0.2 / 1000 each on his page; an Armor spark 3.5, a Power spark 4.0. His blue stones (2 Armor squares) only take blue sparks, which is why they are swapped out, not just re-sparked. On Hoplite and Ravager the any sockets switch from Celerity to Armor.
- **(a) the free space:** his 2 red Regeneration wedges + Armor wedge + 2 blue Armor squares (Regen 2.4 + Armor 5.6 ≈ 39 / 1000, sparks 3 Armor + 2 Celerity) become 3 green Regeneration wedges + 2 red Power squares (Regen 4.2 + Power 1.6 ≈ 50 / 1000, sparks 3 Power + 2 Armor). Regen pays on this page because it keeps healing on the walks between camps, and with no Lifedrain nothing else heals him.
- **(a) cannot add Lifedrain:** with Hoplite and Ravager where he put them, no Draining stone fits in the 26 quarter-cells left (checked every spot and turn).
- **(b) moves the passives to make room for 1 Draining stone.** 2% Lifedrain ≈ 41 / 1000 on its own, the biggest single gain on this page, plus 3 more green sockets for Power.
- **(b) vs recommended:** score -0.011 ≈, clear +11 s, Health left +27 ≈, gank dealt +3.6, lost +4.6. Hoplite + Ravager take about half the board, so there is room for only 1 Draining stone instead of 2-4.

### Why, in numbers: what one point is worth on his page
| Stat | Score ×1000 per point | Clear (s) | Health left | Per spark / stone (score ×1000) |
|---|---|---|---|---|
| Lifedrain % | 20.60 | -4.62 | +28.2 | Draining stone 2%: +41.19 |
| Power | 9.96 | -1.36 | +10.4 | Power spark 0.4: +3.98 |
| Regen /5 s | 8.02 | -0.00 | +18.6 | red Regen wedge 1.2: +9.62 |
| Armor | 3.52 | -0.40 | +4.8 | Armor spark 1: +3.52 |
| Health | 0.59 | -0.00 | +1.0 | Health spark 4.7: +2.77 |
| CDR % | 0.44 | -0.62 | +4.7 | Celerity spark 0.4%: +0.18 |

## His "full lifesteal" page: 4× Draining with Armor in the any sockets
- Against the all-Power version: score -0.008, clear +3 s, Health left +0 ≈, gank dealt -0.9, lost -0.4 (Armor version minus Power version).
- Against the recommended page: score +0.007 ≈, clear -2 s, Health left +47 ≈, gank dealt +0.9, lost +3.4.

Every way to fill the 4 any sockets (Power 0.4 / Armor 1 / Health 4.7 each):

| Any sockets | Score (range) | Clear (s) | Health left | Gank dealt % | Gank lost % |
|---|---|---|---|---|---|
| 1 Health + 3 Power | 0.398 (0.397-0.398) | 206 | 828 | 63 | 26 |
| 3 Health + 1 Power | 0.397 (0.395-0.399) | 208 | 837 | 62 | 25 |
| 4 Health | 0.397 (0.394-0.399) | 209 | 842 | 62 | 25 |
| 4 Power | 0.397 (0.396-0.399) | 206 | 823 | 63 | 26 |
| 2 Health + 2 Power | 0.396 (0.394-0.398) | 208 | 832 | 63 | 26 |
| 1 Armor + 3 Power | 0.396 (0.395-0.396) | 206 | 823 | 63 | 26 |
| 1 Armor + 2 Health + 1 Power | 0.395 (0.393-0.398) | 208 | 832 | 62 | 26 |
| 1 Armor + 3 Health | 0.395 (0.392-0.397) | 209 | 837 | 62 | 25 |
| 1 Armor + 1 Health + 2 Power | 0.394 (0.392-0.396) | 208 | 828 | 63 | 26 |
| 2 Armor + 1 Health + 1 Power | 0.394 (0.391-0.395) | 208 | 828 | 62 | 26 |
| 2 Armor + 2 Health | 0.393 (0.390-0.395) | 209 | 832 | 62 | 25 |
| 2 Armor + 2 Power | 0.392 (0.390-0.394) | 208 | 823 | 63 | 26 |
| 3 Armor + 1 Power | 0.391 (0.389-0.394) | 208 | 823 | 62 | 26 |
| 3 Armor + 1 Health | 0.391 (0.389-0.393) | 209 | 828 | 62 | 25 |
| 4 Armor | 0.389 (0.387-0.391) | 209 | 823 | 62 | 25 |

- Highest average: 1 Health + 3 Power. A tie with it (not lower at every step): 3 Health + 1 Power, 4 Health, 4 Power.

