# Recommended page vs Haste and Armor pages (Basko, Hunter)

Made by `tools/compare_haste_armor.py`. Full sim: clear of one side, walk to a lane, and the level 3 / 6 lane ganks (a chase, with the lane partner hitting back). Same start (Hunger + 1 potion), order (Q > E > W > Q > Q) and yardstick as `results/basko_hunter.md`.

**Noise.** The same page gives slightly different numbers at a different time step (Health left at the end can swing by about 100). So every number below is the average of three step sizes (0.05, 0.025 and 0.0125 s). A difference marked **≈** does NOT point the same way at all three; treat it as a tie.

## At a glance
- Every Haste / Armor page loses to the recommended page at every time step. The best of them (d. Warden + Haste/Armor) is 0.017 behind and 24 s slower.
- The reason is not the stats themselves: without Lifedrain, Basko cannot survive pulling a whole camp, so he has to pull one creature at a time, which costs about 25 s.
- 4% Lifedrain returns 589 Health per clear, about what 37 Armor (max Armor page) saves (609), and the Draining stones also carry Power sparks.
- Recommended vs 4× Draining (Lifedrain 8, no passive): a real difference on score (0.358 vs 0.383). 4× Draining clears 11 s faster and deals 1.9 points more in a gank, but loses 4.4 points more of his own Health.
- The 0.4% CDR spark is worth next to nothing (≈ 0.5 / 1000 score). Every option for that one cell is inside the noise; swap freely.
- Haste does speed up the clear (-0.76 s per point), but Power does more per point (-1.63 s), and the sparks are the same size.

## The six pages
- **a. max Haste**: Haste 22.4; no passive. Stones: 4× Haste bar (4 cells).
- **b. max Armor**: Armor 36.8; no passive. Stones: 16× Spiritstone of Armor (Square).
- **c. best Haste + Armor mix**: Armor 29.2, Haste 11.2; no passive. Stones: 4× Armor + Haste J (4 cells).
- **d. Warden + Haste/Armor**: Armor 22.6, CDR % 0.8, Haste 5.6; Warden. Stones: 2× Armor + Haste J (4 cells), Spiritstone of Haste (Square), Spiritstone of the Warden.
- **e. recommended**: Armor 9, CDR % 0.4, Lifedrain % 4, Power 3.2; Warden.
- **f. 4x Draining**: Lifedrain % 8, Power 6.4; no passive.
- The recommended page's Armor 9 is not a choice of Armor: the Warden stone's 7 sockets are red or any, and a red socket can only take a red spark (Armor 1 was the best red).

## Head-to-head
| Page | Score (range over steps) | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | How it clears |
|---|---|---|---|---|---|---|
| f. 4x Draining | 0.383 (0.374-0.397) | 226 | 782 | 63 | 43 | pulls the whole camp |
| e. recommended | 0.358 (0.348-0.366) | 237 | 724 | 61 | 38 | pulls the whole camp |
| d. Warden + Haste/Armor | 0.341 (0.333-0.349) | 261 | 774 | 60 | 38 | one creature at a time |
| c. best Haste + Armor mix | 0.304 (0.300-0.311) | 255 | 714 | 60 | 42 | one creature at a time |
| b. max Armor | 0.263 (0.246-0.286) | 269 | 651 | 59 | 40 | one creature at a time |
| a. max Haste | 0.125 (0.117-0.128) | 243 | 302 | 60 | 48 | one creature at a time |

Against the recommended page (≈ = not the same way at every step):

| Page | Score | Clear (s) | Health left | Gank dealt | Gank lost |
|---|---|---|---|---|---|
| a. max Haste | -0.234 | +6 | -422 | -0.8 | +9.3 |
| b. max Armor | -0.095 | +31 | -73 | -1.9 | +2.0 |
| c. best Haste + Armor mix | -0.054 | +18 | -10 | -0.9 | +3.7 |
| d. Warden + Haste/Armor | -0.017 | +24 | +50 | -1.6 | -0.6 ≈ |
| f. 4x Draining | +0.025 | -11 | +58 | +1.9 | +4.4 |

Why the Haste / Armor pages lose: without Lifedrain, Basko cannot afford to pull a whole camp, so he pulls one creature at a time, which is slower. What each page would get if it pulled the whole camp anyway (step 0.025 s):

