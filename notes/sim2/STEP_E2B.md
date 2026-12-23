# Sim 2.0 step (e2b): the first clear as a decision tree (2026-12-23)

Branch `dev/sim2-c`.
- Built: bed79a3 (tree + enemy map presets + tests) · 48d7ac4 (fixed-route test, all six) · 631462e (table, what-ifs) · b063c27 (seeds, replay) · fb6f322 (the table's second pass) · 7fcb0fa (sensitivity) · 41e70e9 (this note, first version).
- Review fixes (.scratch/dawngate-e2b-review/REPORT.md): 6f11582 (end gank's way in) · 086b4f8 (8:00 pro-rated; gains at 7:30 / 8:30) · 1673322 (pigs after his route) · 3ba9d68 (a wait at the lane) · 41b443f (Health not counted twice) · 1c11fad (steal cap; counter-jungle why) · 9f1ceca (Parasite margin; with / without readings) · 51432da (runner-up, ties) · 56853bc (beam 16) · aabea60 (golden test) · 98d680d + 6bca6d8 (table and sensitivity re-run) · the commit with this note.

## In one look
- After every camp he now chooses: keep clearing, skip ahead to the nearest camp, take his pigs, gank, take the Parasite, or go back.
- Every path is scored at **8:00** in Vim (his farm + XP, ganks, the team's Parasite Vim, minus camp steals). A fight still going at 8:00 counts only its share before 8:00. The fixed route is the root.
- **The tree beats the fixed route in all 36 cells**: **+297 to +1,078 Vim** by 8:00, **mean +587** (human +482, passive +634, aggressive +644).
  - The same policies at **7:30**: +211 to +927 (mean +534). At **8:30**: +294 to +1,100 (mean +622). The end time moves a cell by up to 356 Vim (Salous passive bots at 8:30), never its sign.
- **Where the gain comes from** (the gain split below, 4 cells):
  - **Not walking to the lane at the end of the clear** (his route, his pigs, then straight back): +28 to +195. The fixed route walks to the lane after his pigs and waits 15 s there.
  - **Ganks from the clear**, where the lane's wards miss: +420 to +1,729, minus the farm they cost (−59 to −996). Net +360 to +730 in the gank cells.
  - **Petrus and Freia: back at ~4:20, then the Parasite at 5:00** (it is level 1 then): +716 for Petrus (600 of it the team's).
  - **Fewer steals** (his far camps taken sooner, or seen less): −136 to +203.
  - "Back earlier" is **not** a cause by itself: the first back is at 5:34 on average, the fixed route's at 5:40.
- **Ganks pay much more than before the review**: 22 of 36 cells gank before the back (8 did before). The reason: a gank's Health was counted twice (fix 5). Now the engine pays for the Health he loses (his next camps, an earlier back), and the gank's price doesn't charge it again.
  - **But the engine pays only part of it**: in the top 3 cells ~200-340 Vim of gank Health is paid nowhere (he clears on at low Health for free). Not fixed yet; see "The top 3 cells".
- **Ties**: in **12 of 36 cells** the runner-up policy is within 25 Vim. Most are the same plan in a different order; three are a different plan (section 4).
- **The Parasite**: with a 5-point safety margin (he must keep 30% Health), Petrus (36%) and Freia (31.5%) still take it. Without the Parasite branch their gain drops by 9 to 273 Vim. Both readings are in section 5.
- **The two open questions**: our laners' join rate hardly moves the best policy (same, or a tie, in 8 of 12 cells). **A 3:00 human first ward changes it in 9 of 12 cells** (beyond a tie): an early gank before the ward pays +37 to +316.
- Old results are byte-identical (proof at the end). Tests: **342 pass** (310 + 32). All 10 of the review's code breaks are now caught.
- Run it:
  - `python tools/first_clear_tree.py --table --polish`: every cell, seeded with the jungler's best policies from results/first_clear_tree.json. About 60-70 min at beam 16. Run it one jungler (`--jungler petrus`) or one preset (`--preset human`) at a time with `--out`.
  - `python tools/first_clear_tree.py --sens`: the two open questions (results/first_clear_tree_sens.json). About 7-9 min per jungler.

## What moved in the review fixes, and why
| fix | what was wrong | now | what it moved (same policies, fixed route vs best) |
|---|---|---|---|
| 1. End gank's way in | valued from his last own camp; he really walks in from his pigs (once even on the wrong lane: Salous) | the lane nearest the pigs (top); the way in = the more-seen of that lane's two camps nearest the pigs (buff-ugger-w, the conservative pick); the sighting on the same lane | gain −61..0 per cell (mean −5); the review's +226..+258 artefact in the passive cells is gone |
| 2. The horizon | a camp started before 8:00 paid in full | only the share of its fight before 8:00 pays (Vim, XP, steal loss); gains also at 7:30 and 8:30 | gain −232..+165 per cell (mean +11); second_loop.run's own numbers untouched |
| 3. Pigs after his route | "his route, his pigs, back" couldn't be chosen | `pigs` is offered whenever the pigs aren't done (up within 30 s) | the no-team-Parasite lever for Petrus: −194 now (−386 before) |
| 4. A wait at the lane | the fixed route was "seen for sure" at an end gank it didn't make | p = 1 only for ganks that went in; a wait is seen with the lane's ward chance | gain −70..0 (mean −6) |
| 5. Health counted twice | the engine took the Health off him **and** the gank's price (v3_hp) charged it again; at the end gank he recalls, so he never pays it | v3_hp is left out of every gank's value | **the biggest mover**: gain −101..+1,289 (mean +269); the fixed route's end gank +0..+281. Ganks now pay in 22 cells |
| 6. Steal exposure | a steal was counted over a camp's whole up time | at most one respawn before his take (an earlier steal would be back up) | gain 0..+35 (mean +4); the counter-jungle "why" now says the known rate adds to the blind rate (0.5/min human, the code's rule) |
| 7. The Parasite knife edge | Petrus's Parasite rested on 25.38% vs a 25% line | knob `parasite_safe_margin` 0.05 (30% Health); every cell also without the Parasite | Petrus's 25.4% path is gone; his new Parasite path keeps 36% |
| 8. Search width | beam 8; "8 vs 16 the same" didn't hold | beam 16 + seeds; the runner-up and its gap per cell; under 25 Vim = tie | 12 ties; "no gank beats farming vs human laners" was a 1-Vim tie and is now false |
| 9. Tests | 22 tests caught 1 of 10 breaks | 32 tests: a golden score() with pinned numbers, gank clock + Health, every fix | 17 of 17 breaks caught (proof at the end) |
- "What it moved": each score-side fix undone alone, on the new best path and the fixed route of all 36 cells (.scratch/dawngate-e2b-fix/analyse.py moved). Fixes 3, 7 and 8 change which policies exist, so they show in the policies.
- Before the fixes: +198 to +830, mean +479. After: +297 to +1,078, mean +587. Fix 5 alone is worth more than the whole change; fixes 1 and 4 took a little off, fix 6 added a little.

## The gain split (normal branch, 4 cells)
| | Petrus human / human2014 | Salous human / human2014 | Basko passive / human2014 | Viridian aggressive / human2014 |
|---|---|---|---|---|
| tree − fixed | **+550** | **+701** | **+569** | **+792** |
| lane trip ("his route, his pigs, back" − fixed) | +100 | +137 | +28 | +195 |
| the Parasite (the path − the same without it) | +716 (600 team) | 0 | 0 | 0 |
| route + skip (farm) | −225 (the back + Parasite cost these camps) | −59 | −702 (the farm the ganks cost) | −996 (the farm the ganks cost) |
| ganks | 0 | +420 (the end gank from ugger-wnw: 9% called off) | +1,253 (top L3 3:33, top L4 4:32, end top L5) | +1,729 (top L3 3:24, top L4 4:32, end top L6) |
| steals | −41 | +203 | −9 | −136 |
| memo: what the pro-rating changed | +76 (the fixed route's overhang) | −58 | −22 | +165 (the fixed route's overhang) |
| memo: gain at 7:30 / 8:30 | +518 / +566 | +720 / +811 | +542 / +593 | +1,033 / +700 |
- Rows 2-6 add up to the gain. .scratch/dawngate-e2b-fix/analyse.py split.
- Model-real decision value, roughly:
  - **Petrus**: the Parasite (+716) minus what backing for it costs (−225), plus +100 for not walking to the lane.
  - **Salous**: his route start + skipping ahead and the end gank from ugger-wnw (+420), +203 of fewer steals (guessed rates).
  - **Basko passive, Viridian aggressive**: the ganks, net of the farm they cost: +551 and +733.
  - Viridian aggressive backs only at 7:39 (after three ganks): its gain is +1,033 at 7:30 but +700 at 8:30, the cell most tied to the end time.

### The top 3 cells, and where a gank's Health cost lands
| | Freia passive / human2014 | Freia aggressive / human2014 | Salous aggressive / human2014 |
|---|---|---|---|
| EV gain (normal branch) | **+1,078** (+1,078) | **+945** (+968) | **+932** (+785) |
| lane trip | +208 | +227 | +28 |
| the Parasite | 0 | 0 | 0 |
| route + skip (farm) | −491 | −303 | −9 |
| ganks | +1,326 (top L3 3:02, top L4 4:06) | +955 (top L4 3:25, 9% called off) | +581 (top L3 3:28) |
| steals | +35 | +90 | +185 |
| memo: what the pro-rating changed | −9 | −20 | −16 |
| memo: gain at 7:30 / 8:30 | +928 / +1,024 | +856 / +951 | +749 / +872 |
| **of the ganks: the Health-twice fix** (v3_hp no longer charged) | +476 | +578 | +340 |
| … what the engine charges back for that Health | −260 (inside "farm") | −374 (inside "farm") | **0** |
| … **Health cost that lands nowhere** | **~216** | **~204** | **~340** |
- Rows 2-6 add up to the normal-branch gain. .scratch/dawngate-e2b-fix/top3.py.
- "What the engine charges back": the same policy replayed with the ganks' Health loss **not** applied; the difference is what the lower Health cost him in the engine (slower or fewer camps, an earlier back).
- **The check found a partial artefact.** The engine only charges for low Health when a camp would kill him. Otherwise he just clears on at low Health, free:
  - Freia passive clears ugger-w at **6% Health** (5:41) after her two ganks.
  - Salous aggressive loses 30% Health in his gank and his path doesn't change at all: same camps, same back at 5:35 (at 23%). The engine charges 0.
- So about 200-340 Vim of each top cell is Health he loses in a gank and pays for nowhere: not in the score (fix 5), not in the engine.
- **What drives the +1,078**: Freia's two early top ganks vs passive laners (+1,326 of gank value, −491 of farm). About 216 of it is that unpaid Health, so ~+860 is model-real.
- **Not fixed yet** (it changes the headline; the main chat decides). My pick for the next step:
  - charge each mid-clear gank's Health once, at the larger of the two prices: max(v3_hp, the engine's own charge for it). The engine charge needs one extra replay per gank path (no Health loss), so ~1.3× the run time.
  - Other options: put v3_hp back and stop taking the Health off the engine (cheap, but then camps never kill him after a gank); or a price for every second spent below ~30% Health (a new guess).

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
| pigs | his Money Pigs (boar-nw) | not taken yet, up within 30 s (also once his route is done) |
| gank | the lane nearest this camp: `enemy_pools.gank_value(level, minute, from_camp, start_health, preset, pool)` | at one of his camps, L2+, Health ≥ 35%, at most 2 before the back, not two in a row |
| Parasite | `parasite.parasite_take(engine=…)` from where he is | it wins with ≥ 30% Health (the 25% "safe" line + the 5-point margin), he arrives after 4:30 |
| back | recall + shop (the second loop's back: the build list, potions refilled), then the second loop to 8:00 | he is not at the fountain |
| back + Parasite | back, then the Parasite from the fountain, then the second loop | as Parasite |
| end | the default end of the clear (walk to the lane, gank there, back) | his route and pigs are done |

### Finishing a path (the rollout)
- Every node is judged by its finished path: the **default** from there.
  - His route in order, then his pigs, then the walk to the lane, the gank there (15 s, knob loop2_gank_s), back + shop, then the second loop's farming (the camp he can start soonest) to 8:00.
- **The root's path is the fixed route exactly**: `second_loop.run(setup, None, end_s=480, targets=parasite.build_list(sh))`.
  - Same Vim, XP, level, items, clock and Health at 8:00 for all six junglers (tested).
  - So "the fixed route" = his route + pigs + the walk to the lane + 15 s there + back + the second loop.
- One difference after a choice: if a camp would kill him, the default **goes back** (recall + shop). The fixed route instead recalls, heals and walks out for that one camp (run_clear's rule).
- **The end gank's way in** (fix 1):
  - From one of his camps: that camp.
  - From his pigs (the fixed route, every jungler): he walks to the top lane (nearest the pigs). No gank sim starts at the pigs, so it is valued from the **more-seen** of the two top camps nearest the pigs: ugger-wnw and buff-ugger-w. That is buff-ugger-w for all six. The conservative pick: it never flatters the fixed route.
- **The end gank goes in only if it pays** (value > 0). Otherwise he only waits at the lane. A wait is seen only with the lane's ward chance (fix 4).

### A gank's clock and Health
- He walks from the camp to the lane, then 15 s at the lane (loop2_gank_s: brush wait + chase + escape), called off or not.
- His Health afterwards: what the gank sims say he loses on average (hp_end), taken off his Health now. That is how he pays for it (fix 5).
- The gank sims start at one of 3 Health levels: full (≥ 85%), 70% (55-85%), 40% (below 55%).
- A gank's level, minute (vision) and camp come from the node.

### The score (Vim at 8:00)
- **Farm**: his kill Vim + his XP × 0.5 (v3_xp_in_vim).
  - A fight still going at 8:00 pays only its share before 8:00 (fix 2). The engine (and second_loop.run) still count it in full; only the tree's score pro-rates.
- **Ganks**: each gank's v3 value (net3) without its time part (v3_time) and without its Health part (v3_hp), ÷ v3 per_vim (0.00081).
  - Time: the clock already pays for it (what he didn't farm).
  - Health: mid-clear, the engine takes it off him and he pays in his next camps; at the end gank he recalls at once, so he pays nothing.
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
| … knowing where he is: added on top (per min, his far side) | +0.4 (0.5 in all) | +0.2 (0.23) | +0.7 (0.9) |
| counter-jungling from | 3:00 | 4:00 | 2:30 |
| a sighting tells them where he is for | 60 s | 60 s | 60 s |
| enemy jungler's ward on his side from / up after | 2:30 / 60% | 2:00 / 90% | 4:00 / 40% |
| laner dips into its nearest camp (per min) | 0.03 | 0.01 | 0.06 |
| collapse on his gank: base / + if they knew | 15% / +25% | 5% / +15% | 25% / +25% |
| a collapse cuts the gank's gains / adds a death chance | 50% / 10% | 50% / 5% | 50% / 15% |
- A steal in the minute after he is seen (human): 1 − exp(−0.5) ≈ 2 in 5. The why in the file now says so (it said 1 in 3).

### The invade at the start
- A chance branch at the root: with the preset's chance, the enemy takes **his buff nearest their fountain** (buff-ugger-w, 486 m walk; the other two 500 m) by 1:55. It is back 5:00 later.
- He knows (his laners see them walk in): the tree searches that branch on its own (his route without the buff).
- Each cell's value = (1 − p) × normal + p × invaded, for the tree and the fixed route alike.

### Counter-jungling
- **His far side** = his camps whose nearest lane is not the one he is near (top: 6 camps, bottom: 4). At the fountain or the Parasite: all his camps.
- The rate is **for his whole far side** (one enemy jungler), shared by the far camps that are up.
- **Blind** (the enemy doesn't know where he is): applies to the far side of where he really is.
- **Knowing**: applies to the far side of where he was **seen**, × the chance they know. Added to the blind rate.
- How they know where he is:
  - **He ganks** (and goes in): seen for sure. His other side is free for 60 s. ("He was seen top, so his bottom side is free.")
  - **He only waits at the lane** (the end gank that doesn't pay): seen with the lane's ward chance.
  - **The enemy jungler's ward**: its smart spot from the vision model (walls block sight, 29 m) is the walkable spot near one of his buffs that sees the most of his camps: it sees **buff-fungus-sw, fungus-ssw and fungus-wsw** (the centre of his jungle). A camp fight there is seen with chance = ward up × (1 − exp(−notice × fight seconds)).
  - **A laner's ward**: vision.p_knows_camp (0 at every camp today: e2a).
  - **The Parasite**: seen for sure (the centre).
- A steal's cost:
  - a camp he takes later: the chance it was gone × (his Vim + XP × 0.5 from it) × 2 (his loss + the enemy's gain, knob steal_enemy_gain 1.0);
  - only a steal in the **last respawn before his take** counts (180 s small camps, 300 s buffs): an earlier one would be back up (fix 6);
  - a camp still up at 8:00: the chance it was taken × its value (the enemy's gain).
- It is an **expected value**: the engine still fights the camp (his level path doesn't drop a camp). Only the score pays for it. See UNSURE.

### Laner dips
- Humans dip into a camp between waves; bots never do (Muzzy). The camp nearest each lane: **fungus-w** (70 m from the top lane middle) and **fish-se** (78 m from bottom). The next ones are 103-128 m away.

### Collapses
- During his gank, someone arrives (the enemy jungler, or the mid laner rotating).
- Chance = base + "if they knew" × the chance they knew where he was before the gank.
- It cuts the gank's gains (damage, kill, burn, out of lane) by half, and adds a death chance for ganks that go in.

### How strong is each lever (human preset, human2014 pool, normal branch, best path at 8:00)
| lever | Vim moved (6 junglers) | best policy changes |
|---|---|---|
| no steals at all | +172 to +414 | 3 of 6 (Basko, Salous, Viridian; the old policy loses 100, 7 and 23 there) |
| counter-jungling ×2 | −75 to −237 | 3 of 6 (Basko, Salous, Freia; the old policy loses 56, 92, 142) |
| laner dips ×3 | −39 to −69 | 2 of 6 (Basko, Freia; ties: 6 and 16) |
| no collapses | 0 to +292 | 4 of 6 (Basko, Salous, Freia, Viridian gank more; the old policy loses 47-277) |
| collapses ×2 | +3 to −86 | 3 of 6 (Basko −45, Salous −64, Freia: a 3-Vim tie) |
| no team Parasite Vim | Petrus −194, Freia −10, others 0 | 2 of 6 (Petrus, Freia drop the Parasite) |
- Each row: a fresh seeded search with that change (.scratch/dawngate-e2b-fix/levers.py, outside the repo; patches the preset in memory).
- Basko's "no team Parasite Vim" row came out +17 though Basko never takes the Parasite: the search's own noise (its seeds came from the new table, the table's from the old one). A tie.
- **Steals are still the biggest map lever. Collapses are now a close second**: ganks pay more, so what cuts them matters more.

## 3. The search
- **Beam search**: each depth keeps the **16** best open nodes (by their finished path's score). One node per (place, camps left, pigs, ganks, Parasite, 5-second time slot), the better one kept.
- **Seeds** (`--polish`): every node on the jungler's best paths from an earlier table stays in the beam.
  - Why: a beam can drop the best path early.
  - This table was seeded with the pre-review table's policies.
  - Checked after: each cell's best vs every other best policy of that jungler, replayed there. Two cells are beaten: Viridian aggressive/bots by 28 Vim (its human2014 policy) and Desecrator passive/bots by 7. So a cell can be up to ~30 Vim short.
- **The beam width, measured** (unseeded, normal branch):
  - Basko human/human2014: beam 8 and 16 find 3373 (gank top, pigs, back); **32 finds 3424** (+51: a second gank). Viridian human/bots: 3081 at 8, 16 and 32.
  - Time per branch: ~25 s (8), ~40 s (16), ~115 s (32). The table at 32 would take ~2.5 h, so 16 + seeds.
- **Runner-up and ties**: for each cell, the best other policy found (a different path, not just a different order of 'keep clearing') and its gap. **Under 25 Vim is a tie** (knob tie_vim, less than one small camp).
- **Expected value** over the enemy's chances: the invade is a real branch; steals and collapses are expected values in the score.
- Speed: ~750-800 paths per branch, ~40-90 s. The rollouts run on the process pool (tools/parallel.py); gank sims are cached on disk (sim2_cache, results/_cache/first_clear_tree_parts.jsonl, keyed on every file but this one).
- "Matters most" (the * lines in the output): where the best path leaves the default, what that choice is worth against the best path found that keeps clearing there. **An upper bound**: the other choice's subtree is searched only as far as the beam reached.

## 4. The tables
### Gain over the fixed route (Vim at 8:00, pro-rated; "tree / fixed / gain / 7:30 / 8:30" are the EV with the invade branch; the parts are the normal branch)
| jungler | preset | pool | tree | fixed | gain | 7:30 | 8:30 | farm | ganks | Parasite (team) | steals | ganks taken | first back | runner-up gap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| basko | human | bots | 3273 | 2976 | +297 | +229 | +294 | −39 | +290 | 0 | +19 | top L5 4:46 | 5:50 | **tie** (14) |
| basko | human | human2014 | 3375 | 3011 | +364 | +296 | +361 | −39 | +357 | 0 | +19 | top L5 4:46 | 5:50 | **tie** (18) |
| basko | passive | bots | 3458 | 3036 | +422 | +321 | +463 | −172 | +563 | 0 | +33 | top L3 3:33, top L4 4:32 | 6:13 | 26 |
| basko | passive | human2014 | 3618 | 3051 | +568 | +543 | +587 | −560 | +1122 | 0 | +7 | top L3 3:33, top L4 4:32, end top L5 6:36 | 6:51 | 29 |
| basko | aggressive | bots | 3395 | 2873 | +523 | +455 | +544 | −15 | +638 | 0 | −111 | bottom L3 2:47, top L4 4:18 | 5:39 | 108 |
| basko | aggressive | human2014 | 3710 | 3016 | +695 | +720 | +681 | −596 | +1417 | 0 | −132 | bottom L2 2:06, top L4 4:15, end top L5 6:36 | 6:51 | 51 |
| petrus | human | bots | 3957 | 3437 | +521 | +489 | +533 | +209 | −143 | 600 | −95 | - | 4:21 | 82 |
| petrus | human | human2014 | 3966 | 3457 | +509 | +478 | +522 | +209 | −163 | 600 | −95 | - | 4:21 | 82 |
| petrus | passive | bots | 4141 | 3492 | +649 | +582 | +643 | +209 | −103 | 600 | −31 | - | 4:21 | 35 |
| petrus | passive | human2014 | 4145 | 3500 | +645 | +578 | +639 | +209 | −111 | 600 | −31 | - | 4:21 | 210 |
| petrus | aggressive | bots | 3659 | 3264 | +396 | +387 | +455 | +209 | −137 | 600 | −132 | - | 4:21 | 106 |
| petrus | aggressive | human2014 | 3690 | 3287 | +402 | +393 | +461 | +209 | −161 | 600 | −132 | - | 4:21 | **tie** (18) |
| salous | human | bots | 3244 | 2564 | +680 | +688 | +785 | +259 | +208 | 0 | +189 | end top L5 5:23 | 5:38 | 42 |
| salous | human | human2014 | 3308 | 2584 | +724 | +743 | +861 | +259 | +253 | 0 | +189 | end top L5 5:23 | 5:38 | 66 |
| salous | passive | bots | 3458 | 2810 | +647 | +659 | +1004 | +42 | +469 | 0 | +136 | top L3 3:12, top L4 4:24 | 6:05 | **tie** (1) |
| salous | passive | human2014 | 3643 | 2830 | +814 | +773 | +890 | −232 | +994 | 0 | +52 | top L3 3:28, top L5 5:34, end top L5 6:21 | 6:36 | 56 |
| salous | aggressive | bots | 3281 | 2578 | +702 | +690 | +876 | +309 | +171 | 0 | +163 | top L3 3:28 | 5:35 | 71 |
| salous | aggressive | human2014 | 3547 | 2614 | +932 | +908 | +1100 | +309 | +313 | 0 | +163 | top L3 3:28 | 5:35 | 71 |
| freia | human | bots | 3757 | 3246 | +512 | +506 | +522 | +174 | 0 | 600 | −243 | - | 4:17 | **tie** (5) |
| freia | human | human2014 | 3783 | 3246 | +537 | +506 | +549 | +174 | 0 | 600 | −243 | - | 4:17 | **tie** (10) |
| freia | passive | bots | 4115 | 3324 | +791 | +641 | +750 | −302 | +1038 | 0 | +53 | top L3 3:02, top L4 4:06 | 5:52 | **tie** (18) |
| freia | passive | human2014 | 4403 | 3326 | +1078 | +927 | +1037 | −302 | +1326 | 0 | +53 | top L3 3:02, top L4 4:06 | 5:52 | **tie** (18) |
| freia | aggressive | bots | 3787 | 3085 | +702 | +548 | +713 | −114 | +653 | 0 | +127 | top L4 3:25 | 4:50 | 59 |
| freia | aggressive | human2014 | 4032 | 3087 | +945 | +802 | +1007 | −114 | +955 | 0 | +127 | top L4 3:25 | 4:50 | 31 |
| desecrator | human | bots | 3448 | 2997 | +451 | +378 | +442 | +206 | +319 | 0 | −44 | top L5 4:56 | 5:37 | 159 |
| desecrator | human | human2014 | 3561 | 3019 | +542 | +469 | +533 | +206 | +407 | 0 | −44 | top L5 4:56 | 5:37 | 159 |
| desecrator | passive | bots | 3614 | 3043 | +570 | +417 | +581 | −79 | +624 | 0 | +31 | top L3 3:12, top L4 4:26 | 5:43 | **tie** (1) |
| desecrator | passive | human2014 | 3821 | 3052 | +769 | +655 | +762 | −279 | +1029 | 0 | +31 | top L2 2:06, top L2 3:12 | 5:46 | 48 |
| desecrator | aggressive | bots | 3362 | 2867 | +495 | +419 | +529 | +206 | +200 | 0 | +107 | top L3 3:26 | 5:36 | **tie** (10) |
| desecrator | aggressive | human2014 | 3623 | 2814 | +808 | +750 | +810 | −93 | +955 | 0 | −43 | bottom L2 2:05, top L4 4:25 | 6:04 | **tie** (5) |
| viridian | human | bots | 3059 | 2723 | +336 | +230 | +387 | +369 | −108 | 0 | +90 | - | 5:32 | 62 |
| viridian | human | human2014 | 3060 | 2750 | +311 | +211 | +346 | +369 | −135 | 0 | +90 | - | 5:32 | 62 |
| viridian | passive | bots | 3174 | 2839 | +335 | +249 | +399 | +369 | −80 | 0 | +49 | - | 5:32 | 57 |
| viridian | passive | human2014 | 3174 | 2849 | +324 | +239 | +389 | +369 | −91 | 0 | +49 | - | 5:32 | 57 |
| viridian | aggressive | bots | 3096 | 2606 | +490 | +623 | +410 | −673 | +1301 | 0 | −53 | top L3 3:24, top L4 4:32, end top L6 7:24 | 7:39 | **tie** (16) |
| viridian | aggressive | human2014 | 3306 | 2666 | +640 | +713 | +514 | −673 | +1490 | 0 | −25 | top L3 3:24, top L4 4:32, end top L6 7:24 | 7:39 | 28 |
- Generated from results/first_clear_tree.json (.scratch/dawngate-e2b-fix/analyse.py table). Times are rounded (the code's mmss), not cut off.
- "ganks" < 0 with no gank taken = the fixed route's end gank paid and the tree's path doesn't have it (it backs from the pigs).
- "steals" > 0 = fewer steals than the fixed route.
- "ganks taken": the time is when he reaches the lane; "end" = the default end gank (it went in).
- **The ties that are a different plan** (the rest are the same choices in another order):
  - Petrus aggressive/human2014: the Parasite path vs "gank top, fungus-w, pigs, back" (18 Vim).
  - Freia human (both pools): two Parasite paths (skip to buff-fungus-sw, or to fungus-w / buff-ugger-w with the pigs).
  - Basko human (both pools): two gank paths (with or without a second gank).

### The invade branch
- If the enemy takes buff-ugger-w at the start, the best path loses 141 Vim on average (−518 to +81) vs the normal branch. The fixed route loses 63 (−408 to +170: Petrus's route then skips that buff and walks less).
- The policy after an invade: usually a gank top from his last camp, then pigs and back. Petrus gives up the Parasite there (gank, pigs, back).

## 5. The Parasite: with and without (Muzzy is asked whether a 2014 jungler soloed it at 5:00)
| cell (EV) | with the Parasite (30% line) | without the Parasite | Health he keeps | the margin at which it flips |
|---|---|---|---|---|
| Petrus human, bots | +521: skip ahead, pigs, back 4:21 + Parasite | +305: skip ahead, pigs (then the end gank) | 36.1% | 0.11 (a 36% line) |
| Petrus human, human2014 | +509 | +344 (same policy) | 36.2% | 0.11 |
| Petrus passive, bots | +649 | +376: 2 ganks top, pigs, back | 36.1% | 0.11 |
| Petrus passive, human2014 | +645 | +445 (same) | 36.1% | 0.11 |
| Petrus aggressive, bots | +396 | +327: gank top, fungus-w, pigs, back | 36.1% | 0.11 |
| Petrus aggressive, human2014 | +402 | +390 (same; a tie) | 36.1% | 0.11 |
| Freia human, bots | +512: skip ahead twice, back 4:17 + Parasite | +346: fungus-w, 2 ganks top, pigs | 31.5% | 0.065 (a 31.5% line) |
| Freia human, human2014 | +537 | +528: buff-fungus-sw, buff-ugger-w, gank, pigs, back (a 9-Vim tie) | 31.5% | 0.065 |
| every other cell | no Parasite on the best path (Basko, Salous, Desecrator, Viridian never win it safely; Freia's passive and aggressive cells gank instead) | same | - | - |
- "The plain 25% line" (margin 0) gives the same best policy in every cell: no Parasite take between 25% and 30% wins.
- **Why 30%** (knob parasite_safe_margin 0.05): the tree picks the one back time + items out of ~10 that clears the line (a selection, like the horizon). One item swap at the first back moves his Health left by ~7 points (Freia Time → Clarity: 24% → 31%; Petrus Power → Might: dies → 25.4%). Half of that is 5 points.
- **For Muzzy's answer**: "yes, soloed at 5:00" keeps the Petrus and Freia lines above. "No" makes Petrus a farming (human) or ganking (passive, aggressive) jungler, and Freia a ganker; Petrus loses 12-273 Vim of gain, Freia 9-166.

## 6. What it says per jungler (human2014 pool; the full lists: `--jungler <name>` or results/first_clear_tree.json)
### Basko
- Human laners: his route to ugger-wnw, then **gank top from ugger-wnw at 4:46 (L5)** (only 9% called off: that way in is the lane's blind spot), then buff-ugger-w, his pigs, **back at 5:50**. +364. A tie (18 Vim) with a variant.
- Passive laners: **gank top from buff-fungus-sw at 3:33 (L3) and from fungus-wsw at 4:32 (L4)**, skip ahead to fungus-w and buff-ugger-w, pigs, then the end gank. +568.
- Aggressive laners: **gank bottom at 2:06 (L2), before their first ward**, then top at 4:15 (L4) and the end gank. +695.
### Petrus
- Every preset: skip ahead to fungus-wsw and buff-ugger-w, **his pigs, back at 4:21 and the Parasite at 5:00** (36% Health left). +402 to +649.
- Without the Parasite (section 5): farm and back (human), or ganks (passive, aggressive).
### Salous
- **Start at buff-fish-s (Basko's route), not buff-fungus-sw (his own)**, skip ahead to fungus-w and buff-ugger-w, pigs.
- Human laners: then the default: ugger-wnw and **the end gank from there (L5, 9% called off)**, back 5:38. +724.
- Passive: also a gank top from buff-fungus-sw at 3:28 (L3) and from ugger-wnw at 5:34. +814.
- Aggressive: a gank top from buff-fungus-sw at 3:28 (L3, before their first ward). +932.
### Freia
- Human laners: skip ahead to buff-fungus-sw and buff-ugger-w, **back at 4:17, the Parasite at 5:00** (31.5% Health). +537. Without it a gank path is 9 Vim behind.
- Passive: **two ganks top** (L3 at 3:02 from buff-fungus-sw, L4 at 4:06 from fungus-wsw). +1,078, the biggest gain.
- Aggressive: **gank top from fungus-wsw at 3:25 (L4), before their first ward** (9% called off), back at 4:50. +945.
### Desecrator
- Human laners: skip through the centre (fungus-w, buff-ugger-w), **gank top from ugger-wnw at 4:56 (L5)**, pigs, back 5:37. +542.
- Passive: start at buff-fungus-sw, **two L2 ganks top** (2:06 and 3:12), back 5:46. +769.
- Aggressive: **gank bottom at 2:05 (L2)** and top at 4:25 (L4). +808.
### Viridian
- Human and passive laners: skip ahead (fungus-w, buff-ugger-w), **pigs at full Health, back 5:32**. +311 to +335. Never ganks vs these laners: his ganks are worth less than the camps.
- Aggressive laners: **two ganks top** (3:24 L3 before their ward, 4:32 L4) and the end gank at L6, back only at 7:39. +640 (+713 at 7:30, +514 at 8:30: the cell most tied to the end time).
### Vs human laners, in short
- Basko, Salous and Desecrator gank top from **ugger-wnw**: the lane's wards see only 9-17% of that way in.
- Petrus and Freia take the Parasite. Viridian farms.
- (Before the review the doc said "no gank beats farming vs human laners": that was a 1-Vim tie, and with the Health fix it is false.)

## 7. Sensitivity: the two open questions (human preset, normal branch, both pools)
- Each value is a fresh search (seeded); "the default's policy there" = the default best policy replayed at that value. A change under 25 Vim is a tie.

| jungler, pool | join 0 | join 0.3 (default) | join 0.6 | first ward 1:00 | 1:30 (default) | 3:00 |
|---|---|---|---|---|---|---|
| basko, bots | buff-ugger-w first, then gank (+46) | gank top, pigs, back | tie (+16) | tie (+16) | same | **gank bottom + top before the back** (+300) |
| basko, human2014 | buff-ugger-w first, then gank (+46) | gank top, pigs, back | gank, buff-ugger-w, pigs (+32) | tie (+16) | same | **fish-s, 2 ganks** (+297) |
| petrus, bots | same | skip, pigs, back + Parasite | same | same | same | tie (+22) |
| petrus, human2014 | same | skip, pigs, back + Parasite | same | same | same | **fish-s, gank bottom, back + Parasite** (+84) |
| salous, bots | skip, pigs, back (+30) | Basko's route, skip, pigs | same | same | same | **fish-s, gank bottom** (+144) |
| salous, human2014 | same | Basko's route, skip, pigs | same | same | same | **2 ganks** (+316) |
| freia, bots | tie (+3) | skip, back + Parasite | same | same | same | same |
| freia, human2014 | same | skip, back + Parasite | **a gank instead of the Parasite** (+77) | same | same | **fish-s, gank bottom, back** (+219) |
| desecrator, bots | same | skip, gank top, pigs, back | same | same | same | **2 ganks** (+181) |
| desecrator, human2014 | same | skip, gank top, pigs, back | same | same | same | **2 ganks** (+314) |
| viridian, bots | same | skip, pigs, back | same | same | same | same |
| viridian, human2014 | same | skip, pigs, back | same | same | same | **2 ganks** (+37) |
- (+N) = what the new best policy gains over the default's policy replayed at that value.
- **Our laners' join rate**: the best policy is the same or a tie in 8 of 12 cells. Basko (both pools), Salous bots and Freia human2014 change, by 30-77 Vim.
- **A 1:00 first ward**: nothing beyond a tie.
- **A 3:00 first ward**: the best policy changes in 9 of 12 cells beyond a tie (not Viridian bots, Freia bots, or Petrus bots: +22): an early gank before the lane's first ward, worth +37 to +316.
- The fixed route moves too: join 0 → 0.6 moves it by 0 (Freia: her end gank never pays) to +73 (its end gank).
- **For Muzzy's answers this means**: the join rate matters little for the first clear. **When human laners place their first ward matters a lot**: a late first ward opens early ganks for five of the six.

## UNSURE
- **The Health fix (5) is the biggest mover** (+269 mean, −101 to +1,289 per cell). It rests on the engine paying for lost Health well enough: slower next camps, an earlier back, a camp that would kill him becoming a back. It doesn't charge lane pressure or the risk of a later fight at low Health. **Checked on the top 3 cells: the engine charges back 0-374 of the 340-578 Vim of Health their ganks cost, so ~200-340 Vim per top cell is unpaid** (section "The top 3 cells").
- **The team's Parasite Vim** (4/5 shares counted, knob team_parasite_vim): the single biggest lever for Petrus. No contest by the enemy is modelled at the pit, and no teammate time.
- **The Parasite at 5:00 (level 1)**: Freia and Petrus are safe only arriving at 5:00. A minute later it is level 3 and Petrus dies (step d). Is a solo take at 5:00 what 2014 players did? Ask Muzzy (section 5 shows both answers).
- **The 30% Parasite line** (margin 0.05): a judgement from one item swap's effect, not a measured fight spread.
- **Counter-jungle rates** (0.1 + 0.4 per minute human): guesses.
- **A stolen camp is an expected value**: he still fights it in the engine (his level path keeps its XP, its buff); only the score pays. A real steal would also cost the buff and a little XP on the way.
- **A stolen camp's respawn** counts from his later take, not from the steal; and only the last respawn before his take is exposed.
- **The 60 s sighting window**, the enemy jungler's ward spot (it sees the centre of his jungle: buff-fungus-sw, fungus-ssw, fungus-wsw) and its timing (2:30, 60% after): guesses.
- **Collapses**: chance and effect are guesses (15% + 25% if known; halves the gains; +10% death). Now a close second map lever.
- **The invade**: always buff-ugger-w, always known to him, never contested.
- **The end gank from the pigs**: valued from buff-ugger-w (the more-seen camp), a conservative stand-in: no gank sim starts at the pigs.
- **A gank's clock is 15 s at the lane** (loop2_gank_s), called off or not; his Health after = the average loss.
- **Gank sims start at 3 Health levels** (full / 70% / 40%) and with his start items (gank_value has no item argument).
- **His death in a gank** costs only v3_death (no respawn time on the clock); he stays alive at 5% Health.
- **The default after a choice backs** when a camp would kill him; the fixed route heals and walks out (run_clear's rule).
- **The beam** (16 + seeds) isn't exhaustive: beam 32 found +51 in one cell, and two cells are up to 28 Vim short of a policy found elsewhere. Read gaps under ~50 Vim as "about the same". "Matters most" regrets are upper bounds.
- **After the back** the path is the second loop's rule (no more choices) to 8:00.
- **Horizon 8:00, pro-rated**: the 7:30 and 8:30 columns show how much each cell leans on it (Viridian aggressive most: +713 / +514; Salous passive bots +659 / +1,004).

## For the next step
### The hooks
```
first_clear_tree.search(sh, preset, pool, invaded=None, beam=16, seeds=None) -> {root, best, ctx, n_eval, parasite_tries, runner_up}
first_clear_tree.run_combo(sh, preset, pool, seeds=None, readings=True) -> both branches + EV + gain_at (7:30/8:00/8:30) + no_parasite / parasite_at_25 readings + parasite_flip_margin
first_clear_tree.replay(sh, preset, pool, actions, invaded=None, horizon=None) -> the node of one policy (None if not possible)
first_clear_tree.summarize(res) -> {value, fixed, gain, actions, decisions, key, detail, fixed_detail, runner_up, parasite_best_hp}
first_clear_tree.score(rollout, ctx) -> (Vim at the horizon, pro-rated; parts incl. overhang)
first_clear_tree.what_if(join=, first_ward_s=, preset="human")   # context manager
first_clear_tree.map_values(preset) -> the "map" preset (flat)
first_clear_tree.TREE -> the search's settings (horizon, beam, max ganks, tie_vim, parasite, parasite_safe_margin, ...)
```
- An action list (results/first_clear_tree.json "actions") is the policy; `replay` re-scores it under other knobs or another horizon.
- Build picks on top of this: score at 7:30 / 8:00 / 8:30, keep the Parasite readings apart, and treat gaps under 25 Vim as ties.
- Not modelled yet: choices after the first back (a second gank, a counter-jungle of his own, the Parasite with a teammate), enemy-side camps, tower dives.

## Proof old results are unchanged
- Dumps made on a4a1478 before any e2b change, re-run on the final code (after the review fixes):
  - **The e2b review's dump** (.scratch/dawngate-e2b-review/mydump.py: clears, second_loop to 8:00 / 15:00, parasite_take, gank_value with minute + camp, vision.p_seen): 68,479 bytes, sha256 215dbb1f…f7c779, **old = new**.
  - **e1b's review dump** (old-path clears, second loop to 15:00, best_gank / run_gank, duels, every e1 kit gank and duel): 781,163 bytes, sha256 80622a90…ca0f8, **old = new**.
  - **e2a's review dump**, flat + v2 and flat + v3: 279,986 bytes, sha256 66b4d06b…2606, **old = new**, both modes.
  - **The e2a-default dump** (wards + v3 gank_value, vision.p_seen, p_knows_camp, level_times, second_loop.run to 8:00, parasite_take): 68,786 bytes, sha256 30018bc8…339e, **old = new**.
- No old file changed except data/enemy_behaviour.json, which has a top-level "map" section (the presets e1b reads are untouched; the review fixes changed only three "why" texts inside "map").
- Importing first_clear_tree changes no knob (tested in a fresh process).
- Tests: **342 pass** (310 + 32 in tools/tests/test_first_clear_tree.py).
- Code breaks (each made in the repo after a commit, undone with `git stash push`; .scratch/dawngate-e2b-fix/mutate.py, mutate.txt): **17 of 17 caught**.
  - The review's 10:
    - team Parasite 5/5 → test_golden_score_of_a_hand_made_path
    - gank time counted twice → test_a_gank_is_not_charged_for_health_the_engine_already_pays, golden
    - the gank's Health loss not applied → test_a_gank_from_the_clear_walks_on_the_clock_and_costs_his_health
    - the detour not charged → test_collapse_cuts_a_gank_more_when_they_know, golden
    - no enemy gain for a camp up at 8:00 → golden
    - counter-jungling from 0:00 → golden
    - XP left out of the farm → test_a_camp_in_progress_at_the_horizon_pays_only_its_share_before_it, golden
    - the Parasite seen top, not the centre → golden
    - the Parasite's safe check replaced by "won" → test_the_parasite_needs_its_safe_margin
    - the gank's walk off the clock → test_a_gank_from_the_clear_walks_on_the_clock_and_costs_his_health
  - Each fix undone: end gank from the less-seen camp → test_fixed_end_gank_is_valued_on_the_lane_he_walks_to · no pro-rating → test_a_camp_in_progress…, golden · pigs only while his route is left → test_route_then_pigs_then_back_is_reachable · a wait seen for sure → test_a_wait_at_the_lane_is_seen_only_with_the_wards_chance · v3_hp kept → test_a_gank_is_not_charged…, golden · no steal cap → test_a_steal_counts_at_most_one_respawn_before_his_take, golden · the margin ignored → test_the_parasite_needs_its_safe_margin.
  - The builder's 7 breaks (before the review) are still covered by the same tests.
