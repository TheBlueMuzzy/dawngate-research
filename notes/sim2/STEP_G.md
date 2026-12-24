# Sim 2.0 step (g): a basic build for all six junglers + the coach-basis tables (2026-12-23)

Branch `dev/sim2-c`.
- Built: 89e422a (item type tags, item pools, basic goals, swap / suggested / coach code, 29 tests) · 0e0f7c5 (the swap climb, 32 tests) · aed4fc8 (refreshed worth + worth table) · fc123bd (the 6 basic builds, the threat table) · the commit with this note.

## In one look
- **A basic build for all six**, from each jungler's own item pool, judged by the same fights (duel 1, gank 1, reach 0.25):

| Jungler | Basic build (when each is bought, on his tree curve) | grid mean | vs the suggested build |
|---|---|---|---|
| Basko | Conquest 8:37, **Strife** 12:03, Ambition 14:58, Judgement 17:53, Finesse 21:07, Justice 24:41 | +0.156 | **+0.34** beats it |
| Petrus | Decay 7:16, Conquest 11:40, Fluidity 14:03, Faith 17:08, Order 19:32, Rampancy 22:16 | +0.156 | **+0.28** beats it |
| Salous | Judgement 7:54, Conquest 12:03, Fluidity 14:22, Strife 17:02, Ambition 20:01, Justice 23:40 | +0.058 | **+0.16** beats it |
| Freia | **Decay** 7:56, Ambition 12:02, Faith 15:01, Strife 17:41, Equilibrium 20:41, Judgement 23:40 | +0.040 | **+0.20** beats it |
| Desecrator | Destruction 8:51, **Decay** 12:28, Faith 15:26, Order 17:45, Oppression 20:43, Conquest 23:41 | +0.152 | **+0.19** beats it |
| Viridian | Conquest 8:24, **Decay** 12:17, Ambition 15:13, Equilibrium 18:09, Faith 21:05, Judgement 24:01 | +0.174 | **+0.22** beats it |

- "grid mean" = the score over 81 game states (3 enemy damage mixes x 3 enemy strengths x 3 timings x 3 sim steps). 0 = even with a shaper who spent the same Vim on plain stats. A tie is 0.04.
- **Every basic build beats the game's suggested build, everywhere on the grid**: every mix, every enemy strength, every timing. By 0.16 to 0.34, 4 to 8 times the tie.
- **Bold** = a swap the method made. **4 of 6 swaps take Fluidity out** (35 Haste, no passive): Basko -> Strife; Freia, Desecrator, Viridian -> Decay. Each one wins the whole grid by more than the tie (+0.05 to +0.09). Petrus and Salous keep Fluidity: their best swap is inside the tie (+0.035, +0.033).
  - Likely why: with Fluidity the build has Haste far past the cooldown cap (67). Basko's pick had 135 Haste, 68 of it past the cap. An item's worth is measured alone, so it doesn't see Haste piling up past the cap. The fight with the whole build does.
- **Item worth, refreshed on today's sim for all 6** (curves from each jungler's best tree policy): for Petrus, Salous and Freia it's the same as the 2026-12-22 worth. Basko moves a little: his tree curve has him at level 7 at 9:00, not 8 (Wisdom 0.79 -> 0.90, Preservation 0.99 -> 1.09).
- **The worth ranking (stage 1) predicts the fights badly on these big pools.** Rank correlation stage 1 vs stage 2: Basko -0.23, Salous -0.03, Petrus +0.08, Freia +0.15, Desecrator +0.24, Viridian +0.35. Salous's winner was stage-1 rank 72,475. The search widened itself where it had to, and the swaps catch what's left. That's why worth is only a soft ranking here, never a cut.
- **Coach tables** (the start of the live coach):
  - (a) Worth per shaper and per goal: results/coach_worth.md.
  - (b) Each item vs each enemy kit and threat type (physical / magic, burst / sustained, heavy crowd control): results/coach_threat.md.
  - **Faith is the answer to magic damage for all six**: +2,685 to +4,642 Vim more against magic kits than against the average kit. It's also the best against burst for all six.
  - **Equilibrium / Order answer physical damage** (+1,157 to +1,532), except for Viridian (Preservation +2,100).
