# Old-Haste results re-run on the engine Haste formula (2026-12-24)

Branch `dev/sim2-c`. Every result in results/OLD_HASTE.md, re-run on the game's own cooldown formula (the sim's default since the g review). The old files stay in git history; `DG_HASTE=old` brings the old formula back.
- "OLD" below = the stored result. "ENGINE" = today's re-run. A tie = a gap under **0.04** (the project's tie line: tools/item_builds.py `TIE`, used by search2 too).
- Where it matters, a third run on the old formula with today's code ("old-Haste today", in its own git worktree) splits "the Haste formula" from "other sim changes since the result was made".
- Picks ran with PYTHONHASHSEED=0. The logs don't record it; the review's own seed-0 replay of Burst matched the stored numbers to 4 decimals.
- No search cut its pool to save time: each tool searched every item **in its own pool** (Petrus's goals: the goals.json pools, Burst 19 items; basko_cooldown 21 items; freia_pipeline its POOL; freia_item_test core + 3 of 8, by design).

## Surprises first
1. **Burst: same items, but buy Divinity earlier (4th, or 3rd).** On the engine formula the live Burst order tops only 16% of the game states (was 81%). Buying Divinity before the two Haste items (Potency, Conquest) wins back the gap: Divinity 4th +0.054 over live, Divinity 3rd +0.056 (the two tie). Divinity 4th is the smaller change: the tab's core (first 3 items) stays. The search's own pick swaps Conquest for Pain instead (it passed over the Divinity-3rd build for a "stacks Power" flag).
2. **Petrus's solo Parasite is gone everywhere.** The risky reading took a solo Parasite in all 6 of his tree cells; now in 0 of 6 (his cooldowns are longer, he can't do it safely). Freia still does (5 of 6 cells).
3. **Most of the big moves in Basko's and Freia's older tools are NOT the Haste formula.** Those tools date from 12-20/21. Run today on the OLD formula they already give nearly the engine answers (e.g. Basko's 6th: Betrayal on both; Freia's search: first back Hunger + Consumption on both). So those results were stale for other reasons (the 12-21/22 game-file fixes). The Haste formula's own share is small there.
4. **Two live first backs fit Muzzy's rule but are no longer the best.** (Muzzy's rule, as the guide uses it: a first back buys only parts of the core **or** full build; tools/guide_data.py guard, tools/first_back_in_build.py `build_parts(core | full)`.) Both live ones fit: Might builds into Decay; Time builds into Potency and Conquest (Burst slots 4-5). Re-judged under that rule (the review's fb_guide_rule.json, same judge, gank weight 1):
   - Armor: Hunger + Might +0.155 beats the live Might +0.103, by **0.052** (past the tie).
   - Burst: Aggression (or Power + Aggression) +0.112 beats the live Power + Time **-0.052**, by **0.164**.
   - Both winners are parts of the core, so they fit either reading of the rule.
   - (My first write-up said "don't fit": my script counted only the first 3 items, so Power + Time wasn't even tried. Wrong rule, fixed here.)
5. **The searches that feed the guide's inputs now pick other builds** (Freia's search: core Ambition, Betrayal, Voracity; Basko's cooldown search: Betrayal, Justice, Rebirth core, max order W; Salous's item search, see the Salous section). They're kept in `results/engine_rerun/`, not over the old files, so the guide doesn't change by itself at publish: Muzzy's call.
   - Fixed in the review: item_builds.json (Salous's Sim's pick) had been written over; it's back to the old file, and a rebuilt guide now differs from the live one only in camp clear times (see Salous).

## Petrus: the 3 live tabs (tree picks = the live tabs' source)
Judge: the goal's own (results/sim2_picks_tree.md), 81 game states, curves from his best first clear (the new tree cell: pigs first, ugger-wnw, blue buff, back at 4:52). First backs = the live guide's.

### Armor Bruiser
| Slot | OLD pick (= live) | ENGINE pick |
|---|---|---|
| 1 | Decay | Decay |
| 2 | Vengeance | Vengeance |
| 3 | Ambition | Ambition |
| 4 | Subjugation | **Justice** |
| 5 | Adamance | Adamance |
| 6 | Defiance | Defiance |
- Scores on the engine grid: live +0.108 (tops 100%), engine pick +0.091 (96%). The live build has the **best mean** of every finalist.
- Why the pick moved: the tie-break, not the score. 13 builds tie; the rule prefers a "clearer identity" (its biggest damage source a bigger share), and Justice's version has one (35% vs 30%).
- Old-Haste check (the run's own, today's curve): picks Justice too, so the move comes from the new opening's curve, not the formula directly.
- **Verdict: same build.** Slot 4 Subjugation -> Justice is a tie-break (live +0.018 ahead on mean; tie < 0.04).
- Alt sells (results/alt_sells.json): unchanged. Faith and Stability both sell Defiance.

### Scaling
| Slot | OLD pick (= live) | ENGINE pick |
|---|---|---|
| 1-5 | Strife, Subjugation, Judgement, Decay, Faith | same |
| 6 | Rampancy | **Justice** |
- Live +0.0650 vs pick +0.0656: gap 0.0006. The same coin flip as step f (Rampancy was Muzzy's "whichever keeps me alive longer").
- Old-Haste check: picks Rampancy. So this one is the formula, and it's a tie.
- **Verdict: slot 6 changes Rampancy -> Justice (gap 0.0006, a tie): keep Rampancy.**
- Alt sells: Stability still sells Rampancy.
- Ground-truth re-score (results/ground_truth_rerun.md, new section): Justice before Decay still beats the 12-21 order, +1.352 vs +1.302 (gap 0.050, was 0.200: the engine formula shrank it).

### Burst
| Slot | OLD pick (= live) | ENGINE pick | best mean on the grid |
|---|---|---|---|
| 1 | Destruction | Destruction | Destruction |
| 2 | Judgement | Judgement | Judgement |
| 3 | Rage | **Divinity** | **Divinity** |
| 4 | Potency | **Rage** | **Rage** |
| 5 | Conquest | **Potency** | **Potency** |
| 6 | Divinity | **Pain** | Conquest |
- Scores (engine grid): live +0.942, tops 16% (was 81%). Engine pick +0.959, tops 56%. Best mean: the live items with Divinity 3rd, +0.998, tops 81%.
- Gaps: pick vs live 0.017 (tie). Divinity 3rd vs live **0.056 (past the tie)**. The pick skipped Divinity 3rd only for a flag: "stacks Power: 56% of its stat vim" (a burst build stacking Power is the point of it).
- Where Divinity goes, same six items (the review's re-score, results in .scratch/dawngate-engine-review/burst_rescore.json: no cache, the same 81-state grid, PYTHONHASHSEED=0; it reproduces the stored live +0.9415 and Divinity 3rd +0.9975 exactly):

| Order (same six items) | Engine mean | Old-Haste mean |
|---|---|---|
| live: Destruction, Judgement, Rage, Potency, Conquest, Divinity | +0.9415 | +0.9793 |
| Divinity 3rd: Destruction, Judgement, Divinity, Rage, Potency, Conquest | +0.9975 | +0.9741 |
| **Divinity 4th: Destruction, Judgement, Rage, Divinity, Potency, Conquest** | **+0.9956** | +0.9708 |
| Divinity 5th: Destruction, Judgement, Rage, Potency, Divinity, Conquest | +0.9642 | +0.9548 |
- Divinity 4th ties Divinity 3rd (gap 0.002) and keeps the tab's core (first 3 items) as it is. Both beat live by about 0.055 (past the tie).
- So the gain is buying Divinity **before the two Haste items** (Potency, Conquest), not beating Rage to slot 3. Haste is worth less on the engine formula, so Potency and Conquest early are worth less.
- On the old formula the live order is ahead (+0.005 over Divinity 3rd, a tie). So the move is the Haste formula.
- No sign of a scoring artefact (the review's checks): buy times follow item cost (Divinity 3rd lands at 946 s, Rage 3rd at 884 s); the six-item end state is the same; the gap is all in the kill judge (1.896 vs 1.778), gank / duel / reach about equal; with Aggression as first back instead of Power + Time the gap is the same (0.056).
- Old-Haste checks, two of them: (1) the run's own `other_haste_model` re-judge (the engine finalists judged again on the old set) picks the live build exactly; (2) the review's separate old-formula re-score (table above) agrees.
- Kill time at level 11 (ground-truth judge): live 3.35 s, Divinity 3rd 2.35 s; level 16 the same 2.83 s.
  - These are **the same on the old formula** (Divinity 3rd was already faster at level 11 before), so this line is not evidence for the Haste formula.
  - These kill times move in 0.5 s steps: the 1.0 s gap is two steps.
  - Divinity 4th's level-11 kill = live's 3.35 s (Divinity isn't held yet at level 11).
  - The guide's Burst note says level-11 kill "about 1.6 s": that number comes from another judge (BURST_CHECK). If the order changes, take the note's number from one judge only.
- **Verdict: slots 3-6 change. My read: keep the six items, buy Divinity 4th (the smaller change: core unchanged; +0.054 over live, ties Divinity 3rd). Divinity 3rd is just as good. For Muzzy.**
- Alt sells flipped, both inside the tie: Faith now sells Conquest (was Divinity; gap 0.028), Stability sells Divinity (was Conquest; gap 0.028).

### The other two readings (not on the guide)
- Fixed route (results/sim2_picks.md): Armor slot 4 Justice (live again the best mean, +0.104 vs +0.086); Scaling unchanged (Justice 6th, as before); Burst Destruction, Judgement, Divinity, Rage, Potency, Justice (live 0.038 behind, tops 31%).
- Risky (results/sim2_picks_risky.md): Petrus's risky = his normal opening now (no solo Parasite), so all three = the tree picks (from cache). Armor and Burst ran this time (they were skipped before: the old risky opening wasn't possible with their first backs).

## Freia
### Live build (guide: Voracity, Ambition, Creation, Justice, Zeal, Rebirth; first back Hunger + Clarity)
Judge: the Sim-1 full judge (freia_item_test / freia_defence: level 16, 25:00, clear + gank chase + duel, 3 time steps).
| | OLD | ENGINE | old-Haste today |
|---|---|---|---|
| Live build score | +0.670 | +0.776 | +0.664 |
| Best of the item test (core + 3 of 8) | Justice, Finesse, Betrayal +0.709 | **Justice, Betrayal, Resonance** +0.898 | Justice, Finesse, Betrayal +0.803 |
| Gap live -> best | 0.039 (tie) | **0.122** | 0.139 |
| Best last slot (base + Justice + Finesse) | Prosperity +0.795 (Rebirth .724) | Prosperity +0.936 (Rebirth .859) | Prosperity +0.852 |
- Slot by slot vs the item test's best: slots 1-4 same; slot 5 Zeal -> Betrayal; slot 6 Rebirth -> Resonance.
- The gap was already 0.139 on the old formula with today's code: the change since 12-21 is mostly NOT the Haste formula (the game-file fixes). The engine formula itself narrows it a little.
- Zeal and Rebirth were Muzzy's calls (Zeal "the hp + haste and reduced cooldown approach"; Rebirth from his game). The sim scored Zeal low then too.
- Defence row (freia_defence): unchanged, every defensive item still sells Zeal.
- **Verdict: same build on the guide (Muzzy's picks), but the sim now prefers slots 5-6 Betrayal, Resonance by 0.12 (past the tie). Mostly not Haste.**

### On-hit goal (freia_onhit, Sim 2.0, an example goal)
| Slot | OLD (tree) | ENGINE (tree) |
|---|---|---|
| 1 | Ambition | Ambition |
| 2 | Creation | Creation |
| 3 | Voracity | **Ruin** |
| 4 | Betrayal | **Voracity** |
| 5 | Finesse | **Betrayal** |
| 6 | Ruin | **Finesse** |
- Same six items, Ruin moves from 6th to 3rd. (Fixed route: Voracity 2nd, Creation 3rd. Risky: Finesse 4th, Betrayal 5th. Same six items in all three.)
- Freia's live build vs this pick: gap 0.072 -> **0.038 (now inside the tie)** on the tree reading.
- Her best opening: unchanged (blue buff, pigs); 3,609 -> 3,516 Vim at 8:00.
- **Verdict: same items, order changes (Ruin 6th -> 3rd).**

### Her search (freia_pipeline, kept in results/engine_rerun/freia.json)
- Page, ability order, route: same (duelist, QEWQQ, fish buff start).
- First back Hunger + Clarity -> **Hunger + Consumption**; core Voracity, Ambition, Creation -> **Ambition, Betrayal, Voracity**.
- Old-Haste today: Hunger + Consumption, Ambition, Voracity, Betrayal. So NOT the formula.
- Note for Muzzy: Zeal builds from Clarity, which is why Clarity is the live first back.

## Basko: the live build (Justice, Ambition, Subjugation, Rebirth, Conquest, Momentum; first back Command; max order Q > W > E)
Judge: the Sim-1 full judge of basko_his_build (level 16, 25:00, yardstick = the game's suggested build).
| | OLD | ENGINE | old-Haste today |
|---|---|---|---|
| 6th slot best | Finesse +0.994 | **Betrayal** +0.829 | Betrayal +0.775 |
| Momentum (live 6th) | +0.917 (rank 12/16) | +0.644 (rank 11/16) | +0.557 |
| Gap Momentum -> best | 0.077 | **0.185** | 0.218 |
| First back best | Power + Command = Command +0.186 | **Hunger + Command** +0.051 | Hunger + Command +0.047 |
| Live first back (Command) | +0.186 (tie best) | -0.022 (gap 0.073) | -0.026 |
| Vim at the first back | 1,449 | 1,794 | 1,786 |
- Slot by slot vs the sim's best: slots 1-5 same (Muzzy's 5); slot 6 Momentum -> Betrayal (was -> Finesse).
- Momentum was Muzzy's role call (mobility, CC cut; the sim's enemies never stun, so it can't see Tenacity). The sim's distance grew, but it was already 0.218 on the old formula today.
- First back: Hunger + Command now fits (1,794 Vim at the back vs 1,449; the live note says "Hunger does not fit"). Also on the old formula today. So not Haste.
- Creation's slot (basko_last_slot): Rebirth is now the clear best (+0.883 vs Zeal +0.837); was a tie with Vibrance. Rebirth confirmed.
- Subjugation 3rd (basko_third): same items, so the full build ties (gap 0); the core costs 0.142 vs Betrayal 3rd (was 0.094). Muzzy's survivability call.
- Alt final (basko_alt): Faith (MR) +0.519 vs Oppression +0.614 (gap 0.095, was a tie); Glory (AR) +0.717 vs Vengeance +0.841 (gap 0.124, was 0.06). Both were picked by stats (Muzzy asked for the most MR + Health / Armor + Health), not score.
- Max order (cooldown search): W first +0.841 vs the live Q first +0.832, a tie (0.010). Keep Q.
- **Verdict: same build (Muzzy's 5 + his 6th). The sim's 6th is Betrayal (gap 0.185 to Momentum, past the tie); first back Hunger + Command beats Command by 0.073. Neither change is the Haste formula.**

## First-clear tree table (results/first_clear_tree.json, 36 cells)
- **19 of 36 best openings unchanged**, counting the named choices (camps, ganks, backs). Comparing the full step lists gives **18**: Freia passive / bots keeps the same named steps, but its 'next' steps fall in other places. Mean value at 8:00 3,331 -> 3,296 Vim; the fixed route 2,976 -> 2,945 (cooldowns longer -> clears slower). Mean gain over the fixed route about the same (+354 -> +350).
- Per jungler, cells unchanged: Basko 0/6 (but 5 of his 6 new best openings are ties: a runner-up within 25 Vim, the tree's tie line), Petrus 3/6, Salous 3/6, Freia 3/6, Desecrator 5/6, Viridian 5/6.
- Petrus: pigs first, then ugger-wnw, blue buff, back (all 3 human / passive cells that changed). His risky solo Parasite: 6/6 cells -> 0/6.
- Freia: risky solo Parasite 6/6 -> 5/6; on the 2014-human cell she keeps 31.5% Health; the tree takes it only above 30% (the 25% "safe" line + a 5-point margin, tools/first_clear_tree.py `solo_ok`), so a 1.5-point cushion (was 0.6).
- Ganks in the best opening: 8 cells -> 6.
- Biggest single drop: Salous aggressive / 2014 humans 3,341 -> 3,115 (its gank after the clear no longer pays).
- Sensitivity (first_clear_tree_sens.json): see "Runs still going" (re-run on the current knobs, join 0.6).
- Haste or other changes? Petrus's human / 2014-humans cell (the one his picks read), replayed on the old formula today: **exactly the stored row** (3,596.4 Vim, same opening, same risky Parasite at 36.1% Health). So that cell's change is all the Haste formula. The other 35 cells weren't replayed (~2 h). Since that table (26f3b09) the sim code the tree runs on changed in the Haste formula (tools/basko.py, knobs), reporting fields in tools/first_clear_tree.py, and one real change there (git diff 26f3b09..HEAD -- tools/first_clear_tree.py, commit 5405eae, f review 3): the `gain` fed to the risky reading's tie-break is now the normal branch's gain (`normal_gain`), not the EV with the invade branch. That only touches the risky reading. So for the normal openings the same is expected; the risky column may also move for that reason.

## Haste study
- The step-b question (flat_pct vs ratio) is settled by the engine code. haste_models.md re-run as asked, but on the engine defaults its rows aren't the old models any more: "flat_pct" there = flat percent with NO cap (cooldowns hit the 1% floor; Basko -2.6) and the "old (ratio, no cap)" row = the engine row. Read it as one model.
- The real successor: the same two live builds, same field and judge, engine set vs old set (results/engine_rerun/haste_engine_vs_old.json):

| Build | Old set: score, rank, field's best | Engine: score, rank, field's best |
|---|---|---|
| Basko live | +0.557, 6/16, Betrayal +0.775 | +0.644, 11/16, Betrayal +0.829 |
| Freia live | +0.664, 37/52, Prosperity +0.852 | +0.776, 32/52, Prosperity +0.936 |
- **Conclusion: the formula doesn't change which build is best** (same best in both fields); both live builds score higher on the engine set; Basko's falls 5 places in rank (others gain more), Freia's rises 5.
- compare_haste_armor (Basko's loadout page vs Haste / Armor pages): **same conclusion**, the recommended page still beats every Haste / Armor page at every time step (best rival 0.017 behind, was 0.047). Haste per point is worth a bit less on the engine formula (-0.76 s of clear per point vs -0.92 on the old formula today); Power still does more (-1.63 s). 4x Draining is now ahead of the recommended page at all 3 steps (0.383 vs 0.358), under the tie line. Most of the other moves since 12-19 (clear 211 -> 237 s) are not the formula (old formula today: 232 s).

## Old worth table (results/vim_values.json + .md)
- On the old formula today it is **identical** to the stored file (mean change 0.000), so every move here is the Haste formula. It now has all 6 shapers (was 4).
- Average move is small: 0.024 on the vim curve (item worth / price). Biggest movers (vim curve; worth / price of the passive):

| Shaper | Item | Vim curve | Passive worth / price |
|---|---|---|---|
| Basko | Resonance | 1.13 -> 0.93 | 1.93 -> 0.49 |
| Basko | Zeal | 0.85 -> 0.71 | 0.64 -> 0.29 |
| Basko | Vengeance | 0.76 -> 0.88 | 0.36 -> 0.68 |
| Basko | Defiance | 0.63 -> 0.74 | 0.08 -> 0.34 |
| Petrus | Ruin | 0.90 -> 0.80 | 0.75 -> 0.51 |
| Salous | Voracity | 0.93 -> 0.84 | 0.80 -> 0.55 |
| Basko | Glory | 0.74 -> 0.83 | 0.46 -> 0.65 |
| Freia | Chaos | 0.92 -> 0.84 | 0.65 -> 0.28 |
| Petrus | Judgement | 1.11 -> 1.04 | 1.74 -> 1.28 |
- The pattern: Haste-passive items lose (Resonance, Zeal: cooldown cuts are smaller on the engine formula), Health / Armor items gain.
- Desecrator / Viridian (new in this table) move most: Viridian Decay 1.02 -> 0.75, Desecrator Conquest 1.25 -> 1.05 (the same moves the g review saw in vim_values_g.json).

## What was kept aside, and why (results/engine_rerun/)
- `basko_cooldown.json`, `freia.json`: inputs of the guide (Freia's first back + core) and of the later tools (the build Basko's tools edit, the max order). Their engine re-runs pick other builds (not because of Haste, see above). Over the old files they'd silently change the guide's Freia core (it would stop matching her live full build) and break basko_last_slot (it swaps out Creation, which the new search doesn't have).
- `petrus_identity/tabs/tabs_detail/burst/scaling_alt/no_glory.json`: the 12-21 Sim-1 tab searches. The live tabs' items come from the Sim 2.0 picks now; the guide reads only the Armor and Burst first backs from these. Re-run, they search whole new tabs (old formula today too: petrus_burst gives the identical answer on both).
- Could not re-run: **petrus_round3** (crashes: its Glory swap finds nothing because the new Scaling search already has Glory). Its question (Glory / Judgement / Adamance on the 12-21 tabs) is superseded.

## What I read for claims about code
- Tree picks read only the jungler's human / 2014-humans cell: tools/sim2_picks.py `goal_curves` -> tools/first_clear_tree.py `picks_policy` (one row by jungler/preset/pool).
- First backs of the picks come from the live guide: tools/sim2_picks.py `live_build` -> `live_tabs()` execs tools/guide_data.py's `_tabs` block, which reads petrus_tabs.json (Armor) and petrus_burst.json (Burst); Freia's from freia.json "pick".
- The disk cache is keyed by every knob + the code hash (tools/sim2_cache.py `Cache.key`, `code_hash`), so no old-formula result was reused.
- Pick = tie-break inside the 0.04 group (identity, flags, top share): the `tie_group` / `pick_reason` fields of each goal in the picks json.

## Tests
- `python -m pytest tools/tests -q`: **448 passed** (5 min 33 s, 2026-12-24 05:00). The tests that pin old-Haste numbers run on the old set (tools/tests/conftest.py `old_haste`) and still pass.

## Runs still going
- Tree sensitivity (join 0 / 0.3 / 0.6, first ward 1:00 / 1:30 / 3:00), started 04:50.

## Progress log
- 02:01 tree cells Petrus + Freia, old worth table. 02:07-03:56 the 12 picks. 03:35-04:07 Basko and Freia tools. 02:23-04:50 the tree table (36 cells, 3 runs at once: CPU at 100%, memory near the commit limit). 04:25-04:55 old-formula checks in a separate worktree.
