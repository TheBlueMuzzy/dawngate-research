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
   - Fixed in the review: item_builds.json (Salous's Sim's pick) had been written over; it's back to the old file. A rebuilt guide now has the same Sim's picks as the live one; only camp clear times move, plus the 12-22 Desecrator / Viridian game-build rows (see Salous).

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

## Salous: the guide's "Sim's pick" (added in the review)
Source: results/item_builds.json, read by tools/guide_data.py (`IB`, line 70) for Salous's core + full. First back: results/first_back_in_build.json (`FB`, line 131). Route: results/route_order.json (`RO`, line 14; Salous uses the "best" route). All three are kept as they were on the guide; engine runs in results/engine_rerun/.
- My first re-run had written over item_builds.json without a Salous section. Fixed: the 22b9072 file is back; the engine run is results/engine_rerun/item_builds.json.
- Check: guide.json rebuilt from today's files in a scratch worktree, compared with site/src/data/guide.json. All four Sim's picks (Basko, Petrus, Salous, Freia) are identical. Camp clear times differ (expected: new formula). The only other change: Desecrator + Viridian rows and the Chaos / Oppression items, from the 12-22 Sim2 (c) game-build file (data/suggested_builds.json, f7d2fff), which came after the last guide build (985bec4). Not the formula.

