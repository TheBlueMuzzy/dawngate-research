# Dawngate Loadout system: Spiritstones and Sparks

The Loadout was Dawngate's version of LoL's runes and masteries. Before a match you filled a small square board with shaped pieces (**Spiritstones**). Then you put small gems (**Sparks**) into the holes (**sockets**) on those pieces. The result was a page of small stat bonuses and, optionally, one passive effect.

- Data: `spirit_stones.json`, `sparks.json`
- Sources and conflicts: `../sources/loadout.md`
- Images: `../images/loadout/`

"Final" means patch 37.1 (2014-11-04), the last patch before the shutdown announcement.

---

## 1. Timeline

| When | What |
|---|---|
| 2013 alpha / early closed beta | No custom board. Players chose from **premade loadouts** ("Brawler Loadout", "Adventurer Loadout", "Force Bubble Loadout", "Power Loadout", and others). Each was a fixed stat bundle, some with a passive. Source: Fandom wiki, 2013-07-31 snapshot. |
| Closed Beta patch 22 (Jan 2014) | The custom Loadout system launched ("brand new"). Destiny and owned shapers were reset. Accounts made before 2014-01-13 got 1,000 Destiny to try it. Official tutorial video posted (zc7kbeQiT7s). |
| Patch 23 | First balance pass on stones, sparks and passives. All Spiritstone and Spark prices "adjusted" (no numbers given). |
| Patches 24–29 | Tooltip fixes, the "Will Fit" filter change, Draining and Speed buffs, Stamina and Regeneration nerfs, Duelist bug fixes. |
| Beta patch 30 | Brawler, Hoplite and Rogue nerfs. |
| Beta patch 31 | The chosen loadout page is remembered per shaper. |
| Beta patch 32.1 | Health-regen nerf to Sparks and Spiritstones. |
| 33.1 hotfix | Rogue no longer triggers on minions or creeps. |
| 33–37.1 | No further Loadout number changes found. |
| Late 2014 | Duplicate rewards turn into "Crafting Currency". In Oct 2014 it was "not yet usable". |

---

## 2. The board (grid)

- **Size:** 4 × 4 cells.
  - The OpenDawngate server code is written against the real build-854 files: "the board is 4 x 4 cells".
  - Official tutorial: "a 4x4 grid".
- **Cell numbering:** index = row × 4 + column, so cells are 0–15. Row 0 is the top row.

```
        col0 col1 col2 col3
row0  [  0 ][  1 ][  2 ][  3 ]
row1  [  4 ][  5 ][  6 ][  7 ]
row2  [  8 ][  9 ][ 10 ][ 11 ]
row3  [ 12 ][ 13 ][ 14 ][ 15 ]
```

- **Finer than cells:** stones may have diagonal edges, so the board also tracks half-cell triangles.
  - The Gamepedia wiki: the page is "up to 32 45-45-90 triangles arranged in a square". That is 16 cells × 2 halves.
  - The server code counts coverage in **quarter cells**: each cell splits into 4 triangles by both diagonals (top, right, bottom, left), 64 in total. A half-cell triangle is 2 quarters.
  - All outline corners sit on whole cell points. Every edge runs along a cell side or a cell diagonal.
- **Board art:** the empty board shows faint guide lines. Each cell has one diagonal, and the diagonals alternate, so they form diamonds and X's. "\\" = diagonal from the top-left corner to the bottom-right corner; "/" = the other one.

```
   +----+----+----+----+
   | \  |  / | \  |  / |
   |  \ | /  |  \ | /  |
   +----X----+----X----+      X = guide lines cross at that corner
   |  / | \  |  / | \  |
   | /  |  \ | /  |  \ |
   +----+----X----+----+
   | \  |  / | \  |  / |
   |  \ | /  |  \ | /  |
   +----X----+----X----+
   |  / | \  |  / | \  |
   | /  |  \ | /  |  \ |
   +----+----+----+----+
```

