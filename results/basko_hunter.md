# Basko, Hunter (jungle): best loadout page and item build

Made by `tools/run_all.py` on 2026-12-19. Sources: the repo data, plus the raw map data file `data/opendawngate_map-data.json` (fetched with Muzzy's OK; raw game data, no guides). Every number is from the sim. Check **Assumptions** before you trust one.

## At a glance
- **Page:** Armor 9, Cooldown reduction % 0.4, Lifedrain % 4, Power 3.2; passive stones: Warden. Picture: `results/basko_page_balanced.png`.
- **Start:** Hunger + 1× Vitality Potion (500 vim).
- **First back** (1413 vim): Life, Might.
- **Core:** Destruction + Decay.
- **Full build:** Destruction, Divinity, Justice, Resonance, Dominance, Judgement.
- **Ability order, levels 1-5:** Q > E > W > Q > Q; Uprising (R) at 6.
- **Clear route** (one side, 1010 m of walking around walls, then on to the nearest lane): buff-fish-s > fish-se > fish-s > fungus-ssw > buff-fungus-sw > fungus-wsw > fungus-w > ugger-w > ugger-wnw > buff-ugger-w.
- **With this page vs an empty page:** -34 s clear, +573 Health left, gank +2.0 points dealt / -7.5 points lost.

## Recommended page (balanced goal)
![balanced page](basko_page_balanced.png)

How to read the placement:
- The board is 4 × 4 cells; column 0 is the left edge, row 0 the top.
- Turn = quarter turns clockwise from the stone's shape as listed in the game.
- Box top-left = where the top-left corner of the turned stone's bounding box sits.
- Socket colour first, then the spark in it. "any" = tri-colour socket.

| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Power (Square) | blue | Power 0.8 | 0 | 3, 0 | Blue Celerity in blue |
| 2 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 1 | 0, 1 | Green Power in green, Green Power in green, Red Armor in any, Green Power in green |
| 3 | Spiritstone of Draining | one version | Lifedrain_pct 2 | 1 | 2, 1 | Green Power in green, Green Power in green, Red Armor in any, Green Power in green |
| 4 | Spiritstone of the Warden | passive | passive | 3 | 0, 0 | Red Armor in red, Red Armor in red, Red Armor in any, Red Armor in red, Red Armor in red, Red Armor in red, Red Armor in any |

- **Page totals:** Armor 9, Cooldown reduction % 0.4, Lifedrain % 4, Power 3.2.
- **Passive stones:** Warden.
- **In the sim:** clear 205 s + 9 s walk to a lane = 213 s · Health left 778 · gank: deals 62% of the target's Health, loses 22% of his own (level 3: deals 56%, loses 25%; level 6: deals 69%, loses 20%).
- **Empty page, same items and order:** clear 238 s + 9 s walk to a lane = 247 s · Health left 205 · gank: deals 60% of the target's Health, loses 30% of his own (level 3: deals 54%, loses 32%; level 6: deals 67%, loses 28%).
- **Score:** 0.379 (empty page 0.044); 437 different pages were run through the full sim.

### Why it wins
- What one point of each stat adds to the balanced score, measured on this page (slope of the sim, ×1000):
  - Lifedrain %: 21.77
  - Power: 10.18
  - Penetration: 7.30
  - Health regen /5 s: 6.70
  - Cooldown reduction %: 6.00
  - Mastery: 5.82
  - Health %: 4.68
  - Haste: 3.99
  - Worth nothing here: Vim /5 s, Haste %.
- What each passive stone adds to this page (score ×1000; for one already on the page, what taking it off would lose), before paying for the space it takes: Warden 54, Duelist 53, Ravager 42, Rogue 14, Berserker 9, Brawler 9, Hoplite 9, Adventurer 6, Outrider 6, Reaper 0, Scavenger 0.
- The empty page ends the clear at 205 Health (below 0 = he would have had to recall).
- Noise floor: re-running the top 10 pages with a time step half as long moves scores by up to 0.026. Pages closer than that are a tie, so the final pick among the top 10 uses the finer time step. Those 10, finer scores: Warden, Armor 9, Cooldown reduction % 0.4, Lifedrain % 4, Power 3.2: 0.406; Warden, Armor 9, Lifedrain % 4, Power 3.5: 0.405; Warden, Armor 10, Lifedrain % 4, Power 3.2: 0.405; Warden, Armor 10.6, Lifedrain % 4, Power 2.8: 0.403; none, Lifedrain % 8, Power 6.4: 0.402; Warden, Armor 11.3, Lifedrain % 4, Power 2.4: 0.402; none, Armor 4, Lifedrain % 8, Power 4.8: 0.393; Ravager, Cooldown reduction % 0.4, Health 19.3, Lifedrain % 4, Power 7.1: 0.387; Ravager, Health 14.1, Lifedrain % 4, Mastery 0.9, Power 6.4: 0.384; Ravager, Health 9.4, Health regen /5 s 1.4, Lifedrain % 4, Power 6.8: 0.383.
- **Close call.** Under some knob changes another of the top 8 comes out on top:
  - none, Lifedrain % 8, Power 6.4: wins with xp_curve ×1.25, weight clear ×2, gank_reaction_s = 1.0, gank_enemies_near = 1.
  - Warden, Armor 11.3, Lifedrain % 4, Power 2.4: wins with xp_curve ×0.75.
  - Warden, Armor 9, Lifedrain % 4, Power 3.5: wins with weight gank ×2.
- Best page found for each set of passive stones (score at the standard time step; best first):
  - none: 0.396: Lifedrain % 8, Power 6.4; -3 s clear, +45 Health left, gank +1.9 points dealt / +3.1 points lost vs recommended
  - Ravager: 0.382: Cooldown reduction % 0.4, Health 19.3, Lifedrain % 4, Power 7.1; +9 s clear, +55 Health left, gank +3.3 points dealt / +4.4 points lost vs recommended
  - Warden: 0.379: Armor 9, Cooldown reduction % 0.4, Lifedrain % 4, Power 3.2; +0 s clear, +0 Health left, gank +0.0 points dealt / +0.0 points lost vs recommended
  - Outrider: 0.365: Health 32.8, Lifedrain % 4, Power 7.6; +17 s clear, +44 Health left, gank +3.3 points dealt / +4.3 points lost vs recommended
  - Brawler: 0.365: Health 37.7, Lifedrain % 4, Power 6; +20 s clear, +49 Health left, gank +1.6 points dealt / +2.3 points lost vs recommended
  - Rogue: 0.364: Health 22, Lifedrain % 4, Power 6.4; +20 s clear, +33 Health left, gank +4.3 points dealt / +4.0 points lost vs recommended
  - Hoplite: 0.362: Health 14.1, Lifedrain % 4, Power 6.4; +18 s clear, +28 Health left, gank +3.7 points dealt / +4.0 points lost vs recommended
  - Berserker: 0.356: Health 18.8, Lifedrain % 4, Power 6.4; +20 s clear, +30 Health left, gank +1.9 points dealt / +2.7 points lost vs recommended
  - Adventurer: 0.352: Health 22, Lifedrain % 4, Power 6.4; +19 s clear, +33 Health left, gank +1.9 points dealt / +4.0 points lost vs recommended
  - Reaper: 0.349: Health 23.4, Lifedrain % 4, Power 6; +20 s clear, +34 Health left, gank +1.6 points dealt / +4.0 points lost vs recommended
- Several passives on one page are allowed (if they fit), and the solver was free to use them. The best such page found: Hoplite + Ravager, 0.332 (Armor 6, Health regen /5 s 4.2, Power 4.4). A second passive costs board space that stat stones use better, so no top page carries two.
- Best page holding each passive stone (scores at the standard time step, like the list above; the final pick between near-ties used the finer one): Ravager 0.382 (with Ravager); Warden 0.379 (with Warden); Outrider 0.365 (with Outrider); Brawler 0.365 (with Brawler); Rogue 0.364 (with Rogue); Hoplite 0.362 (with Hoplite); Berserker 0.356 (with Berserker); Adventurer 0.352 (with Adventurer); Reaper 0.349 (with Reaper); Duelist 0.307 (with Duelist); Scavenger 0.262 (with Scavenger).

## Passive stones in real play
Each passive switched on or off on the recommended page, everything else the same (the space it takes is not charged here; the page search does that):

| Passive | Score ×1000 | Clear s | Health left | Gank dealt (points) | Gank lost (points) | Reaches target (s) |
|---|---|---|---|---|---|---|
| Warden (on page) * | 54 | -27.6 | -28 | +0.0 | -4.3 | +0.00 |
| Duelist | 53 | -16.5 | +41 | +1.9 | -0.1 | +0.00 |
| Ravager | 42 | -11.2 | +45 | +1.0 | -0.2 | +0.00 |
| Rogue | 14 | +0.0 | +0 | +2.4 | -0.1 | +0.00 |
| Berserker | 9 | +0.0 | +0 | +0.0 | -1.7 | +0.00 |
| Brawler | 9 | +0.0 | +0 | +0.0 | -1.7 | +0.00 |
| Hoplite | 9 | -3.5 | -29 | +2.4 | -0.4 | +0.00 |
| Adventurer | 6 | -1.8 | +8 | +0.0 | +0.0 | +0.00 |
| Outrider | 6 | -2.4 | +7 | +0.6 | +0.7 | -0.12 |
| Reaper | 0 | +0.0 | +0 | +0.0 | +0.0 | +0.00 |
| Scavenger | 0 | +0.0 | +0 | +0.0 | +0.0 | +0.00 |

- \* The extra safety lets the sim switch clear tactic, which changes the clear time much more than the passive itself: Warden (one by one → all in).
- Changes smaller than about 26 (score ×1000), a few seconds or a few dozen Health are within the sim's rounding (a creature dying one slice earlier shifts everything after it).

### Movement: Outrider, Adventurer, Scavenger
- Basko's speed is 390. Of the other 34 shapers, 25 are slower, 3 the same and 6 faster (370: 7, 380: 12, 385: 6, 390: 3, 395: 5, 400: 1).
- So in a straight chase he can't catch anyone with a speed of 390 or more. He needs W's slow (25%, range 500), a dash (Q 300, E 250, R 1000), or a speed bonus. Outrider's +10% lasts until his first hit, which is exactly the chase.
- Walk from a camp to the nearest lane middle, around walls: 120 m on average, 10.5 s at his speed. Outrider saves 0.9 s per trip; Adventurer 0.2 s (with 25% of the walk in grass).
- Walking during the clear (between camps, then to the lane): 65 s. Outrider would save at most 5.9 s (it needs 5 s out of combat to come back); Adventurer 1.3 s.
- Scavenger needs the target under 40% Health; the ganks in the table show how often that happens in the window.
- Tall grass: no repo file, map picture or the map data file marks where the grass is (the map data only says brush exists), so the share of walking in grass is a knob (now 25%). See the sensitivity check below.

### Fights: Ravager, Warden, Reaper, Hoplite, Brawler, Berserker
- Ravager (Power ramps over 10 s of dealing damage): the camp fights last 15 s on average (9 of 10 last 10 s or more: 33, 13.3, 13.3, 12.5, 19.1, 12.1, 9.6, 10.3, 10.8, 14.5 s). In a gank he fights for 3.6 s at level 3, 3.6 s at level 6.
- Warden (shield of 7% max Health after 10 s without being hit): the shield is up at 4 of 10 camps, and at every gank (he walks in).
- Reaper (+30 Power for 10 s on a kill or assist): Basko scores the kill inside the window in 0% of level-3 ganks, 0% of level-6 ganks. Assists and the next fight after a kill are not counted, so this is a lower bound.
- Hoplite (Power = 10% of Armor): Armor on this page with the start items is 28 at level 1 (+2.8 Power), 35 at level 3 (+3.5 Power), 45 at level 6 (+4.5 Power).
- Brawler (3-6 Armor and MR per nearby enemy shaper): 2 enemies near in a lane gank (the target and its lane partner) gives +6.6 at level 3, +7.6 at level 6. There are no enemy shapers in the clear.
- Berserker (5% less damage for 2 s after he damages a shaper): only in ganks, while the lane partner hits back.

## The gank, as simulated
- Basko steps out of the grass 500 units (15 m) from the target. After 0.5 s the target runs straight away at its own speed. Every target speed in the roster is run and averaged by how many shapers have it.
- He uses each ability once the target is in its range: W first (slows, and empowers Q), then whatever closes the gap (E, Q, R). E's second cast stuns for 0.75 s.
- The target's lane partner hits him for the whole 5 s window: the roster's average basic attack, plus ability damage (magic) at 1× that.
- Gank score = damage dealt (share of target Health) − 1 × Health lost (share of his own max Health).
- Level 3, recommended page: reaches the target after 1.38 s on average; by target speed: 370: 1.30 s / 56%, 380: 1.35 s / 56%, 385: 1.40 s / 56%, 390: 1.45 s / 56%, 395: 1.45 s / 56%, 400: 1.50 s / 56%.
- Level 6, recommended page: reaches the target after 1.38 s on average; by target speed: 370: 1.30 s / 70%, 380: 1.35 s / 70%, 385: 1.40 s / 70%, 390: 1.45 s / 70%, 395: 1.45 s / 63%, 400: 1.50 s / 63%.
- For comparison, the plain combo with Basko already in melee and the target standing still: level 3: 65%, level 6: 83% of target Health.

## Runner-up pages, one per metric
### Best for fastest clear (and walk to a lane)
![clear page](basko_page_clear.png)

- Page: Cooldown reduction % 1.6, Haste 8.1, Penetration 1.2, Power 6.9; passives: Ravager.
- In the sim: clear 204 s + 9 s walk to a lane = 213 s · Health left 485 · gank: deals 67% of the target's Health, loses 30% of his own (level 3: deals 60%, loses 32%; level 6: deals 74%, loses 27%).
- Against the recommended page: -1 s clear, -293 Health left, gank +4.4 points dealt / +7.2 points lost.
- Balanced score 0.246 vs 0.379 recommended: the cost of the trade-off is 0.134.

| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Piercing | blue | Penetration 1.2 | 1 | 2, 1 | Blue Celerity in blue |
| 2 | (unnamed) Power + Haste | one version | Power 2.5, Haste 2.5 | 0 | 0, 0 | Green Power in green, Green Power in any, Green Power in any, Blue Celerity in blue |
| 3 | Spiritstone of Haste (Square) | green | Haste 0.8 | 0 | 1, 0 | Green Power in green |
| 4 | Spiritstone of Haste (Square) | green | Haste 0.8 | 0 | 0, 2 | Green Power in green |
| 5 | (unnamed) Haste | one version | Haste 4 | 0 | 0, 3 | Blue Celerity in blue, Green Power in any, Green Power in any, Blue Celerity in blue |
| 6 | Spiritstone of the Ravager | passive | passive | 3 | 2, 0 | Green Power in any, Green Power in green, Green Power in green, Green Power in green |

### Best for most Health left
![hp page](basko_page_hp.png)

- Page: Armor 16, Health 88, Health regen /5 s 6.4; passives: none.
- In the sim: clear 240 s + 9 s walk to a lane = 248 s · Health left 845 · gank: deals 60% of the target's Health, loses 24% of his own (level 3: deals 54%, loses 26%; level 6: deals 67%, loses 23%).
- Against the recommended page: +35 s clear, +67 Health left, gank -2.0 points dealt / +1.8 points lost.
- Balanced score 0.332 vs 0.379 recommended: the cost of the trade-off is 0.047.

| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Stamina | red | Health 11, HealthRegen_per5 0.8 | 0 | 2, 2 | Red Armor in red, Red Armor in red |
| 2 | Spiritstone of Stamina | red | Health 11, HealthRegen_per5 0.8 | 1 | 0, 0 | Red Armor in red, Red Armor in red |
| 3 | Spiritstone of Stamina | red | Health 11, HealthRegen_per5 0.8 | 1 | 2, 0 | Red Armor in red, Red Armor in red |
| 4 | Spiritstone of Stamina | red | Health 11, HealthRegen_per5 0.8 | 1 | 0, 2 | Red Armor in red, Red Armor in red |
| 5 | Spiritstone of Stamina | red | Health 11, HealthRegen_per5 0.8 | 2 | 2, 2 | Red Armor in red, Red Armor in red |
| 6 | Spiritstone of Stamina | red | Health 11, HealthRegen_per5 0.8 | 3 | 0, 0 | Red Armor in red, Red Armor in red |
| 7 | Spiritstone of Stamina | red | Health 11, HealthRegen_per5 0.8 | 3 | 2, 0 | Red Armor in red, Red Armor in red |
| 8 | Spiritstone of Stamina | red | Health 11, HealthRegen_per5 0.8 | 3 | 0, 2 | Red Armor in red, Red Armor in red |

### Best for best gank trade
![gank page](basko_page_gank.png)

- Page: Power 20; passives: none.
- In the sim: clear 206 s + 9 s walk to a lane = 215 s · Health left 476 · gank: deals 72% of the target's Health, loses 28% of his own (level 3: deals 67%, loses 30%; level 6: deals 78%, loses 26%).
- Against the recommended page: +2 s clear, -302 Health left, gank +10.1 points dealt / +5.5 points lost.
- Balanced score 0.280 vs 0.379 recommended: the cost of the trade-off is 0.099.

| # | Stone | Version | Gives | Turn (¼ turns clockwise) | Box top-left (column, row) | Sparks |
|---|---|---|---|---|---|---|
| 1 | Spiritstone of Power (Triangle) | green | Power 1.7 | 0 | 0, 0 | Green Power in green, Green Power in green |
| 2 | Spiritstone of Power (Triangle) | green | Power 1.7 | 0 | 0, 2 | Green Power in green, Green Power in green |
| 3 | Spiritstone of Power (Triangle) | green | Power 1.7 | 0 | 2, 2 | Green Power in green, Green Power in green |
| 4 | Spiritstone of Power (Triangle) | green | Power 1.7 | 1 | 2, 0 | Green Power in green, Green Power in green |
| 5 | Spiritstone of Power (Triangle) | green | Power 1.7 | 2 | 0, 0 | Green Power in green, Green Power in green |
| 6 | Spiritstone of Power (Triangle) | green | Power 1.7 | 2 | 0, 2 | Green Power in green, Green Power in green |
| 7 | Spiritstone of Power (Triangle) | green | Power 1.7 | 2 | 2, 2 | Green Power in green, Green Power in green |
| 8 | Spiritstone of Power (Triangle) | green | Power 1.7 | 3 | 2, 0 | Green Power in green, Green Power in green |

## Items
### Start
- The page, the start and the ability order depend on each other, so the search went round until they agreed, then compared every start/order it met on the 40 best pages: Hunger + 1 consumables, order QEWQW: 0.391; Hunger + 1 consumables, order QEWQQ: 0.399.
- **Hunger + 1× Vitality Potion** (500 vim): clear 214 s, Health left 823, gank deals 62% / loses 22%, score 0.399
- Resilience + 3× Vitality Potion (500 vim): clear 222 s, Health left 786, gank deals 59% / loses 23%, score 0.351
- Life + 3× Vitality Potion (500 vim): clear 251 s, Health left 817, gank deals 59% / loses 24%, score 0.315
- Power + 3× Vitality Potion (500 vim): clear 231 s, Health left 673, gank deals 65% / loses 27%, score 0.301
- no item + 1× Flask of Prowess, 3× Vitality Potion (495 vim): clear 220 s, Health left 714, gank deals 59% / loses 27%, score 0.301
- no item + 1× Flask of Moxie, 4× Vitality Potion (485 vim): clear 251 s, Health left 823, gank deals 59% / loses 27%, score 0.298

### First back
- Vim at the first back: 1413 = 0 left from the start + 907 from creatures and the Hunter bonus + 506 passive income + 0 from the loadout.
- Judged on a second clear from level 5 at 5:16, and a level-5 gank.
- **Life, Might** (1280 vim): clear 152 s, Health left 1347, gank deals 73% / loses 11%, score 0.659
- Hunger, Might (1360 vim): clear 146 s, Health left 1247, gank deals 76% / loses 12%, score 0.642
- Resilience, Might (1280 vim): clear 152 s, Health left 1247, gank deals 73% / loses 9%, score 0.638
- Will, Might (1240 vim): clear 152 s, Health left 1247, gank deals 73% / loses 11%, score 0.625
- Time, Might (1320 vim): clear 146 s, Health left 1247, gank deals 73% / loses 14%, score 0.619
- Power, Might (900 vim): clear 152 s, Health left 1247, gank deals 73% / loses 13%, score 0.614

### Core (first two finished items)
- Judged at level 9, 11:00, 90 kills so far (for kill-stacking items).
- Best single items: Destruction 0.735, Decay 0.727, Strife 0.686, Supremacy 0.674, Vengeance 0.672, Divinity 0.671, Dominance 0.669, Hostility 0.668.
- **Destruction + Decay** (5700 vim): clear 120 s, Health left 1605, gank deals 167% / loses 8%, score 1.184
- Destruction + Dominance (6600 vim): clear 113 s, Health left 1285, gank deals 175% / loses 10%, score 1.145
- Destruction + Divinity (6300 vim): clear 111 s, Health left 1208, gank deals 178% / loses 11%, score 1.139
- Destruction + Strife (5400 vim): clear 124 s, Health left 1788, gank deals 147% / loses 6%, score 1.125
- Destruction + Supremacy (5700 vim): clear 115 s, Health left 1285, gank deals 170% / loses 8%, score 1.120

### Full build (six items)
- Judged at level 16, 25:00. Cost 19200 vim. The enemy in the gank has base stats only, so late-game numbers are generous.
- **Destruction, Divinity, Justice, Resonance, Dominance, Judgement**: clear 76 s, Health left 2197, gank deals 468% / loses 1%, score 3.285.
- How it was built: add Justice (1.342); add Resonance (1.8744); add Dominance (2.4108); add Judgement (3.0979); swap Decay -> Divinity (3.2848).
- What each item is worth: take it out and see what is lost:
  - without Destruction: score 2.335 (full 3.285), clear +5 s, Health left +0, gank dealt -152 points
  - without Divinity: score 2.562 (full 3.285), clear +6 s, Health left +0, gank dealt -115 points
  - without Justice: score 2.059 (full 3.285), clear +12 s, Health left -200, gank dealt -188 points
  - without Resonance: score 2.286 (full 3.285), clear +17 s, Health left +0, gank dealt -158 points
  - without Dominance: score 2.453 (full 3.285), clear +9 s, Health left +0, gank dealt -132 points
  - without Judgement: score 2.489 (full 3.285), clear +2 s, Health left -250, gank dealt -120 points

## Ability order
- Best: **Q > E > W > Q > Q** for levels 1-5, Uprising (R) at 6, 11 and 16; after 5 the ability with most points keeps getting them.
- Ranks: level 1: Q 1; level 2: Q 1, E 1; level 3: Q 1, W 1, E 1; level 4: Q 2, W 1, E 1; level 5: Q 3, W 1, E 1; level 6: Q 3, W 1, E 1, R 1.
- Next best orders (score): QEWQW 0.378, QEWQE 0.376, QEWWQ 0.371, QEWEQ 0.362, QWEQQ 0.359.
- Worst orders: EWEWW 0.156, WEWEW 0.149, WEEWW 0.149.

## The clear, camp by camp (recommended page and start)
- buff-fish-s: walk 31 s, fight 1:30 to 2:03, Health after 432, level 2
- fish-se: walk 4 s, fight 2:08 to 2:21, Health after 408, level 2
- fish-s: walk 7 s, fight 2:28 to 2:41, Health after 395, level 2
- fungus-ssw: walk 9 s, fight 2:51 to 3:03, Health after 493, level 3
- buff-fungus-sw: walk 3 s, fight 3:06 to 3:25, Health after 391, level 3
- fungus-wsw: walk 2 s, fight 3:28 to 3:40, Health after 510, level 4
- fungus-w: walk 5 s, fight 3:45 to 3:55, Health after 555, level 4
- ugger-w: walk 10 s, fight 4:04 to 4:15, Health after 634, level 4
- ugger-wnw: walk 10 s, fight 4:24 to 4:35, Health after 690, level 4
- buff-ugger-w: walk 5 s, fight 4:40 to 4:55, Health after 761, level 5
- Then 9 s on to the nearest lane.
- With recalls allowed (he recalls when the next camp would kill him): 0 recall(s), 213 s, died: False. Empty page: 0 recall(s), 247 s, died: False.
- Clear tactic picked by the sim: all in ("all in" = use the area abilities at once; "one by one" = only single-target until the other creatures are already fighting, so fewer creatures hit him at once).

## Assumptions, knobs, and what would change the answer
All knobs are in `tools/knobs.py`. Change one and run `python tools/run_all.py`.

### Rules taken as given
- Several passive stones per page are allowed if they fit, each at most once (Muzzy, checked in the game, 2026-12-19). Every socket needs a spark; sparks are unlimited; stone copies capped at `owned_in_screenshot`.
- % stones and % sparks multiply Basko's whole stat: base + level growth + flat loadout + flat items. Temporary buffs (jungle buffs, flasks, passives) are added after and are not multiplied.
- Loadout cooldown reduction multiplies the Haste cooldown: cooldown × 100/(100 + 0.6 × Haste) × (1 − CDR).
- Mastery is used as its average: +1% crit (200% damage) per point on basic attacks, +0.5% damage per point on abilities (not on Revolt's on-hit effects, patch 33).
- Hunter role on: +10% damage to creatures, heal 2.5% of the creature's max Health per kill, +7.5 vim per kill on average.
- Creatures fight back only once hit (patch 29). Creature damage = attack + its Power. Creatures are level 1 until 6:00.
- Walking goes around walls: shortest path on the terrain map (`images/map_dawngate_terrain_lanepushinggames.png`, lined up with the map data's coordinates; table in `results/terrain_paths.json`). The clear ends at the nearest lane middle.
- Unbreakable's shield: per chained enemy per second, 33% vs creatures, lasts 2 s, capped.
- Onslaught: second cast ready 0.5 s after the first, for 4 s; cooldown from the first cast.
- Uprising works on shapers only; its damage grows from full to 25% target Health.
- Gank target: the 35-shaper average base Health/Armor/MR at that level, no items. Damage keeps counting past 0 Health so strong pages still differ.
- Scoring run: Basko never recalls and can't die, so 'Health left' can go below 0, which says how short he was. The realistic run with recalls is shown above.

### Knobs (not in the data; our picks)
- Starting vim: 500. Passive income: 100 vim/min.
- Experience to level up: 280, 380, 480, 580, 680, 780... (one side's clear = 1,875 XP).
- Rank cap (rank ≤ (level+1)/2): True. Ultimate at level 6.
- Cast time 0.25 s; creature first swing 0.75 s; recall channel 8.0 s.
- Gank: reveal gap 500 units, target reacts after 0.5 s, window 5.0 s, 2 enemies near, partner ability damage 1× basic attacks, Health lost weighted 1; levels [3, 6].
- Share of walking in tall grass: 25% (only Adventurer cares).
- Level-scaled passive text ("5-14 by level") is stretched over levels 1-20.
- Weights: {'clear': 1.0, 'hp': 1.0, 'gank': 1.0}. Underdog mode: items_only.

### How much the answer depends on them
- **Starting vim** (best start at each amount): 300: no item + 5 consumables; 400: Resilience + 0 consumables; 500: Hunger + 1 consumables; 650: Hunger + 4 consumables; 800: Resilience + 2 consumables; 1000: Hunger + 5 consumables.
- **Underdog** ("whichever stat he has invested the most vim into"): the data does not say whether loadout stats count as vim. Both were run:
  - items only: boosts Power early and Power with the full build; early score 0.379, full-build score 3.285.
  - with loadout: boosts Power early and Power with the full build; early score 0.379, full-build score 3.285.
- **Top 8 pages re-ranked under other knobs** (finer time step; 0 = the recommended page; with today's knobs the order is [0, 1, 2, 3, 4, 6, 5, 7]). The top 8 are: 0: Warden, Armor 9, Cooldown reduction % 0.4, Lifedrain % 4, Power 3.2; 1: Warden, Armor 9, Lifedrain % 4, Power 3.5; 2: Warden, Armor 10, Lifedrain % 4, Power 3.2; 3: Warden, Armor 10.6, Lifedrain % 4, Power 2.8; 4: none, Lifedrain % 8, Power 6.4; 5: none, Armor 4, Lifedrain % 8, Power 4.8; 6: Warden, Armor 11.3, Lifedrain % 4, Power 2.4; 7: Ravager, Cooldown reduction % 0.4, Health 19.3, Lifedrain % 4, Power 7.1.
  - XP needed × 0.75: page 6 on top; order [6, 4, 0, 1, 2, 5, 3, 7]
  - XP needed × 1.25: page 4 on top; order [4, 5, 7, 1, 2, 3, 0, 6]
  - clear weight × 2: page 4 on top; order [4, 0, 1, 2, 3, 6, 5, 7]
  - Health weight × 2: recommended page still on top; order [0, 1, 2, 3, 4, 6, 5, 7] (unchanged)
  - gank weight × 2: page 1 on top; order [1, 2, 0, 3, 6, 4, 7, 5]
  - gank_reveal_gap_units = 300: recommended page still on top; order [0, 1, 2, 3, 4, 6, 5, 7] (unchanged)
  - gank_reveal_gap_units = 800: recommended page still on top; order [0, 3, 6, 2, 1, 4, 5, 7]
  - gank_reaction_s = 0.25: recommended page still on top; order [0, 1, 2, 3, 6, 4, 5, 7]
  - gank_reaction_s = 1.0: page 4 on top; order [4, 0, 1, 2, 3, 6, 5, 7]
  - enemy_ability_dps_ratio = 0.5: recommended page still on top; order [0, 4, 1, 2, 3, 6, 5, 7]
  - enemy_ability_dps_ratio = 2.0: recommended page still on top; order [0, 1, 2, 3, 6, 4, 5, 7]
  - gank_enemies_near = 1: page 4 on top; order [4, 7, 5, 0, 1, 2, 3, 6]
  - gank_enemies_near = 3: recommended page still on top; order [0, 1, 2, 3, 6, 4, 5, 7]
  - grass_fraction_of_travel = 0.0: recommended page still on top; order [0, 1, 2, 3, 4, 6, 5, 7] (unchanged)
  - grass_fraction_of_travel = 0.5: recommended page still on top; order [0, 1, 2, 3, 4, 6, 5, 7] (unchanged)

### Not modelled
- Where the tall grass is (no source marks it): a knob instead.
- Ally and vision effects of items (auras for allies, Brilliance, Tenacity, slows, Zealous Charge, Life Link, Lockdown, etc.) score 0. Rage's Furious Assault scores 0 because neither creatures nor the item-less target have bonus defences.
- In the gank: the target only runs (never fights back or uses a dash/slow of its own); the partner is never chained by W (so W's shield counts one enemy); no allies help, so Reaper only gets Basko's own kills; Basko moves and attacks at once.
- Money Pigs (spawn 3:30) are left out of the clear; Parasite not modelled.
- The XP curve, starting vim, recall channel and Onslaught recast timing are not in the data.
- Creature stats for the three buff monsters are flagged 'approximate' by the source.

