# Recommended page vs Haste and Armor pages (Basko, Hunter)

Made by `tools/compare_haste_armor.py`. Full sim: clear of one side, walk to a lane, and the level 3 / 6 lane ganks (a chase, with the lane partner hitting back). Same start (Hunger + 1 potion), order (Q > E > W > Q > Q) and yardstick as `results/basko_hunter.md`.

**Noise.** The same page gives slightly different numbers at a different time step (Health left at the end can swing by about 100). So every number below is the average of three step sizes (0.05, 0.025 and 0.0125 s). A difference marked **≈** does NOT point the same way at all three; treat it as a tie.

## At a glance
- Every Haste / Armor page loses to the recommended page at every time step. The best of them (d. Warden + Haste/Armor) is 0.047 behind and 30 s slower.
- The reason is not the stats themselves: without Lifedrain, Basko cannot survive pulling a whole camp, so he has to pull one creature at a time, which costs about 25 s.
- 4% Lifedrain returns 579 Health per clear, about what 37 Armor (max Armor page) saves (568), and the Draining stones also carry Power sparks.
- Recommended vs 4× Draining (Lifedrain 8, no passive): a tie on score (0.382 vs 0.397). 4× Draining clears 5 s faster and deals 1.9 points more in a gank, but loses 3.8 points more of his own Health.
- The 0.4% CDR spark is worth next to nothing (≈ 0.4 / 1000 score). Every option for that one cell is inside the noise; swap freely.
- Haste does speed up the clear (-0.79 s per point), but Power does more per point (-1.33 s), and the sparks are the same size.

## The six pages
- **a. max Haste**: Haste 22.4; no passive. Stones: 4× Haste bar (4 cells).
- **b. max Armor**: Armor 36.8; no passive. Stones: 16× Spiritstone of Armor (Square).
- **c. best Haste + Armor mix**: Armor 33.2, Haste 9.6; no passive. Stones: 4× Armor + Haste J (4 cells).
- **d. Warden + Haste/Armor**: Armor 25.9, Haste 4.8; Warden. Stones: Spiritstone of Armor (Square), 2× Armor + Haste J (4 cells), Spiritstone of the Warden.
- **e. recommended**: Armor 9, CDR % 0.4, Lifedrain % 4, Power 3.2; Warden.
- **f. 4x Draining**: Lifedrain % 8, Power 6.4; no passive.
- The recommended page's Armor 9 is not a choice of Armor: the Warden stone's 7 sockets are red or any, and a red socket can only take a red spark (Armor 1 was the best red).

## Head-to-head
| Page | Score (range over steps) | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | How it clears |
|---|---|---|---|---|---|---|
| f. 4x Draining | 0.397 (0.396-0.399) | 206 | 823 | 63 | 26 | pulls the whole camp |
| e. recommended | 0.382 (0.365-0.400) | 211 | 776 | 61 | 22 | pulls the whole camp |
| d. Warden + Haste/Armor | 0.335 (0.328-0.343) | 241 | 796 | 60 | 22 | one creature at a time |
| c. best Haste + Armor mix | 0.308 (0.292-0.325) | 236 | 775 | 60 | 27 | one creature at a time |
| b. max Armor | 0.283 (0.270-0.291) | 246 | 740 | 59 | 26 | one creature at a time |
| a. max Haste | 0.127 (0.100-0.151) | 224 | 333 | 60 | 31 | one creature at a time |

Against the recommended page (≈ = not the same way at every step):

| Page | Score | Clear (s) | Health left | Gank dealt | Gank lost |
|---|---|---|---|---|---|
| a. max Haste | -0.255 | +13 | -443 | -0.8 | +9.2 |
| b. max Armor | -0.099 | +35 | -36 | -1.9 | +3.5 |
| c. best Haste + Armor mix | -0.074 | +25 | -1 ≈ | -1.5 | +4.7 |
| d. Warden + Haste/Armor | -0.047 | +30 | +20 ≈ | -1.6 | -0.0 ≈ |
| f. 4x Draining | +0.015 ≈ | -5 | +47 ≈ | +1.9 | +3.8 |

Why the Haste / Armor pages lose: without Lifedrain, Basko cannot afford to pull a whole camp, so he pulls one creature at a time, which is slower. What each page would get if it pulled the whole camp anyway (step 0.025 s):

