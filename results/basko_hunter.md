# Basko, Hunter (jungle): best loadout page and item build

Made by `tools/run_all.py` on 2026-12-19, from the repo data only (no web). Every number is from the sim. Check **Assumptions** before you trust one.

## At a glance
- **Page:** Lifedrain % 8, Power 6.4; passive stone: none. Picture: `results/basko_page_balanced.png`.
- **Start:** Life + 3× Vitality Potion (500 vim).
- **First back** (1384 vim): Life, Might.
- **Core:** Destruction + Conquest.
- **Full build:** Destruction, Resonance, Judgement, Justice, Dominance, Divinity.
- **Ability order, levels 1-5:** Q > E > Q > E > Q; Uprising (R) at 6.
- **Clear route** (one side, 877 m of walking): buff-fish-s > fish-se > fish-s > fungus-ssw > buff-fungus-sw > fungus-wsw > fungus-w > ugger-w > buff-ugger-w > ugger-wnw.
- **With this page vs an empty page:** -42 s clear, +1238 Health left, +4.7 points of burst.

## Recommended page (balanced goal)
![balanced page](basko_page_balanced.png)

How to read the placement:
- The board is 4 × 4 cells; column 0 is the left edge, row 0 the top.
- Turn = quarter turns clockwise from the stone's shape as listed in the game.
- Box top-left = where the top-left corner of the turned stone's bounding box sits.
- Socket colour first, then the spark in it. "any" = tri-colour socket.

| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 0 | 1, 0 | Green Power in green, Green Power in green, Green Power in any, Green Power in green |
| 2 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 0 | 1, 2 | Green Power in green, Green Power in green, Green Power in any, Green Power in green |
| 3 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 2 | 0, 0 | Green Power in green, Green Power in green, Green Power in any, Green Power in green |
| 4 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 2 | 0, 2 | Green Power in green, Green Power in green, Green Power in any, Green Power in green |

- **Page totals:** Lifedrain % 8, Power 6.4.
- **Passive stone:** none.
- **In the sim:** clear 196 s · Health left 903 · burst 78% of target Health (level 3: 66%, level 6: 90%).
- **Empty page, same items and order:** clear 238 s · Health left -335 · burst 73% of target Health (level 3: 62%, level 6: 85%).
- **Score:** 0.403 (empty page -0.189); 883 different pages were run through the full sim in the last search.

### Why it wins
- What one point of each stat adds to the balanced score, measured on this page (slope of the sim, ×1000):
  - Lifedrain %: 26.38
  - Power: 11.67
  - Penetration: 11.59
  - Cooldown reduction %: 11.28
  - Mastery: 10.76
  - Health regen /5 s: 7.57
  - Haste: 6.74
  - Armor: 4.31
  - Worth nothing here: Vim /5 s, Magic Resistance, Magic Resistance %, Haste %.
- What each passive stone adds on its own (score, ×1000), before paying for the space it takes: Duelist 60, Hoplite 18, Rogue 12, Outrider 5, Adventurer 5, Berserker 0, Warden 0, Scavenger 0, Reaper 0, Brawler 0, Ravager -22.
- The empty page ends the clear at -335 Health (below 0 = he would have had to recall or be leashed). Sustain is the first thing the page has to fix.
- Noise floor: re-running the top 10 pages with a time step half as long moves scores by up to 0.038. Pages closer than that are a tie.
- Best page found with each passive stone (score; the recommended page is first):
  - none: 0.403: Lifedrain % 8, Power 6.4; +0 s clear, +0 Health left, +0.0 points of burst vs recommended
  - Ravager: 0.344: Armor 3, Cooldown reduction % 0.4, Haste 1.6, Lifedrain % 4, Penetration 1.2, Power 4.4; +15 s clear, -148 Health left, +5.6 points of burst vs recommended
  - Hoplite: 0.268: Armor 3.6, Lifedrain % 4, Penetration 1.2, Power 4.8; +21 s clear, -273 Health left, +2.1 points of burst vs recommended
  - Outrider: 0.243: Armor 2, Health 12.4, Lifedrain % 4, Power 8.3; +22 s clear, -324 Health left, +1.4 points of burst vs recommended
  - Rogue: 0.238: Armor 5, Haste 1.6, Lifedrain % 4, Power 4.4; +29 s clear, -350 Health left, +5.3 points of burst vs recommended
  - Brawler: 0.228: Armor 10, Lifedrain % 4, Power 4.8; +30 s clear, -295 Health left, -1.2 points of burst vs recommended
  - Berserker: 0.226: Armor 9, Lifedrain % 4, Power 4.4; +32 s clear, -294 Health left, -1.5 points of burst vs recommended
  - Reaper: 0.218: Armor 4, Health regen /5 s 1.4, Lifedrain % 4, Power 5.2; +29 s clear, -328 Health left, -0.9 points of burst vs recommended
  - Adventurer: 0.217: Armor 8, Lifedrain % 4, Power 4.8; +29 s clear, -326 Health left, -1.2 points of burst vs recommended
  - Warden: 0.213: Armor 10, Lifedrain % 4, Power 3.2; +5 s clear, -424 Health left, -2.4 points of burst vs recommended
  - Duelist: 0.196: Armor 5, Cooldown reduction % 2.4, Power 6.8; +7 s clear, -615 Health left, +11.3 points of burst vs recommended
  - Scavenger: 0.155: Armor 7.8, Haste 2.9, Power 10.5; +13 s clear, -649 Health left, +7.6 points of burst vs recommended