| Page | Whole camp: clear (s) / Health left | One at a time: clear (s) / Health left |
|---|---|---|
| a. max Haste | 221 / 61 | 242 / 285 |
| b. max Armor | 242 / 469 | 268 / 636 |
| c. best Haste + Armor mix | 232 / 452 | 255 / 713 |
| d. Warden + Haste/Armor | 237 / 525 | 260 / 782 |
| e. recommended | 238 / 728 | 263 / 795 |
| f. 4x Draining | 225 / 813 | 254 / 822 |
- Health below 0 means he would have died (the scoring run never lets him die, so it shows how far short he was).

## Lifedrain against Armor
- 4% Lifedrain (recommended page) gives back **589 Health** over the clear (Health actually gained, overheal not counted). 8% (page f) gives back 1089.
- Damage taken over the clear (after Armor, before shields): recommended 2856 (Armor 9); max Armor page 2247 (Armor 36.8). So b's extra Armor saves about **609 Health**; 4% Lifedrain gives back about the same.
- But Lifedrain stones also carry 3 green sockets each (Power sparks), so the recommended page also kills faster: 237 s against 269 s.
- Fighting creatures is mostly dealing damage to big Health pools, so Lifedrain has a lot to feed on. Armor only cuts the creatures' hits.

### What one point is worth, on the recommended page
Change per point added, averaged over the three time steps (straight-line fit over +0 to +3 steps).

| Stat | Score ×1000 | Clear (s) | Health left | Gank dealt (pts) | Gank lost (pts) | Per spark / stone |
|---|---|---|---|---|---|---|
| Lifedrain % | 8.55 | +0.00 | +16.3 | +0.00 | -0.34 | Draining stone 2%: score ×1000 +17.10 |
| Power | 7.69 | -1.63 | +4.2 | +0.59 | -0.08 | Power spark 0.4: score ×1000 +3.08 |
| Haste | 2.00 | -0.76 | +1.7 | +0.04 | +0.01 | Haste spark 0.4: score ×1000 +0.80 |
| Armor | 1.72 | +0.00 | +2.3 | -0.00 | -0.14 | Armor spark 1: score ×1000 +1.72 |
| CDR % | 1.24 | -1.09 | +2.7 | -0.20 | +0.04 | CDR spark 0.4%: score ×1000 +0.50 |

## The blue socket on the Power square
The recommended page's Power square has one blue-only socket, so it must take a blue spark. Every blue spark, and every other stone that fits that one cell (with its best spark):

| In that cell | Score (range) | Clear (s) | Health left | Gank dealt % | Gank lost % |
|---|---|---|---|---|---|
| Spiritstone of Health (Square) + Green Spark of Power (Health 11, Power 0.4) | 0.367 (0.360-0.371) | 238 | 740 | 61 | 37 |
| Spiritstone of Health (Square) + Red Spark of Armor (Armor 1, Health 9.2) | 0.366 (0.359-0.370) | 238 | 741 | 61 | 37 |
| Spiritstone of Armor (Square) + Green Spark of Power (Armor 1.6, Power 0.4) | 0.363 (0.356-0.367) | 238 | 733 | 61 | 38 |
| Spiritstone of Armor (Square) + Red Spark of Armor (Armor 2.3) | 0.362 (0.356-0.366) | 238 | 735 | 61 | 38 |
| Spiritstone of Health (Square) + Blue Spark of Celerity (CDR % 0.4, Health 11) | 0.362 (0.352-0.370) | 238 | 735 | 61 | 38 |
| Power square + Blue Spark of Fortune | 0.361 (0.355-0.366) | 238 | 729 | 61 | 38 |
| Power square + Blue Spark of Haste Growth | 0.361 (0.355-0.366) | 238 | 729 | 61 | 38 |
| Spiritstone of Resistance (Square) + Red Spark of Armor (Armor 1, MR 1.3) | 0.361 (0.354-0.365) | 238 | 731 | 61 | 38 |
| Spiritstone of Resistance (Square) + Green Spark of Power (MR 1.6, Power 0.4) | 0.361 (0.354-0.365) | 238 | 729 | 61 | 38 |
| Power square + Blue Spark of Celerity | 0.358 (0.348-0.366) | 237 | 724 | 61 | 38 |
| Spiritstone of Armor (Square) + Blue Spark of Celerity (Armor 1.6, CDR % 0.4) | 0.358 (0.348-0.365) | 238 | 728 | 61 | 38 |
| Power square + Blue Spark of Haste | 0.358 (0.349-0.364) | 237 | 722 | 61 | 38 |
| cell left empty | 0.357 (0.351-0.361) | 238 | 728 | 61 | 38 |
| Spiritstone of Haste (Square) + Red Spark of Armor (Armor 1, Haste 0.8) | 0.357 (0.348-0.365) | 237 | 724 | 61 | 38 |
| Spiritstone of Haste (Square) + Green Spark of Power (Haste 0.8, Power 0.4) | 0.356 (0.347-0.364) | 237 | 722 | 61 | 38 |
| Spiritstone of Resistance (Square) + Blue Spark of Celerity (CDR % 0.4, MR 1.6) | 0.356 (0.346-0.363) | 238 | 723 | 61 | 38 |
| Spiritstone of Haste (Square) + Blue Spark of Celerity (CDR % 0.4, Haste 0.7) | 0.354 (0.346-0.361) | 237 | 720 | 61 | 38 |

