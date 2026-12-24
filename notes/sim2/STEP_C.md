# Sim 2.0 step (c): Desecrator + Viridian in the sim (2026-12-22)

Branch `dev/sim2-c`. Spec: `notes/sim2/kits.md` sections 3 and 4 (numbers from the game's own scripts).
No build searches run for them yet (main chat decides). The site is untouched.

## What was built
- **Desecrator** (`tools/desecrator.py` numbers, `sim.DesecratorEngine`):
  - His own base stats (530 Health, 20 Armor, 61 attack, 385 speed) and Haste 0.5 (cooldowns AND attack speed).
  - Every ability and his passive deal **magic** damage: they go through the target's Magic Resist, not its Armor (tested).
  - Passive Mindrot: a basic adds 12 + 3/level + 50% Power magic, **doubled on creatures** (30 at level 1), once per 5 s per target.
    So he spreads his basics: a creature whose 5 s timer is free first.
  - Q: every creature in the camp takes the big hit (90-290 + 80% Power) and is knocked up 0.75 s (no swings).
  - W: creatures swing 15-35% slower for 2 s (new small hook in the shared engine: "attack-speed slow").
  - E: lands **1 s after** the cast on the whole camp.
  - R (Deathfog): up to 3 clouds in 14 s (the casts share the window: about 0 / 7 / 13.9 s), % max Health a second, capped 125/200/275 a tick on creatures. Shapers only for now
    (knob `desecrator_r_camp_types` turns it on for buff camps / Parasite later).
- **Viridian** (`tools/viridian.py`, `sim.ViridianEngine`):
  - His own base stats (530 Health, 19.5 Armor, 59 attack, 395 speed), Haste 0.6 on cooldowns, 0.3 on attack speed.
  - Rage: 0 at spawn, +10 per basic and per knife hit. Out of combat it drains 4 a second and **each point heals him**
    (0.72 + 0.12/level + 1% Power).
  - Q knives: 2 held, a new one every 6 s (Haste shortens it), 0.75 s between throws; each knife makes its target take
    +5..15% more damage from him (2 stacks).
  - W: dash + speed; the next basic hits harder and **unlocks the second dash**; cooldown starts at the second dash.
  - E: 55-175 + up to 65-265 more by Rage, spends all Rage (and heals for it), pulls the knife back.
  - R: shapers only (no jungle use).
- **Wired in:** `sim.SHAPER_ENGINES` (so `run_clear`, the gank, the duel and the vim-value judges all take them),
  `search2.shaper_setup` (page, order, route; first back = none, like Basko and Salous), `sim2_picks.SHAPERS`.
  Checked once by hand: duel, gank and one vim-value judge job run for both.
- **Setups (my calls):**
  - Desecrator: his **Warden** page (a tank, like Basko/Salous), order **QEWQQ**, max Q > E > W (kits.md). Fastest of 4 tried (138.1 s; EQWQQ ties at 138.2 s).
  - Viridian: his **Ravager** page (physical damage that ramps in long fights, like Petrus), order **QEWEE**, max E > Q > W.
    Fastest of 5 tried (159.5 s; kits.md's Q W E start: 169.8 s).
  - Both use the route every other shaper uses (Basko's 10 camps), then their own pigs.
- **Tests:** `tools/tests/test_sim2_shapers.py`, 18 tests (156 pass in all). The old four shapers' clears are unchanged
  (same numbers before and after the engine changes).

## First clear (sim, level 1 start, 10 camps + own pigs)

| Shaper | Page | Order | Fights, 10 camps | Pigs | Lowest Health | Health at the lane | First back (time, vim) |
|---|---|---|---|---|---|---|---|
| Petrus | Ravager | EQWQQ | **100.7 s** | 16.7 s | 462 | 497 / 851 | 5:18, 1672 |
| Freia | Duelist | QEWQQ | 115.0 s | 14.8 s | 270 | 298 / 860 | 5:26, 1693 |
| Desecrator | Warden | QEWQQ | 138.8 s | 20.6 s | 480 | 645 / 876 | 6:01, 1783 |
| Basko | Warden | QEWQQ | 142.2 s | 19.6 s | 527 | 764 / 858 | 6:03, 1786 |
| Salous | Warden | WQWEW | 146.7 s | 14.2 s | 421 | 671 / 858 | 6:38, 1878 (his route is longer) |
| Viridian | Ravager | QEWEE | 159.5 s | 22.8 s | 558 | **870 / 870** (full) | 6:21, 1833 |

- **Desecrator camp by camp (s):** buff-fish-s 23.4 · fish-se 13.1 · fish-s 16.6 · fungus-ssw 13.1 · buff-fungus-sw 13.2 ·
  fungus-wsw 15.2 · fungus-w 9.2 · ugger-w 11.3 · ugger-wnw 11.3 · buff-ugger-w 11.9 · pigs 20.4.
  - About Basko's speed. His passive is a big share: ~2650 of ~20800 damage.
- **Viridian camp by camp (s):** buff-fish-s 28.1 · fish-se 18.4 · fish-s 18.3 · fungus-ssw 15.5 · buff-fungus-sw 17.2 ·
  fungus-wsw 14.5 · fungus-w 12.0 · ugger-w 12.3 · ugger-wnw 12.3 · buff-ugger-w 11.1 · pigs 22.8.
  - The slowest of the six (little area damage; the wiki's 0.3 basic ratio), but the healthiest:
    Rage drained on every walk heals him ~1100 Health over the clear, so he reaches the lane full.
- First back = when the second loop recalls (no buys), and the vim he holds then.

## Review fixes (2026-12-22, after an independent review; 158 tests)
- Deathfog never cast its 3rd cloud (each recast waited for the last cloud to end, so the 3rd fell past 14 s). Now the casts left share the rest of the window. Test: `test_desecrator_r_casts_three_clouds_in_14_s`.
- Q with one target allowed hit the first creature in the list (and woke a calm one). Now it hits the angry one. Test: `test_desecrator_q_one_by_one_hits_the_angry_creature`.
- Q and E cooldowns now start 0.1 s into the cast (kits.md), and Deathfog clouds no longer carry into the next fight.
- Effect on his first clear: fights 138.1 -> 138.8 s, Health at the lane 633 -> 645, first back 6:01 with 1783 vim. Other five shapers unchanged.

## UNSURE numbers (not in the extracted game scripts)
- Deathfog's per-tick cap (125/200/275 vs creatures) is applied to the raw number, before Mastery, Vanguard and Hunter +10%, so a tick can land a little above it. Where the game applies the cap: not known.
- E's slow zone lasts 3 s after the 1 s root (4 s from the landing). kits.md "the zone then stays 3 s" could also mean 3 s from the landing. Only matters in gank chases.
- **Desecrator's basic attack** (script missing): 61 + 2.85/level, Power ratio 0.8, 1.5 s, +2.4% attack speed a level,
  Haste -> attack speed 0.5 are the wiki's. Assumed physical, like every melee basic. No wind-up.
- **Mindrot's 5 s per-target limit on creatures**: the logic sits in the missing basic script (wiki says every target).
- **Viridian's basic attack** (script missing): 59 + 2.6/level, **ratio 0.3** (looks low), 1.5 s, +2.6% a level, Haste -> attack speed 0.3.
- **Viridian's E** (script missing): 55-175 + 75% Power, cooldown 12-8, range 170 are the wiki's; the Rage bonus is
  assumed a straight line from 0 to 100 Rage; Haste coefficient assumed 0.6; wind-up assumed 0.25 s;
  "spending Rage heals" taken from the wiki text (knob `viridian_e_spend_heals`).
- Viridian starts with **2 knives** (assumed full; knob `viridian_knives_start`).
- Where Viridian's W bonus lands (on the basic itself here) and how long the dash locks him (0.4 s, the script's most).
- Desecrator's R: when the cooldown starts (after the 3rd cloud or the 14 s window), cloud landing 1.05 s after the cast.

## Guesses (play choices, each a knob)
- Desecrator's Q gives the big first-grave number to **every** creature (they stand in melee): `desecrator_q_big_hits`.
- Desecrator's W also delays a creature swing already under way (the attack-speed slow acts at once).
- Desecrator's E in a gank: the target is assumed still in the circle 1 s later.
- Viridian's knife goes to his basic target first, then shapers, then the smallest creature ("nearest" can't be read in a camp).
- **Viridian casts E at 40+ Rage** (`viridian_e_min_rage`), measured: full bar 171.2 s, 60 Rage 165.1, 40 159.5, 30 158.5,
  0 167.9. Waiting for a full bar wastes E's cooldown; 20-40 is a flat best band.
- Not modelled: Desecrator's silence on shapers, Viridian's knife amp on Vanquish (the game probably applies it).

## Spotted on the way (not changed)
- `FreiaEngine.stats()` builds her stats without the shared Defiance branch, so **Defiance's +50% cooldown cut under 25%
  Health never switches on for Freia**. Small (only matters with Defiance under 25%). The new engines use a shared
  `Engine.BASE_STATS` hook instead, so they keep it. Fix later = give Freia `BASE_STATS = fr.BS` and drop her overrides.
- `data/suggested_builds.json` (the game's suggested builds) now has Desecrator and Viridian rows from their OpenDawngate wiki pages:
  - Desecrator: core Equilibrium, Oppression, Decay; offence Chaos, Adamance; defence Subjugation, Rebirth (wiki start Life + potion).
  - Viridian: core Conquest, Passion, Divinity; offence Rage, Adamance; defence Subjugation, Defiance (wiki start Power + potion).
  - The sim still starts everyone on Resilience + 3 potions (the file's shared start); the wiki starts are kept as `wiki_start`.

## What a logged real clear from Muzzy should check
- **Desecrator** (same route, Warden page, QEWQQ):
  - Basic damage at level 1 (61?) and whether it shows as physical.
  - The Mindrot hit on a creature: 30 at level 1 (33 with Hunter)? Once per 5 s on EACH creature, or once per 5 s in all?
  - Q's number on each creature of a camp (90 -> 99 with Hunter at rank 1): all of them, or only the near ones?
  - Camp times vs the list above (buff-fish-s 23.4 s first).
- **Viridian** (same route, Ravager page, QEWEE):
  - Basic damage at level 1 (59?) and with a Power item (ratio 0.3 or 1.0?): the biggest open number.
  - Knives held at the start (2?), and E's damage at full Rage vs half Rage.
  - Does E's Rage spend heal him? How fast Rage drains after a camp (4 a second = empty 25 s after a full bar)?
  - Health at each camp: the sim says the Rage drain heals him to full before the lane.