## Runner-up pages, one per metric
### Best for fastest clear
![clear page](basko_page_clear.png)

- Page: Cooldown reduction % 2.4, Haste 2.5, Penetration 1.2, Power 11.5; passive: Ravager.
- In the sim: clear 197 s · Health left 265 · burst 85% of target Health (level 3: 82%, level 6: 88%).
- Against the recommended page: +1 s clear, -638 Health left, +6.8 points of burst.
- Balanced score 0.175 vs 0.403 recommended: the cost of the trade-off is 0.228.

| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Power (Square) | green | Power 0.7 | 0 | 3, 0 | Green Power in green |
| 2 | Spiritstone of Power (Square) | green | Power 0.7 | 0 | 3, 3 | Green Power in green |
| 3 | Spiritstone of Piercing | blue | Penetration 1.2 | 0 | 1, 3 | Blue Celerity in blue |
| 4 | Spiritstone of Power (Triangle) | blue | Power 2 | 1 | 0, 0 | Blue Celerity in blue, Blue Celerity in blue |
| 5 | Spiritstone of Power (Triangle) | blue | Power 2 | 3 | 0, 0 | Blue Celerity in blue, Blue Celerity in blue |
| 6 | (unnamed) Power + Haste | one version | Power 2.5, Haste 2.5 | 0 | 2, 0 | Green Power in green, Green Power in any, Green Power in any, Blue Celerity in blue |
| 7 | Spiritstone of the Ravager | passive | passive | 2 | 0, 2 | Green Power in any, Green Power in green, Green Power in green, Green Power in green |

### Best for most Health left
![hp page](basko_page_hp.png)

- Page: Armor 4, Lifedrain % 8, Power 4.8; passive: none.
- In the sim: clear 202 s · Health left 857 · burst 77% of target Health (level 3: 65%, level 6: 88%).
- Against the recommended page: +6 s clear, -46 Health left, -1.2 points of burst.
- Balanced score 0.370 vs 0.403 recommended: the cost of the trade-off is 0.034.

| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 0 | 0, 0 | Green Power in green, Green Power in green, Red Armor in any, Green Power in green |
| 2 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 1 | 2, 0 | Green Power in green, Green Power in green, Red Armor in any, Green Power in green |
| 3 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 2 | 1, 2 | Green Power in green, Green Power in green, Red Armor in any, Green Power in green |
| 4 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 3 | 0, 1 | Green Power in green, Green Power in green, Red Armor in any, Green Power in green |

### Best for biggest gank burst
![burst page](basko_page_burst.png)

- Page: Cooldown reduction % 2.4, Power 8.8; passive: Duelist.
- In the sim: clear 200 s · Health left 211 · burst 91% of target Health (level 3: 83%, level 6: 98%).
- Against the recommended page: +4 s clear, -692 Health left, +12.9 points of burst.
- Balanced score 0.177 vs 0.403 recommended: the cost of the trade-off is 0.227.

| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Power (Triangle) | blue | Power 2 | 0 | 0, 2 | Blue Celerity in blue, Blue Celerity in blue |
| 2 | Spiritstone of Power (Triangle) | blue | Power 2 | 1 | 2, 2 | Blue Celerity in blue, Blue Celerity in blue |
| 3 | Spiritstone of Power (Triangle) | blue | Power 2 | 3 | 2, 2 | Blue Celerity in blue, Blue Celerity in blue |
| 4 | Spiritstone of the Duelist | passive | passive | 3 | 0, 0 | Green Power in any, Green Power in green, Green Power in any, Green Power in any, Green Power in green, Green Power in any, Green Power in any |