- **Old results unchanged**: the old picks path (`--fixed-route`, freia_onhit) is byte-identical to the code before step (g), apart from its run-time lines. So are the old goals' pools and legal builds, and the default worth for all 6 (proof at the end).
- Tests: **410 pass** (371 + 39 new). Code breaks: **30 of 31 caught**. The one missed changes no item today (see Tests).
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
- **Every winning swap** (slot, buy time, old -> new, margin vs the tie) is in results/basic_builds.md, one table per shaper. The swaps that beat the tie:
  - **Basko**, slot 2 (11:44): Fluidity -> Strife +0.092 (at that buy +0.084), Valor +0.072, Decay +0.065, Destruction +0.062, Rampancy +0.055, Passion +0.045, Preservation +0.043, Voracity +0.040, Vengeance +0.040. **All 9 are the Fluidity slot.**
  - **Freia**, slot 1 (6:31): Fluidity -> Conquest +0.055 (at that buy +0.226), Decay +0.050 (+0.251). Conquest wins at the centre; Decay wins more of the grid (+0.046 vs +0.043).
  - **Desecrator**, slot 2 (11:49): Fluidity -> Decay +0.069, Strife +0.051.
  - **Viridian**, slot 2 (11:38): Fluidity -> Decay +0.081, Strife +0.079, Vengeance +0.062, Valor +0.053, Destruction +0.052, Betrayal +0.051, Creation +0.051, Voracity +0.047.
  - **Petrus, Salous**: none beat the tie (best +0.034, +0.023).
- "At that buy" can disagree with the whole game. Basko's Fluidity -> Valor loses at 11:44 (-0.040) but wins over the whole game (+0.072): it pays off later. The coach needs both: what's best now, and what pays off by the end.

## 4. Basic build vs the suggested build (same judge, same grid)
| Jungler | suggested (3 core + 2 offensive + 1st defensive) | its grid mean | basic - suggested | where the suggested build is ahead |
|---|---|---|---|---|
| Basko | Glory, Rebirth, Subjugation, Adamance, Betrayal, Faith | -0.185 | **+0.341** | nowhere |
| Petrus | Adamance, Stability, Subjugation, Preservation, Judgement, Passion | -0.126 | **+0.281** | nowhere |
| Salous | Vengeance, Passion, Betrayal, Ambition, Adamance, Preservation | -0.104 | **+0.162** | nowhere |
| Freia | Adamance, Ambition, Ruin, Betrayal, Finesse, Rebirth | -0.159 | **+0.198** | nowhere |
| Desecrator | Equilibrium, Oppression, Decay, Chaos, Adamance, Subjugation | -0.034 | **+0.186** | nowhere |
| Viridian | Conquest, Passion, Divinity, Rage, Adamance, Subjugation | -0.047 | **+0.222** | nowhere |
- The search's own pick (before the swaps) beats the suggested build too: Basko +0.25, Petrus +0.28, Salous +0.16, Freia +0.15, Desecrator +0.17, Viridian +0.22.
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
- Worth is per shaper and per goal, never one number. Decay, for example: 0.85 for Basko, 0.91 for Petrus, 0.81 for Salous, 0.12-0.79 for Freia (by goal), 0.77 for Desecrator, 1.03 for Viridian.
- How to read it: efficiency under 0.9 = he pays too much for it (over-costed for him). Over 1.1 = a bargain (under-costed). Basko's bargains: Conquest 1.32, Destruction 1.25. Reach adds 0 passive worth for every item at the 3 anchor times.
- Strife rates "under" (0.58) on its basic goal for every shaper. **Corrected in the g review**: that 0.58 is a measuring artefact, not what the item does. The worth read each moment's item as bought at that same moment, so a passive that grows with kills after you buy it (Strife, Decay, Prosperity) had no stacks yet. The step (g) text said "its stats fit a build that's already at the Haste cap"; that was wrong (and the engine has no such cap).
  - The table now also keeps the item bought at an earlier moment and read at a later one (`by_bought`, `to_end`). Strife at 25:00: 0.58 bought then, **0.85 (Basko) to 1.26 (Salous)** bought at 9:00. Only Strife, Decay and Prosperity grow this way.
  - Why Strife won Basko's Fluidity slot in step (g): most likely its kill stacks from 11:44 on (Soul Master), which the whole-game fight sees and the bought-then worth didn't.

