# Sim 2.0 step (g): a basic build for all six junglers + the coach-basis tables (2026-12-23)

Branch `dev/sim2-c`.
- Built: 89e422a (item type tags, item pools, basic goals, swap / suggested / coach code, 29 tests) · 0e0f7c5 (the swap climb, 32 tests) · aed4fc8 (refreshed worth + worth table) · fc123bd (the 6 basic builds, the threat table) · 0f9d189 / bb5bc43 (this note, coach lookups).
- **Reviewed and fixed (g review, 2026-12-23/24)**: 6940397 · 5dbf6b9 · 0854a11 · 085a2b1 · 0a49ede · 52a5f23 · the commit with this text. What changed: "Review fixes" below. **Every number in "In one look" is the g-review re-run on the engine's Haste formula.**

## In one look
- **A basic build for all six**, from each jungler's own item pool, judged by the same fights (duel 1, gank 1, reach 0.25), on **the game's own Haste formula** (read from Dawngate.exe in the g review):

| Jungler | Basic build (when each is bought, on his tree curve) | grid mean | vs the suggested build | changed from step (g)? |
|---|---|---|---|---|
| Basko | Conquest 8:38, **Strife** 12:03, Ambition 14:58, Judgement 17:53, Ruin 21:07, Justice 24:41 | +0.161 | **+0.36** beats it | slot 5 Finesse -> Ruin (inside the tie: step g's build is +0.009 on the same judge) |
| Petrus | Judgement 7:16, Conquest 11:40, Fluidity 14:03, Ambition 17:08, Rage 19:52, Faith 22:57 | +0.159 | **+0.27** beats it | 4 items new (step g's Decay ... Rampancy is +0.009 on the same judge: inside the tie) |
| Salous | Judgement 8:03, Strife 11:49, Conquest 14:47, Ambition 17:45, Rampancy 20:23, Justice 24:01 | +0.124 | **+0.19** beats it | Fluidity out, Rampancy in; **+0.069 better** than step g's build (wins 100% of the grid by more than the tie) |
| Freia | Ambition 7:55, **Strife** 11:41, Equilibrium 14:40, Voracity 18:00, Judgement 21:00, Valor 24:20 | +0.066 | **+0.22** beats it | 4 items new; +0.024 better than step g's (inside the tie) |
| Desecrator | Destruction 8:50, Decay 12:28, Faith 15:26, Order 17:44, Oppression 20:43, Conquest 23:41 | +0.171 | **+0.19** beats it | **same as step g**: the re-search missed it (its own pick +0.082); the seed check put it back (+0.089) |
| Viridian | Conquest 8:24, Ambition 12:17, Creation 14:53, Subjugation 18:09, Betrayal 21:44, Equilibrium 24:40 | +0.157 | **+0.18** beats it | 5 items new; step g's build is +0.034 on the same judge (inside the tie; UNSURE) |

- "grid mean" = the score over 81 game states (3 enemy damage mixes x 3 enemy strengths x 3 timings x 3 sim steps). 0 = even with a shaper who spent the same Vim on plain stats. A tie is 0.04.
- **Every basic build beats the game's suggested build, everywhere on the grid**: in all 81 states, for all six (0 of 81 at or below the tie). By +0.18 to +0.36, 4 to 9 times the tie. Smallest single state: Viridian +0.067.
- **Bold** = a swap the climb took. Both take **Fluidity** out for **Strife** (Basko +0.095 on the grid, wins 94% of it; Freia +0.041, wins 43%). Fluidity is still in 4 of 6 search picks (not Salous's or Viridian's) and stays in Petrus's build.
  - The step (g) "why" (Haste piling up past a 67 cooldown cap) is **withdrawn**: the engine has no cap, and Freia's and Desecrator's step-g swaps happened with 0 Haste past it. The likelier reason is Strife's kill stacks (it grows after you buy it; see 5a).
- **Why the seed check is there**: stage 1 ranks builds by a quick worth estimate, not by fights, so it can rank a good build out before the fights ever see it. So every known build for the shaper is also played in the fights, and the best one wins if it's clearly better.
- **The re-search is not the last word.** On the same judge, step (g)'s old builds are within the tie for Basko, Petrus and Viridian, and clearly better for Desecrator. The stage-1 worth ranking can rank the best build out (winners' stage-1 ranks: up to 761,373 for Freia). So the climb's result is now checked against known-good builds (the seed check, "Review fixes").
- **Item worth, refreshed on the engine formula** (results/vim_values_g.json): Salous and Desecrator are now level 7 at 9:00 (was 8; slower clears). Biggest moves (basic goal): Viridian's Decay 1.03 -> 0.75, Desecrator's Conquest 1.25 -> 1.07, Basko's Resonance 1.13 -> 0.94.
- **The worth ranking (stage 1) predicts the fights badly on these big pools.** Rank correlation stage 1 vs stage 2: Basko -0.12, Petrus -0.08, Salous 0.00, Freia +0.06, Desecrator +0.25, Viridian +0.25.
- **Coach tables** (the start of the live coach):
  - (a) Worth per shaper and per goal: results/coach_worth.md. Now also **bought early, read late**: Strife, Decay and Prosperity grow after you buy them (Strife at 25:00: 0.58 bought then, 0.85 to 1.26 bought at 9:00).
  - (b) Each item vs each enemy kit and threat type: results/coach_threat.md. Re-run against a stronger enemy, so only **20 of 4,800 cells** are outside the measured ladder (was 210), each flagged.
  - **Faith is the answer to magic damage for all six**: +1,870 (Viridian) to +4,730 (Desecrator) Vim more against magic kits than against the average kit, now measured, not extrapolated. It's also the best against burst for all six.
  - **Equilibrium / Order answer physical damage** for all six (+1,127 to +1,848).
- **Old results unchanged**: with `DG_HASTE=old` the old picks path (`--fixed-route`, freia_onhit) is byte-identical to the code before the review, and so are the old goals' pools, legal builds and the default worth for all 6 (proof at the end). The old goals' stored results are on the old Haste and **must be re-run before /deliver** (results/OLD_HASTE.md).
- Tests: **431 pass** after the review (410 + 21). Code breaks: the review's 14 + 15 new (see "Review fixes").
- **For the Live Coach**: every table is keyed JSON with a schema note, read by a small tested lookup module (tools/coach_lookup.py). What each needs as game state, and what's still missing: "For the Live Coach" below.

## 1. What changed in the code
| piece | what | where |
|---|---|---|
| Item type tags | each passive's text -> tags (on-hit, ability-hit, burst, dot, aoe, sustain, anti-heal, shield, cc, shred, amp, mobility, cooldown, for-allies-only, ...). Each tag has its own words / patterns, "unless" phrases and a one-line why. Each tag on an item says which phrase made it | data/item_type_rules.json, tools/item_types.py -> data/item_types.json (88 items) |
| Item pools | per shaper: traits (melee, magic share, how much Haste turns into attack speed, sticks to a target), damage shares measured in a 15:00 duel, rules with a why, and for each dropped item the rules that dropped it | data/item_pools.json, tools/item_pools.py |
| Basic goals | basko_basic, petrus_basic, salous_basic, freia_basic, desecrator_basic, viridian_basic: pool "item_pools", judge duel 1 / gank 1 / reach 0.25, compared with the suggested build | data/goals.json |
| goal_pool | `pool: "item_pools"` reads the shaper's pool from data/item_pools.json. Old goals are untouched | tools/search2.py |
| vim_values mix | `vim_values(..., mix=None)`: None = the centre mix, as before; a mix gives the worth against physical-heavy / magic-heavy enemies | tools/search2.py |
| Suggested build | `suggested_build(sh)` = 3 core + 2 offensive + the 1st defensive, from data/suggested_builds.json. A goal with `live.suggested` compares with it | tools/sim2_picks.py |
| Basic builds | worth on his tree curve (the anchors at 9:00 / 15:00 / 25:00 moved to his levels), then `sim2_picks.run_goal` (the full two-stage method), then **the climb**. Every one-slot swap is judged at buy time. The swap that wins the whole grid by the most (and by more than the tie) is taken, then every swap is tried again (up to 4 rounds). The result and the suggested build are judged on the same grid | tools/basic_builds.py -> results/basic_builds/<goal>.json, results/basic_builds.md/.json, results/vim_values_g.json |
| Coach tables | (a) worth per shaper per goal, passive worth / passive price. (b) A recording fight books every hit (time, kind, damage) -> each enemy kit's profile -> groups; each item's Vim vs each kit and per group, relative to the average kit | tools/coach_tables.py -> results/coach_worth.*, results/coach_threat.* |
| Items page data | value / worth / goals / pool for all 6 (from coach_worth.json); type tags from data/item_types.json | tools/items_page.py (data only; not published) |
- The basic-build cache ignores changes to the report-only files (basic_builds.py, coach_tables.py, item_types.py, item_pools.py, items_page.py), so a report edit doesn't throw away hours of fights (`sim_code_hash`).

## 2. The item pools (what each jungler can build from)
| Jungler | basics / abilities (15:00 duel) | pool | dropped, beyond the 4 everyone drops |
|---|---|---|---|
| Basko | 44% / 56% | 51 | Oppression (magic-only); Duress, Chaos, Resonance (caster stats) |
| Petrus | 25% / 75% | 44 | the on-hit items: Vengeance, Ruin, Finesse, Furor, Zeal, Fate, Voracity (his basics are a quarter of his damage); Oppression, Duress, Chaos, Resonance |
| Salous | 59% / 41% | 51 | as Basko |
| Freia | 68% / 25% | 51 | Divinity, Potency, Passion (pay only when abilities hit); Oppression. **Keeps** Duress, Chaos, Resonance: her Haste turns fully into attack speed |
| Desecrator | 41% / 59% | 52 | Duress, Chaos, Resonance. The only one who keeps **Oppression** (75% of his damage is magic) |
| Viridian | 44% / 56% | 51 | as Basko |
- Everyone drops Pestilence and Empathy (they help allies only, and a hunter is alone), Harmony (named), and Insight (it raises a ranged basic's range; all six are melee).
- The rules in plain words (each in data/item_pools.json with its why):
  - **Hunter alone**: a passive that only helps allies is worth nothing to him.
  - **Melee range**: "more basic attack range" items are for ranged shapers.
  - **Caster stats**: an item with no Power, Health, Armor or MR (only Haste / Mastery and a passive). It's dropped because the fights say so, not because Mastery does nothing for him (it's a damage stat for everyone: crit and overload). No swap of one of these into any slot of his basic build wins the grid by more than the tie (results/pool_swaps.json, see "Review fixes"). It's kept when Haste turns fully into attack speed (Freia).
  - **On-hit needs basics**: basics must be a third of his damage or more, and he must stick to a target (Muzzy on Vengeance).
  - **Ability items need abilities**: the same rule, for abilities.
  - **Magic-only boosts** need 40% magic damage.
- Pools are big (44 to 52 of 59 legendaries): the rules only remove clear misfits. There's no cut by worth (Muzzy: soft ranking, never a hard cut).

## 3. The six basic builds: how they were found
**g review re-run (engine Haste, 2026-12-23/24)**:

| Jungler | first back | search pick (two-stage) | its stage-1 rank (of 14.4 M) | swaps that win at the centre (that beat the tie) | climb |
|---|---|---|---|---|---|
| Basko | nothing | Conquest, Fluidity, Ambition, Judgement, Ruin, Justice | 3,544 | 41 (7) | Round 1: slot 2 Fluidity -> Strife, grid +0.095 (wins 94% of the grid): **taken**. Round 2: best Ruin -> Destruction +0.012: stop. Seed (step g's build) +0.009: inside the tie |
| Petrus | Life, Might | Judgement, Conquest, Fluidity, Ambition, Rage, Faith | 292 | 0 (0) | Best: Conquest -> Decay +0.022 (33%): stop. Seed +0.009: inside the tie |
| Salous | nothing | Judgement, Strife, Conquest, Ambition, Rampancy, Justice | 567,441 | 38 (0) | Best: Justice -> Faith +0.006: stop. Seed -0.069 |
| Freia | Hunger, Clarity | Ambition, Fluidity, Equilibrium, Voracity, Judgement, Valor | 761,373 | 14 (0) | Round 1: slot 2 Fluidity -> Strife, grid +0.041 (43%): **taken**. Round 2: best Valor -> Faith +0.010: stop. Seed -0.024 |
| Desecrator | nothing | Conquest, Strife, Fluidity, Faith, Equilibrium, Judgement | 2,874 | 16 (1) | Best: Conquest -> Equilibrium +0.003: stop. **Seed (step g's Destruction, Decay, Faith, Order, Oppression, Conquest) +0.089, wins 96% of the grid: taken**; its own best swap Conquest -> Equilibrium +0.003: stop |
| Viridian | nothing | Conquest, Ambition, Creation, Subjugation, Betrayal, Equilibrium | 12,421 | 21 (0) | Best: Betrayal -> Voracity +0.018: stop. Seed +0.034 (36% of the grid): inside the tie |
- "Seed" = step (g)'s final build for that shaper, played on the same grid (results/basic_builds/seeds.json). See "Review fixes" 1.
- **Every known build as a seed** (pass 3c, 2026-12-24; the main chat's call): step (g)'s pass 1 / pass 2 picks and finals, this run's search pick, the game's suggested build (made legal where it broke the goal's rules), and the live guide builds for Basko, Petrus and Freia. Each plays the same 81-state grid; the margin is vs the climbed build (+ = the seed is better; the tie is 0.04):

| Jungler | best seed (margin) | the other seeds | result |
|---|---|---|---|
| Basko | step g final +0.009 | step g pass 1 pick -0.081, this run's search pick -0.095, live guide (his build: Justice, Ambition, Subjugation, Rebirth, Conquest, Momentum) -0.255, suggested -0.361 | inside the tie: climbed build kept |
| Petrus | step g final +0.009 | live tab burst -0.017, live tab armor -0.025 (Vengeance made Conquest), live tab scaling -0.094, suggested -0.256 (Preservation made Conquest) | inside the tie: kept |
| Salous | step g final -0.069 | suggested -0.191 (Preservation made Conquest) | kept |
| Freia | step g final -0.024 | this run's search pick -0.041, step g pick -0.077, live guide (Voracity, Ambition, Creation, Justice, Zeal, Rebirth) -0.143, suggested -0.215 | kept |
| Desecrator | **step g final +0.089** | step g pick +0.017, suggested -0.070 (Chaos made Destruction) | **step g's build taken** (its own climb found no swap past the tie) |
| Viridian | step g final +0.034 | step g pick -0.030, suggested -0.176 | inside the tie: kept |
- So the seeds change only Desecrator. No live guide build or suggested build comes near the basic builds (-0.017 to -0.361). The closest is Petrus's live burst tab (-0.017, inside the tie).
- Made legal: an item that breaks the goal's rules (outside the pool, or sharing a unique passive with an earlier item) is swapped for the legal item of best worth (tools/basic_builds.py make_legal). The suggested build's own score in section 4 is still the build as written.
- Freia's slot-2 Strife swap won only 0.041 on the grid, just past the tie; Freia's step-g Fluidity -> Decay slot-1 swap isn't there any more (Decay's worth dropped on the engine formula).
- Swaps from the FINAL build that beat the tie: none, for any of the six (results/basic_builds.json `winning_swaps_from_basic_build`).
- Dropped items (pool rules) swapped into every slot of every final build: none beats it (best -0.0002, Basko's Ruin -> Resonance). results/pool_swaps.json.

Step (g)'s first pass (old Haste, kept for the record; superseded):
| Jungler | first back | search pick (two-stage) | its stage-1 rank (of 14.4 M) | swaps that win at the centre (that beat the tie) | climb |
|---|---|---|---|---|---|
| Basko | nothing (all into legendaries) | Conquest, Fluidity, Ambition, Judgement, Finesse, Justice | 2,078 | 42 (9) | Round 1: slot 2 Fluidity -> Strife, grid +0.090 (wins 99% of the grid): **taken**. Round 2: best is Justice -> Order -0.000: stop |
| Petrus | Life, Might | Decay, Conquest, Fluidity, Faith, Order, Rampancy | 2,585 | 8 (0) | Best: slot 3 Fluidity -> Judgement, grid +0.035 (wins 40%): inside the tie, stop |
| Salous | nothing | Judgement, Conquest, Fluidity, Strife, Ambition, Justice | 72,475 | 11 (0) | Best: slot 3 Fluidity -> Destruction, grid +0.033 (25%): inside the tie, stop |
| Freia | Hunger, Clarity | Fluidity, Ambition, Faith, Strife, Equilibrium, Judgement | 168 | 18 (2) | Round 1: slot 1 Fluidity -> Decay, grid +0.046 (57%): **taken**. Round 2: best is Strife -> Rampancy +0.020: stop |
| Desecrator | nothing | Destruction, Fluidity, Faith, Order, Oppression, Conquest | 20 | 20 (2) | Round 1: slot 2 Fluidity -> Decay, grid +0.068 (84%): **taken**. Round 2: best is Conquest -> Equilibrium +0.002: stop |
| Viridian | nothing | Conquest, Fluidity, Ambition, Equilibrium, Faith, Judgement | 447 | 57 (8) | Round 1: slot 2 Fluidity -> Decay, grid +0.083 (78%): **taken**. Round 2: best is Conquest -> Destruction +0.011: stop |
- The method is Muzzy's: "choose from the most efficient items for that shaper, and cross reference that choice with the state of the game and the fights to determine if it should be a different item in that slot, at that time."
  - **Stage 1** ranks every legal build by worth on his own curve. It's a soft ranking: it keeps the 20,000 best sets by an order-free estimate.
  - **Stage 2** judges the best of them in real fights, plus a random check sample. The pick has to hold up across the 81-state grid.
  - **The swap**: every item in every slot is tried at the time he buys it, and judged both over the whole game and at that buy. The winning swaps go on the grid. One that wins the grid by more than the tie is taken.
- **Every winning swap** (slot, buy time, old -> new, margin vs the tie) is in results/basic_builds.md, one table per shaper. The swaps that beat the tie (step g, old Haste; the re-run's are in the table above and in basic_builds.md):
  - **Basko**, slot 2 (11:44): Fluidity -> Strife +0.092 (at that buy +0.084), Valor +0.072, Decay +0.065, Destruction +0.062, Rampancy +0.055, Passion +0.045, Preservation +0.043, Voracity +0.040, Vengeance +0.040. **All 9 are the Fluidity slot.**
  - **Freia**, slot 1 (6:31): Fluidity -> Conquest +0.055 (at that buy +0.226), Decay +0.050 (+0.251). Conquest wins at the centre; Decay wins more of the grid (+0.046 vs +0.043).
  - **Desecrator**, slot 2 (11:49): Fluidity -> Decay +0.069, Strife +0.051.
  - **Viridian**, slot 2 (11:38): Fluidity -> Decay +0.081, Strife +0.079, Vengeance +0.062, Valor +0.053, Destruction +0.052, Betrayal +0.051, Creation +0.051, Voracity +0.047.
  - **Petrus, Salous**: none beat the tie (best +0.034, +0.023).
- "At that buy" can disagree with the whole game. Basko's Fluidity -> Valor loses at 11:44 (-0.040) but wins over the whole game (+0.072): it pays off later. The coach needs both: what's best now, and what pays off by the end.

## 4. Basic build vs the suggested build (same judge, same grid)
**g review re-run (engine Haste)**:

| Jungler | suggested's grid mean | basic - suggested | worst of 81 states | search pick - suggested |
|---|---|---|---|---|
| Basko | -0.200 | **+0.361** | +0.235 | +0.266 |
| Petrus | -0.114 | **+0.273** | +0.164 | +0.273 |
| Salous | -0.069 | **+0.194** | +0.133 | +0.194 |
| Freia | -0.150 | **+0.215** | +0.155 | +0.174 |
| Desecrator | -0.018 | **+0.188** | +0.111 | +0.099 (9 of 81 states inside the tie) |
| Viridian | -0.019 | **+0.176** | +0.067 | +0.176 |
- Where the suggested build is ahead: nowhere, for all six.
- Desecrator's re-searched pick (+0.099) was the one weak margin; the seed check replaced it.

Step (g)'s first pass (old Haste, superseded):
| Jungler | suggested (3 core + 2 offensive + 1st defensive) | its grid mean | basic - suggested | where the suggested build is ahead |
|---|---|---|---|---|
| Basko | Glory, Rebirth, Subjugation, Adamance, Betrayal, Faith | -0.185 | **+0.341** | nowhere |
| Petrus | Adamance, Stability, Subjugation, Preservation, Judgement, Passion | -0.126 | **+0.281** | nowhere |
| Salous | Vengeance, Passion, Betrayal, Ambition, Adamance, Preservation | -0.104 | **+0.162** | nowhere |
| Freia | Adamance, Ambition, Ruin, Betrayal, Finesse, Rebirth | -0.159 | **+0.198** | nowhere |
| Desecrator | Equilibrium, Oppression, Decay, Chaos, Adamance, Subjugation | -0.034 | **+0.186** | nowhere |
| Viridian | Conquest, Passion, Divinity, Rage, Adamance, Subjugation | -0.047 | **+0.222** | nowhere |
- The search's own pick (before the swaps) beats the suggested build too: Basko +0.25, Petrus +0.28, Salous +0.16, Freia +0.15, Desecrator **+0.118**, Viridian **+0.138**. (Corrected in the g review: this line said Desecrator +0.17 and Viridian +0.22; the stored step-g results are +0.118 and +0.138.)
- Where the gap comes from (at each buy, centre state): mostly the **gank**, around 11:00-16:00. The suggested builds open with defensive or slow items (Glory, Adamance) and lose ganks there by -0.3 to -0.8. The basic builds win them by +0.4 to +0.97. By the 6th item the gap narrows: Basko's suggested build climbs back to even (+0.001), but his basic build is still at +0.198.
- The suggested builds for Petrus and Salous aren't legal builds under the goal's rules, and Desecrator's holds Chaos, which is outside his pool. Each was judged anyway, as written.
- The judge wasn't tuned for this. Duel 1, gank 1, reach 0.25 was set before any run.

## 5. Coach tables
### (a) Worth per shaper: results/coach_worth.md / .json
- One row per item per shaper. For each of his goals:
  - efficiency = (stat price + passive worth) / price;
  - verdict: under / on / over (band 0.1);
  - passive worth, and **passive worth / passive price**;
  - the passive's worth split by judge (duel / gank / kill / clear HP / reach).
- Worth is per shaper and per goal, never one number. Decay, for example (step g, old Haste): 0.85 for Basko, 0.91 for Petrus, 0.81 for Salous, 0.12-0.79 for Freia (by goal), 0.77 for Desecrator, 1.03 for Viridian (0.75 on the engine formula).
- How to read it: efficiency under 0.9 = he pays too much for it (over-costed for him). Over 1.1 = a bargain (under-costed). Basko's bargains: Conquest 1.32, Destruction 1.25. Reach adds 0 passive worth for every item at the 3 anchor times.
- Strife rates "under" (0.58) on its basic goal for every shaper. **Corrected in the g review**: that 0.58 is a measuring artefact, not what the item does. The worth read each moment's item as bought at that same moment, so a passive that grows with kills after you buy it (Strife, Decay, Prosperity) had no stacks yet. The step (g) text said "its stats fit a build that's already at the Haste cap"; that was wrong (and the engine has no such cap).
  - The table now also keeps the item bought at an earlier moment and read at a later one (`by_bought`, `to_end`). Strife at 25:00: 0.58 bought then, **0.85 (Basko) to 1.26 (Salous)** bought at 9:00. Only Strife, Decay and Prosperity grow this way.
  - Why Strife won Basko's Fluidity slot in step (g): most likely its kill stacks from 11:44 on (Soul Master), which the whole-game fight sees and the bought-then worth didn't.

### (b) Item value vs the enemy's threat: results/coach_threat.md / .json
- **g review**: re-run on the engine Haste, with the enemy kit **+5,700 Vim stronger** and the Vim ladder up to 12,000 (was 6,000), so the duel margins stay inside what's measured. Now **20 of 4,800 item-vs-kit cells** fall outside the ladder (2 above it, 18 below, none at the duel's ceiling of 1.0); before, 210 were extrapolated (105 above, 105 below). Each such cell, and every group number that uses one, is marked **(e)** in coach_threat.md and `extrapolated` in the JSON (`coach_lookup.threat_value(..., with_flag=True)`).
- **Modelled**: a 1v1 duel at 15:00 (level 11) against each of the 16 enemy kits, with its real abilities, damage types and crowd control on him. Also the average enemy at the physical-heavy and magic-heavy mixes (data/damage_mix.json).
- **Not modelled (assumed or left out)**: team fights; several enemies at once; enemy items beyond plain stats; skill-shot misses (every ability lands in a duel); the enemy jungler's own build.
- The threat groups come from each kit's measured damage on our six:
  - **physical / magic**: 70% or more of one type.
  - **burst / sustained**: the third of kits with the biggest / smallest share of damage in the first 3 s. It's a relative cut: every kit opens with its abilities, so a fixed line put nearly all of them in "burst".
  - **cc_heavy**: 1.5 s or more of hard crowd control.
- Who's in each group (re-measured on the engine formula; see coach_threat.md for the list):
- Step (g)'s groups (old Haste):
  - Burst: Amarynth, Dibs, Faris, Mikella, Mina, Nissa.
  - Sustained: Cerulean, Desecrator, Freia, Raina, Renzo, Varion.
  - CC-heavy: Desecrator, Freia, Raina, Renzo, Viyana.
  - Physical: 7 kits. Magic: 4. Neither: Dibs, Mina, Vex, Zeri.
- The best answer to each threat (how much more Vim than against the average kit), **g review re-run**:

| Jungler | vs physical | vs magic | vs burst | vs sustained | vs heavy CC | best vs all kits |
|---|---|---|---|---|---|---|
| Basko | Equilibrium +1262 | Faith +2042 | Faith +615 | Order +937 | Prosperity +377 | Passion 4271 |
| Petrus | Equilibrium +1127 | Faith +4468 | Faith +1709 | Equilibrium +988 | Divinity +949 | Passion 4691 |
| Salous | Order +1135 | Faith +3280 | Faith +1266 | Equilibrium +699 | Destruction +344 | Faith 3941 |
| Freia | Equilibrium +1362 | Faith +2704 | Faith +2514 (e) | Equilibrium +1070 | Ambition +665 | Faith 5620 (e) |
| Desecrator | Order +1413 | Faith +4730 | Faith +1400 | Order +834 | Pursuit +296 | Faith 4982 |
| Viridian | Equilibrium +1848 | Faith +1870 | Faith +1136 | Order +1219 | Passion +645 | Passion 5119 |

Step (g)'s table (old Haste, weaker enemy; 3 of 4 magic-kit cells for Faith were past the ladder):

| Jungler | vs physical | vs magic | vs burst | vs sustained | vs heavy CC | best vs all kits |
|---|---|---|---|---|---|---|
| Basko | Equilibrium +1157 | Faith +2685 | Faith +1593 | Equilibrium +992 | Passion +546 | Passion 4910 |
| Petrus | Equilibrium +1532 | Faith +3596 | Faith +1270 | Order +1172 | Destruction +602 | Passion 5956 |
| Salous | Equilibrium +1222 | Faith +3296 | Faith +1182 | Adamance +1004 | Adamance +465 | Faith 4203 |
| Freia | Order +1387 | Faith +4330 | Faith +1108 | Order +961 | Order +505 | Faith 5548 |
| Desecrator | Equilibrium +1393 | Faith +3795 | Faith +1509 | Equilibrium +1002 | Order +360 | Faith 4408 |
| Viridian | Preservation +2100 | Faith +4642 | Faith +3016 | Preservation +1910 | Preservation +1809 | Passion 7751 |
- Faith swings the most. **Re-stated in the g review**: for Basko, **-2,006 against physical kits and +2,042 against magic** (step g said -2,699 / +2,685, but most of those magic cells were extrapolated past the ladder). Now every Faith cell is measured for 5 of 6; Freia's burst and overall numbers still use 2 extrapolated kits (Mina, Viyana). The swing is still 4,000 to 8,000 Vim, so the coach should never say "Faith is good" without looking at the enemy.
- Against the stronger enemy, our jungler no longer wins every duel before buying: with no extra Vim he loses to Desecrator (Basko), Cerulean / Desecrator / Renzo (Petrus, Salous), Desecrator / Freia / Renzo / Varion (Viridian). So this table now partly says which item saves a lost fight, not only which widens a win. (Step g: margins 0.57-0.92, all won.)

## 6. Items page data
- tools/items_page.py now reads results/coach_worth.json for all 6 junglers:
  - value_<shaper>: the basic goal's efficiency;
  - worth_<shaper>: passive worth / passive price;
  - goals_<shaper>, pool_<shaper>, and the type tags.
- Written to .scratch/dawngate-items-page/items_page.json (88 items). **Not published.**
- The page HTML (tools/items_page.html) still shows 4 shaper columns. Adding Desecrator and Viridian columns is for the main chat.

## 7. Runs (how long)
- g review: a full basic-goal run on the new Haste 29-35 min (pairs ~8 min, grid ~11 min); the seed check adds ~2 min, or one climb round (~5 min) when a seed is taken. The threat table's last run came mostly from the fight cache (seconds per shaper); its first-run time wasn't recorded.
- Each basic goal's first run: 20-35 min (stage 1 ranks 14.4 M builds in 3-6 min; Salous widened stage 2 to 939 builds). A re-run from the cache: 3-6 min, plus the climb (~5 min per round of 200-270 swaps). Threat table: ~10 min.
- At most 3 heavy runs at once. A 4th pool (~49 GB each) killed the Salous run once (BrokenProcessPool), and it was re-run.

## Review fixes (g review, 2026-12-23/24)
The review (.scratch/dawngate-g-review/REPORT.md) found 7 things. Fixed in this order; each commit starts "Sim2 (g review)".
1. **The engine's Haste formula is the default** (6940397). Cooldown = cd x (1 - CDR) / (1 + coef x H / 100), floored at 1% of the base, no cap. Basic attacks: 1 / (1 + coef x H / 100 + level growth + AttackSpeedIncrease), one sum. Move speed + H / 68 m/s (unchanged: the sim already did it). The old model stays as `DG_HASTE=old`, byte-identical (see Proof).
   - Worth re-measured (results/vim_values_g.json), the 6 basic goals fully re-run with PYTHONHASHSEED=0 (pass 3 in results/basic_builds/run.log; passes 1 and 2 marked superseded), coach worth / threat and basic_builds.* refreshed.
   - **What changed**: Basko slot 5 Finesse -> Ruin; Petrus 4 items (Judgement first, Ambition, Rage, Faith); Salous Fluidity out, Strife 2nd, Rampancy in; Freia 4 items (Ambition, Strife, Voracity, Valor); Viridian 5 items (Ambition, Creation, Subjugation, Betrayal, Equilibrium); Desecrator unchanged (after the seed check).
   - **New margins vs the suggested builds**: Basko +0.361 (was +0.341), Petrus +0.273 (+0.281), Salous +0.194 (+0.162), Freia +0.215 (+0.198), Desecrator +0.188 (+0.186), Viridian +0.176 (+0.222). All beat it in all 81 states.
   - **Surprise, and a new check**: the re-searched Desecrator build (Conquest, Strife, Fluidity, Faith, Equilibrium, Judgement, +0.082) was 0.089 worse than step g's build on the same engine judge (step g's wins 96% of the grid). The stage-1 soft ranking ranked it out. So `basic_builds.seed_check` now plays known-good builds (results/basic_builds/seeds.json = step g's six) on the same grid after the climb; one that beats the climbed build by more than the tie gets its own climb, and the better final is kept (52a5f23, 3 tests). It changed Desecrator only. Basko's, Petrus's and Viridian's step-g builds are +0.009, +0.009 and +0.034 better, inside the tie; Salous's and Freia's new builds are +0.069 and +0.024 better than step g's.
   - The old goals' stored results stay as they were, each with a `_note_g_review` / "OLD HASTE" line: **re-run them before /deliver** (results/OLD_HASTE.md lists them).
2. **Worth for items that grow after you buy them** (5dbf6b9): coach_worth keeps each item bought at one moment and read at a later one (`by_bought`, `to_end`, `grown_passive`); `coach_lookup.worth_to_end` and `best_value(read="end")` read it. Strife's explanation corrected in 5a.
3. **Threat table without saturation** (5dbf6b9 code, 0a49ede results): enemy +5,700 Vim, ladder to 12,000; 20 of 4,800 cells left outside the ladder, each flagged (e). Faith's swing re-stated in 5b.
4. **Docs**: §4's Desecrator / Viridian search-pick margins corrected to the stored +0.118 / +0.138; the Fluidity "past the cap" reason withdrawn (UNSURE); run.log's first two passes marked superseded.
5. **Tests for the missed breaks** (5dbf6b9): mix_reads, ladder duel-only, scenario weights, threat_value on a hand-made table. Breaks now caught: reviewer's 10 of 14 (was 7), new 15 of 15 (Tests).
6. **caster_stats reason** (data/item_pools.json) now rests on the fights: results/pool_swaps.json, every dropped item in every slot of every final build, none beats it (best -0.0002). **The final build's last climb round is stored** (`winning_swaps_from_basic_build`), so `coach_lookup.swaps_at` gives swaps for items that are in `basic_build` / `next_buy` (tested on the real table).
7. This section; the "In one look" headline; the Haste "Ask Muzzy" turned into the SETTLED note (UNSURE).

## Fluidity on Petrus (g fluidity, 2026-12-24)
Muzzy: "i feel like that item is rarely purchased. he already gets faster movement from spin ... maybe it's the stats? i'd probably end up selling it late for something more dmg dealing." Numbers: results/fluidity.md (tools/fluidity_check.py; commits b57dbd5, 9624aa0).
- Fluidity = 35 Haste, 15 Power, 10% move speed, and Spirit Walk ("you move through units"). The sim ignores Spirit Walk (items.IGNORED), and no gank or duel in the sim has minions in it. So **walking through minions is worth 0 here**. If it matters in game, the sim undervalues Fluidity, it doesn't overvalue it.

### Selling it late
- **How**: at 22, 25 and 28 minutes he sells Fluidity. He gets 1,050 back (half its price; data/items.json sell_value). He buys the new item in its slot as soon as he has its price minus 1,050. Anything still to buy comes after.
- Every item of his pool that can take the slot was tried: 37. Retribution can't take it (it shares a unique passive with the build).
- Same 81 game states, same judge, same yardstick as the basic build.
- **Result: no sell wins.** Not one of the 111 sells beats the tie, either from the swap to the end of the game or over the whole game. From 25:00 on, every sell loses by 0.07 or more after the swap.
- Closest, per sell time (after the swap; tie 0.04):
  - 22:00: Passion -0.016. It wins 22% of the states, mostly when his buys come early (timing 1.15: 67% of those, by +0.05). Then Subjugation and Equilibrium -0.028, Decay -0.032, Destruction -0.040.
  - 25:00: Subjugation -0.072, Equilibrium -0.073, Passion -0.078.
  - 28:00: Destruction -0.102. It wins only when his buys come late (timing 0.85: 64% of those, by +0.05).
- **Why, in plain words**:
  - A damage item makes his 1v1 better at 22:00 (Passion: duel +0.13), while Faith isn't bought yet.
  - From 25:00, with Faith in, his duel is already well won, and the new item adds almost nothing. Passion at 25:10 (normal timing): duel +0.440 with it, +0.436 with Fluidity.
  - What every sell loses is speed. His ganks get worse (-0.13) and he gets to fights later (-0.12).
- **What this doesn't judge**: team fights, objectives, sieges, split pushing. That's the late game where "more damage" usually pays. The basic goals judge 1v1 duels, ganks and the walk to a fight. So inside these judges, keep Fluidity. In a 5v5 the answer could be different, and that's what Muzzy's test in game can show.
- **Other shapers**: Fluidity is the only item in the six basic builds whose passive the sim doesn't model. No other shaper needs this check.

### Where its worth comes from
- Each part was switched off in turn through the run-time knob `fluidity_off`. It's a wrapper that takes the part back out of his numbers. Nothing shared was edited.
- With nothing off, the build scores +0.1591 on the grid, exactly the stored number.
- Fluidity vs an empty slot of the same price: **+0.108** over the game (+0.155 while he holds it, from 14:03).

| part of Fluidity | worth (whole game) | share | where it shows |
|---|---|---|---|
| 15 Power | +0.051 | 47% | ganks and duels |
| 10% move speed | +0.031 | 29% | ganks and getting to fights |
| Haste on move speed (+17.5 speed) | +0.013 | 12% | ganks and getting to fights |
| Haste on attack speed | +0.009 | 9% | duels |
| Haste on cooldowns | +0.005 | 5% | duels only |
- The parts add up (0.109 vs 0.108), so nothing is lost or counted twice in the split.
- **In plain words**:
  - **It is the stats, as Muzzy guessed, but not the Haste.** Half of Fluidity's worth is its 15 Power. Two-fifths is moving faster.
  - **The Haste on his cooldowns is the smallest part (5%).** 35 Haste makes his cooldowns 15% shorter: at level 10, a 10 s cooldown comes back in 7.35 s instead of 8.7 s. But in a gank he uses his combo once, and the gank is over before anything comes back. Only a long 1v1 sees a second round.
  - **Attack speed is small too (9%).** Only a quarter of his damage is basic attacks, and he doesn't attack while he spins.
  - **Speed is the surprise.** Fluidity is what gets him to a fight sooner and lets him catch people. At level 10 he moves 11.5% faster with it (420 -> 469 speed).
- **The spin and the move speed** (Muzzy: "he already gets faster movement from spin"):
  - The spin gives +15% only while he spins: 2.5 s, then a cooldown. Most of a walk to a lane, and most of a chase, happen without it.
  - When he spins with Fluidity, the two add into one +25% (the sim adds % speed bonuses together; UNSURE: not checked in the engine code, only the soft caps are from the game files). Then the game's soft cap on high speeds trims the top. With the spin, Fluidity takes him from 469 to 508 speed: +8.4%, not +11.5%.
  - So nothing is counted twice. The overlap with the spin even costs Fluidity a little (tested: test_fluidity.py test_move_parts_add_with_the_spin).
- **Minions**: walking through minions isn't modelled at all, neither Fluidity's Spirit Walk nor the spin's own pass-through (the latter is "still open" in kits.md). See the first bullet of this section.
- In its own slot (14:03), the closest other item is Strife at -0.003 (results/basic_builds.md). That's a coin flip, not a clear win for Fluidity. Fluidity stays because nothing beats it by more than the tie.
- Tests: tools/tests/test_fluidity.py, 15 tests. 16 of 16 code breaks caught (.scratch/dawngate-g-fluidity/mutate.py; the first pass caught 14, and 2 tests were added).

## For the Live Coach
Muzzy: "any work we do now should be in support of building a foundation for that." So every table from this step is a keyed JSON lookup with a `schema` note at the top. The .md files are only views of it for people.
- **The code that makes the tables is split from the code that reads them.** tools/coach_lookup.py only reads (no sim, no numpy): a coach can import it. It's tested in tools/tests/test_coach_lookup.py, on hand-made tables (each rule exactly) and on the real files (keys in step).

| table | keys | what the coach asks | game state it needs | lookup |
|---|---|---|---|---|
| results/coach_worth.json | shaper -> items -> item -> goals -> goal -> {efficiency, verdict, passive_worth, passive_ratio, by_anchor [9:00, 15:00, 25:00 on his curve]} | "is this item a good price for him, now?" | shaper; minute OR his level; goal (default basic); items owned | `worth`, `worth_at` (straight line between his moments), `best_value` (n best not owned, from his pool) |
| results/coach_threat.json | profiles -> enemy kit -> {magic_share, burst_share, hard_cc_s, slow_s, groups}; shaper -> vs_kits -> kit -> items -> item -> vim; shaper -> groups -> item -> group -> vs_all; shaper -> mix -> item -> {physical_heavy, centre, magic_heavy} | "what answers THESE enemies?" | shaper; enemy picks; items owned | `enemy_groups`, `threat_value` (item vs one threat group), `answers_to` (ranked by mean vim vs the picked kits; picks with no kit model listed apart) |
| data/item_types.json | items -> item -> {tier, tags, from -> passive -> tag -> phrase}; words -> tag -> meaning | "what does this item do?" (on-hit, shield, anti-heal, ...) | item | `item_tags`, `items_with_tag` |
| results/basic_builds.json | goals -> <shaper>_basic -> {basic_build, buy_times, levels, grid_mean, swaps_taken, vs_suggested, winning_swaps_from_search_pick and winning_swaps_from_basic_build [{slot, t, level, old, new, margin, at_buy, beats_tie}], seed_check} | "what's my next item, and what could replace it?" | shaper; items owned | `basic_build`, `next_buy`, `swaps_at` |
| data/item_pools.json | pools -> shaper -> [items]; dropped -> shaper -> item -> [rule ids]; rules [{id, why}] | "can he use this at all?" | shaper | (read directly; it's also the `in_basic_pool` flag in coach_worth) |

- Example (Basko, g review numbers): `best_value("basko", minute=10)` -> Conquest 1.55, Preservation 1.30, Judgement 1.19. At minute 24 -> Destruction 1.44, Divinity 1.42, Dominance 1.29. Read at the end of the game (`read="end"`, bought now, worth at 25:00) at minute 10 -> Destruction 1.51, Divinity 1.47, Dominance 1.33. `answers_to("basko", ["Faris", "Mina", "Viyana"])` -> Faith (+1,924 vim over the average kit, 0 extrapolated cells), Voracity, Passion.
- **Still missing for a coach** (not built in this step):
  - **Vim / gold in hand**: no lookup takes the Vim he has to spend. The buy times on his curve stand in for it; there are no component / partial buys.
  - **What the enemies have built**: the threat table assumes plain-stat enemies.
  - **Four of our six have no enemy kit model** (Basko, Petrus, Salous, Viridian aren't among the 16 kits). An enemy picking them is "unmodelled".
  - **Team fights, lane state, objectives, being behind or ahead**: the fights are 1v1 duels and ganks on an even curve. The grid's enemy strength (0.85 / 1 / 1.15) is the only "ahead / behind" there is.
  - **Swaps from a build he actually has**: the swap table is from the basic build (g review; `swaps_at` reads `winning_swaps_from_basic_build` by default), not from any items he owns. A live "swap this slot now" needs the swap judged live, or a bigger table.
  - **Worth between moments** is a straight line between 9:00, 15:00 and 25:00, not measured.
  - **Threat at other times**: the threat table is 15:00 only.
- The tables' keys and the lookups' answers are tested: 7 lookup tests + 1 for worth per moment; 12 of 12 code breaks on them caught.

## UNSURE
- **The climb is one step past the brief.** The brief said "swap per slot at buy time, report every winning swap". Taking the swaps that beat the tie on the whole grid, and re-trying after each, was my call. The search pick is kept and reported next to the basic build, with its own margin vs the suggested build.
- **Fluidity was in all 6 step-g search picks** (4 of 6 after the re-run). Step (g) blamed Haste piling up past the cooldown cap. **Withdrawn in the g review**: Freia's and Desecrator's step-g picks had **0 Haste past the cap** when the swap took Fluidity out, and the engine has no cap at all. What's left: stage 1 rates each item as bought then, so items that grow after the buy (Strife, Decay) are rated low and Fluidity's plain Haste fills the slot; the fights then swap it out. Not proven.
- ~~Haste past the cap still gives attack and move speed~~: settled in the g review (no cap in the engine; see "SETTLED" below).
- **The damage shares** (they decide which pools drop on-hit or ability items) come from one duel at 15:00, centre mix. Petrus at 25% basics is clearly below the 35% line, and no one sits near it (the next lowest is Desecrator at 41%).
- **The threat table is a 1v1 at 15:00.** It says nothing about team fights, or about a kit's damage at 9:00 or 25:00.
- **The one break the tests missed is harmless**: the on-hit "unless" phrase "taken from basic attacks" changes no item today (no defence passive also matches an on-hit word). It's kept as a guard for future text, and its test (Order is not on-hit) passes either way.
- **The tree table (sim2_picks_tree) and the other old goals were made on the old Haste** (results/OLD_HASTE.md). Petrus's risky solo Parasite after Life + Might is **no longer safe** on the engine formula (3 step-f tests now pin it on the old Haste only). All of these must be re-run before /deliver.
- **The search is path-dependent.** Its stage-1 rank of the final build goes up to 761,373 (Freia): a soft ranking can rank the best build out, and one single-slot climb can't always get back. Desecrator's re-search missed step g's build by 0.089 (the seed check put it back). Viridian's step-g build is +0.034 better, inside the tie, so the new build stands; a third build could beat both.
- **Level attack speed** uses (level - 1) x the per-level growth (level 1 = base). The engine adds "level x attackSpeedPercentPerLevel"; if its level counts from 0 that's the same, if from 1 every shaper is one level's growth slower. Not checked.
- **The 0.4 s fastest-attack floor** (knob) was kept. The reviewer didn't find the engine reading basicAttackCooldownMinimum; if it doesn't, very high attack speed is slightly undervalued. No basic build gets near it.
- **The client exe** wasn't read (the reviewer read the host). The formula is the host's.
- **How the suggested builds are read**: 3 core + 2 offensive + the 1st defensive. Another reading of data/suggested_builds.json (2 defensive, say) would score differently.

SETTLED (g review, from the game's engine code, not a guess): the Haste question is answered by Dawngate.exe (host build 1.0.903.854, disassembled by the reviewer; .scratch/dawngate-g-review/REPORT.md "Haste answer").
- **Cooldowns**: the cooldown multiplier (0x008D8770) and the CooldownReductionPercent getter (0x008DAF00) are `max(0.01, (1 - CDR) / (1 + coef x Haste / 100))`. So 50 Haste on a 0.6 shaper = 23.1% off, not 30%. Nothing found reads hasteMultiplierCap (AttributeTuning +4): **there is no 40% cap**, so there is no "past the cap".
- **Attack speed**: the same function adds Haste, the level's attack speed and AttackSpeedIncrease into **one sum**: `1 / (1 + coef x H / 100 + level x attackSpeedPercentPerLevel + ASInc)` (0x008D884D-0x008D885A). Straight line, no Haste cap.
- **Move speed** (0x00880FF0): + Haste / moveSpeedFromHasteRating (68) m/s on the base, then the soft caps on the total. Straight line, no Haste cap. The sim already did this.
- The sim's default is now that formula (tools/knobs.py `ENGINE_HASTE`); the old one is `OLD_HASTE` (env `DG_HASTE=old`).
- Not checked: the client exe (the reviewer read the host exe) and any read of the cap through a cached pointer. A test match would confirm 23% at 50 Haste on a 0.6 shaper.
SETTLED (main chat's call, 2026-12-24; not yet seen by Muzzy): the seed check stays, seeded with every known build (step g's runs, the search pick, the suggested build made legal, the live guide builds).
Ask Muzzy: the basic build = the search pick plus any swap that wins the whole grid by more than the tie, re-tried until none does. Is that the "basic build" you want, or should it stay the search pick, with the swaps only reported?
Ask Muzzy: the basic goals judge duel 1, gank 1, reach 0.25, with no clear speed (your call: clear speed only matters in the first 2 clears). Is a gank worth as much as a duel for a basic build?
Ask Muzzy: Petrus already had 3 goals (Armor, Scaling, Burst). None of them is a plain basic build, so petrus_basic is new, with his usual weaving. OK, or should "basic" reuse one of the 3?

## Proof old results are unchanged
**g review (the engine Haste made the default)**: the old model is `DG_HASTE=old` (tools/knobs.py `OLD_HASTE`: flat %, 40% cap, attack speed as a product).
- Two worktrees: `.scratch/dawngate-g-fix/wt_old` (6c14933, before the review) and `wt_new` (6940397, the engine default), the new one with `DG_HASTE=old`:
  - `PYTHONHASHSEED=0 python tools/sim2_picks.py freia_onhit --fixed-route`: results/sim2_picks.json **identical** once the run-time lines are out, sha256 1e76216e...afb32 in both (the same as step g's proof below). The .md differs only in its run-time line.
  - `.scratch/dawngate-g-fix/proof_old_paths.py` (old goals' pools, legal-build counts + hashes, live builds; `vim_values` for all 6 on the default path): sha256 **e7b2167b...caf89a in both** (1,075,518 bytes), again the same as step g's.
- So every old path is byte-identical on the old Haste. On the default (engine) Haste the numbers change by design.

Step (g)'s proof:
- Two worktrees: `.scratch/dawngate-g/wt_old` (5e4d0cf, the code before step g) and `wt_new` (fc123bd). Each ran `PYTHONHASHSEED=0 python tools/sim2_picks.py freia_onhit --fixed-route`.
  - results/sim2_picks.json is **identical** once the run-time lines are taken out (`timings_s`, `seconds`): sha256 1e76216e...afb32 in both. The raw files differ in 14 lines, all of them run times.
- `.scratch/dawngate-g/proof_old_paths.py` ran on both. For each old goal (petrus_armor, petrus_scaling, petrus_burst, freia_onhit) it records the pool, the legal-build count + hash and the live build; for all 6 shapers, `vim_values(sh)` on the default path. Output sha256 **e7b2167b...caf89a in both** (1,075,518 bytes).

## Tests
**g review**:
- All tests: `python -m pytest tools/tests -q`: **428 passed** at 0a49ede (9 min 3 s), then 3 more seed / last-round tests: **431 passed** at 52a5f23 + this note (5 min 0 s).
- New tests: the engine Haste default (cooldown ratio, 1% floor, one attack-speed sum with level growth, move speed from Haste, the old set as the what-if); grown worth (toy + stored); threat cell flags (saturated / above / below), group flags, the stored table; threat_value on a hand-made table; answers_to's extrapolated count; worth_to_end / best_value read=end; mix_reads, ladder duel-only, scenario weights; last_round; swaps_at from the basic build; seed check (taken / inside the tie / stored seeds legal).
- The reviewer's 14 breaks (`.scratch/dawngate-g-fix/mutants_review.py`, at 52a5f23): **10 of 14 caught** (was 7). All 3 the review asked for are caught now: mix_reads swapped, ladder_reader on the gank judge, scenario_wins ignoring weights. Still missed (not asked for; none changes a stored number today): SWAP_GRID_PER_SLOT 2 -> 1, the share-rule boundary < -> <=, the physical boundary <= -> <, the passive ratio for tiny passive prices.
- 15 new breaks on the review's code (`mutants_fix.py`): **15 of 15 caught** (Haste floor / sum / default / cap / what-if; grown worth x3; flags x3; answers_to; threat_value; swaps_at default; last_round).
- Old-Haste pins: the golden clear, Petrus's solo-Parasite tests and two shaper cooldown tests run under the `old_haste` fixture (tools/tests/conftest.py), with engine-formula twins where the number is new.

Step (g)'s tests:
- tools/tests/test_step_g.py: 32 tests. They cover:
  - tags and their exceptions; stored item types and pools being current; each pool rule; goal_pool;
  - the suggested build; the vs-suggested verdicts;
  - the tree anchors and their restore; the worth mix switch;
  - swap orders; the swap report; take_swap and the climb (on a toy scorer); scenario groups;
  - kit profiles and threat groups; coach worth and the passive ratio.
- tools/tests/test_coach_lookup.py: 6 tests, plus test_worth_rows_keep_each_moment in test_step_g.py (33 there).
- All tests: `python -m pytest tools/tests -q`: **410 passed** (4 min 42 s).
- Lookup breaks (`mutate.py lookup`): **12 of 12 caught**:
  - worth ignores the goal; no line between moments; no hold before the first / after the last;
  - best value suggests owned items, or ignores the pool;
  - answers not relative to the average kit, ignore the picks, or hide unmodelled picks;
  - next buy ignores what he owns; the swap filter ignores the tie; worth per moment is just the mean.
  - Two of them (another goal, worth per moment) were green until their tests were added.
- Code breaks (`.scratch/dawngate-g/mutate.py`: break the committed code, run the tests, undo with `git stash push -m "<why>" -- <file>`): **18 of 19 caught**.
  - Caught:
    - unless ignored; Conquest counted as basics-only;
    - on-hit ignores sticking; Freia's attack-speed exception; the on-hit line moved;
    - goal_pool ignores item_pools; the suggested build's defensive;
    - "beats the tie" ignores the tie; the climb takes swaps inside the tie; the climb stops after one swap;
    - anchors keep the knob level; anchors not restored on an error;
    - worth ignores the mix; the burst cut; groups absolute; slows counted as hard CC;
    - the vs-suggested sign; the passive ratio dropped (caught once its test was added).
  - Missed: 1, harmless (see UNSURE).

## How to run
- Tags: `python tools/item_types.py` (-> data/item_types.json; `--show` prints them).
- Pools: `python tools/item_pools.py` (measures the damage shares, ~3 min; `--no-measure` re-uses the stored ones).
- Worth on the tree curves, all 6: `python tools/basic_builds.py --values` (-> results/vim_values_g.json).
- One basic build: `PYTHONHASHSEED=0 python tools/basic_builds.py basko_basic` (20-35 min the first time; **at most 3 at once**; it plays results/basic_builds/seeds.json too).
- The old Haste for any run: put `DG_HASTE=old` in front. Then `python tools/basic_builds.py --report` (-> results/basic_builds.md/.json).
- Coach tables: `python tools/coach_tables.py` (both tables), or `--worth` (worth only, fast).
- Items page data: `python tools/items_page.py` (writes .scratch/dawngate-items-page/; doesn't publish).
- Coach lookups: `import coach_lookup as cl` (from tools/), e.g. `cl.best_value("freia", minute=14, owned=("Decay",))`, `cl.answers_to("salous", ["Renzo", "Faris"])`, `cl.next_buy("viridian", owned=("Conquest",))`.
- Cache note: the type-tag files (data/item_types.json, item_type_rules.json) and coach_lookup.py are now outside the fight cache's hash (they never change a fight). Changing that list changed the hash once, so the next basic-goal run starts its cache fresh.