## Items
### Start
- The page, the start and the ability order depend on each other, so the search went round until they agreed, then compared every start/order it met on the 40 best pages: Hunger + 1 consumables, order QEWQQ: 0.373; Life + 3 consumables, order QEWQQ: 0.382; Life + 3 consumables, order QEQEQ: 0.403; no item + 4 consumables, order QEQEQ: 0.397.
- **no item + 1× Flask of Prowess, 3× Vitality Potion** (495 vim): clear 167 s, Health left 777, burst 77%, score 0.395
- Hunger + 1× Vitality Potion (500 vim): clear 194 s, Health left 823, burst 80%, score 0.387
- Power + 3× Vitality Potion (500 vim): clear 209 s, Health left 823, burst 84%, score 0.379
- Life + 3× Vitality Potion (500 vim): clear 202 s, Health left 857, burst 77%, score 0.370
- Resilience + 3× Vitality Potion (500 vim): clear 202 s, Health left 823, burst 77%, score 0.356
- Time + 2× Vitality Potion (500 vim): clear 210 s, Health left 795, burst 81%, score 0.351

### First back
- Vim at the first back: 1384 = 0 left from the start + 907 from creatures and the Hunter bonus + 477 passive income + 0 from the loadout.
- Judged on a second clear from level 5 at 4:59, and a level-5 gank.
- **Life, Might** (1280 vim): clear 135 s, Health left 1447, burst 91%, score 0.595
- Hunger, Might (1360 vim): clear 129 s, Health left 1347, burst 94%, score 0.592
- Time, Might (1320 vim): clear 125 s, Health left 1347, burst 91%, score 0.585
- Resilience, Might (1280 vim): clear 135 s, Health left 1347, burst 91%, score 0.564
- Will, Might (1240 vim): clear 135 s, Health left 1347, burst 91%, score 0.564
- Power, Might (900 vim): clear 135 s, Health left 1347, burst 91%, score 0.564

### Core (first two finished items)
- Judged at level 9, 11:00, 90 kills so far (for kill-stacking items).
- Best single items: Destruction 0.691, Decay 0.682, Dominance 0.647, Vengeance 0.644, Finesse 0.644, Conquest 0.641, Judgement 0.638, Divinity 0.636.
- **Destruction + Conquest** (5700 vim): clear 88 s, Health left 1208, burst 218%, score 1.050
- Destruction + Decay (5700 vim): clear 100 s, Health left 1528, burst 198%, score 1.026
- Destruction + Dominance (6600 vim): clear 93 s, Health left 1208, burst 213%, score 1.018
- Destruction + Divinity (6300 vim): clear 94 s, Health left 1208, burst 211%, score 1.006
- Destruction + Hostility (6000 vim): clear 96 s, Health left 1418, burst 195%, score 0.992

### Full build (six items)
- Judged at level 16, 25:00. Cost 19200 vim.
- **Destruction, Resonance, Judgement, Justice, Dominance, Divinity**: clear 60 s, Health left 2197, burst 586%.
- How it was built: add Judgement (1.33); add Finesse (1.9174); add Dominance (2.4731); add Hostility (3.0864); swap Conquest -> Resonance (3.1165); swap Hostility -> Divinity (3.2173); swap Finesse -> Justice (3.2503).
- What each item is worth: take it out and see what is lost:
  - without Destruction: score 2.282 (full 3.250), clear +5 s, Health left +0, burst -193 points
  - without Resonance: score 2.373 (full 3.250), clear +15 s, Health left +0, burst -172 points
  - without Judgement: score 2.438 (full 3.250), clear +1 s, Health left -250, burst -153 points
  - without Justice: score 2.223 (full 3.250), clear +11 s, Health left -200, burst -196 points
  - without Dominance: score 2.366 (full 3.250), clear +9 s, Health left +0, burst -175 points
  - without Divinity: score 2.511 (full 3.250), clear +7 s, Health left +0, burst -147 points

## Ability order
- Best: **Q > E > Q > E > Q** for levels 1-5, Uprising (R) at 6, 11 and 16; after 5 the ability with most points keeps getting them.
- Ranks: level 1: Q 1; level 2: Q 1, E 1; level 3: Q 2, E 1; level 4: Q 2, E 2; level 5: Q 3, E 2; level 6: Q 3, E 2, R 1.
- Next best orders (score): QEQEE 0.395, QEQWQ 0.389, QEWQQ 0.382, QEQWE 0.380, QEQWW 0.379.
- Worst orders: EWEWW 0.084, WEWEW 0.082, WEEWW 0.080.