### (b) Item value vs the enemy's threat: results/coach_threat.md / .json
- **Modelled**: a 1v1 duel at 15:00 (level 11) against each of the 16 enemy kits, with its real abilities, damage types and crowd control on him. Also the average enemy at the physical-heavy and magic-heavy mixes (data/damage_mix.json).
- **Not modelled (assumed or left out)**: team fights; several enemies at once; enemy items beyond plain stats; skill-shot misses (every ability lands in a duel); the enemy jungler's own build.
- The threat groups come from each kit's measured damage on our six:
  - **physical / magic**: 70% or more of one type.
  - **burst / sustained**: the third of kits with the biggest / smallest share of damage in the first 3 s. It's a relative cut: every kit opens with its abilities, so a fixed line put nearly all of them in "burst".
  - **cc_heavy**: 1.5 s or more of hard crowd control.
- Who's in each group:
  - Burst: Amarynth, Dibs, Faris, Mikella, Mina, Nissa.
  - Sustained: Cerulean, Desecrator, Freia, Raina, Renzo, Varion.
  - CC-heavy: Desecrator, Freia, Raina, Renzo, Viyana.
  - Physical: 7 kits. Magic: 4. Neither: Dibs, Mina, Vex, Zeri.
- The best answer to each threat (how much more Vim than against the average kit):

| Jungler | vs physical | vs magic | vs burst | vs sustained | vs heavy CC | best vs all kits |
|---|---|---|---|---|---|---|
| Basko | Equilibrium +1157 | Faith +2685 | Faith +1593 | Equilibrium +992 | Passion +546 | Passion 4910 |
| Petrus | Equilibrium +1532 | Faith +3596 | Faith +1270 | Order +1172 | Destruction +602 | Passion 5956 |
| Salous | Equilibrium +1222 | Faith +3296 | Faith +1182 | Adamance +1004 | Adamance +465 | Faith 4203 |
| Freia | Order +1387 | Faith +4330 | Faith +1108 | Order +961 | Order +505 | Faith 5548 |
| Desecrator | Equilibrium +1393 | Faith +3795 | Faith +1509 | Equilibrium +1002 | Order +360 | Faith 4408 |
| Viridian | Preservation +2100 | Faith +4642 | Faith +3016 | Preservation +1910 | Preservation +1809 | Passion 7751 |
- Faith swings the most: for Basko, -2,699 against physical kits and +2,685 against magic. The coach should never say "Faith is good" without looking at the enemy.
- Our jungler wins every kit duel at 15:00 with these items (margins 0.57-0.92). So this table says which item widens the win most, not which one saves a lost fight.

## 6. Items page data
- tools/items_page.py now reads results/coach_worth.json for all 6 junglers:
  - value_<shaper>: the basic goal's efficiency;
  - worth_<shaper>: passive worth / passive price;
  - goals_<shaper>, pool_<shaper>, and the type tags.
- Written to .scratch/dawngate-items-page/items_page.json (88 items). **Not published.**
- The page HTML (tools/items_page.html) still shows 4 shaper columns. Adding Desecrator and Viridian columns is for the main chat.

## 7. Runs (how long)
- Each basic goal's first run: 20-35 min (stage 1 ranks 14.4 M builds in 3-6 min; Salous widened stage 2 to 939 builds). A re-run from the cache: 3-6 min, plus the climb (~5 min per round of 200-270 swaps). Threat table: ~10 min.
- At most 3 heavy runs at once. A 4th pool (~49 GB each) killed the Salous run once (BrokenProcessPool), and it was re-run.

## For the Live Coach
Muzzy: "any work we do now should be in support of building a foundation for that." So every table from this step is a keyed JSON lookup with a `schema` note at the top. The .md files are only views of it for people.
- **The code that makes the tables is split from the code that reads them.** tools/coach_lookup.py only reads (no sim, no numpy): a coach can import it. It's tested in tools/tests/test_coach_lookup.py, on hand-made tables (each rule exactly) and on the real files (keys in step).

