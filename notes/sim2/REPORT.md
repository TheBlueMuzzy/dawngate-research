# Sim 2.0: overnight research report (2026-12-23 morning)

Branch `dev/ground-truth`. The live site is untouched. Detail is in the five notes beside this file:
- `items_economy.md`
- `kits.md`
- `map_vim.md`
- `loadouts.md`
- `outside_research.md`

## 1. What we now know

### Items: every price follows one rule
- **Price = stats × a fixed vim rate + a budget for the passive.**
  - No recipe fee, no completion bonus.
  - Eight pure-stat items cost exactly their stats.
- **Exact rates:** Power 30, Haste 30, Mastery 60, Penetration 40, move speed 60 per 1%.
- **Close but not exact:** Health ~2, Armor ~15, MR ~10, Lifedrain ~45 per 1%.
- **Passives are priced in 150-vim steps.** Some are priced as plain stats:
  - Guard Break = 30 Penetration.
  - Rising Hunger = 35 Power.
- **Basko's Underdog** has its own stat-price table. It's an older or weighted list, so only Underdog uses it.
- **Best value for a jungler:**
  - Might (Soul Collector)
  - Integrity/Order (Toughness vs creature hits)
  - Equilibrium
  - Conquest
  - Voracity
- **Worst value for clears:** Insight, Hope, Furor, Duress.

### Loadouts are on the same vim scale
- A full page of stats is worth about 900 vim at item prices. Mastery is the most expensive stat per cell.
- A passive stone costs about 200-300 vim of stats given up; Duelist costs about 480.
- The asset files swap some passive names: the live "Ravager" is the file's Berserker, and so on.
- **Ravager is the best jungle passive.**
  - It ramps on any damage, camps included: 1 stack at once, then +1 per second up to 10.
  - Worth about 340-650 vim, against about 220-270 vim of stats given up.
  - Next best: Duelist (only for basic-attack shapers like Freia), then Warden, then Outrider.

### Kits: all six now read from the game's scripts
- Internal names: Salous = Penitent, Viridian = DeepOne.
- Desecrator and Viridian are fully specced and ready to build.
- How each clears:
  - **Basko:** all-round AoE (area damage).
  - **Salous:** best burst AoE.
  - **Petrus:** spin AoE, plus Q melting big creatures.
  - **Freia:** single-target bleed that ramps.
  - **Desecrator:** front-loaded AoE stuns, double damage to creatures, a strong Parasite tool from level 6.
  - **Viridian:** single-target and ramping; leftover Rage heals him between camps.

### Map and vim timing (game data, checked against your 3 matches)
- **Camps:**
  - Camps spawn at 1:30. Small camps respawn 3:00 after a clear, buffs after 5:00.
  - A buff lasts 150 s, so your own buffs are up only half the time.
  - Pigs spawn at 3:30, then every 5:00.
- **Camp growth:** creatures level up from 6:00. By 15:00 a camp has 78% more Health but pays only 9% more vim. Late camps are worse value.
- **Your vim:**
  - About 450-490 vim a minute at most from farming.
  - First back about 4:35 (one advanced item).
  - 1st legendary about 7:00-8:00, 2nd about 12:00-15:00 without kills.
- **Parasite:**
  - Attackable from 5:00. Gains a level every 30 s up to 14:30.
  - Health 4000 → 8275. Pays 150 → 245 vim to every teammate.
  - It fights only its attackers on the fan server (2014 data: anyone within 27 m; STEP_D.md), and evolves at 15:00 and 25:00.

## 2. What the sim gets wrong today, by impact
1. **Spirit Well income is missing.** Every first back is about 140 vim too low, and pigs are switched off (+177 vim). Every buy time is late.
2. **Three cooldowns start at the wrong moment.** Basko E and Salous Q should start after the recast or window, like the Freia fix tonight. Basko gets one empowered Q per W/E/R cast, not every Q for 3 s.
3. **No Parasite, no creature levelling after 6:00, no kill or assist vim.** The second loop ignores camp respawns.
4. **Smaller loadout misses:**
   - Ravager starts at 1 stack (the sim starts at 0).
   - Warden's shield refills 10 s after the last hit.
   - The grass knob is 25%; real grass is 1-4% of jungle walking.
5. **Still unsure; these need the real-engine test bench:**
   - The Haste → cooldown formula and its 0.4 cap.
   - Whether Rage pierces creature defences.
   - The exact Armor/MR vim rates.

## 3. Sim 2.0: the design (my engineering call)
- **One currency.** Every stat, item passive, loadout passive and kit difference gets a vim value.
  - A passive's real worth = run the sim with it, then with the same vim in raw stats instead.
  - That says, per shaper, whether a passive beats its price.
  - It's also how "attack speed / on-hit Freia"-style goals get judged fairly.
- **Score power over time, not finished builds.** Vim arrives gradually: about 4:35, 7:30 and 13:00 for the first three buys. A build is judged on how strong it is at each buy, weighted by game time.
- **The first clear as a decision tree.** After each camp:
  - The choices: keep clearing, gank, take a pig or Parasite, or go back.
  - Search the tree on routes, opening skill order and page together.
- **Two-stage search, so permutations stay affordable.**
  - Stage 1: a fast estimate ranks thousands of builds and pages.
  - Stage 2: the full sim runs only on the best ~50.
- **Robustness.** Each finalist plays a grid of games:
  - Enemy damage 70/30, 50/50, 30/70 physical/magic.
  - Enemy behind, even or ahead.
  - Your buys earlier or later.
  - Plus random rolls.
  - Pick: the build that's best in the most games. A 4th, 5th or 6th item is "confident" when it wins at least 70% of games; otherwise you get the two options and when each wins.
- **Playstyle layer (makes guides interesting, not just correct):**
  - Each build gets a one-line identity (e.g. "spin-to-win tank", "bleed duelist") and its power spikes (the minutes it's strongest).
  - Builds that stack one stat to extremes or win through a gap in the sim are flagged.
  - When builds score about the same, the one with the clearer playstyle wins.
- **Goal presets** live in a JSON file you can edit (e.g. "on-hit sustain Freia" = an item filter + what to judge).

## 4. What I still need
- **A real-engine test bench** (option 3): your host's Lua probes, to measure Haste, Rage vs creatures and the Armor/MR prices first-hand.
- **Archived patch notes before 37.1**, opened by you in a browser (the Wayback Machine blocks my fetches). They would pin the Armor/MR prices and the old Hunter values.
- **One clear each on Desecrator and Viridian**, the same way as Petrus match 4, to check their new code against real play.

## 5. Questions for you
1. Scaling Petrus: buy Justice before Decay? Same items; score 1.31 → 1.51. My pick: yes.
2. Burst Petrus: move Conquest from 3rd to 4th? Kill at level 11 drops 3.9 → 2.9 s. My pick: yes.
3. Build order for Sim 2.0. My pick: the economy fixes first (wells, pigs, the three cooldowns). Then the vim-value layer and the search engine. Then Desecrator and Viridian. Then Parasite.
