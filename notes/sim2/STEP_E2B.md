# Sim 2.0 step (e2b): the first clear as a decision tree (2026-12-23)

Branch `dev/sim2-c`.
- Built: bed79a3 (tree + enemy map presets + tests) · 48d7ac4 (fixed-route test, all six) · 631462e (table, what-ifs) · b063c27 (seeds, replay) · fb6f322 (the table's second pass) · 7fcb0fa (sensitivity) · 41e70e9 (this note, first version).
- Review fixes (.scratch/dawngate-e2b-review/REPORT.md): 6f11582 (end gank's way in) · 086b4f8 (8:00 pro-rated; gains at 7:30 / 8:30) · 1673322 (pigs after his route) · 3ba9d68 (a wait at the lane) · 41b443f (Health not counted twice) · 1c11fad (steal cap; counter-jungle why) · 9f1ceca (Parasite margin; with / without readings) · 51432da (runner-up, ties) · 56853bc (beam 16) · aabea60 (golden test) · 98d680d + 6bca6d8 (re-run) · 93d4124 + a9fb40d (this note; the top-3 check).
- After the top-3 check: a4ae18c (fix 11: his gank Health charged once, at the larger price) · 709c04a (fix 10: the target's damage priced by its effect) · 3210138 (no camp started under 20% Health) · 1eeb496 + ee81e9a + 3a21f48 (the final re-run) · the commit with this note.

## In one look
- After every camp he now chooses: keep clearing, skip ahead to the nearest camp, take his pigs, gank, take the Parasite, or go back.
- Every path is scored at **8:00** in Vim (his farm + XP, ganks, the team's Parasite Vim, minus camp steals). A fight still going at 8:00 counts only its share before 8:00. The fixed route is the root.
- **The tree beats the fixed route in all 36 cells**: **+141 to +713 Vim** by 8:00, **mean +449** (human +464, passive +468, aggressive +415).
  - The same policies at **7:30**: +73 to +682 (mean +368). At **8:30**: +131 to +805 (mean +475). The end time never flips a sign.
- **Ganks from the clear almost never pay now**: 1 of 36 best paths ganks before the back (Basko passive: bottom at 2:47, and 86% of the time he calls it off). Before fixes 10 and 11 it was 22 of 36.
  - Why: a gank's value had two artefacts (rows 10 and 11 below). The target's damage was paid in full even when it just healed back, and his own Health loss was paid nowhere.
  - Without the Parasite, Freia still ganks (her passive cells).
- **Where the gain comes from now** (the top cells, split below):
  - **Not walking to the lane at the end of the clear** (his route, his pigs, then straight back): +155 to +224.
  - **Petrus and Freia: back at ~4:20, then the Parasite at 5:00**: +738 to +818 (600 of it the team's), minus the camps the early back costs (−225 to −248).
  - **Skipping ahead to the camps that are up** (Salous starts with Basko's route): +147 for Salous.
  - **Fewer steals**: Salous +307 (guessed rates).
  - **Backing earlier**: the first back is at 5:04 on average, the fixed route's at 5:40.
- **Ties**: in **12 of 36 cells** the runner-up policy is within 25 Vim. All are the same plan with one camp more or less, or in another order.
- **The Parasite**: Petrus (36% Health kept) and Freia (31.5%) take it in every cell. Without it their gain drops by 91 to 550 Vim (section 5).
- **The two open questions**: neither moves the best policy any more (section 7). Our laners' join rate: the same policy in 11 of 12 cells. The first ward at 1:00 or 3:00: the same in all 12.
- Old results are byte-identical (proof at the end). Tests: **345 pass** (310 + 35). All 22 code breaks are caught.
- Run it:
  - `python tools/first_clear_tree.py --table --polish`: every cell, seeded with the jungler's best policies from results/first_clear_tree.json. About 75 min at beam 16. Run it one jungler and preset at a time with `--out` (and `--pool` for Freia and Petrus: ~5 min each).
  - `python tools/first_clear_tree.py --sens`: the two open questions (results/first_clear_tree_sens.json). About 7-9 min per jungler.

## What moved in the review fixes, and why
| fix | what was wrong | now | what it moved |
|---|---|---|---|
| 1. End gank's way in | valued from his last own camp; he really walks in from his pigs (once even on the wrong lane: Salous) | the lane nearest the pigs (top); the way in = the more-seen of that lane's two camps nearest the pigs (buff-ugger-w, the conservative pick) | gain −61..0 per cell (mean −5) |
| 2. The horizon | a camp started before 8:00 paid in full | only the share of its fight before 8:00 pays; gains also at 7:30 and 8:30 | gain −232..+165 per cell (mean +11) |
| 3. Pigs after his route | "his route, his pigs, back" couldn't be chosen | `pigs` is offered whenever the pigs aren't done | the no-team-Parasite lever for Petrus: −194 (−386 before) |
| 4. A wait at the lane | the fixed route was "seen for sure" at an end gank it didn't make | a wait is seen with the lane's ward chance | gain −70..0 (mean −6) |
| 5. Health counted twice | the engine took the Health off him **and** the gank's price (v3_hp) charged it again | v3_hp left out of the gank's value (see row 11: it overshot) | gain −101..+1,289 (mean +269) |
| 6. Steal exposure | a steal was counted over a camp's whole up time | at most one respawn before his take | gain 0..+35 (mean +4) |
| 7. The Parasite knife edge | Petrus's Parasite rested on 25.38% vs a 25% line | knob `parasite_safe_margin` 0.05 (30% Health); every cell also without the Parasite | Petrus's 25.4% path is gone; his new path keeps 36% |
| 8. Search width | beam 8; "8 vs 16 the same" didn't hold | beam 16 + seeds; the runner-up and its gap per cell; under 25 Vim = tie | 12 ties |
| 9. Tests | 22 tests caught 1 of 10 breaks | 35 tests: a golden score() with pinned numbers, gank clock + Health, every fix | 22 of 22 breaks caught |
| **10. The target's damage** | the target's Health share was paid at the currency rate (1.0 of its Health ≈ 1,230 Vim) even when the gank neither killed nor made it recall. That damage just heals back: its real cost to the target (lane time) is already in "out of lane" and the recall | damage counts only when the gank kills or makes the target recall (TREE `target_dmg_by_effect`). The recall rule max(damage, recall) stays. Our laners' extra damage counts only through those two checks | old best policies: gain −110..+522 (mean +140) |
| **11. His Health, charged once** | fix 5 dropped v3_hp because the engine pays for lost Health. But the engine only charges when a camp would kill him: he clears on at 6% for free | each mid-clear gank's Health is charged once, at the larger of v3_hp and what the engine charged (the same choices replayed without the Health loss) | old best policies: gain 0..+894 (mean +284), in the 22 gank cells |
| **12. A floor to start a camp** | the engine lets him start a camp at any Health; Freia cleared ugger-w down to 6% | after a choice he doesn't start a camp under 20% Health (TREE `min_camp_start_hp`): he backs instead. The fixed route is unchanged | old best policies: 0..+374 (3 cells: Freia's gank paths) |
- Rows 1-6: each fix undone alone, on the best path and the fixed route of all 36 cells (.scratch/dawngate-e2b-fix/analyse.py moved).
- Rows 10-12: the previous table's best policy per cell, re-scored with all fixes, then with one fix undone (.scratch/dawngate-e2b-fix/moved2.py, an_moved2.txt).
  - Together they cut the old gank policies hard: Freia passive's +1,078 path is worth +31 now; Basko aggressive's +689 path −267.
  - Paths without a mid-clear gank went **up** a little under fix 10 (Petrus, Viridian: +32 to +110): the fixed route's end gank lost its damage value too.
- Row 11 in practice: the engine's own charge came out **0** in every cell checked. Losing Health makes the default end with a back, and that back beats the default's walk to the lane. So the rule charges v3_hp in full: the same as before fix 5, for mid-clear ganks only (the end gank still pays nothing, as he recalls at once).
- Fix 10: done on copies of the gank sims' runs inside the tree (gank_lookup). The old gank value (enemy_pools) is untouched. Each run's damage is rebuilt from its numbers and checked against the stored one: 0 mismatches in 4,320 runs.
  - Of the two ways the main chat offered, this is the cheaper one to do right: it needs no new data. "The target's regen time × lane value" would need each target's regen rate and its time to its next back.
- Before the review: +198 to +830, mean +479. After fixes 1-9: +297 to +1,078, mean +587. **Now: +141 to +713, mean +449.**

## The top 3 cells now: the gain split (normal branch)
| | Salous human / bots | Salous human / human2014 | Petrus passive / bots | (was top: Freia passive / human2014) |
|---|---|---|---|---|
| EV gain (normal branch) | **+713** (+678) | **+709** (+674) | **+701** (+734) | +670 (+683); was +1,078 |
| lane trip ("his route, his pigs, back" − fixed) | +224 | +219 | +155 | +208 |
| the Parasite (the path − the same without it) | 0 | 0 | +818 (600 team) | +738 (600 team) |
| route + skip (farm) | +147 | +147 | −225 (the early back) | −248 (the early back) |
| ganks | 0 | 0 | 0 | 0 |
| steals | +307 | +307 | −14 | −16 |
| memo: gain at 7:30 / 8:30 | +646 / +765 | +642 / +761 | +676 / +718 | +688 / +729 |
| his gank Health charged (fix 11) | 0 (no gank) | 0 | 0 | 0 |
| fix 10 on this path (target damage at the old price) | +615 | +591 | +675 | +683 |
- Rows 2-6 add up to the normal-branch gain. .scratch/dawngate-e2b-fix/top3b.py (an_top3b.txt).
- **Nothing in the top cells is a gank any more**: the parts are the lane trip, the Parasite, skipping ahead and steals.
- The last row: fix 10 on these paths makes the gain **bigger**: the fixed route loses its end gank's damage value (Salous: −63 on the fixed route).
- **Salous's +307 of steals**: his own route starts in the centre; Basko's route (which the tree picks) takes his far camps sooner. It rests on the guessed counter-jungle rates (not checked camp by camp).
- **What drove the old +1,078**: Freia's two early top ganks. Undoing fixes 10, 11 and 12 one at a time gives back +239, +476 and +348 of it. Her best path now is the Parasite (+670).

## 1. The model (tools/first_clear_tree.py)
### A node
- His engine (time, level, Health, Vim, cooldowns, items, buffs), where he is, and each camp's timer (when it is up again).
- Also: his route's camps not yet taken, pigs taken, ganks so far, Parasite taken.

### The choices at a node
| choice | what it does | when it is offered |
|---|---|---|
| keep clearing | the next camp on his route | his route has camps left, the camp won't kill him, and he has ≥ 20% Health |
| start route X | (0:00 only) one of the 10 existing route options (route_order.routes) | at 0:00 |
| skip ahead to X | the nearest camp of his route that is up (or up within 30 s) | it isn't the next one anyway |
| pigs | his Money Pigs (boar-nw) | not taken yet, up within 30 s (also once his route is done) |
| gank | the lane nearest this camp: `enemy_pools.gank_value(level, minute, from_camp, start_health, preset, pool)` | at one of his camps, L2+, Health ≥ 35%, at most 2 before the back, not two in a row |
| Parasite | `parasite.parasite_take(engine=…)` from where he is | it wins with ≥ 30% Health (the 25% "safe" line + the 5-point margin), he arrives after 4:30 |
| back | recall + shop (the second loop's back), then the second loop to 8:00 | he is not at the fountain |
| back + Parasite | back, then the Parasite from the fountain, then the second loop | as Parasite |
| end | the default end of the clear (walk to the lane, gank there, back) | his route and pigs are done |

### Finishing a path (the rollout)
- Every node is judged by its finished path: the **default** from there.
  - His route in order, then his pigs, then the walk to the lane, the gank there (15 s, knob loop2_gank_s), back + shop, then the second loop's farming to 8:00.
- **The root's path is the fixed route exactly**: `second_loop.run(setup, None, end_s=480, targets=parasite.build_list(sh))`. Same Vim, XP, level, items, clock and Health at 8:00 for all six junglers (tested).
- After a choice, the default **goes back** (recall + shop) when a camp would kill him **or he is under 20% Health** (fix 12). The fixed route instead recalls, heals and walks out for that one camp (run_clear's rule), and has no floor.
- **The end gank's way in** (fix 1): from his camp, or from the pigs valued from buff-ugger-w (the more-seen of the two top camps nearest the pigs).
- **The end gank goes in only if it pays** (value > 0). Otherwise he only waits at the lane. A wait is seen only with the lane's ward chance (fix 4).

### A gank's clock and Health
- He walks from the camp to the lane, then 15 s at the lane (loop2_gank_s), called off or not.
- His Health afterwards: what the gank sims say he loses on average (hp_end), taken off his Health now.
- The gank sims start at one of 3 Health levels: full (≥ 85%), 70% (55-85%), 40% (below 55%).

### The score (Vim at 8:00)
- **Farm**: his kill Vim + his XP × 0.5 (v3_xp_in_vim). A fight still going at 8:00 pays only its share before 8:00 (fix 2).
- **Ganks**: each gank's v3 value (net3), changed in three ways, ÷ v3 per_vim (0.00081):
  - without its time part (v3_time): the clock already pays for it;
  - the target's damage only when it kills or makes the target recall (fix 10);
  - without its Health part (v3_hp) here, but see the next line.
  - Minus a detour's seconds × his clearing second (4.55 Vim), minus a collapse (section 2).
- **His Health in a mid-clear gank** (fix 11): charged once, at max(v3_hp, the engine's charge). The engine's charge = the same choices replayed without the ganks' Health loss, its score minus this one (one extra rollout per gank path, on the process pool). The end gank pays nothing (he recalls at once).
- **Team Parasite Vim**: 4 of the 5 shares (each teammate gets the same Vim as him).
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
- A steal in the minute after he is seen (human): 1 − exp(−0.5) ≈ 2 in 5.

### The invade at the start
- A chance branch at the root: with the preset's chance, the enemy takes **buff-ugger-w** by 1:55. It is back 5:00 later.
- He knows (his laners see them walk in): the tree searches that branch on its own.
- Each cell's value = (1 − p) × normal + p × invaded, for the tree and the fixed route alike.

### Counter-jungling
- **His far side** = his camps whose nearest lane is not the one he is near. At the fountain or the Parasite: all his camps.
- The rate is **for his whole far side** (one enemy jungler), shared by the far camps that are up.
- **Blind**: applies to the far side of where he really is. **Knowing**: applies to the far side of where he was **seen**, × the chance they know. Added to the blind rate.
- How they know where he is: he ganks (seen for sure); he waits at the lane (the lane's ward chance); the enemy jungler's ward (it sees buff-fungus-sw, fungus-ssw and fungus-wsw: the centre of his jungle); a laner's ward (0 at every camp today); the Parasite (seen for sure).
- A steal's cost: the chance it was gone × (his Vim + XP × 0.5 from it) × 2 (his loss + the enemy's gain); only a steal in the **last respawn before his take** counts (fix 6); a camp still up at 8:00: the chance it was taken × its value.
- It is an **expected value**: the engine still fights the camp. Only the score pays for it. See UNSURE.

### Laner dips
- Humans dip into a camp between waves; bots never do (Muzzy). The camp nearest each lane: **fungus-w** (top) and **fish-se** (bottom).

### Collapses
- During his gank, someone arrives. Chance = base + "if they knew" × the chance they knew where he was.
- It cuts the gank's gains by half and adds a death chance for ganks that go in.

### How strong is each lever (measured before fixes 10-12; not re-run)
| lever | Vim moved (6 junglers) | best policy changes |
|---|---|---|
| no steals at all | +172 to +414 | 3 of 6 |
| counter-jungling ×2 | −75 to −237 | 3 of 6 |
| laner dips ×3 | −39 to −69 | 2 of 6 |
| no collapses | 0 to +292 | 4 of 6 (they gank more) |
| collapses ×2 | +3 to −86 | 3 of 6 |
| no team Parasite Vim | Petrus −194, Freia −10, others 0 | 2 of 6 |
- .scratch/dawngate-e2b-fix/levers.py. **Steals are the biggest map lever.** With ganks now rare, collapses should matter much less than this table says; steals still apply to every path.

## 3. The search
- **Beam search**: each depth keeps the **16** best open nodes (by their finished path's score). One node per (place, camps left, pigs, ganks, Parasite, 5-second time slot), the better one kept.
- **Seeds** (`--polish`): every node on the jungler's best paths from an earlier table stays in the beam. Why: a beam can drop the best path early.
  - This table was seeded with the table before fixes 10-12. The check after (each cell's best vs every other best policy of that jungler, replayed there) found 5 cells beaten by 20-131 Vim. Those 5 (6 cells) were re-run with the new table as seeds; now **no cell is beaten**.
- **The beam width, measured** (unseeded, before fixes 10-12): beam 32 found +51 over 16 in one cell (Basko human/human2014); Viridian the same at 8, 16 and 32. ~25 s (8), ~40 s (16), ~115 s (32) per branch.
- **Runner-up and ties**: the best other policy found (a different path) and its gap. **Under 25 Vim is a tie** (knob tie_vim).
- **Expected value** over the enemy's chances: the invade is a real branch; steals and collapses are expected values.
- Speed: ~750-800 paths per branch, ~40-120 s (the Health charge adds one rollout per gank path). Gank sims are cached on disk (results/_cache/first_clear_tree_parts.jsonl).
- "Matters most" (the * lines in the output): **an upper bound**.

## 4. The tables
### Gain over the fixed route (Vim at 8:00, pro-rated; "tree / fixed / gain / 7:30 / 8:30" are the EV with the invade branch; the parts are the normal branch)
| jungler | preset | pool | tree | fixed | gain | 7:30 | 8:30 | farm | ganks | Parasite (team) | steals | ganks taken | first back | runner-up gap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| basko | human | bots | 3090 | 2895 | +195 | +127 | +245 | +208 | −106 | 0 | +63 | - | 5:24 | 39 |
| basko | human | human2014 | 3090 | 2949 | +141 | +73 | +191 | +208 | −160 | 0 | +63 | - | 5:24 | 51 |
| basko | passive | bots | 3206 | 2995 | +211 | +144 | +263 | +181 | −7 | 0 | +62 | bottom L3 2:47 | 5:39 | 29 |
| basko | passive | human2014 | 3214 | 3014 | +199 | +132 | +251 | +181 | −19 | 0 | +62 | bottom L3 2:47 | 5:39 | 35 |
| basko | aggressive | bots | 2996 | 2782 | +213 | +137 | +223 | +193 | −208 | 0 | +146 | - | 5:32 | 54 |
| basko | aggressive | human2014 | 3176 | 2969 | +207 | +177 | +131 | −193 | +280 | 0 | +17 | end top L5 5:51 | 6:06 | **tie** (18) |
| petrus | human | bots | 3924 | 3328 | +596 | +559 | +621 | +209 | −33 | 600 | −95 | - | 4:21 | 82 |
| petrus | human | human2014 | 3924 | 3348 | +576 | +539 | +601 | +209 | −53 | 600 | −95 | - | 4:21 | 82 |
| petrus | passive | bots | 4134 | 3433 | +701 | +642 | +690 | +209 | −44 | 600 | −31 | - | 4:21 | 35 |
| petrus | passive | human2014 | 4134 | 3440 | +693 | +635 | +674 | +209 | −52 | 600 | −31 | - | 4:21 | 35 |
| petrus | aggressive | bots | 3636 | 3175 | +460 | +381 | +575 | +209 | 0 | 600 | −187 | - | 4:21 | 151 |
| petrus | aggressive | human2014 | 3636 | 3180 | +455 | +376 | +570 | +209 | 0 | 600 | −192 | - | 4:21 | 151 |
| salous | human | bots | 3223 | 2511 | +713 | +682 | +805 | +465 | −80 | 0 | +293 | - | 5:06 | **tie** (6) |
| salous | human | human2014 | 3223 | 2514 | +709 | +678 | +801 | +465 | −85 | 0 | +293 | - | 5:06 | **tie** (6) |
| salous | passive | bots | 3289 | 2778 | +511 | +494 | +590 | +465 | −74 | 0 | +112 | - | 5:06 | **tie** (1) |
| salous | passive | human2014 | 3289 | 2782 | +507 | +490 | +586 | +465 | −78 | 0 | +112 | - | 5:06 | **tie** (1) |
| salous | aggressive | bots | 3100 | 2518 | +582 | +542 | +700 | +465 | −120 | 0 | +108 | - | 5:06 | **tie** (23) |
| salous | aggressive | human2014 | 3100 | 2586 | +514 | +475 | +633 | +465 | −224 | 0 | +108 | - | 5:06 | **tie** (20) |
| freia | human | bots | 3764 | 3246 | +518 | +394 | +512 | +123 | 0 | 600 | −153 | - | 4:39 | **tie** (11) |
| freia | human | human2014 | 3785 | 3246 | +539 | +432 | +543 | +123 | 0 | 600 | −153 | - | 4:39 | 36 |
| freia | passive | bots | 3982 | 3323 | +659 | +662 | +702 | +174 | 0 | 600 | −92 | - | 4:17 | **tie** (17) |
| freia | passive | human2014 | 3993 | 3323 | +670 | +666 | +723 | +174 | 0 | 600 | −92 | - | 4:17 | 314 |
| freia | aggressive | bots | 3492 | 3085 | +407 | +262 | +379 | +123 | 0 | 600 | −261 | - | 4:39 | **tie** (4) |
| freia | aggressive | human2014 | 3492 | 3087 | +405 | +261 | +378 | +123 | 0 | 600 | −261 | - | 4:39 | 55 |
| desecrator | human | bots | 3296 | 2901 | +395 | +251 | +346 | +393 | −69 | 0 | +94 | - | 5:16 | 34 |
| desecrator | human | human2014 | 3296 | 2902 | +394 | +250 | +345 | +393 | −70 | 0 | +94 | - | 5:16 | 31 |
| desecrator | passive | bots | 3362 | 2994 | +369 | +222 | +333 | +393 | −69 | 0 | +52 | - | 5:16 | **tie** (0) |
| desecrator | passive | human2014 | 3362 | 2998 | +364 | +217 | +328 | +393 | −73 | 0 | +52 | - | 5:16 | **tie** (0) |
| desecrator | aggressive | bots | 3141 | 2718 | +423 | +289 | +339 | +393 | −64 | 0 | +138 | - | 5:16 | 131 |
| desecrator | aggressive | human2014 | 3141 | 2701 | +440 | +304 | +357 | +393 | 0 | 0 | +102 | - | 5:16 | 51 |
| viridian | human | bots | 3059 | 2646 | +413 | +308 | +464 | +369 | −31 | 0 | +90 | - | 5:32 | 62 |
| viridian | human | human2014 | 3059 | 2678 | +381 | +275 | +431 | +369 | −63 | 0 | +90 | - | 5:32 | 62 |
| viridian | passive | bots | 3174 | 2803 | +371 | +285 | +435 | +369 | −45 | 0 | +49 | - | 5:32 | 57 |
| viridian | passive | human2014 | 3174 | 2817 | +357 | +271 | +422 | +369 | −58 | 0 | +49 | - | 5:32 | 57 |
| viridian | aggressive | bots | 2921 | 2443 | +478 | +342 | +500 | +369 | −16 | 0 | +129 | - | 5:32 | 61 |
| viridian | aggressive | human2014 | 2921 | 2522 | +399 | +264 | +421 | +369 | −95 | 0 | +129 | - | 5:32 | 61 |
- Generated from results/first_clear_tree.json (.scratch/dawngate-e2b-fix/analyse.py table, an_table3.txt).
- "ganks" < 0 with no gank taken = the fixed route's end gank paid and the tree's path doesn't have it (it backs from the pigs).
- "steals" > 0 = fewer steals than the fixed route.
- "ganks taken": the time is when he reaches the lane; "end" = the default end gank (it went in).
- **The ties** are all the same plan with one camp more or less, or in another order (Salous: buff-ugger-w or not before his pigs; Freia: ugger-wnw or not; Desecrator passive: the same choices, the camps in another order).
- Basko passive's gank bottom at 2:47: the lane's ward is up and he calls it off 86% of the time; the 14% that go in pay a little more than the camp (+29 over the runner-up).

### The invade branch
- If the enemy takes buff-ugger-w at the start, the best path loses 152 Vim on average (−611 to +108) vs the normal branch. The fixed route loses 56 (−364 to +153).
- Petrus and Freia give up the Parasite there (it needs that buff's camps: they farm, pigs, back). Basko and Salous do as well or better (the walk to that buff is saved).

## 5. The Parasite: with and without (Muzzy is asked whether a 2014 jungler soloed it at 5:00)
| cell (EV) | with the Parasite (30% line) | without the Parasite | Health he keeps | the margin at which it flips |
|---|---|---|---|---|
| Petrus human, bots | +596: skip ahead twice, pigs, back 4:21 + Parasite | +213: pigs, back | 36.2% | 0.11 (a 36% line) |
| Petrus human, human2014 | +576 | +193 (same) | 36.2% | 0.11 |
| Petrus passive, bots | +701 | +151: pigs, back | 36.1% | 0.11 |
| Petrus passive, human2014 | +693 | +167: skip ahead twice, pigs | 36.1% | 0.11 |
| Petrus aggressive, bots | +460 | +265: pigs, back | 36.1% | 0.11 |
| Petrus aggressive, human2014 | +455 | +260 (same) | 36.1% | 0.11 |
| Freia human, bots | +518: skip ahead twice, pigs, back 4:39 + Parasite | +253: buff-ugger-w, pigs, back | 31.5% | 0.065 (a 31.5% line) |
| Freia human, human2014 | +539 | +274 (same) | 31.5% | 0.065 |
| Freia passive, bots | +659: skip ahead twice, back 4:17 + Parasite | +211: buff-fungus-sw, **gank**, fungus-w, pigs, back | 31.5% | 0.065 |
| Freia passive, human2014 | +670 | +371: **gank**, pigs, back | 31.5% | 0.065 |
| Freia aggressive, bots | +407 | +316: buff-ugger-w, pigs, back | 31.5% | 0.065 |
| Freia aggressive, human2014 | +405 | +291: buff-fungus-sw, pigs, back | 31.5% | 0.065 |
| every other cell | no Parasite on the best path (Basko, Salous, Desecrator, Viridian never win it safely) | same | - | - |
- "The plain 25% line" (margin 0) gives the same best policy in every cell.
- **Why 30%** (knob parasite_safe_margin 0.05): one item swap at the first back moves his Health left by ~7 points; half of that is 5 points.
- **For Muzzy's answer**: "yes, soloed at 5:00" keeps the Petrus and Freia lines above. "No" makes both farm and back (Freia ganks vs passive laners); Petrus loses 195-550 Vim of gain, Freia 91-448.

## 6. What it says per jungler (human2014 pool; the full lists: `--jungler <name>` or results/first_clear_tree.json)
- **Vs every preset, no jungler ganks before his back on the best path** (one exception: Basko passive). The policies are about which camps to take, when to back, and the Parasite.
### Basko
- Human laners: his route to fungus-wsw, **skip ahead to ugger-w and buff-ugger-w, his pigs, ugger-wnw, back at 5:24**. +141.
- Passive: start fish-s, **gank bottom at 2:47** (mostly called off), skip ahead, pigs, back 5:39. +199.
- Aggressive: start at fish-s, skip ahead, pigs, the end gank top (L5), back 6:06. +207 (a tie with "buff-ugger-w, pigs").
### Petrus
- Every preset: skip ahead to fungus-wsw and buff-ugger-w, **his pigs, back at 4:21 and the Parasite at 5:00** (36% Health left). +455 to +701.
### Salous
- Every preset: **start at buff-fish-s (Basko's route), not buff-fungus-sw (his own)**, skip ahead to fungus-w and buff-ugger-w, his pigs, **back at 5:06**. +507 to +713. Most of it: the lane trip saved and fewer steals.
### Freia
- Every preset: skip ahead (fungus-w, buff-ugger-w; passive: buff-fungus-sw), **back at 4:17-4:39, the Parasite at 5:00** (31.5% Health). +405 to +670.
### Desecrator
- Every preset: skip ahead to fungus-w, his route to ugger-wnw, **his pigs, buff-ugger-w, back at 5:16**. +364 to +440.
### Viridian
- Every preset: skip ahead (fungus-w, buff-ugger-w), **pigs at full Health, back 5:32**. +357 to +478.
### In short
- **Skip ahead, take the pigs, back without walking to the lane.** Petrus and Freia add the Parasite at 5:00.
- (After fixes 1-9 the doc said ganks paid in 22 cells; that came from the two artefacts fixed in rows 10 and 11.)

## 7. Sensitivity: the two open questions (human preset, normal branch, both pools)
- **Superseded: join is 0.6 since step (f)** (Muzzy: "Often (~60%)"). "(default)" below means the default at e2b (0.3); this table and results/first_clear_tree_sens.json were made at 0.3 and not re-run (notes/sim2/STEP_F.md section 5).
- Each value is a fresh search (seeded); a change under 25 Vim is a tie.

| jungler, pool | join 0 | join 0.3 (default) | join 0.6 | first ward 1:00 | 1:30 (default) | 3:00 |
|---|---|---|---|---|---|---|
| basko, bots | same as the table's policy | the table's policy (this search found a 39-Vim-worse one) | same | same | as default | same |
| basko, human2014 | same | skip to ugger-w, buff-ugger-w, pigs, ugger-wnw, back | **buff-ugger-w, pigs** (+98) | same | same | same |
| petrus (both pools) | same | skip, pigs, back + Parasite | same | same | same | same |
| salous (both pools) | same | Basko's route, skip, pigs, back | same | same | same | same |
| freia (both pools) | same | skip, pigs, back + Parasite | same | same | same | same |
| desecrator (both pools) | same | skip, pigs, back | same | same | same | same |
| viridian (both pools) | same | skip, pigs, back | same | same | same | same |
- (+N) = what the new best policy gains over the default's policy replayed at that value.
- **Our laners' join rate**: the same policy in 11 of 12 cells. The gain moves with it (0 to −127 from join 0 to 0.6; Freia 0): the fixed route's end gank is worth more when our laners join.
- **The first ward at 1:00 or 3:00**: the same policy in all 12 cells. (After fixes 1-9 a 3:00 ward opened early ganks in 9 of 12 cells; with the target's damage priced by its effect those ganks don't pay.)
- **For Muzzy's answers this means**: neither answer changes the first clear now. They still matter for what a gank is worth later.

## UNSURE
- **Clearing a camp down to 6% Health** is something the engine allows and a player wouldn't do: the engine only checks he survives. Knob TREE `min_camp_start_hp` (20%, on) stops the tree **starting** a camp under 20%; he can still **end** one lower (Freia's old path ended boar-nw at 11%). The fixed route has no floor.
- **His gank Health (fix 11)**: in practice it is v3_hp. The engine's own charge came out 0 in every cell checked, because a low-Health default backs, and that back beats the walk to the lane. So "what the engine charges" mixes the Health cost with the default's own choices.
- **The target's damage (fix 10)**: a hit that leaves the target at 40% is worth only its lane time. That assumes it heals before it matters (no tower dive, no second gank, no lane lost to it). It is the main reason ganks don't pay now.
- **The team's Parasite Vim** (4/5 shares counted): the single biggest lever for Petrus. No contest at the pit, and no teammate time.
- **The Parasite at 5:00 (level 1)**: Freia and Petrus are safe only arriving at 5:00. Is a solo take at 5:00 what 2014 players did? Ask Muzzy (section 5).
- **The 30% Parasite line** (margin 0.05): a judgement from one item swap's effect, not a measured fight spread.
- **Counter-jungle rates** (0.1 + 0.4 per minute human): guesses. Salous's +307 of steals rests on them.
- **A stolen camp is an expected value**: he still fights it in the engine; only the score pays.
- **The 60 s sighting window**, the enemy jungler's ward spot and timing: guesses.
- **Collapses**: chance and effect are guesses. They matter less now that ganks are rare.
- **The invade**: always buff-ugger-w, always known to him, never contested.
- **The end gank from the pigs**: valued from buff-ugger-w (a conservative stand-in).
- **A gank's clock is 15 s at the lane**, called off or not; his Health after = the average loss.
- **Gank sims start at 3 Health levels** and with his start items.
- **His death in a gank** costs only v3_death (no respawn time on the clock).
- **The beam** (16 + seeds) isn't exhaustive: beam 32 found +51 in one cell (before fixes 10-12). Read gaps under ~50 Vim as "about the same". "Matters most" regrets are upper bounds.
- **After the back** the path is the second loop's rule (no more choices) to 8:00.
- **Horizon 8:00, pro-rated**: the 7:30 and 8:30 columns show how much each cell leans on it.
- **The levers table** (section 2) is from before fixes 10-12.

## For the next step
### The hooks
```
first_clear_tree.search(sh, preset, pool, invaded=None, beam=16, seeds=None) -> {root, best, ctx, n_eval, parasite_tries, runner_up}
first_clear_tree.run_combo(sh, preset, pool, seeds=None, readings=True) -> both branches + EV + gain_at (7:30/8:00/8:30) + no_parasite / parasite_at_25 readings + parasite_flip_margin
first_clear_tree.replay(sh, preset, pool, actions, invaded=None, horizon=None) -> the node of one policy (None if not possible)
first_clear_tree.summarize(res) -> {value, fixed, gain, actions, decisions, key, detail, fixed_detail, runner_up, parasite_best_hp}
first_clear_tree.score_all(rollouts, ctx) -> [(Vim at the horizon, parts)] with his gank Health charged (fix 11): use this, not score(), for paths with ganks
first_clear_tree.score(rollout, ctx) -> the score without the fix-11 charge (parts incl. overhang)
first_clear_tree.dmg_by_effect(run) -> one gank run with the target's damage priced by its effect (fix 10)
first_clear_tree.what_if(join=, first_ward_s=, preset="human")   # context manager
first_clear_tree.map_values(preset) -> the "map" preset (flat)
first_clear_tree.TREE -> the search's settings (horizon, beam, max ganks, tie_vim, parasite, parasite_safe_margin, target_dmg_by_effect, min_camp_start_hp, ...)
```
- An action list (results/first_clear_tree.json "actions") is the policy; `replay` re-scores it under other knobs or another horizon.
- Build picks on top of this: score at 7:30 / 8:00 / 8:30, keep the Parasite readings apart, and treat gaps under 25 Vim as ties.
- Not modelled yet: choices after the first back (a second gank, a counter-jungle of his own, the Parasite with a teammate), enemy-side camps, tower dives.

## Proof old results are unchanged
- Dumps made on a4a1478 before any e2b change, re-run on the final code (after fixes 10-12):
  - **The e2b review's dump** (.scratch/dawngate-e2b-review/mydump.py: clears, second_loop to 8:00 / 15:00, parasite_take, gank_value with minute + camp, vision.p_seen): 68,479 bytes, sha256 215dbb1f…f7c779, **old = new**.
  - **e1b's review dump** (old-path clears, second loop to 15:00, best_gank / run_gank, duels, every e1 kit gank and duel): 781,163 bytes, sha256 80622a90…ca0f8, **old = new**.
  - **e2a's review dump**, flat + v2 and flat + v3: 279,986 bytes, sha256 66b4d06b…2606, **old = new**, both modes.
  - **The e2a-default dump** (wards + v3 gank_value, vision.p_seen, p_knows_camp, level_times, second_loop.run to 8:00, parasite_take): 68,786 bytes, sha256 30018bc8…339e, **old = new**.
- No old file changed except data/enemy_behaviour.json (its top-level "map" section; the review fixes changed only three "why" texts inside it). Fix 10 lives in the tree's own file: enemy_pools.py is untouched.
- Importing first_clear_tree changes no knob (tested in a fresh process).
- Tests: **345 pass** (310 + 35 in tools/tests/test_first_clear_tree.py).
- Code breaks (each made in the repo after a commit, undone with `git stash push`; .scratch/dawngate-e2b-fix/mutate.py): **22 of 22 caught**.
  - The review's 10: team Parasite 5/5 → golden · gank time counted twice → the Health test, golden · the gank's Health loss not applied → the gank clock test · the detour not charged → the collapse test, golden · no enemy gain for a camp up at 8:00 → golden · counter-jungling from 0:00 → golden · XP left out of the farm → the horizon test, golden · the Parasite seen top → golden · the Parasite's safe check replaced by "won" → the margin test · the gank's walk off the clock → the gank clock test.
  - Fixes 1-7 undone: each caught by its own test (and golden where the score moves).
  - Fixes 10-12 undone: the target's damage kept without a kill or recall → test_target_damage_that_neither_kills_nor_recalls_is_worth_only_its_lane_time · our laners' damage counted without the checks → the same test · his gank Health not charged → test_mid_clear_gank_health_is_charged_once_at_the_larger_price · the engine charge only (no v3_hp floor) → the same test · no camp floor → test_he_does_not_start_a_camp_below_the_minimum_health.
