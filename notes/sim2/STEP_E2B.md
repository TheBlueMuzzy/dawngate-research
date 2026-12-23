# Sim 2.0 step (e2b): the first clear as a decision tree (2026-12-23)

Branch `dev/sim2-c`. Commits: bed79a3 (tree + enemy map presets + tests) · 48d7ac4 (fixed-route test, all six) · 631462e (table, what-ifs) · b063c27 (seeds, replay) · fb6f322 (the table's second pass) · 7fcb0fa (sensitivity) · the commit with this note.

## In one look
- After every camp he now chooses: keep clearing, skip ahead to the nearest camp, take his pigs, gank, take the Parasite, or go back.
- Every path is scored at **8:00** in Vim (his farm + XP, ganks, the team's Parasite Vim, minus camp steals). The fixed route is the root.
- **The tree beats the fixed route in all 36 cells**: +198 to +830 Vim by 8:00 (mean +467 human, +519 passive, +450 aggressive).
- **Where the gain comes from** (most to least):
  - **Back earlier**: first back 5:00 on average, not 5:40. The fixed route backs only after his pigs, often at 30-40% Health.
  - **Take the pigs before the last camps**, while Health is high (most cells).
  - **Skip ahead**: after buff-fungus-sw go to fungus-w (the nearest camp up), not fungus-wsw.
  - **Freia and Petrus: back at ~4:10, then the Parasite at 5:00** (it is level 1 then). +600 team Vim. In 10 of their 12 cells (Petrus all 6, Freia 4).
  - **Salous: start on Basko's route** (buff-fish-s first). His own route (buff-fungus-sw first) is the worst start: up to +459 to +600 Vim from that choice (an upper bound, section 3).
- **Ganks from the clear pay only when the lane's wards miss**:
  - vs passive laners, from buff-fungus-sw / fungus-wsw into top (their wards see only 25-32% of that way): Basko, Salous, Freia, Desecrator gank there at L3.
  - vs aggressive laners, around their first ward (3:30): Freia L3 top at 3:12 (before it: 9% called off), Basko L3 top at 3:33 (just after it: 38%) (human2014 pool).
  - vs human laners: **no gank beats farming** before the first back (their wards see 55-70%).
- **Enemy map behaviour** (counter-jungling, laner dips, collapses, an invade at the start) costs 100-350 Vim on the best path. It changes **how** he clears more than **whether** he ganks.
- **The two open questions barely move it** (human preset): the best policy is the same in **10 of 12** jungler × pool cells at every value. Only Basko vs human2014 laners changes (details in Sensitivity).
- Old results are byte-identical (proof at the end). Tests: **332 pass** (310 + 22).
- Run it:
  - `python tools/first_clear_tree.py --table`: every cell (writes results/first_clear_tree.json). About 30 min; `--jungler freia` for one (about 5 min).
  - `python tools/first_clear_tree.py --table --polish`: the second pass (seeds every cell with the jungler's best policies).
  - `python tools/first_clear_tree.py --sens`: the two open questions (results/first_clear_tree_sens.json).

## 1. The model (tools/first_clear_tree.py)
### A node
- His engine (time, level, Health, Vim, cooldowns, items, buffs), where he is, and each camp's timer (when it is up again).
- Also: his route's camps not yet taken, pigs taken, ganks so far, Parasite taken.

### The choices at a node
| choice | what it does | when it is offered |
|---|---|---|
| keep clearing | the next camp on his route | his route has camps left and the camp won't kill him |
| start route X | (0:00 only) one of the 10 existing route options (route_order.routes: every first camp, then the shortest walk) | at 0:00 |
| skip ahead to X | the nearest camp of his route that is up (or up within 30 s) | it isn't the next one anyway |
| pigs | his Money Pigs (boar-nw) | up within 30 s, his route not done |
| gank | the lane nearest this camp: `enemy_pools.gank_value(level, minute, from_camp, start_health, preset, pool)` | at one of his camps, L2+, Health ≥ 35%, at most 2 before the back, not two in a row |
| Parasite | `parasite.parasite_take(engine=…)` from where he is | it is "safe" (wins with ≥ 25% Health), he arrives after 4:30 |
| back | recall + shop (the second loop's back: the build list, potions refilled), then the second loop to 8:00 | he is not at the fountain |
| back + Parasite | back, then the Parasite from the fountain, then the second loop | as Parasite |
| end | the default end of the clear (walk to the lane, gank there, back) | his route and pigs are done |

### Finishing a path (the rollout)
- Every node is judged by its finished path: the **default** from there.
  - His route in order, then his pigs, then the walk to the lane, the gank there (15 s, knob loop2_gank_s), back + shop, then the second loop's farming (the camp he can start soonest) to 8:00.
- **The root's path is the fixed route exactly**: `second_loop.run(setup, None, end_s=480, targets=parasite.build_list(sh))`.
  - Same Vim, XP, level, items, clock and Health at 8:00 for all six junglers (tested).
  - So "the fixed route" = his route + pigs + the gank at the lane + back + the second loop.
- One difference after a choice: if a camp would kill him, the default **goes back** (recall + shop). The fixed route instead recalls, heals and walks out for that one camp (run_clear's rule).
- **The gank at the end of the clear goes in only if it pays** (value > 0); otherwise he waits there (the clock is the second loop's either way). Without this, the fixed route was charged for ganks at 30% Health that no player would take.

### A gank's clock and Health
- He walks from the camp to the lane, then 15 s at the lane (loop2_gank_s: brush wait + chase + escape), called off or not.
- His Health afterwards: what the gank sims say he loses on average (hp_end), taken off his Health now.
- The gank sims start at one of 3 Health levels: full (≥ 85%), 70% (55-85%), 40% (below 55%).
- A gank's level, minute (vision) and camp come from the node.

### The score (Vim at 8:00)
- **Farm**: his kill Vim + his XP × 0.5 (v3_xp_in_vim).
- **Ganks**: each gank's v3 value (net3) without its time part (v3_time), ÷ v3 per_vim (0.00081). The clock already pays for his time: what he didn't farm.
  - Minus a detour's seconds × his clearing second (1.9 Vim + 5.3 XP × 0.5 = 4.55 Vim).
  - Minus a collapse (section 2).
- **Team Parasite Vim**: 4 of the 5 shares (each teammate gets the same Vim as him). A gank's value counts the team too (the target's loss), so this is the same currency.
- **Minus camp steals** (section 2).
- Tiebreak: Vim spent at the first back (his power).
- Deaths: inside the gank value (v3_death = −2.0 per death, about 2,500 Vim). A camp that would kill him is not a choice.

## 2. Enemy behaviour on the map (data/enemy_behaviour.json "map")
- A competent human by default (Muzzy's rule). Three presets, each value with its why in the file.
- The enemy laners' wards and the gank fights are e2a's (vision.py, enemy_pools.py). This section is what the enemy does **between** ganks.

| | human | passive | aggressive |
|---|---|---|---|
| invade at the start | 15% | 5% | 35% |
| enemy jungler steals, not knowing where he is (per min, his far side) | 0.1 | 0.03 | 0.2 |
| … knowing where he is (per min, his far side) | 0.4 | 0.2 | 0.7 |
| counter-jungling from | 3:00 | 4:00 | 2:30 |
| a sighting tells them where he is for | 60 s | 60 s | 60 s |
| enemy jungler's ward on his side from / up after | 2:30 / 60% | 2:00 / 90% | 4:00 / 40% |
| laner dips into its nearest camp (per min) | 0.03 | 0.01 | 0.06 |
| collapse on his gank: base / + if they knew | 15% / +25% | 5% / +15% | 25% / +25% |
| a collapse cuts the gank's gains / adds a death chance | 50% / 10% | 50% / 5% | 50% / 15% |

### The invade at the start
- A chance branch at the root: with the preset's chance, the enemy takes **his buff nearest their fountain** (buff-ugger-w, 486 m walk; the other two 500 m) by 1:55. It is back 5:00 later.
- He knows (his laners see them walk in): the tree searches that branch on its own (his route without the buff).
- Each cell's value = (1 − p) × normal + p × invaded, for the tree and the fixed route alike.

### Counter-jungling
- **His far side** = his camps whose nearest lane is not the one he is near (top: 6 camps, bottom: 4). At the fountain or the Parasite: all his camps.
- The rate is **for his whole far side** (one enemy jungler), shared by the far camps that are up.
- **Blind** (the enemy doesn't know where he is): applies to the far side of where he really is.
- **Knowing**: applies to the far side of where he was **seen**, × the chance they know.
- How they know where he is:
  - **He ganks**: seen for sure (a ward saw him and he called it off, or he fought in the lane). His other side is free for 60 s. ("He was seen top, so his bottom side is free.")
  - **The enemy jungler's ward**: its smart spot from the vision model (walls block sight, 29 m) is the walkable spot near one of his buffs that sees the most of his camps: it sees **buff-fungus-sw, fungus-ssw and fungus-wsw** (the centre of his jungle). A camp fight there is seen with chance = ward up × (1 − exp(−notice × fight seconds)).
  - **A laner's ward**: vision.p_knows_camp (0 at every camp today: e2a).
  - **The Parasite**: seen for sure (the centre).
- A steal's cost:
  - a camp he takes later: the chance it was gone × (his Vim + XP × 0.5 from it) × 2 (his loss + the enemy's gain, knob steal_enemy_gain 1.0);
  - a camp still up at 8:00: the chance it was taken × its value (the enemy's gain).
- It is an **expected value**: the engine still fights the camp (his level path doesn't drop a camp). Only the score pays for it. See UNSURE.

### Laner dips
- Humans dip into a camp between waves; bots never do (Muzzy). The camp nearest each lane: **fungus-w** (70 m from the top lane middle) and **fish-se** (78 m from bottom). The next ones are 103-128 m away.

### Collapses
- During his gank, someone arrives (the enemy jungler, or the mid laner rotating).
- Chance = base + "if they knew" × the chance they knew where he was before the gank.
- It cuts the gank's gains (damage, kill, burn, out of lane) by half, and adds a death chance for ganks that go in.

### How strong is each lever (human preset, human2014 pool, best path at 8:00)
| lever | Vim moved (6 junglers) | best policy changes |
|---|---|---|
| no steals at all | +131 to +413 | 2 of 6 (Salous, Viridian; Viridian's is a tie) |
| counter-jungling ×2 | −74 to −296 | 3 of 6 (Petrus, Freia, Desecrator); the old policy loses only 3-48 Vim there |
| laner dips ×3 | −40 to −71 | 1 of 6 (Salous; −24 Vim for the old one) |
| no collapses | 0 to +116 | 1 of 6 (Basko then skips ahead to buff-ugger-w and ganks top from there) |
| collapses ×2 | 0 | none |
| no team Parasite Vim | Freia −360, Petrus −386, others 0 | 2 of 6 (Freia, Petrus drop the Parasite) |
- Each row: a fresh seeded search with that change (.scratch/dawngate-e2b/levers.py, outside the repo; patches the preset in memory).
- Counter-jungling is the biggest map lever: it moves the score most and decides the order of his far-side camps.
- **The team's Parasite Vim is the biggest single lever** for Freia and Petrus: it is why they back at 4:10 and take it at 5:00.

## 3. The search
- **Beam search**: each depth keeps the 8 best open nodes (by their finished path's score). One node per (place, camps left, pigs, ganks, Parasite, 5-second time slot), the better one kept.
- **Seeds**: each cell is searched twice. The second pass keeps every node on the jungler's best paths from his other cells in the beam (`--polish`).
  - Why: a beam can drop the best path early. The first pass missed up to 290 Vim in a few cells (Freia passive bots, Viridian aggressive, Salous passive bots).
  - With seeds, each cell is at least as good as every policy found for that jungler elsewhere (when it is possible there).
  - Beam 8 vs 16 gave the same best path on two cells checked (Basko aggressive, Petrus human).
- **Expected value** over the enemy's chances: the invade is a real branch; steals and collapses are expected values in the score.
- Speed: ~360-400 paths per cell, ~20 s per branch. The rollouts run on the process pool (tools/parallel.py); gank sims are cached on disk (sim2_cache, results/_cache/first_clear_tree_parts.jsonl, keyed on every file but this one).
- "Matters most" (the * lines in the output): where the best path leaves the default, what that choice is worth against the best path found that keeps clearing there. **An upper bound**: the other choice's subtree is searched only as far as the beam reached.

## 4. The tables
### Gain over the fixed route (Vim at 8:00; normal branch parts; the EV with the invade branch is "tree / fixed")
| jungler | preset | pool | tree | fixed | gain | farm | ganks | Parasite (team) | steals | ganks taken | first back |
|---|---|---|---|---|---|---|---|---|---|---|---|
| basko | human | bots | 3120 | 2883 | +237 | +342 | −80 | 0 | −20 | - | 4:54 |
| basko | human | human2014 | 3120 | 2921 | +199 | +342 | −109 | 0 | −20 | - | 4:54 |
| basko | passive | bots | 3352 | 3017 | +335 | −92 | +457 | 0 | −22 | top L3 3:33, end top L5 5:59 | 6:14 |
| basko | passive | human2014 | 3463 | 3031 | +431 | −92 | +556 | 0 | −22 | top L3 3:33, end top L5 5:59 | 6:14 |
| basko | aggressive | bots | 2945 | 2664 | +281 | +206 | −77 | 0 | +135 | - | 2:40 |
| basko | aggressive | human2014 | 2991 | 2771 | +220 | +57 | +64 | 0 | +91 | top L3 3:33 | 5:51 |
| petrus | human | bots | 3980 | 3428 | +552 | +181 | −50 | +600 | −154 | - | 4:04 |
| petrus | human | human2014 | 3980 | 3471 | +509 | +181 | −83 | +600 | −154 | - | 4:04 |
| petrus | passive | bots | 4186 | 3546 | +640 | +181 | −74 | +600 | −54 | - | 4:04 |
| petrus | passive | human2014 | 4186 | 3559 | +627 | +181 | −86 | +600 | −54 | - | 4:04 |
| petrus | aggressive | bots | 3694 | 3205 | +489 | +133 | 0 | +600 | −151 | - | 4:20 |
| petrus | aggressive | human2014 | 3694 | 3205 | +489 | +133 | 0 | +600 | −151 | - | 4:20 |
| salous | human | bots | 3274 | 2444 | +830 | +524 | −2 | 0 | +324 | - | 5:18 |
| salous | human | human2014 | 3281 | 2456 | +825 | +524 | −17 | 0 | +324 | - | 5:18 |
| salous | passive | bots | 3455 | 2763 | +691 | +274 | +333 | 0 | +83 | top L3 3:11, end top L5 5:53 | 6:08 |
| salous | passive | human2014 | 3601 | 2782 | +819 | +274 | +461 | 0 | +83 | top L3 3:11, end top L5 5:53 | 6:08 |
| salous | aggressive | bots | 3097 | 2440 | +657 | +524 | 0 | 0 | +146 | - | 5:18 |
| salous | aggressive | human2014 | 3097 | 2440 | +657 | +524 | 0 | 0 | +146 | - | 5:18 |
| freia | human | bots | 3767 | 3219 | +548 | +205 | 0 | +600 | −215 | - | 4:17 |
| freia | human | human2014 | 3767 | 3219 | +548 | +205 | 0 | +600 | −215 | - | 4:17 |
| freia | passive | bots | 3948 | 3315 | +634 | +117 | 0 | +600 | −74 | - | 4:24 |
| freia | passive | human2014 | 4076 | 3315 | +762 | −144 | +850 | 0 | +56 | top L3 3:02, top L4 4:15 | 5:41 |
| freia | aggressive | bots | 3477 | 3025 | +452 | +205 | 0 | +600 | −318 | - | 4:17 |
| freia | aggressive | human2014 | 3518 | 3025 | +493 | +2 | +416 | 0 | +133 | top L3 3:12 | 3:58 |
| desecrator | human | bots | 3308 | 2902 | +406 | +447 | −48 | 0 | +66 | - | 5:25 |
| desecrator | human | human2014 | 3314 | 2898 | +415 | +447 | −45 | 0 | +66 | - | 5:25 |
| desecrator | passive | bots | 3424 | 3016 | +408 | +447 | −78 | 0 | +59 | - | 4:09 |
| desecrator | passive | human2014 | 3490 | 3026 | +463 | +297 | +135 | 0 | +50 | top L3 3:11 | 5:57 |
| desecrator | aggressive | bots | 3154 | 2692 | +462 | +447 | 0 | 0 | +124 | - | 4:09 |
| desecrator | aggressive | human2014 | 3154 | 2692 | +462 | +447 | 0 | 0 | +124 | - | 4:09 |
| viridian | human | bots | 3059 | 2774 | +285 | +204 | 0 | 0 | +80 | - | 5:36 |
| viridian | human | human2014 | 3059 | 2809 | +250 | +204 | −33 | 0 | +80 | - | 5:36 |
| viridian | passive | bots | 3187 | 2973 | +214 | +203 | −49 | 0 | +64 | - | 5:43 |
| viridian | passive | human2014 | 3187 | 2989 | +198 | +203 | −63 | 0 | +64 | - | 5:43 |
| viridian | aggressive | bots | 2944 | 2575 | +369 | +203 | 0 | 0 | +162 | - | 5:40 |
| viridian | aggressive | human2014 | 2944 | 2575 | +369 | +203 | 0 | 0 | +162 | - | 5:40 |
- "ganks" < 0 with no gank taken = the fixed route's end gank paid a little and the tree's path doesn't have it.
- "steals" > 0 = fewer steals than the fixed route (his far camps are taken sooner, or he is seen less).
- Bots vs human2014 pools give the same policy in most cells: the pool changes only the gank fights, and most best paths don't gank.

### The invade branch
- If the enemy takes buff-ugger-w at the start, the best path loses 90-150 Vim on average (vs the normal branch). The fixed route loses about nothing (−19 to +74): his route then skips that buff and walks less.
- The policy after an invade is usually the same idea one camp earlier: pigs then back (Basko, Viridian), the Parasite after a back (Petrus), skip ahead to buff-fungus-sw (Freia, Desecrator).

## 5. What it says per jungler (human2014 pool; the full lists: `--jungler <name>` or results/first_clear_tree.json)
### Basko
- Human laners: his route to ugger-wnw (4:33, L5, 97%), then **his pigs**, then **back at 4:55**. +199.
  - The fixed route takes buff-ugger-w, then the pigs, and backs at 5:45.
- Passive laners: **gank top from buff-fungus-sw at 3:21 (L3)** (their wards see 32% of that way), then skip to fungus-w, then buff-ugger-w; back 6:14 after the end gank. +431.
- Aggressive laners: the same gank from buff-fungus-sw (L3), reaching the lane at 3:33, just after their first ward (38% called off), then pigs, back 5:51. +220. In the bots pool: back at 2:40 and clear the rest with items (+281).
### Petrus
- Human and passive: his route to ugger-w (3:36, L4), **his pigs**, then **back at 4:05 and the Parasite at 5:00**. +509 to +640.
- Aggressive: skip ahead to fungus-wsw and buff-ugger-w, pigs, back at 4:21, the Parasite. +489.
- The Parasite is level 1 at 5:00 (it gains a level every 30 s): arriving at 5:00 is what makes it safe for him. Step (d)'s table (a back at 5:00, arriving ~5:45) said it kills him until 8:00.
### Salous
- **Start at buff-fish-s (Basko's route), not buff-fungus-sw (his own)**: worth +459 to +600 by itself.
- Then skip from buff-fungus-sw to fungus-w, pigs after ugger-w, back at 5:18. +657 to +830 (the biggest gain of the six: his fixed route is the slowest).
- Passive laners: also a gank top from buff-fungus-sw at 3:00 (L3).
### Freia
- Human and aggressive (bots pool): skip ahead to buff-fungus-sw then buff-ugger-w, **back at 4:17, the Parasite at 5:00**. +452 to +548.
- Passive (human2014): **two ganks top** (L3 at 3:02 from buff-fungus-sw, L4 at 4:15 from fungus-wsw), +850 from ganks. +762.
- Aggressive (human2014): **gank top from buff-fungus-sw (L3), at the lane at 3:12, before their first ward** (called off 9%), then back at 3:58 at 35% Health. +493.
### Desecrator
- Every preset: skip ahead through the centre (fungus-ssw, buff-fungus-sw, then fungus-w, buff-ugger-w), pigs, back 4:09-5:57. +406 to +571.
- Passive (human2014): also the gank top from buff-fungus-sw at 3:00 (L3).
### Viridian
- Every preset: his route, skip ahead one or two camps (fungus-w and buff-ugger-w, or buff-fungus-sw), **pigs at full Health**, back 5:36-5:43. +198 to +369 (the smallest gain: his clear already ends at full Health).
- Never ganks from the clear: his L3-L5 ganks are worth less than the camps.

## 6. Sensitivity: the two open questions (human preset, normal branch, both pools)
- Each value is a fresh search (seeded); "the default's policy there" = the default best policy replayed at that value.

| jungler, pool | join 0 | join 0.3 (default) | join 0.6 | first ward 1:00 | 1:30 (default) | 3:00 |
|---|---|---|---|---|---|---|
| basko, bots | same | pigs, back | same | same | pigs, back | same |
| basko, human2014 | same | pigs, back | **skip to buff-ugger-w, then the default** (its end gank top L5 pays +361) (+49) | same | pigs, back | **gank bottom from fish-se at L3, 2:47, before the ward** (+153) |
| petrus, both | same | pigs, back + Parasite | same | same | same | same |
| salous, both | same | Basko's route, skip, pigs, back | same | same | same | same |
| freia, both | same | skip, back + Parasite | same | same | same | same |
| desecrator, both | same | skip through the centre, pigs, back | same | same | same | same |
| viridian, both | same | skip, pigs, back | same | same | same | same |
- **The best policy is the same at every value in 10 of 12 cells.** Only Basko vs human2014 laners changes, at join 0.6 and at a 3:00 first ward.
- Where it changes, the default's policy loses 49 Vim (join 0.6) and 153 Vim (first ward 3:00).
- Why so little: under the human preset, ganks from the clear rarely beat farming (their wards see 55-70% of his ways in), so the join rate and the ward time only move gank values that the best path doesn't use.
- The fixed route moves more: join 0 → 0.6 moves its end gank by up to +73 Vim.
- **For Muzzy's answers this means**: they matter for the gank tables (e2a), hardly for the first clear. A 3:00 first ward opens an L3 bottom gank for Basko (as aggressive laners' 3:30 ward does for Freia and Basko).

## UNSURE
- **The team's Parasite Vim** (4/5 shares counted, knob team_parasite_vim): the single biggest lever for Freia and Petrus. No contest by the enemy is modelled at the pit, and no teammate time.
- **The Parasite at 5:00 (level 1)**: Freia and Petrus are "safe" only arriving at 5:00. A minute later it is level 3 and Petrus dies (step d). Is a solo take at 5:00 what 2014 players did? Ask Muzzy.
- **Counter-jungle rates** (0.1 / 0.4 per minute human): guesses; the biggest map lever.
- **A stolen camp is an expected value**: he still fights it in the engine (his level path keeps its XP, its buff); only the score pays. A real steal would also cost the buff and a little XP on the way.
- **A stolen camp's respawn** counts from his later take, not from the steal.
- **The 60 s sighting window**, the enemy jungler's ward spot (it sees the centre of his jungle: buff-fungus-sw, fungus-ssw, fungus-wsw) and its timing (2:30, 60% after): guesses.
- **Collapses**: chance and effect are guesses (15% + 25% if known; halves the gains; +10% death).
- **The invade**: always buff-ugger-w, always known to him, never contested.
- **A gank's clock is 15 s at the lane** (loop2_gank_s), called off or not; his Health after = the average loss.
- **Gank sims start at 3 Health levels** (full / 70% / 40%) and with his start items (gank_value has no item argument).
- **His death in a gank** costs only v3_death (no respawn time on the clock).
- **The default after a choice backs** when a camp would kill him; the fixed route heals and walks out (run_clear's rule).
- **The beam** (8 + seeds) isn't exhaustive: a better path may exist. "Matters most" regrets are upper bounds.
- **After the back** the path is the second loop's rule (no more choices) to 8:00.
- **Horizon 8:00**: a later horizon would value items bought at the first back more; an earlier one would favour skipping the back.

## For the next step
### The hooks
```
first_clear_tree.search(sh, preset, pool, invaded=None, beam=8, seeds=None) -> {root, best, ctx, n_eval}
first_clear_tree.run_combo(sh, preset, pool, seeds=None) -> both branches + EV (the table's row)
first_clear_tree.replay(sh, preset, pool, actions, invaded=None) -> the node of one policy (None if not possible)
first_clear_tree.summarize(res) -> {value, fixed, gain, actions, decisions, key, detail, fixed_detail}
first_clear_tree.score(rollout, ctx) -> (Vim at 8:00, parts)
first_clear_tree.what_if(join=, first_ward_s=, preset="human")   # context manager
first_clear_tree.map_values(preset) -> the "map" preset (flat)
first_clear_tree.TREE -> the search's settings (horizon, beam, max ganks, ...)
```
- An action list (results/first_clear_tree.json "actions") is the policy; `replay` re-scores it under other knobs.
- Not modelled yet: choices after the first back (a second gank, a counter-jungle of his own, the Parasite with a teammate), enemy-side camps, tower dives.

## Proof old results are unchanged
- Dumps made on a4a1478 before any change, re-run on the final code (.scratch/dawngate-e2b/):
  - **e1b's review dump** (old-path clears, second loop to 15:00, best_gank / run_gank, duels, every e1 kit gank and duel): 781,163 bytes, sha256 80622a90…ca0f8, **old = new**.
  - **e2a's review dump**, flat + v2 and flat + v3: 279,986 bytes, sha256 66b4d06b…2606, **old = new**, both modes.
  - **A new e2a-default dump** (wards + v3 gank_value with minute and from_camp for all six junglers, vision.p_seen for every lane × camp × preset, p_knows_camp, level_times, second_loop.run to 8:00 with the build list, parasite_take from that engine): 68,786 bytes, sha256 30018bc8…339e, **old = new**.
- No old file changed except data/enemy_behaviour.json, which gained a top-level "map" section (the presets e1b reads are untouched; test_presets_load_with_a_why_for_every_value still passes).
- Importing first_clear_tree changes no knob (tested in a fresh process).
- Tests: **332 pass** (310 + 22 in tools/tests/test_first_clear_tree.py).
  - Code breaks each failing a test (committed first; each break undone with `git stash push`): the default end gank paid when negative · the "known side" rule reversed · the invaded buff left in his route · collapses ignoring what the enemy knew · a steal counting only the enemy's gain · no potion refill on a back · seeds ignored.
