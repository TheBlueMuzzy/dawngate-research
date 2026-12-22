# Burst check (Petrus), 2026-12-22

Branch `dev/ground-truth`. The site, `tools/guide_data.py` and the Armor and Scaling picks were not touched.
Full numbers are in `results/sim2_picks.md` and `.json` (the petrus_burst section).
The measurement scripts are in `~/Documents/dev/.scratch/dawngate-burst/` (conquest_procs.py, conquest_measure.py, weave_compare.py).

## The final Burst pick
- **Destruction > Judgement > Rage > Potency > Conquest > Divinity**
  - mean +0.987, worst +0.367, top share 78%.
  - Plays as an **auto-attack assassin**: 35% of its damage comes from basic attacks, 24% of it from on-hit (Conquest).
  - Flag: it stacks Power (56% of its stat vim). Every build in the tie group carries the same flag, so the flag decided nothing.
  - Spikes at 18:20 (4th buy) and 25:00 (6th buy).
  - Same pick under both Haste formulas (the flat-% one and the old ratio one).
  - It stays the pick in 11 of 12 judge-weight what-ifs. Only "kill off" changes it.
- **Why this one:** 10 builds are equally good (within 0.04 of the best mean). It has the highest top share of them.
- **Tie group** (mean / top share):
  - D > J > R > P > **Conquest > Divinity**: +0.987 / 78% (the pick)
  - D > J > R > **Conquest > Potency** > Divinity: +0.975 / 69%
  - D > J > R > P > Conquest > **Wisdom**: +0.970 / 69%
  - D > J > R > P > Conquest > **Dominance**: +0.973 / 62%
  - six more orders of the same items with Wisdom or Dominance 6th: +0.950 to +0.964
  - **All 10 hold Conquest.**
- **Old pick vs new**
  - Old pick D > J > R > P > Divinity > Hostility: now +0.858. It falls out of the tie group (0.129 behind).
  - Live tab Potency > Destruction > Judgement > Conquest > Divinity > Rage: +0.816, top share 0%. Not a tie.

## Conquest: measured, not guessed
- **Why it lost before: the sim never used it.**
  - The old combo was abilities first: R > W > Q > E spin. The spin blocks basic attacks for 3 s (game files: AutoAttackSilence).
  - In the kill duel at levels 11, 12, 14 and 16 the target died inside the spin before any basic attack.
    - Basic attacks per kill: 0. Aftermath procs: 0. Precision hits: 0.
    - Kill time with vs without Conquest's passive (same stats): identical, e.g. 3.85 s vs 3.85 s at level 12, 3.33 vs 3.33 at 16.
  - In the gank, Aftermath fired 6 times over 12 runs at levels 12 and 14 (about 280 damage each), and never at level 16. Gank value from the passive: +0.007.
  - Aftermath itself matches the game files:
    - an ability arms it for 6 s, and the 3 s cooldown starts at the cast;
    - the next basic uses it up;
    - Petrus Q is not a basic (no IsBasic), so it doesn't use it up.
  - Precision matches too (+20 on every basic). The fault was the play, not the item.
- **The fix (with tests): weaving.** A real player lands a basic attack between abilities.
  - Knob `petrus_weave` has three modes: off (the old order), aftermath (land the armed basic first), always (a basic whenever it is ready).
  - Each weave costs the basic's 0.23 s wind-up (game files).
  - The Burst judges try every mode and keep the best one per judge, the same way they already try R as opener or finisher.
  - Weaving helps every build, not just Conquest: the old pick kills in 3.33 s → 2.33 s at level 12.
  - In the gank, weaving is worse: the wind-up lets the target run. The judges keep the no-weave play there.
- **Conquest's passive, with weaving** (best play; the same build with and without the passive):
  - Per kill: 1 Aftermath (186 to 219 damage after Armor) plus 1 to 2 Precision hits (11 to 16 damage each).
  - Kill time: level 11 **1.60 s vs 2.60 s**; level 12 2.58 vs 3.58; level 14 1.82 vs 2.32; level 16 **1.08 vs 1.32**.
  - Duel (Health-left margin): 2 to 3 Aftermath procs (340 to 620 damage). Margin at level 11 +0.52 vs +0.19; level 12 +0.20 vs −0.22; level 14 +0.49 vs +0.12; level 16 +0.32 vs +0.29.