| Slot | OLD (= guide) | ENGINE | old-Haste today |
|---|---|---|---|
| core 1 | Decay | Decay | Decay |
| core 2 | Prosperity | **Rebirth** | Prosperity |
| core 3 | Rebirth | **Prosperity** | Rebirth |
| full 4-6 (the full judge doesn't care about order) | Glory, Strife, Creation | **Strife, Faith, Glory** | Strife, **Judgement**, Creation |

- Core: same three items, the same core score (+0.816 either order on the engine). The order comes from the best 2-item start: Decay + Rebirth +0.719 vs Decay + Prosperity +0.698 (gap 0.021, a tie). Old-Haste today keeps Prosperity 2nd. So the formula flips a tie.
- Full: one item changes, Creation -> Faith. Head to head, same judge (my script, .scratch/dawngate-engine-fix/scripts/salous_h2h.py):
  - engine: engine build +1.110 vs guide build +1.076 (gap 0.034, a tie);
  - old-Haste today: guide build +1.094 vs engine build +1.089 (guide ahead by 0.005, a tie). Its own search there picks Judgement for Glory (+1.096, also a tie).
  - So the formula moves it, but inside the tie line on both formulas.
- The item search's own first back: Hunger + Might -> Conviction + Might on both the engine and old-Haste today: not the formula. The guide doesn't show this one (it shows first_back_in_build's, below).
- **Verdict: same build. Every Salous move is inside the 0.04 tie; keep the guide's.**
- Note: /deliver puts Salous on the guide with his step (g) basic build anyway (results/basic_builds.md: Judgement, Strife, Conquest, Ambition, Rampancy, Justice), so this Sim's pick is the one being replaced.

## Guide inputs the first re-run missed (added in the review)
### Salous's first back (results/first_back_in_build.json, 12-21)
Judge: item_builds.first_back, only parts of his guide core + full (Muzzy's rule). Same allowed items as the stored run.
| | OLD (= guide) | ENGINE | old-Haste today |
|---|---|---|---|
| Best | Life + Might +0.202 | **Vigor + Might** +0.141 | Vigor + Might +0.130 |
| Live Life + Might | +0.202 (best) | +0.071 | +0.059 |
| Gap live -> best | 0 | **0.070** | 0.071 |
- Past the tie, but the same on old-Haste today: **not the formula** (other sim changes since 12-21).
- Both fit Muzzy's rule (Vigor and Might are parts of his build).
- **Verdict: the sim now prefers Vigor + Might by 0.07. Moot if /deliver puts his basic build on (that one has no first back: all into legendaries).**
- The same run re-did Basko and Petrus, but the guide doesn't take theirs from here (Basko: Muzzy's Command, basko_his_build; Petrus: his tabs). Petrus's row matches the review's Armor number (Hunger + Might +0.155).

### Routes and ability orders (results/route_order.json, 12-19)
Judge: tools/route_order.py (early score: clear + walk to lane + level 3/6 ganks, 3 pages, 3 time steps; tie 0.04).
| Shaper | OLD | ENGINE | old-Haste today |
|---|---|---|---|
| Basko (QEWQQ from fish buff) | keep | keep | keep |
| Petrus (EQWQQ from fish buff) | keep (QEWQQ +0.005) | keep (EQWEQ +0.0004) | keep (EQWEQ +0.003) |
| Salous: guide route WQWEW from fungus buff | **best**, +0.295 | +0.172 | +0.214 |
| Salous: best pair | the guide's | QWWEW from fish buff +0.222 | QWWEW from fish buff +0.241 |
| Salous: gap guide -> best | 0 | **0.050** | 0.027 (tie) |
- Basko and Petrus: unchanged on every run.
- Salous: his fungus-buff start already slipped on old-Haste today (inside the tie), and the engine formula pushes it past the tie (0.050). Part other changes, part the formula.
  - Same order from the fish buff (WQWEW): +0.207 on the engine, 0.035 ahead of the fungus start (a tie). So the route alone is a tie; the gain past the tie needs the order change too (Q first).
- Clear times are longer on both new runs (Salous's guide route 219 s -> 283 s engine, 270 s old-Haste today): mostly not the formula, as in the Haste study.
- **Verdict: Basko, Petrus same. Salous: the sim now prefers QWWEW from the fish buff by 0.05 (just past the tie). For Muzzy, and moot for his items if /deliver uses the basic build (its curves already start at the fish buff).**
- Kept aside (results/engine_rerun/route_order.json): written over, the guide would read the new "best" route but keep the WQWEW order, a mix nobody tested.

## First-clear tree table (results/first_clear_tree.json, 36 cells)
- Made in two passes, like step f's: pass 1 seeded from the old table; **pass 2 seeded from pass 1** (each jungler's best openings tried in every cell). Pass 2 was added because the sensitivity run found 2 cells where the beam search had missed an opening. Pass 2 changed 7 cells, all by +3 to +14 Vim (inside the 25-Vim tie) except Freia human / bots (+89: back to her old opening, blue buff, pigs, back). **Petrus's and Freia's 2014-humans cells (the ones the picks read) didn't move**, so no pick needed a re-run.
- **15 of 36 best openings unchanged** vs the old table, counting the named choices (camps, ganks, backs); 14 comparing the full step lists. 14 of the 21 changed ones are ties (a runner-up within 25 Vim, the tree's tie line, tools/first_clear_tree.py `tie_vim`). (Before pass 2 the count was 19 / 18: some of pass 2's +3..+14 Vim finds differ from the old opening, inside the tie.)
- Mean value at 8:00 3,331 -> 3,299 Vim; the fixed route 2,976 -> 2,946 (cooldowns longer -> clears slower). Mean gain over the fixed route the same (+354).
- Per jungler, cells unchanged: Basko 0/6 (5 of his 6 new best openings are ties), Petrus 3/6, Salous 3/6, Freia 4/6, Desecrator 1/6 (5 ties), Viridian 4/6.
- Changed by more than the tie: Salous aggressive / 2014 humans (-225 Vim: its gank after the clear no longer pays), Freia aggressive / 2014 humans (+65), Petrus passive / bots (-38), Salous passive / 2014 humans (-34), and three small ones (-6 to -14).
- Petrus: pigs first, then ugger-wnw, blue buff, back (all 3 human / passive cells that changed). His risky solo Parasite: 6/6 cells -> 0/6.
- Freia: risky solo Parasite 6/6 -> 5/6; on the 2014-human cell she keeps 31.5% Health; the tree takes it only above 30% (the 25% "safe" line + a 5-point margin, tools/first_clear_tree.py `solo_ok`), so a 1.5-point cushion (was 0.6).
- Ganks in the best opening: 8 cells -> 6.
- The step (g) basic builds read the same 2014-humans cell for all 6 (tools/basic_builds.py `tree_curves` -> sim2_picks.goal_curves). The openings they used (results/vim_values_g.json `curves_from`, same tool run): 4 of 6 = today's best; Basko's and Desecrator's differ but are inside the 25-Vim tie of today's best. So the basic builds don't need a re-run for the tree.
- **Sensitivity** (results/first_clear_tree_sens.json, re-run on the pass-2 table at today's knobs: laners join 0.6, human first ward 1:30; the old file was made at join 0.3). Human preset, 6 junglers x 2 pools = 12 rows. Best opening the same as the default's:

| Changed | OLD (at join 0.3) | ENGINE (at join 0.6) |
|---|---|---|
| join 0 | 11 of 12 | 10 of 12 |
| join 0.3 | default | 10 of 12 |
| join 0.6 | 10 of 12 | default |
| first ward 1:00 | 11 of 12 | 12 of 12 |
| first ward 3:00 | 11 of 12 | 11 of 12 |
  - The 3 moves: with fewer laners joining (0 or 0.3), **Basko and Freia on 2014 humans drop their one gank** (Basko 3,197 -> 3,091, Freia 3,516 -> 3,484); Desecrator on 2014 humans takes an early gank if the enemy's first ward comes at 3:00 (+102).
  - So the join rate (Muzzy's answer "often, ~60%") decides Basko's and Freia's gank on the 2014-humans cell. First-ward time barely matters.
  - (The first sensitivity run, on the pass-1 table, also showed Freia / bots and Desecrator / bots "moving" at every value: that was the beam miss pass 2 fixed, not the knobs.)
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
- `item_builds.json` (Salous's Sim's pick), `first_back_in_build.json` (Salous's first back), `route_order.json` (every route on the guide): added in the review, see the two sections above. item_builds.json had been written over at first; it's back.
- Could not re-run: **petrus_round3** (crashes: its Glory swap finds nothing because the new Scaling search already has Glory). Its question (Glory / Judgement / Adamance on the 12-21 tabs) is superseded.

## What I read for claims about code
- Tree picks read only the jungler's human / 2014-humans cell: tools/sim2_picks.py `goal_curves` -> tools/first_clear_tree.py `picks_policy` (one row by jungler/preset/pool).
- First backs of the picks come from the live guide: tools/sim2_picks.py `live_build` -> `live_tabs()` execs tools/guide_data.py's `_tabs` block, which reads petrus_tabs.json (Armor) and petrus_burst.json (Burst); Freia's from freia.json "pick".
- The disk cache is keyed by every knob + the code hash (tools/sim2_cache.py `Cache.key`, `code_hash`), so no old-formula result was reused.
- Pick = tie-break inside the 0.04 group (identity, flags, top share): the `tie_group` / `pick_reason` fields of each goal in the picks json.

## Tests
- `python -m pytest tools/tests -q`: **448 passed** (5 min 33 s, 2026-12-24 05:00).
- After the review fixes: **448 passed** (6 min 57 s, 2026-12-24 06:10).
- After tree pass 2 + the new sensitivity file: **448 passed** (4 min 55 s, 2026-12-24 07:20). The tests that pin old-Haste numbers run on the old set (tools/tests/conftest.py `old_haste`) and still pass.

## Runs (late)
- Sensitivity: done (the first try died at 05:44, 'insufficient system resources' with another session's run on the machine; re-run in 3 pieces, 05:45-06:08).
- Second polish pass of the tree table: done 06:09-06:50 (see the tree section). Sensitivity re-run on it: 06:50-07:10.
- Nothing is running now.

## Progress log
- Review fixes (05:26-06:00): item_builds.json put back; first_back_in_build + route_order on the engine formula; old-Haste today for item_builds, first_back_in_build, route_order (worktrees in .scratch/dawngate-engine-fix and .scratch/dawngate-engine-rerun/wt-old); guide.json rebuild check.
- 02:01 tree cells Petrus + Freia, old worth table. 02:07-03:56 the 12 picks. 03:35-04:07 Basko and Freia tools. 02:23-04:50 the tree table (36 cells, 3 runs at once: CPU at 100%, memory near the commit limit). 04:25-04:55 old-formula checks in a separate worktree.

## Muzzy's two Burst ideas (2026-12-24, checked the same morning)
His words: "i'm always surprised conquest isn't an earlier buy because of how much the passive is triggered on low CD shapers already building haste. i also feel like rage is best built after the enemy team has build resistances".
Test: every order of slots 3-6 (24 orders, Destruction + Judgement first), same judge and 81-state grid as the picks, engine formula, live first back. `tools/burst_orders.py` -> results/engine_rerun/burst_orders.json.
- **Best: Divinity 3rd or 4th, then Potency, Conquest last** (+0.998 / +0.996). Live (Rage, Potency, Conquest, Divinity) +0.942.
- **Conquest earlier:** better at duels (duel part .21 vs .19) and ganks, worse at the fast kill this tab is for. Best Conquest-3rd order +0.938, behind by 0.06. So his read is right for duels: a dueling tab would buy it earlier.
- Conquest's passive is in the sim (tools/sim.py, Aftermath: a cast arms the next basic, 3 s cooldown), so more Haste = more casts = more procs is counted.
- **Rage last:** the 6 worst orders (+0.86..+0.88). Rage's 40 Power counts from the moment it's bought; its pierce grows with the enemy's item defences.
- **But the sim's enemy doesn't build defences against Petrus.** It spends its Vim like the average legendary item (tools/late_game.py `enemy_items`): only ~24 Armor at 6,000 Vim, ~41 at 10,000. An enemy who stacks Armor against him makes Rage's pierce worth much more. That is a matchup question -> ROADMAP Next #2 (matchup builds), where the enemy buys against the threat.
- Verdict: keep Divinity 4th for the guide. Note on the tab: "vs a team stacking Armor, Rage rises".

### Rage vs an enemy that stacks Armor (Muzzy's note, same morning)
New what-if knob `enemy_item_armor_mult` (tools/knobs.py, used in tools/late_game.py `enemy_items`; default 1.0 = unchanged, the x1 run reproduces the table above exactly). Script tools/burst_armor_whatif.py (sys.path points at the repo's tools), results/engine_rerun/burst_armor_x{1,2,4}.json. Enemy item Armor at 10,000 Vim: x1 40, x2 81, x4 162.
| Enemy Armor | Best order (slots 3-6) | Divinity 4th (Rage > Div > Pot > Conq) | Rage last (best of) |
|---|---|---|---|
| x1 | Div > Rage > Pot > Conq +0.998 | rank 2, +0.996 | rank 19-20 |
| x2 | **Rage > Div > Pot > Conq** +0.910 | **rank 1** | rank 19 |
| x4 | Rage > Pot > Div > Conq +0.903 | rank 2, +0.898 | rank 24 (last) |
- The more Armor the enemy stacks, the EARLIER Rage wants to be: every top-5 order at x4 has Rage 3rd; Rage last falls to the very bottom.
- Why (plain words): Rage's pierce IS worth more against more Armor (Muzzy's efficiency point is right). But once bought you keep it for every fight after, so the earlier it comes the more fights it pierces in. Holding it later only pays when another item is worth more right now (Divinity, while the enemy has little Armor).
- So the human rule "buy Rage when they get tanky" is the right trigger; once they're tanky, buy it next, not last.
- Divinity 4th (Rage stays 3rd) is top-2 at every Armor level: the safest order for the guide.
- Limit: here the enemy's Armor grows with its Vim from minute 1. A real team that only stacks after he pops off (mid-game) is the matchup-builds step (ROADMAP Next #2).
