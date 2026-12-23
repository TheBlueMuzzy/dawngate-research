# Sim 2.0 step (f): Muzzy's answers in, the tree re-run, build picks on top of the tree (2026-12-23)

Branch `dev/sim2-c`.
- Built: 3067ff5 (answers as defaults, the risky reading, picks curves from the tree, 14 tests) · 3fb3fb5 (the test for "only the first back buys") · f278034 + df40d66 (a tie at 8:00 broken by 7:30 / 8:30) · 26f3b09 (the tree table) · 2b90c8f (the picks) · the commit with this note.

## In one look
- **Muzzy's answers are the defaults now**:
  - No solo Parasite at 5:00 in the tree's default (TREE `parasite` False). The solo take is kept as the **risky option**: every cell reports it apart (`solo_parasite`: its Vim and the Health he keeps).
  - Our laners join his ganks **60%** of the time (knob `v3_our_laners_join` 0.3 -> 0.6).
  - First ward 1:30: no change.
- **The tree, re-run (36 cells)**: the tree beats the fixed route in every cell, **+141 to +691 Vim** at 8:00, **mean +359** (e2b +449). At 7:30 mean +281, at 8:30 mean +406. The end time never flips a sign.
  - **Petrus and Freia lost the "back at ~4:20 + Parasite at 5:00" line**, as expected: Petrus mean gain +263 (was +580), Freia +353 (was +533).
  - **Ganks are back in places** (the 60% join): a mid-clear gank on the best path in 8 cells (e2b: 2, Basko passive in both pools), the default end gank (walk to the lane, gank, back) in 11; 15 cells in all (4 have both). Mostly against the human2014 pool.
  - **Basko human / human2014 changed** to "buff-ugger-w, pigs, then the end gank" (+190), as e2b's join-0.6 check said it would.
  - 17 of 36 cells keep e2b's policy. 10 of 36 are ties (runner-up within 25 Vim).
- **The risky option (solo Parasite)**: only Petrus and Freia can ever take it safely (the other four tried it 300-450 times per cell, never won). Petrus +460 to +688 (keeps 36.1% Health), Freia +407 to +679 (30.6-31.5%): **+76 to +502 over the default**, of which 600 is the team's Vim.
- **Build picks now start from the jungler's best tree policy** (cell human / human2014): its route order, first back time and the Vim he carries into it.
  - Petrus: "his pigs, ugger-wnw, buff-ugger-w, back": **first back 4:51** (fixed 5:18), **Vim at 10:00 3,942** (fixed 3,625, +317).
  - Freia: "buff-ugger-w, his pigs, then the end gank, back": first back 5:37 (5:26), Vim at 10:00 3,574 (3,453, +121).
- **Picks: 3 of 4 goals pick the same build**. Petrus Scaling's 6th item moves **Justice -> Rampancy**: a tie flip (0.0001 of score apart; a tie is 0.04). Rampancy is what the live Scaling tab already has.
- **The risky reading's picks**: Scaling also Rampancy; Freia the same build. **Armor and Burst can't take the solo Parasite at all**: with their first back (Might; Power + Time) he doesn't keep 30% Health.
- **Old results unchanged**: the old picks path (`--fixed-route`) is byte-identical to the code before step (f) (proof at the end). Tests: **361 pass**. Code breaks: **12 of 12 caught**. After the review fixes: **371 pass**, and the review's 12 breaks + 3 new are all caught (see "Review fixes").
- Run it:
  - Tree: `python tools/first_clear_tree.py --table --polish` (seeded from results/first_clear_tree.json). Petrus and Freia take 6-19 min per cell (the risky search), the others 3-10. Run one jungler (or preset / pool) per process with `--out`. **At most 4 at once**: each process holds ~49 GB of Windows memory (30 workers); 6 at once ran out.
  - Picks: `python tools/sim2_picks.py <goal>` (tree, default reading -> results/sim2_picks_tree.*), `--risky` (-> results/sim2_picks_risky.*), `--fixed-route` (the old path -> results/sim2_picks.*). `--tree-preset` / `--tree-pool` pick another cell, written to its own files (results/sim2_picks_tree_<preset>_<pool>.*, risky likewise) so cells never merge.