| Page | Whole camp: clear (s) / Health left | One at a time: clear (s) / Health left |
|---|---|---|
| a. max Haste | 199 / 27 | 223 / 270 |
| b. max Armor | 218 / 434 | 245 / 762 |
| c. best Haste + Armor mix | 210 / 415 | 236 / 754 |
| d. Warden + Haste/Armor | 214 / 432 | 240 / 804 |
| e. recommended | 211 / 823 | 239 / 805 |
| f. 4x Draining | 205 / 823 | 231 / 823 |
- Health below 0 means he would have died (the scoring run never lets him die, so it shows how far short he was).

## Lifedrain against Armor
- 4% Lifedrain (recommended page) gives back **579 Health** over the clear (Health actually gained, overheal not counted). 8% (page f) gives back 1111.
- Damage taken over the clear (after Armor, before shields): recommended 2574 (Armor 9); max Armor page 2006 (Armor 36.8). So b's extra Armor saves about **568 Health**; 4% Lifedrain gives back about the same.
- But Lifedrain stones also carry 3 green sockets each (Power sparks), so the recommended page also kills faster: 211 s against 246 s.
- Fighting creatures is mostly dealing damage to big Health pools, so Lifedrain has a lot to feed on. Armor only cuts the creatures' hits.

### What one point is worth, on the recommended page
Change per point added, averaged over the three time steps (straight-line fit over +0 to +3 steps).

| Stat | Score ×1000 | Clear (s) | Health left | Gank dealt (pts) | Gank lost (pts) | Per spark / stone |
|---|---|---|---|---|---|---|
| Power | 6.84 | -1.33 | +2.6 | +0.59 | -0.08 | Power spark 0.4: score ×1000 +2.74 |
| Lifedrain % | 4.56 | +0.20 | +7.1 | +0.00 | -0.36 | Draining stone 2%: score ×1000 +9.12 |
| Haste | 1.93 | -0.79 | +1.7 | +0.04 | +0.03 | Haste spark 0.4: score ×1000 +0.77 |
| Armor | 1.10 | +0.04 | +1.4 | -0.00 | -0.10 | Armor spark 1: score ×1000 +1.10 |
| CDR % | 0.91 | -0.85 | +2.3 | -0.20 | +0.04 | CDR spark 0.4%: score ×1000 +0.36 |

## The blue socket on the Power square
The recommended page's Power square has one blue-only socket, so it must take a blue spark. Every blue spark, and every other stone that fits that one cell (with its best spark):

| In that cell | Score (range) | Clear (s) | Health left | Gank dealt % | Gank lost % |
|---|---|---|---|---|---|
| Spiritstone of Armor (Square) + Green Spark of Power (Armor 1.6, Power 0.4) | 0.397 (0.394-0.398) | 213 | 818 | 61 | 22 |
| Spiritstone of Health (Square) + Red Spark of Armor (Armor 1, Health 9.2) | 0.395 (0.383-0.402) | 214 | 819 | 61 | 21 |
| Spiritstone of Armor (Square) + Red Spark of Armor (Armor 2.3) | 0.394 (0.388-0.398) | 214 | 817 | 61 | 22 |
| Spiritstone of Health (Square) + Green Spark of Power (Health 11, Power 0.4) | 0.392 (0.370-0.403) | 212 | 800 | 61 | 22 |
| Spiritstone of Resistance (Square) + Red Spark of Armor (Armor 1, MR 1.3) | 0.390 (0.378-0.397) | 214 | 809 | 61 | 22 |
| Spiritstone of Haste (Square) + Red Spark of Armor (Armor 1, Haste 0.8) | 0.389 (0.374-0.398) | 213 | 807 | 61 | 22 |
| Power square + Blue Spark of Fortune | 0.388 (0.369-0.398) | 212 | 792 | 61 | 22 |
| Power square + Blue Spark of Haste Growth | 0.388 (0.369-0.398) | 212 | 792 | 61 | 22 |
| cell left empty | 0.386 (0.368-0.395) | 214 | 802 | 61 | 22 |
| Spiritstone of Resistance (Square) + Green Spark of Power (MR 1.6, Power 0.4) | 0.386 (0.363-0.397) | 212 | 787 | 61 | 22 |
| Spiritstone of Health (Square) + Blue Spark of Celerity (CDR % 0.4, Health 11) | 0.384 (0.366-0.394) | 213 | 791 | 61 | 22 |
| Spiritstone of Armor (Square) + Blue Spark of Celerity (Armor 1.6, CDR % 0.4) | 0.383 (0.371-0.390) | 213 | 793 | 61 | 22 |
| Power square + Blue Spark of Celerity | 0.382 (0.365-0.400) | 211 | 776 | 61 | 22 |
| Spiritstone of Resistance (Square) + Blue Spark of Celerity (CDR % 0.4, MR 1.6) | 0.380 (0.367-0.389) | 213 | 784 | 61 | 22 |
| Power square + Blue Spark of Haste | 0.376 (0.354-0.398) | 221 | 801 | 61 | 22 |
| Spiritstone of Haste (Square) + Green Spark of Power (Haste 0.8, Power 0.4) | 0.374 (0.358-0.393) | 211 | 761 | 61 | 22 |
| Spiritstone of Haste (Square) + Blue Spark of Celerity (CDR % 0.4, Haste 0.7) | 0.368 (0.346-0.385) | 221 | 790 | 61 | 22 |