## The clear, camp by camp (recommended page and start)
- buff-fish-s: 1:30 to 2:04, Health after 491, level 2
- fish-se: 2:07 to 2:20, Health after 582, level 2
- fish-s: 2:27 to 2:40, Health after 643, level 2
- fungus-ssw: 2:48 to 3:00, Health after 671, level 3
- buff-fungus-sw: 3:03 to 3:23, Health after 598, level 3
- fungus-wsw: 3:25 to 3:37, Health after 723, level 4
- fungus-w: 3:42 to 3:53, Health after 795, level 4
- ugger-w: 4:02 to 4:12, Health after 809, level 4
- buff-ugger-w: 4:18 to 4:31, Health after 854, level 5
- ugger-wnw: 4:36 to 4:46, Health after 903, level 5
- With recalls allowed (he recalls when the next camp would kill him): 0 recall(s), clear 196 s, died: False. Empty page: 1 recall(s), 273 s, died: False.
- Clear tactic picked by the sim: all in ("all in" = use the area abilities at once; "one by one" = only single-target until the other creatures are already fighting, so fewer creatures hit him at once).

## Assumptions, knobs, and what would change the answer
All knobs are in `tools/knobs.py`. Change one and run `python tools/run_all.py`.

### Rules taken as given
- One passive stone at most per page; unlimited sparks; stone copies capped at `owned_in_screenshot` (per stone, all colour versions together).
- % stones and % sparks multiply Basko's whole stat: base + level growth + flat loadout + flat items. Temporary buffs (jungle buffs, flasks, passives) are added after and are not multiplied.
- Loadout cooldown reduction multiplies the Haste cooldown: cooldown × 100/(100 + 0.6 × Haste) × (1 − CDR).
- Mastery is used as its average: +1% crit (200% damage) per point on basic attacks, +0.5% damage per point on abilities (not on Revolt's on-hit effects, patch 33).
- Hunter role on: +10% damage to creatures, heal 2.5% of the creature's max Health per kill, +7.5 vim per kill on average.
- Creatures fight back only once hit (patch 29). Creature damage = attack + its Power. Creatures are level 1 until 6:00.
- Unbreakable's shield: per chained enemy per second, 33% vs creatures, lasts 2 s, capped.
- Onslaught: second cast ready 0.5 s after the first, for 4 s; cooldown from the first cast.
- Uprising works on shapers only; its damage grows from full to 25% target Health.
- The gank target is the 35-shaper average base Health/Armor/MR at that level, no items, standing still. Damage keeps counting past 0 Health so strong pages still differ.
- Scoring run: Basko never recalls and can't die, so 'Health left' can go below 0, which says how short he was. The realistic run with recalls is shown above.

### Knobs (not in the data; our picks)
- Starting vim: 500. Passive income: 100 vim/min.
- Experience to level up: 280, 380, 480, 580, 680, 780... (one side's clear = 1,875 XP).
- Rank cap (rank ≤ (level+1)/2): True. Ultimate at level 6.
- Cast time 0.25 s; creature first swing 0.75 s; recall channel 8.0 s.
- Gank window 5.0 s at levels [3, 6].
- Level-scaled passive text ("5-14 by level") is stretched over levels 1-20.
- Weights: {'clear': 1.0, 'hp': 1.0, 'burst': 1.0}. Underdog mode: items_only.

### How much the answer depends on them
- **Starting vim** (best start at each amount): 300: no item + 5 consumables; 400: no item + 1 consumables; 500: Life + 3 consumables; 650: Power + 5 consumables; 800: Power + 2 consumables; 1000: Power + 6 consumables.
- **Underdog** ("whichever stat he has invested the most vim into"): the data does not say whether loadout stats count as vim. Both were run:
  - items only: boosts Health early and Power with the full build; early score 0.403, full-build score 3.250.
  - with loadout: boosts Health early and Power with the full build; early score 0.403, full-build score 3.250.
- **Top 8 pages re-ranked under other knobs** (0 = the recommended page; `[0, 1, 2 ...]` means nothing moved):
  - XP needed × 0.75: new order [0, 2, 1, 5, 6, 7, 3, 4]
  - XP needed × 1.25: new order [1, 0, 2, 3, 4, 7, 6, 5]
  - clear weight × 2: same order
  - Health weight × 2: new order [0, 1, 3, 4, 2, 6, 7, 5]
  - burst weight × 2: new order [0, 2, 1, 3, 4, 5, 6, 7]

### Not modelled
- Terrain: walking is in straight lines between camp centres.
- Ally and vision effects of items (auras for allies, Brilliance, Tenacity, slows, Zealous Charge, Life Link, Lockdown, etc.) score 0. Rage's Furious Assault scores 0 because neither creatures nor the item-less target have bonus defences.
- The gank target never fights back or moves; Brawler, Berserker, Scavenger and Reaper passives therefore score 0 (they need enemy shapers hitting you, or a kill).
- Money Pigs (spawn 3:30) are left out of the clear; Parasite not modelled.
- The XP curve, starting vim, recall channel and Onslaught recast timing are not in the data.
- Creature stats for the three buff monsters are flagged 'approximate' by the source.