## 1. What changed in the code
| piece | what | where |
|---|---|---|
| Parasite off by default | TREE `parasite` False. The default search still simulates the take where it would be a choice and notes it, never takes it (TREE `parasite_probe`) | tools/first_clear_tree.py |
| The risky reading | per cell `solo_parasite`: searched with the solo take allowed only when the default search saw a take the tree would accept (won, "safe", Health >= 30%). Otherwise the search with it allowed is the same search, so it isn't run | `_solo_reading`, `run_combo` |
| Laners join 60% | knob `v3_our_laners_join` 0.6 | tools/knobs.py |
| Curves from a policy | `policy_curves(setup, first_back, sh, actions, preset, pool)`: the policy played to 10:00, the first back buys the goal's items, later backs buy nothing (as second_loop.run's `buys`). Same fields as search2.make_curves | tools/first_clear_tree.py |
| Which policy | `picks_policy(sh, preset, pool, reading)`: the cell's best (normal branch). A **tie at 8:00 is broken by 7:30 and 8:30**: the policy with the higher mean of the three wins. A runner-up 25+ Vim behind at 8:00 never replaces the best; it is only flagged | `horizon_tie_break`, `policy_alternatives` |
| The switch | sim2_picks `CURVES["from"]` "tree" (default) / "fixed" (`--fixed-route`); `--risky`; each mode writes its own files | tools/sim2_picks.py |
- The fixed route through `policy_curves` gives make_curves' numbers exactly: all 6 junglers x 3 first backs (tested).