Image: `../images/loadout/lpg_Dawngate_10.jpg`.

A stone can be cut along **either** diagonal of a cell. Collision is checked against the 64 quarters, so a stone may cover any triangle.

- **No overlap:** stones may not overlap.
- **Board edge:** no part of a stone may go off the board.
- **Empty gaps:** a page does not have to be full. Reddit players complained about leftover half-cell gaps; there was no half-cell stone to fill them.

## 3. Placing and rotating

- **Drag and drop:** drag a stone from the list onto the board.
- **Rotate:** right-click while dragging to rotate it 90° clockwise.
  - 4 orientations: rotation 0–3, in quarter turns clockwise.
  - There is no mirror or flip. The server stores only position + rotation.
- **Auto-place:** right-click a stone in the list.
- **Stored form:** each placement is (stone, anchor cell 0–15, rotation 0–3).
  - The anchor is the board corner where the stone's own (0,0) corner lands after rotating.
  - Rotation maps a point (x, y) to (−y, x), with y pointing down.
  - The anchor is the top-left corner of the anchor cell for rotation 0, its top-right for rotation 1, its bottom-right for rotation 2 and its bottom-left for rotation 3.
- **Sockets turn with the stone:** a Spark is linked to "socket number N of that stone", not to a board position.
- **Will Fit filter:** shows only stones that fit in the space left.
  - From patch 26, Will Fit hides stones you don't own, unless Crafting Mode is on.
- **Buttons:** Save, Undo, Redo, Clear.
- **Page name:** up to 24 characters.

## 4. Sockets, Sparks and colours

- **Three colours** (green, red, blue), plus one extra socket type for "any colour":

| Colour | Group in the client lists | Stats |
|---|---|---|
| Green | Offense | Power, Defense Penetration, Mastery, % Power, Lifedrain |
| Red | Defense / Health / Mitigation | Health, Health regen, Armor, Magic Resistance, and their % versions |
| Blue | Utility | Haste, % Haste, Cooldown reduction, Vim per 5 s, Movement speed, Experience |
| Chromatic ("any") | – | takes a Spark of any colour; drawn as a three-colour (red/green/blue) circle |

- **What a Spark gives:** a Spark always gives its own stat, wherever it sits.
- **When a stone switches on:** a **Spiritstone's** own stats, and its passive, only count once **every** socket on it holds a Spark of the matching colour. Chromatic sockets match any colour.
  - The tutorial: you *may* put a blue Spark in a red socket, but then the stone stays inactive.
  - The tooltip shows "Inactive Bonus: …" until the stone is filled.
- **Auto-socketing:** drop a Spark on a stone and it fills matching sockets first, then chromatic ones, then non-matching ones.
- **No extra set bonus:** some reviews describe an "extra bonus" for matching. That is this same activation rule, not a separate bonus (see the sources file).
- **Colour versions:** most stat stones come in **three colour versions** of the same shape and the same stat. The socket colour is the only difference.
  - A version whose socket colour matches the stone's **own** stat group is weaker.
  - Example, Power (Square): green +0.7 Power, red +0.8, blue +0.8.
  - Example, Health (Square): red +9.2 Health, green and blue +11.
  - The point: if you fill a stone with sparks of the same group, you stack fewer total stats in that group.