- **Its 25 Haste + 5% move speed** (stats taken off, passive kept):
  - Reach: the walk to the lane is **8.35 s vs 9.00 s** (0.65 s sooner, 7%) at levels 11 and 12, and 8.10 vs 8.66 s at levels 14 and 16.
  - Kill time: Haste brings abilities back sooner. Level 14: 1.82 vs 2.33 s; level 16: 1.08 vs 1.41 s. Same at levels 11 and 12.
  - Catch: the best-play gank catches and kills 100% of targets with or without the stats, so net gank moves only +0.003 to +0.005.
    - Where move speed shows: weaving during a chase. Without the 5%, the kill share drops from 100% to 21% at levels 11 and 12.
- **Verdict: Conquest wins.**
  - Best with Conquest +0.987 vs best without (D > J > R > Divinity > P > Justice) +0.925: a gap of 0.062, **not a tie**.
  - With Conquest wins 74% of games (63% clearly); without wins clearly 11%.
  - When it wins it is the 4th buy (45%) or the 3rd (30%).
  - Slots 4 and 5: Potency and Conquest are equal (each tops 81 to 100% of games). The pick has Potency 4th.

## Search depth (stage 2 widened)
- Stage 2 now judges **every legal item set**: 2,171 sets, each in its best stage-1 order.
- The best 30 sets were then judged in 11 to 12 more orders each (330 builds): 2,542 builds in total (190 before).
- Rank correlation between stage 1 and the full sim: 0.89 now (0.34 before; 0.02 in the top).
  - The full sim's winner came from stage-1 rank 954, so judging every set mattered.
- The robustness grid then ran on 21 finalists (81 games each): the top 10, the winner's slot 4 to 6 swaps, the Conquest study, and the old picks (goal field `compare`).
- Runs are resumable now: `tools/sim2_cache.py` caches every job and stops cleanly at `SIM2_BUDGET_S`.
  - This run took 3 foreground runs of about 8 min each.
  - The cache key includes the code and data, so a change never reuses old results.

## 6th item: Wisdom vs Hostility vs Divinity
- **Hostility is out.** It tops only 30% of games in slot 6; its old pick is now 0.129 behind.
- **Divinity vs Wisdom: a tie, Muzzy's call.**
  - With Divinity: +0.987, worst +0.367, top share 78%.
  - With Wisdom: +0.970, worst +0.348, top share 69%.
  - In slot 6, Wisdom tops 93% of games and Divinity 81%. Both are "equal" in the slot check.
  - Both carry the stacked-Power flag (Wisdom more: 63% of stat vim vs 56%).
  - Divinity brings more Health (1,948 vs 1,871 max) and is over the vim curve (1.24 vs Wisdom 1.05).
  - Dominance 6th is in the tie group too (+0.973).

## UNSURE
- **Time step:** at the coarse time step (dt 0.05) Conquest tops slot 4 in only 12 of 27 games, against 27 of 27 at the finer steps. The weave's 0.23 s wind-up sits close to a step's length there. The pick holds on the mean.
- **Vim curve and stage 1** still read vim values measured without weaving (results/vim_values.json). So Conquest's curve number (1.38, over) is the old reading, and stage 1's order inside each set may be off. The by-set stage 2 covers the sets; the orders were refined for the best 30 only.
- **Armor and Scaling** were judged without weaving (`weave_modes` is set only for Burst). Weaving raised every build's duel. Those picks may move if it is turned on for them, especially for on-hit items. Not re-run: Muzzy already decided those picks.
- **Crit:** the game adds Aftermath and Precision into the basic's own damage. Whether a crit doubles them is engine-side. The sim doesn't crit them (pick Mastery 40 = 40% crit chance). If the game does, Conquest is under-counted a little.
- **Stacked Power:** every build in the tie group stacks Power. This looks like what Burst is, not a gap, but the flag stays on.