## 2. The tree table, re-run
| jungler | preset | pool | gain (e2b) | 7:30 / 8:30 | first back (e2b) | policy (skips, pigs, ganks) | same as e2b? | runner-up gap | risky: gain, Health kept |
|---|---|---|---|---|---|---|---|---|---|
| basko | human | bots | +144 (+195) | +75 / +193 | 5:24 (5:24) | ugger-w, buff-ugger-w, pigs, ugger-wnw, back | yes | **tie** (9) | no safe take |
| basko | human | human2014 | +190 (+141) | +276 / +298 | 5:48 (5:24) | buff-ugger-w, pigs, end gank | NO | 29 | no safe take |
| basko | passive | bots | +208 (+211) | +141 / +260 | 5:39 (5:39) | fish-s, gank, fungus-w, buff-ugger-w, pigs, back | yes | 52 | no safe take |
| basko | passive | human2014 | +264 (+199) | +241 / +325 | 6:15 (5:39) | gank, buff-ugger-w, pigs, end gank | NO | 65 | no safe take |
| basko | aggressive | bots | +141 (+213) | +83 / +191 | 5:32 (5:32) | buff-fungus-sw, fungus-w, buff-ugger-w, pigs, back | yes | **tie** (15) | no safe take |
| basko | aggressive | human2014 | +296 (+207) | +283 / +230 | 6:35 (6:06) | gank, fungus-w, buff-ugger-w, pigs, end gank | NO | **tie** (23) | no safe take |
| petrus | human | bots | +229 (+596) | +171 / +387 | 4:33 (4:21) | pigs, ugger-wnw, buff-ugger-w, back | NO | 44 | +574, 36.1% |
| petrus | human | human2014 | +197 (+576) | +99 / +221 | 5:07 (4:21) | fungus-wsw, buff-ugger-w, pigs, end gank | NO | **tie** (6) | +537, 36.1% |
| petrus | passive | bots | +186 (+701) | +89 / +167 | 5:07 (4:21) | fungus-wsw, buff-ugger-w, pigs, end gank | NO | 35 | +688, 36.1% |
| petrus | passive | human2014 | +249 (+693) | +141 / +233 | 5:07 (4:21) | fungus-wsw, buff-ugger-w, pigs, end gank | = e2b's no-Parasite | 121 | +669, 36.1% |
| petrus | aggressive | bots | +379 (+460) | +250 / +597 | 4:33 (4:21) | pigs, ugger-wnw, buff-ugger-w, back | NO | 118 | +498, 36.1% |
| petrus | aggressive | human2014 | +341 (+455) | +212 / +558 | 4:33 (4:21) | pigs, ugger-wnw, buff-ugger-w, back | NO | 118 | +460, 36.1% |
| salous | human | bots | +691 (+713) | +660 / +783 | 5:06 (5:06) | Basko's route, fungus-w, buff-ugger-w, pigs, back | yes | **tie** (6) | no safe take |
| salous | human | human2014 | +683 (+709) | +652 / +776 | 5:06 (5:06) | the same | yes | **tie** (6) | no safe take |
| salous | passive | bots | +507 (+511) | +538 / +610 | 5:38 (5:06) | Basko's route, fungus-w, buff-ugger-w, pigs, end gank | NO | **tie** (12) | no safe take |
| salous | passive | human2014 | +520 (+507) | +551 / +624 | 5:38 (5:06) | the same | NO | 32 | no safe take |
| salous | aggressive | bots | +541 (+582) | +501 / +659 | 5:06 (5:06) | Basko's route, fungus-w, buff-ugger-w, pigs, back | yes | **tie** (23) | no safe take |
| salous | aggressive | human2014 | +636 (+514) | +521 / +640 | 6:30 (5:06) | Basko's route, fungus-ssw, fungus-w, gank, buff-ugger-w, pigs, end gank | NO | 138 | no safe take |
| freia | human | bots | +253 (+518) | +129 / +291 | 4:45 (4:39) | buff-ugger-w, pigs, back | = e2b's no-Parasite | 36 | +518, 30.6% |
| freia | human | human2014 | +376 (+539) | +476 / +426 | 5:19 (4:39) | buff-ugger-w, pigs, end gank | NO | 100 | +556, 30.6% |
| freia | passive | bots | +310 (+659) | +240 / +376 | 5:27 (4:17) | buff-fungus-sw, gank, fungus-w, pigs, back | = e2b's no-Parasite | **tie** (16) | +666, 31.5% |
| freia | passive | human2014 | +511 (+670) | +478 / +707 | 5:26 (4:17) | gank, fungus-w, gank, pigs, end gank | NO | **tie** (5) | +679, 31.5% |
| freia | aggressive | bots | +316 (+407) | +126 / +323 | 4:45 (4:39) | buff-ugger-w, pigs, back | = e2b's no-Parasite | 95 | +407, 30.6% |
| freia | aggressive | human2014 | +351 (+405) | +292 / +424 | 3:58 (4:39) | gank, fungus-w, back | NO | 51 | +427, 30.6% |
| desecrator | human | bots | +343 (+395) | +199 / +294 | 5:16 (5:16) | fungus-w, pigs, back | yes | 34 | no safe take |
| desecrator | human | human2014 | +321 (+394) | +177 / +271 | 5:16 (5:16) | fungus-w, pigs, back | yes | 34 | no safe take |
| desecrator | passive | bots | +340 (+369) | +193 / +304 | 5:16 (5:16) | fungus-w, pigs, back | yes | 30 | no safe take |
| desecrator | passive | human2014 | +407 (+364) | +229 / +357 | 5:48 (5:16) | start buff-fungus-sw, fungus-wsw, gank, pigs, fish-s, buff-fish-s, fish-se, back | NO | 79 | no safe take |
| desecrator | aggressive | bots | +348 (+423) | +213 / +263 | 5:16 (5:16) | fungus-w, pigs, back | yes | 51 | no safe take |
| desecrator | aggressive | human2014 | +386 (+440) | +252 / +302 | 5:16 (5:16) | fungus-w, pigs, back | yes | 51 | no safe take |
| viridian | (all 6) | | +349..+441 (+357..+478) | | 5:32 (5:32) | fungus-w, buff-ugger-w, pigs, back | yes, all 6 | 57-64 | no safe take |
- "gain" and "7:30 / 8:30": the EV with the invade branch, as e2b. "first back": when he starts his recall. "end gank" = the default end (walk to the lane, gank there, back).
- Generated from results/first_clear_tree.json (.scratch/dawngate-f/compare_tree.py, an_tree.txt).

### What moved vs e2b, and why
- **Petrus and Freia (12 cells)**: the Parasite line is gone. They now back without the Parasite (Petrus: his pigs, then ugger-wnw and buff-ugger-w, back at 4:33) or walk to the lane for the end gank.
- **The 60% join makes ganks worth more** (our laners add their hits more often, so more ganks kill or make the target recall). Two effects:
  - The default end gank pays again in 11 cells (+134 to +836 Vim was measured on 10 of them, without Freia passive / human2014), so "skip, pigs, then the lane" beats "pigs, back" there.
  - Mid-clear ganks: 8 cells (Basko passive both pools + aggressive human2014, Salous aggressive human2014, Freia passive both + aggressive human2014, Desecrator passive human2014).
  - The fixed route's own end gank is worth more too (the fixed route scores ~+50 more than in e2b): that is why Desecrator and Viridian gain a little less with the same policy (−6 to −75).