- Highest average: Spiritstone of Health (Square) + Green Spark of Power (Health 11, Power 0.4), 0.367. 0 of the other 16 options are a tie with it (not lower at every step size).
- His current Power square + Celerity (0.358) is below the top at every step; against Power square + Haste spark (0.358) it is a tie; against leaving the cell empty (0.357) it is a tie.
- So that cell barely matters: whatever goes there is worth less than the sim's noise. The solver picked Power + Celerity on its per-point values at one time step; it is not a finding.
- Why not a Haste square there: a Haste square gives 0.8 Haste, and any of its sparks is a small extra. On the per-point values below, 0.8 Haste ≈ 1.5 / 1000 score, Power 0.8 ≈ 5.5 / 1000, both well inside the noise.
- Blue sparks: Celerity 0.4% CDR; Haste 0.4 (about 0.24% shorter cooldowns, as 0.6 Haste ≈ 1% at these numbers); Haste Growth +1% of Haste (Basko has none, so it does nothing); Fortune +0.1 vim / 5 s (nothing in a clear).

## Does Haste speed up the clear?
Haste added on top of the recommended page (averaged over the three time steps):

| Extra Haste | Clear + walk (s) | Fighting (s) | Q / W / E cooldown at level 3 (s) | Attack every (s) | Casts Q / W / E | Score |
|---|---|---|---|---|---|---|
| +0 | 237 | 160 | 2.99 / 13.9 / 10.0 | 1.41 | 63 / 10 / 29 | 0.358 |
| +5 | 257 | 180 | 2.90 / 13.5 / 9.7 | 1.37 | 74 / 9 / 28 | 0.368 |
| +10 | 229 | 152 | 2.82 / 13.2 / 9.4 | 1.34 | 64 / 11 / 29 | 0.385 |
| +20 | 222 | 146 | 2.67 / 12.4 / 8.9 | 1.27 | 63 / 11 / 29 | 0.403 |
| +40 | 208 | 133 | 2.41 / 11.2 / 8.0 | 1.15 | 63 / 10 / 31 | 0.429 |

- Yes, Haste works in the sim: it shortens ability cooldowns AND speeds up basic attacks (Basko's shaper numbers), so every point makes the clear a little shorter.
- Damage split on the recommended page: basic attacks 49%, abilities 44%.
- Per point: Haste -0.76 s, Power -1.63 s. Per spark (both 0.4): Haste -0.30 s, Power -0.65 s.
- Why Haste is weak per point:
  - A Haste spark is only 0.4 Haste, about 0.24% faster everything. Power adds to every hit.
  - Revolt (Q) is strong only when empowered by another ability (W, E). A faster Q mostly adds weak Q's; W (14 s) and E (10 s) set the rhythm.
  - About 78 s of the 237 s is walking. Haste adds only 0.5 movement per point.
  - Haste stones carry blue / any sockets, not green, so a Haste page also gives up the Power sparks.
- Haste does add up when stacked on top of a page that can already pull whole camps (+20 / +40 above). But that Haste is not free: the most a whole page can hold is Haste 22.4 (page a), and that page has no room left for Lifedrain, so it is stuck pulling one creature at a time.