| table | keys | what the coach asks | game state it needs | lookup |
|---|---|---|---|---|
| results/coach_worth.json | shaper -> items -> item -> goals -> goal -> {efficiency, verdict, passive_worth, passive_ratio, by_anchor [9:00, 15:00, 25:00 on his curve]} | "is this item a good price for him, now?" | shaper; minute OR his level; goal (default basic); items owned | `worth`, `worth_at` (straight line between his moments), `best_value` (n best not owned, from his pool) |
| results/coach_threat.json | profiles -> enemy kit -> {magic_share, burst_share, hard_cc_s, slow_s, groups}; shaper -> vs_kits -> kit -> items -> item -> vim; shaper -> groups -> item -> group -> vs_all; shaper -> mix -> item -> {physical_heavy, centre, magic_heavy} | "what answers THESE enemies?" | shaper; enemy picks; items owned | `enemy_groups`, `threat_value` (item vs one threat group), `answers_to` (ranked by mean vim vs the picked kits; picks with no kit model listed apart) |
| data/item_types.json | items -> item -> {tier, tags, from -> passive -> tag -> phrase}; words -> tag -> meaning | "what does this item do?" (on-hit, shield, anti-heal, ...) | item | `item_tags`, `items_with_tag` |
| results/basic_builds.json | goals -> <shaper>_basic -> {basic_build, buy_times, levels, grid_mean, swaps_taken, vs_suggested, winning_swaps_from_search_pick [{slot, t, level, old, new, margin, at_buy, beats_tie}]} | "what's my next item, and what could replace it?" | shaper; items owned | `basic_build`, `next_buy`, `swaps_at` |
| data/item_pools.json | pools -> shaper -> [items]; dropped -> shaper -> item -> [rule ids]; rules [{id, why}] | "can he use this at all?" | shaper | (read directly; it's also the `in_basic_pool` flag in coach_worth) |

- Example (Basko): `best_value("basko", minute=10)` -> Conquest 1.51, Preservation 1.23, Destruction 1.19. At minute 24 -> Destruction 1.38, Divinity 1.37, Dominance 1.32. `answers_to("basko", ["Faris", "Mina", "Viyana"])` -> Faith (+3,917 vim over the average kit), Passion, Voracity.
- **Still missing for a coach** (not built in this step):
  - **Vim / gold in hand**: no lookup takes the Vim he has to spend. The buy times on his curve stand in for it; there are no component / partial buys.
  - **What the enemies have built**: the threat table assumes plain-stat enemies.
  - **Four of our six have no enemy kit model** (Basko, Petrus, Salous, Viridian aren't among the 16 kits). An enemy picking them is "unmodelled".
  - **Team fights, lane state, objectives, being behind or ahead**: the fights are 1v1 duels and ganks on an even curve. The grid's enemy strength (0.85 / 1 / 1.15) is the only "ahead / behind" there is.
  - **Swaps from a build he actually has**: the swap table is from the search pick, not from any items he owns. A live "swap this slot now" needs the swap judged live, or a bigger table.
  - **Worth between moments** is a straight line between 9:00, 15:00 and 25:00, not measured.
  - **Threat at other times**: the threat table is 15:00 only.
- The tables' keys and the lookups' answers are tested: 7 lookup tests + 1 for worth per moment; 12 of 12 code breaks on them caught.

## UNSURE
- **The climb is one step past the brief.** The brief said "swap per slot at buy time, report every winning swap". Taking the swaps that beat the tie on the whole grid, and re-trying after each, was my call. The search pick is kept and reported next to the basic build, with its own margin vs the suggested build.
- **Fluidity is in all 6 search picks.** That looks like the order-free stage-1 estimate valuing Haste one item at a time. Stage 2 only judges what stage 1 lets through, so a cap problem can slip in. The swap fixes it in 4 of 6; Petrus and Salous keep Fluidity, inside the tie.
- ~~Haste past the cap still gives attack and move speed~~: settled in the g review (no cap in the engine; see "SETTLED" below).
- **The damage shares** (they decide which pools drop on-hit or ability items) come from one duel at 15:00, centre mix. Petrus at 25% basics is clearly below the 35% line, and no one sits near it (the next lowest is Desecrator at 41%).
- **The threat table is a 1v1 at 15:00.** It says nothing about team fights, or about a kit's damage at 9:00 or 25:00.
- **The one break the tests missed is harmless**: the on-hit "unless" phrase "taken from basic attacks" changes no item today (no defence passive also matches an on-hit word). It's kept as a guard for future text, and its test (Order is not on-hit) passes either way.
- **How the suggested builds are read**: 3 core + 2 offensive + the 1st defensive. Another reading of data/suggested_builds.json (2 defensive, say) would score differently.

SETTLED (g review, from the game's engine code, not a guess): the Haste question is answered by Dawngate.exe (host build 1.0.903.854, disassembled by the reviewer; .scratch/dawngate-g-review/REPORT.md "Haste answer").
- **Cooldowns**: the cooldown multiplier (0x008D8770) and the CooldownReductionPercent getter (0x008DAF00) are `max(0.01, (1 - CDR) / (1 + coef x Haste / 100))`. So 50 Haste on a 0.6 shaper = 23.1% off, not 30%. Nothing found reads hasteMultiplierCap (AttributeTuning +4): **there is no 40% cap**, so there is no "past the cap".
- **Attack speed**: the same function adds Haste, the level's attack speed and AttackSpeedIncrease into **one sum**: `1 / (1 + coef x H / 100 + level x attackSpeedPercentPerLevel + ASInc)` (0x008D884D-0x008D885A). Straight line, no Haste cap.
- **Move speed** (0x00880FF0): + Haste / moveSpeedFromHasteRating (68) m/s on the base, then the soft caps on the total. Straight line, no Haste cap. The sim already did this.
- The sim's default is now that formula (tools/knobs.py `ENGINE_HASTE`); the old one is `OLD_HASTE` (env `DG_HASTE=old`).
- Not checked: the client exe (the reviewer read the host exe) and any read of the cap through a cached pointer. A test match would confirm 23% at 50 Haste on a 0.6 shaper.
Ask Muzzy: the basic build = the search pick plus any swap that wins the whole grid by more than the tie, re-tried until none does. Is that the "basic build" you want, or should it stay the search pick, with the swaps only reported?
Ask Muzzy: the basic goals judge duel 1, gank 1, reach 0.25, with no clear speed (your call: clear speed only matters in the first 2 clears). Is a gank worth as much as a duel for a basic build?
Ask Muzzy: Petrus already had 3 goals (Armor, Scaling, Burst). None of them is a plain basic build, so petrus_basic is new, with his usual weaving. OK, or should "basic" reuse one of the 3?

## Proof old results are unchanged
- Two worktrees: `.scratch/dawngate-g/wt_old` (5e4d0cf, the code before step g) and `wt_new` (fc123bd). Each ran `PYTHONHASHSEED=0 python tools/sim2_picks.py freia_onhit --fixed-route`.
  - results/sim2_picks.json is **identical** once the run-time lines are taken out (`timings_s`, `seconds`): sha256 1e76216e...afb32 in both. The raw files differ in 14 lines, all of them run times.
- `.scratch/dawngate-g/proof_old_paths.py` ran on both. For each old goal (petrus_armor, petrus_scaling, petrus_burst, freia_onhit) it records the pool, the legal-build count + hash and the live build; for all 6 shapers, `vim_values(sh)` on the default path. Output sha256 **e7b2167b...caf89a in both** (1,075,518 bytes).

## Tests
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
- One basic build: `PYTHONHASHSEED=0 python tools/basic_builds.py basko_basic` (20-35 min the first time; **at most 3 at once**). Then `python tools/basic_builds.py --report` (-> results/basic_builds.md/.json).
- Coach tables: `python tools/coach_tables.py` (both tables), or `--worth` (worth only, fast).
- Items page data: `python tools/items_page.py` (writes .scratch/dawngate-items-page/; doesn't publish).
- Coach lookups: `import coach_lookup as cl` (from tools/), e.g. `cl.best_value("freia", minute=14, owned=("Decay",))`, `cl.answers_to("salous", ["Renzo", "Faris"])`, `cl.next_buy("viridian", owned=("Conquest",))`.
- Cache note: the type-tag files (data/item_types.json, item_type_rules.json) and coach_lookup.py are now outside the fight cache's hash (they never change a fight). Changing that list changed the hash once, so the next basic-goal run starts its cache fresh.