- **Human2014 vs bots now differ** in 9 of 18 preset pairs by the normal branch's policy (Basko x3, Petrus human, Salous aggressive, Freia x3, Desecrator passive; e2b: 1): the human2014 pool has more targets a gank can finish.
- **Salous, Desecrator, Viridian**: mostly as e2b. Salous's big gain is still the lane trip saved + fewer steals.

## 3. The risky option: the solo Parasite at 5:00
| cell | default (no solo Parasite) | risky (solo Parasite) | Health he keeps | risky - default |
|---|---|---|---|---|
| Petrus human, bots / human2014 | +229 / +197 | +574 / +537 | 36.1% | +345 / +340 |
| Petrus passive | +186 / +249 | +688 / +669 | 36.1% | +502 / +420 |
| Petrus aggressive | +379 / +341 | +498 / +460 | 36.1% | +119 / +119 |
| Freia human | +253 / +376 | +518 / +556 | 30.6% | +265 / +180 |
| Freia passive | +310 / +511 | +666 / +679 | 31.5% | +356 / +168 |
| Freia aggressive | +316 / +351 | +407 / +427 | 30.6% | +91 / +76 |
| Basko, Salous, Desecrator, Viridian | | never safe | - | - |
- The risky policy is e2b's: skip ahead, his pigs, back at ~4:20, the Parasite at 5:00.
- 600 of each risky line is the team's Parasite Vim (4 of 5 shares). For his own Vim the solo Parasite is worse for Petrus (Vim at 10:00 3,649 vs 3,942 on the default policy; kills 67 vs 82) and better for Freia (3,757 vs 3,574).
- **It depends on his first back**: Petrus keeps 30% only with Life + Might (Scaling's back). With Armor's (Might) or Burst's (Power + Time) back the take isn't safe. Freia's Hunger + Clarity is safe.

## 4. Build picks on top of the tree
### The curves (cell human / human2014, normal branch)
| | first back | Vim at the back | Vim at 10:00 | kills at 10:00 | level at 10:00 |
|---|---|---|---|---|---|
| Petrus, fixed route | 5:18 | 1,672 | 3,625 | 78 | 9 |
| Petrus, tree (Armor, Scaling) | **4:51** | 1,603 | **3,942** | 82 | 9 |
| Petrus, tree (Burst: Power + Time) | 4:51 | 1,603 | 3,935 | 82 | 9 |
| Petrus, risky (Scaling only) | 4:39 | 1,479 | 3,649 | 67 | 9 |
| Freia, fixed route | 5:26 | 1,693 | 3,453 | 70 | 8 |
| Freia, tree | 5:37 | 1,721 | 3,574 | 74 | 9 |
| Freia, risky | 4:57 | 1,525 | 3,757 | 69 | 9 |
- "first back" here is when he leaves the shop (as make_curves).
- **Petrus's policy came from the tie rule**: the 8:00 best ("fungus-wsw, buff-ugger-w, pigs, end gank", first back 5:25, Vim at 10:00 3,666) was only 6 Vim ahead at 8:00 and behind at 7:30 (−42) and 8:30 (−152). The picks take the runner-up. Flagged in each goal's `curves_from` (it moves the curve: first back 291 vs 325 s, Vim 3,942 vs 3,666).

### The picks
| goal | fixed route (today's code) | tree | risky |
|---|---|---|---|
| Petrus Armor | Decay, Vengeance, Ambition, Subjugation, Adamance, Defiance | **same** (mean +0.099 vs +0.096) | can't take the Parasite (Might) |
| Petrus Scaling | Strife, Subjugation, Judgement, Decay, Faith, **Justice** | Strife, Subjugation, Judgement, Decay, Faith, **Rampancy** | Rampancy too |
| Petrus Burst | Destruction, Judgement, Rage, Potency, Conquest, Divinity | **same** | can't take it (Power + Time) |
| Freia On-hit | Ambition, Creation, Voracity, Betrayal, Finesse, Ruin | **same** | same |
- **Why Scaling's 6th item moves**: Justice and Rampancy are a coin flip in this goal. On the tree's grid the fixed pick is 0.0001 behind; on the fixed grid the tree pick is 0.0002 behind (a tie is 0.04). Both are in each other's tie group, and the tie-break order (flags, clarity, top share, mean) lands on Rampancy now. The weave check already said Scaling's 6th is soft (Justice tied Rebirth).
  - Rampancy is the live Scaling tab's 6th item: the tree pick equals the live build.
- **Why so little moves**: the tree moves his first back by −27 s (Petrus) / +11 s (Freia) and his Vim at 10:00 by +317 / +121. The picks compare builds against a shaper with the same Vim in plain stats, at the same minutes: a curve that is a bit earlier lifts every build about the same.
- The fixed-route picks on today's code are the stored ones (all 4 checked: the same builds).
- Files: results/sim2_picks_tree.* and results/sim2_picks_risky.* (new). results/sim2_picks.* untouched. Nothing live changed: the site and tools/guide_data.py are untouched.

## 5. Which saved results the 60% join changes
- results/first_clear_tree.json: re-run (this note).
- results/first_clear_tree_sens.json: **stale, made at join 0.3**: its "(default)" labels mean e2b's 0.3; its "join=0.6" column is today's default. Not re-run (~50 min). STEP_E2B.md section 7 now says so too.
- The v3 gank numbers in STEP_E2A.md and STEP_E2B.md (tables, levers) are at join 0.3. Not re-run.
- The build picks don't use the join (their gank judge is search2's own).

## 6. Runs (how long)
- Tree table: 14:12 -> 15:48 (~95 min wall clock), 5-6 processes at once. Per cell: 2.5-19 min (Petrus / Freia with the risky search are the long ones). One process (Petrus + Freia together) died out of memory; re-run in pieces.
- Picks, tree mode: Armor 24 min, Scaling 29 min, Freia 16 min, Burst 57 min (every item set judged). Risky: Scaling 24 min, Freia 20 min. All cold cache, with other runs at once.
- Picks, fixed route on today's code (for the fair comparison): Armor 18 min, Scaling 12 min, Freia 11 min, Burst 46 min (the first try died when the machine ran out of memory; re-run).
- Every picks run used PYTHONHASHSEED=0 (see UNSURE).

## UNSURE
- **The policy for the picks is one cell** (human laners, human2014 pool). Other cells give other first backs (Petrus 4:33-5:07, Freia 3:58-5:27). The picks were not re-run per cell.
- **Petrus's policy is a tie at 8:00** broken by 7:30 / 8:30. The other policy gives first back 5:25 and 276 less Vim at 10:00. Scaling's 6th item is a coin flip either way. The picks were not run on that other curve: that they'd be the same there is a guess (they are the same on the fixed route's curve too).
- **The 60% join** brings ganks back in 15 cells (8 mid-clear, 11 end gank, 4 with both). The damage our laners add (`v3_our_laners_damage` 0.3) is still a guess, and it now matters more.
- **The risky reading needs his first back to fit**: Petrus can't take the Parasite with Armor's or Burst's back. A goal that wants the Parasite would have to change its first back.
- **The first back buys only the goal's items** in the picks; the tree itself shops the guide's build list. The policy was chosen with the tree's shopping (the same as e2b).
- **Hash order**: two runs of the same picks code can list equal-share slot items in another order (Python's string hashing changes per run). The pick never changed. Fixed with PYTHONHASHSEED=0 for these runs; not fixed in the code (old behaviour, left as it was).
- **Machine memory**: an older pool of 30 Python workers from 08:04 this morning (not this step's) holds ~49 GB; left running.
- **The picks trust the stored tree table** (f review 4): which policy they start from is read from results/first_clear_tree.json, with no check that it was made on today's knobs and code. Change a knob that moves values (e.g. the join back to 0.3) without re-running the tree, and the picks still start from the 0.6 policies.
  - Fixed in part: the curves themselves are always a replay now (policy_curves), and the tie at 8:00 now replays both policies (it used to compare the table's stored numbers with a fresh replay). When a replay doesn't match the table, the goal gets an UNSURE flag ("the table may be from other knobs or code").
  - Not fixed: a table row carries no knobs / code hash, so a stale table with no tie isn't noticed. That needs a tree re-run to add (~95 min). Today the table is current: the reviewer replayed 3 cells at 0.6 and all matched exactly.
- **Freia's risky reading has almost no cushion** (f review): she keeps 30.6% Health after the solo Parasite, against the 30% line the tree uses (25% "safe" + 5 points). That is 0.6 points to spare. The 5 points were sized to absorb one item swap at the first back, which moved her Health by about 7 points in e2b. So one small change to her first back or her numbers could flip her risky line to "not safe" and remove it. Treat Freia's risky numbers as fragile; Petrus's (36.1%) are not.
- Everything in STEP_E2B's UNSURE still holds (steal rates, collapses, the 8:00 horizon, ...).

## Proof old results are unchanged
- The old picks path: freia_onhit run on the code before step (f) (cd82ed3) and with `--fixed-route` on step (f) (3067ff5, and again on the final code 2b90c8f: 948,410 bytes, the 8 extra bytes are run-time digits), each in its own worktree, PYTHONHASHSEED=0 (the old-code run had a warm cache; the cache key holds the code hash, so it can't serve another code's results): results/sim2_picks.json **948,402 bytes, the same sha256 with the run times taken out** (486b6dcf...); sim2_picks.md the same apart from its "Run time" line.
- The fixed route through the tree's curves = search2.make_curves, all 6 junglers x 3 first backs (test).
- The tree with TREE `parasite` True is e2b's path: the old readings (no_parasite, parasite_at_25) run as before; e2b's 35 tree tests pass (one now sets `parasite` True itself).
- Tests: **361 pass** (345 + 16 in tools/tests/test_step_f.py).
- Code breaks (.scratch/dawngate-f/mutate.py, in a separate worktree): **12 of 12 caught**: Parasite back on · join 0.3 · the probe takes the Parasite · risky never searched · risky searched with it off · Vim at the back after shopping · the first back buys at every back (caught by its own test, added after it was missed) · the first clear's end from the back · picks ignore the switch · the fixed route writes the tree's files · the risky reading reads the default policy · alternatives only at 8:00.

## Review fixes (f review, .scratch/dawngate-f-review/REPORT.md)
- Commits 5405eae (code + 10 tests), 8a63d63 (risky json), c993e4a (docs), and this one.
- **Tests for the picks side of the risky reading**: goal_curves in tree mode (Scaling's back gives the solo-Parasite curve, Armor's is skipped), main()'s flags, the risky tie-break and the "same as default" branch replaying with the Parasite on.
- **Another tree cell gets its own files** (`sim2_picks_tree_<preset>_<pool>.*`): no more mixing cells in one file.
- **`gain` means one thing**: in the picks' `curves_from.tree`, gain = the normal branch's gain in both readings (value minus the fixed route); the risky's EV gain is kept as `ev_gain`. The tie-break re-bases on the same.
  - Stored result changed: results/sim2_picks_risky.json, only those fields (Petrus Scaling 537 -> 621, Freia 556 -> 569; ev_gain added). Written from picks_policy, not a picks re-run: gain feeds no curve and no pick. The tree file's records are unchanged (checked: all 4 goals the same, Petrus's tie-break replays the same).
- **The tie at 8:00 replays both policies** and flags a stale table (see UNSURE).
- **Code breaks**: the review's 8 missed breaks are all caught now, plus 3 new ones (each fix undone): **15 of 15** of the review's set + new (.scratch/dawngate-f-fix/mutate.py).
- Tests: **371 pass** (361 + 10).

## For the next step
```
first_clear_tree.policy_curves(setup, first_back, sh, actions, preset, pool) -> make_curves' dict + "policy"
first_clear_tree.picks_policy(sh, preset, pool, reading="default"|"solo_parasite") -> the policy (tie at 8:00 broken by 7:30 / 8:30)
first_clear_tree.policy_alternatives(sh, pol) -> tied / horizon-flipping policies
first_clear_tree.parasite_allowed(on)   # context manager for the risky reading's replays
sim2_picks.CURVES  {"from": "tree"|"fixed", "preset", "pool", "reading"}
```
- Not done: team Parasite takes (a laner helps); picks per tree cell; the sensitivity file at the new join.
- **Basko, Salous, Desecrator and Viridian have no goal yet** in data/goals.json, so they have no build picks. None were made up: Muzzy wants a plain basic build per shaper first (items that fit the kit and role); playstyle goals come only when he names one.