- Highest average: Spiritstone of Armor (Square) + Green Spark of Power (Armor 1.6, Power 0.4), 0.397. 11 of the other 16 options are a tie with it (not lower at every step size).
- His current Power square + Celerity (0.382) is a tie with the top; against Power square + Haste spark (0.376) it is different at every step; against leaving the cell empty (0.386) it is a tie.
- So that cell barely matters: whatever goes there is worth less than the sim's noise. The solver picked Power + Celerity on its per-point values at one time step; it is not a finding.
- Why not a Haste square there: a Haste square gives 0.8 Haste, and any of its sparks is a small extra. On the per-point values below, 0.8 Haste ≈ 1.5 / 1000 score, Power 0.8 ≈ 5.5 / 1000, both well inside the noise.
- Blue sparks: Celerity 0.4% CDR; Haste 0.4 (about 0.24% shorter cooldowns, as 0.6 Haste ≈ 1% at these numbers); Haste Growth +1% of Haste (Basko has none, so it does nothing); Fortune +0.1 vim / 5 s (nothing in a clear).

## Does Haste speed up the clear?
Haste added on top of the recommended page (averaged over the three time steps):

| Extra Haste | Clear + walk (s) | Fighting (s) | Q / W / E cooldown at level 3 (s) | Attack every (s) | Casts Q / W / E | Score |
|---|---|---|---|---|---|---|
| +0 | 211 | 146 | 2.99 / 13.9 / 10.0 | 1.41 | 58 / 9 / 32 | 0.382 |
| +5 | 208 | 144 | 2.90 / 13.5 / 9.7 | 1.37 | 57 / 9 / 31 | 0.398 |
| +10 | 202 | 138 | 2.82 / 13.2 / 9.4 | 1.33 | 58 / 9 / 32 | 0.406 |
| +20 | 195 | 131 | 2.67 / 12.4 / 8.9 | 1.26 | 57 / 9 / 31 | 0.428 |
| +40 | 180 | 119 | 2.41 / 11.2 / 8.0 | 1.14 | 54 / 9 / 32 | 0.448 |

- Yes, Haste works in the sim: it shortens ability cooldowns AND speeds up basic attacks (Basko's shaper numbers), so every point makes the clear a little shorter.
- Damage split on the recommended page: basic attacks 51%, abilities 49%.
- Per point: Haste -0.79 s, Power -1.33 s. Per spark (both 0.4): Haste -0.32 s, Power -0.53 s.
- Why Haste is weak per point:
  - A Haste spark is only 0.4 Haste, about 0.24% faster everything. Power adds to every hit.
  - Revolt (Q) is strong only when empowered by another ability (W, E). A faster Q mostly adds weak Q's; W (14 s) and E (10 s) set the rhythm.
  - About 65 s of the 211 s is walking. Haste adds only 0.5 movement per point.
  - Haste stones carry blue / any sockets, not green, so a Haste page also gives up the Power sparks.
- Haste does add up when stacked on top of a page that can already pull whole camps (+20 / +40 above). But that Haste is not free: the most a whole page can hold is Haste 22.4 (page a), and that page has no room left for Lifedrain, so it is stuck pulling one creature at a time.

