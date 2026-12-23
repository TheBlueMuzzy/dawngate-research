# Plan — best Hunter (jungle) loadout pages: Basko first

Muzzy, 2026-12-19: "I want to start with Basko, as a test." Stone data confirmed ("yes as far as I can tell").

## Why Basko is a good test
- Basko has no resource: his abilities cost nothing and are limited only by their cooldowns, so Haste/CDR is pure uptime.
- His W, Unbreakable, chains jungle creatures too: damage over time to everything within 500 range, plus a shield (only 33% as strong against creatures).
- His Q, Revolt, has a 3 s cooldown and hits much harder right after another ability.
- His passive, Underdog: below 50% Health, +35% of whichever stat he has spent the most vim on, for 5 s. Loadout stats aren't bought with vim, so the loadout probably doesn't change which stat it picks; we check this.
- The Hunter role: +10% damage to creatures, a heal of 2.5% of the creature's max Health per kill, and a 25% chance of +30 vim per kill.

## Steps
1. **Page solver.** The page is 4 × 4 cells, cut into 64 quarter-cell triangles. Stones turn in quarter-turns and never flip, and they can't overlap. A stone counts only when every socket holds a spark of its colour (a tri-colour socket takes any). The solver lists every legal page, keeping only the best one for each mix of stats. Max one passive per page (to check).
2. **Basko jungle sim.** Basko at levels 1–6 with his starting items:
   - clears the real camps (`jungle.json` stats), using his ability order and cooldowns
   - measures time to clear a camp, Health left after a full clear, and burst damage on an enemy shaper (a gank)
3. **Score every page** with the sim and rank them. Show the top pages as pictures on the 4 × 4 grid, with the stat totals and the reason each one wins.
4. **Item builds.** The same sim with the items from `items.json`: starting buy, first back, full build.
5. Check in game: Muzzy builds the top page and clears the jungle with it. Does it feel right?

## Decisions (2026-12-19)
- Muzzy: "I need Build and loadout" (both items and loadout page) and "I don't want you to use the internet to find suggestions or ideas. I want you to analyze everything and determine it yourself." So: no web, only our data plus our own solver and sim.
- "Best": he didn't pick, so Claude's pick stands: a balance of clear speed, Health left after a full clear, and gank burst. Each metric's own winner is also shown.
- Muzzy checked in game (2026-12-19): "yes, if they can fit" (several passives on one page are allowed if they fit). "every socket MUST have a spark. if a shape doesn't have all the spark slots filled, it doesn't turn on the stone." There is no other spark limit.
- Applied (2026-12-19): the solver takes any set of passive stones that fits without overlap, each at most once (each is owned once); the old "at most 1 passive" rule is gone. Tests: `tools/tests/test_board.py` (two passives that fit are legal, overlapping ones and the same passive twice are refused, the solver packs several different passives when they pay).
- Map data (2026-12-19, Muzzy's OK, raw game data only): `data/opendawngate_map-data.json`. It has camp, lane and base positions but no tall-grass shapes, so the share of walking in grass stays a knob. Walls come from `images/map_dawngate_terrain_lanepushinggames.png` (walking distances go around them).

## Ideas
- 2026-12-23 — Live coach: an app that watches Muzzy's match and suggests the next item, when to back for buying, when to go for a milestone (Parasite, a spirit well), in response to the enemy team's state. Heavy sims run ahead of time into tables; the live part only looks up + a few quick sims (<1 s). First hurdle (Muzzy: "a biiiig next step, and highly dependent on the first hurdle - getting info out of the game"): do self-hosted match logs (dgsim.log, matchrec_*.txt) fill in live? Then a replay test (advice minute by minute on a finished match) before anything live.
- 2026-12-23 — Matchup builds (after step g): the build search's duel enemy = the real enemy team (e1/e1b kits, the 40-comp sampler), threat types (physical/magic, burst/steady, crowd control) as grid axes next to buy timing ±15% and damage mix; answer "what to buy vs this team" per shaper. Muzzy: "the perfect build for a character with order and timing being something that is mapped to their level, and quickly stress tested against a map state and enemy team state".