- **Passive stones:** they have a mix of chromatic and coloured sockets.
- **Ceiling:** at most **16 Sparks** per page is implied by a Reddit calculation (16 × each blue spark's value). Not confirmed from game data.
- **Spark stats:** every Spark gives one small flat stat or one small % stat. The full list is in `sparks.json` (15 Sparks).

## 5. Passive (Unique Passive) stones

- **What they are:** bigger stones (4–10 cells) that carry a **"Unique Passive – <Name>"**. They give no plain stats.
- **Eleven were live:** Adventurer, Berserker, Brawler, Duelist, Hoplite, Outrider, Ravager, Reaper, Rogue, Scavenger, Warden.
- **Six more are in the game files but were never released:** Vanguard, Savant, Piledriver, Colossus, Spellweaver, Marauder.
- **Duelist** was given free to new players in 2014 (Shapers Guild video, 2014-04).

## 6. Exact geometry known

**Conventions for the diagrams:**
- 1 character cell = 1 board cell.
- `#` = fully covered.
- `◥` `◤` `◢` `◣` = half-cell triangle; the solid corner shows where the covered half is.
- `.` = empty.
- `g` / `r` / `b` / `*` = a socket (green / red / blue / chromatic) in the cell it sits in.
- Coordinates in the JSON are (x = column, y = row) in cells, from the top-left of the stone's own box.

**Starter / default page** (from the server code, `content/starter.go`; matches the 2014-09 client frame `yt_sk0cH3-6z3w_2014-09_default_page.png`):

```
   col  0   1   2   3
 row0 [ b ][ b ][ g ][ g ]   Vigor (2x4, 4 blue)  = cols 0-1, all rows
 row1 [ b ][ b ][ g ][ g ]   Bravery (2x2, 2 green) = cols 2-3, rows 0-1
 row2 [ b ][ b ][ ◢ ][ ◤ ]   Fervor A (red, rot 0) = bottom-right half of cols 2-3 rows 2-3
 row3 [ b ][ b ][ ◢ ][ ◤ ]   Fervor B (red, rot 2) = top-left half of the same square
```

The two Fervors split the bottom-right 2 × 2 square along its "/" diagonal (from its top-right corner to its bottom-left corner).

The Jan 2014 tutorial (`yt_zc7kbeQiT7s_2014-01_default_page_full.png`) shows the same four stones mirrored left to right:
- Vigor in columns 2–3.
- The two Fervors in the top-left 2 × 2, split on its "/" diagonal.
- Bravery in the bottom-left 2 × 2.

The final server code uses the layout drawn above.

Page totals:
- In the client: +4 Haste, +9 Power, +108 Health, +4 Armor.
- In the server code: MaxHealth 108, Power 9, Haste 4, Armor 4.

**Vigor**: `rectangle16`, 2 wide × 4 tall, 4 blue sockets in a zig-zag.
```
 [ .b ]     sockets ≈ (1.4,0.6) (0.6,1.5) (1.4,2.5) (0.6,3.4)
 [ b. ]
 [ .b ]
 [ b. ]
```

**Bravery**: `square8`, 2 × 2, 2 green sockets on the diagonal, ≈ (0.6,0.6) and (1.4,1.4).

**Fervor**: `triangle4_starter`.
- Outline (2,0) (2,2) (0,2): the lower-right half of a 2 × 2 square.
- 1 red socket at (1.4,1.4).

**Duelist**: 10 cells, 7 sockets (5 chromatic, 2 green). Shown as placed in the source image (`lpg_Dawngate_12b.png`, right-hand board):
- Fills columns 2–3 in every row.
- Fills all of cell (row 0, col 1).
- Fills the upper-right halves of cells (0,0) and (1,1). The cut runs from board corner (0,0) to board corner (2,2).
- Leaves the lower-left 2 × 2 block empty.
```
   col  0   1   2   3
 row0 [ ◥ ][ # ][ # ][ # ]
 row1 [ . ][ ◥ ][ # ][ # ]
 row2 [ . ][ . ][ # ][ # ]
 row3 [ . ][ . ][ # ][ # ]
```
- Outline: (0,0) (4,0) (4,4) (2,4) (2,2).
- Sockets (x, y) ≈
  - chromatic: (1.4,0.55), (2.5,1.5), (3.5,1.5), (2.5,3.45), (3.5,3.45)
  - green: (3.0,0.5), (3.0,2.5)
- The two green sockets sit on the line between columns 2 and 3, so the cell grid above leaves sockets out.
- The left board in the same image is Vigor on its own page.

**Rogue** (official tutorial, 1080p, placed at cell 0, rotation 0):
```
   col  0   1   2
 row0 [ * ][ * ][ . ]
 row1 [ g ][ * ][ g ]
 row2 [ . ][ . ][ g ]
```
6 cells, 6 sockets: 3 chromatic, 3 green.

**Medium-confidence shapes** (measured from 100-pixel thumbnails, `lpg_Dawngate_15_thumbs_zoomed.png`):

Hoplite (shield):
```
 [ r ][ * ][ g ]
 [ ◥ ][ * ][ ◤ ]
```

Reaper:
```
 [ g ][ g ][ * ]
 [ g ][ . ][ ◤ ]
 [ g ][ . ][ . ]
```
The `◤` is the half under the bar's right end, corners (2,1) (3,1) (2,2).

Outrider (house):
```
 [ ◢ ][ ◣ ]      roof, chromatic socket at (0.9,0.6) on the peak
 [ g ][ g ]
 [ * ][ . ]
```
- The roof is the triangle (0,1) (1,0) (2,1).
- In the diagram, `◢` `◣` mark the roof's lower half of each cell. Strictly, the roof covers the right half of the cell left of the peak (corners (0,1) (1,0) (1,1)) and the left half of the cell right of it.

Adventurer:
```
 [ . ][ * ][ * ][ . ]
 [ * ][ g ][ g ][ * ]
```

Brawler (L):
```
 [ . ][ . ][ * ]
 [ . ][ . ][ * ]
 [ * ][ * ][ r ]
```

Wisdom (3-cell L):
```
 [ . ][ * ]
 [ * ][ b ]
```

Fortune (3-cell L):
```
 [ b ][ . ]
 [ * ][ b ]
```

Stamina: the same half-square triangle as Fervor, with 2 sockets.

Celerity: a 1.5-cell trapezoid (0,1) (1,0) (2,0) (2,1), with 1 socket.

**Squares:** Power, Health, Armor and Resistance (Square) and Haste (Square) are all 1 × 1 with one centred socket.

**Defense:** a 2 × 1 domino with 2 sockets.

**Shapes not measured** (only seen as small icons; described in the JSON, outline = null):
- Berserker, Warden, Scavenger, Ravager
- Draining, Speed, Force, Fortitude
- the five Growth stones (all the same 5-cell arch)
- Piercing, Mastery (Wedge), Power (Triangle), Haste (Triangle), Health (triangle), Regeneration

## 7. Owning things, prices and pages

**Currencies:**
- **Destiny** is earned by playing. It is the only currency that buys stat content.
- **Waypoints** are paid money.
- **Blessings** (reward chests: Common, Grand, Astral, Exalted, Divine) could drop Sparks, Spiritstones, shapers and Destiny.
- **Crafting Currency** (late 2014) comes from duplicate drops.

**Crafting:**
- Turn on **Crafting Mode** in the Loadouts screen to buy ("craft") stones and Sparks with Destiny. You can craft several at once.
- **Owning limit:** the most of any one item you can own is as many as fit on one board. The list shows "Max" when you are at the cap.

**Prices in Destiny:**

| Item | Jan 2014 (launch) | Sep 2014 |
|---|---|---|
| Any Spark | 45 | 110 |
| 1-cell stat stone (Square), Health triangle | – | 160 |
| Piercing, Mastery (Wedge) | – | 325 |
| Power (Triangle) | – | 350 |
| Draining | 250 | 700 |
| +2.3 Power +1.4 Mastery stone | – | 700 |
| Power Growth (+4% Power) | – | 810 |
| Outrider, Ravager | – | 900 |
| Brawler, Hoplite, Reaper, Scavenger | – | 990 |
| Adventurer, Berserker, Rogue, Warden | – | 1,080 |

Notes:
- Patch 23 changed all prices without giving numbers.
- A 2014-03 review says stones cost "650+" Destiny.

**Pages:**

| When | Pages |
|---|---|
| Jan–Mar 2014 | 5 tabs shown |
| Apr 2014 | New players: the default page + 2 blank pages; up to 7 more for sale (10 max) |
| Sep 2014 | 3 free pages; a new page costs **385 Waypoints or 1,200 Destiny** (purchase popup, `yt_sk0cH3-6z3w_2014-09_loadout_page_purchase.png`) |
| Sep 2014, Reddit | one player paid 1,900 Destiny (conflicts with 1,200) |
| Nov 2014 | page offered for 1 WP / 1 Destiny (end-of-life discount, `reddit_nwU8gh2.png`) |
| Server code | 10 pages maximum |

**Picking a page:**
- Pick a page in **shaper select**.
- From patch 31 the game remembers the last page used with each shaper.

**Tournaments:** the tournament realm unlocked every Spark, Spiritstone and Shaper.

## 8. Not covered or uncertain (see sources for detail)

- **Outlines:** exact outlines and socket points for about 20 stone shapes.
- **Missing stats:** Force, Fortitude, Health Growth and Haste Growth.
- **Missing prices:** Utility-stone prices.
- **Unverified finals:** Defense and Celerity values after 2014-01 were not re-checked.
- **Asset names:** the internal names of the colour versions.
- **No tiers or rarities:** none were found. The game shows none. Fields are left null.

---

## Final stone list from the game itself (2026-12-19)

`stones_final.json` has every stat stone in the final game: 38 stones, shapes, socket colours and stats per colour. It's read from Muzzy's screenshots of the OpenDawngate client (final build). **Build loadouts from that file.** `spirit_stones.json` keeps the history, prices and passive text.

Shape families (cell units; a page is 4 × 4 = 16 cells):

| Shape | Area | Stones |
|---|---|---|
| square (1 × 1) | 1 | Power, Health, Armor, Magic Resistance, Haste squares |
| little triangle (long side 2, point 1 deep) | 1 | Health triangle, 1 socket |
| wedge A (one cell + a half cell, slope rising) | 1.5 | Piercing, Armor wedge, Celerity (CDR) |
| wedge B (mirror of A) | 1.5 | Mastery wedge, Magic Resistance wedge, Regeneration |
| big triangle (half of 2 × 2) | 2 | Power, Haste and Stamina triangles (2 sockets); Fervor (1 socket) |
| domino (2 × 1) | 2 | Defense |
| L of 3 | 3 | Power+Pen, Health+Power, Fortune (Vim), Wisdom (XP) |
| bar of 4 | 4 | Mastery bar, Haste bar |
| L of 4 / J of 4 (mirrors) | 4 | L: Draining, Power+Mastery, Health+MR · J: Health+Armor, Armor+Haste, Speed |
| S of 4 / Z of 4 (mirrors) | 4 | S: Power+Haste · Z: Health+CDR |
| 2 × 2 square | 4 | Bravery |
| arch (bar of 3 with a leg under each end) | 5 | the five Growth stones (+% Power / Health / Armor / MR / Haste) |
| 2 × 4 | 8 | Vigor |

- Stones turn but never flip, so mirror pairs (wedge A/B, L/J, S/Z) are different pieces.
- Little triangles fill whole-cell quarters: three of them plus two big triangles tile the top half of the page (checked against Muzzy's board screenshot, `images/loadout/check_triangles_rebuilt.png`).
- The number on each row of the list matches 16 ÷ area, rounded down, for most stones: 16 squares and little triangles, 10 wedges, 8 big triangles and dominoes, 5 L-of-3s, 4 four-cell pieces. Arches, zigzags, Fervor, Bravery and Vigor show lower numbers (2 or 1).
- Names: the list shows stats, not names, so 12 multi-stat stones have `name: null` (Force and Fortitude are probably two of them).
