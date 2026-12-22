# Sim 2.0 step (b): final report (2026-12-22)

Branch `dev/ground-truth`. Nothing live changed: `tools/guide_data.py`, `site/` and the live picks are untouched.
Full numbers: `results/sim2_picks.md` (per goal), `results/vim_values.md` (per shaper), `results/haste_models.md`.
Build log and every engineering call: `notes/sim2/STEP_B.md`.

## 1. What the sim now does
- **Two-stage search.** Stage 1 estimates every legal buy order from measured vim values. Stage 2 runs the full sim on the best ~150 plus a check sample.
- **Score = power over time.** The build is judged after each legendary buy, against a shaper who spent the same vim on plain stats.
- **Whole-item judges** (Muzzy: "judge the entirety of the item"):
  - duel = Health left in a 1v1;
  - gank = walk in unseen, catch, trade, escape (move speed counts in all of it);
  - kill = kill time;
  - clear_hp = lowest Health in a clear;
  - **reach** (new) = how much sooner it reaches a fight. This is the walk from the last camp to the lane, so move speed, Haste's move speed, Outrider and grass all count.
- **Judge weights** and a one-line why for each: `data/goals.json`.
  - Burst = kill 1, gank 0.5 (getting the kill), duel 0.25 (not dying), reach 0.25.
  - Armor and Scaling = duel 1, gank 1, reach 0.25.
  - Freia = duel 1, clear_hp 1, reach 0.25.
- **Grid** = the enemy damage mixes from `data/damage_mix.json`: 75% / 55% / 45% physical, weights 35% / 40% / 25%.
  - Each mix is crossed with enemy behind / even / ahead, our buys late / on time / early, and 3 time steps: 81 games.
  - Means and top shares are weighted by the mix weights.
  - The mix applies only to enemy shaper damage (the duel enemy and the gank's lane partner); camps never read it.
- **Haste:** flat % off cooldowns (default), capped at 40%. Every goal is also re-judged under the old "ratio" maths.
- **The pick:**
  - The tie group = every finalist whose mean is within 0.04 of the best mean ("equally good").
  - The pick comes from that group: fewest gap flags first, then the clearer identity (more of its damage from one source; only a gap over 5 points counts), then top share, then mean.
  - Nothing in the sim is random: the same inputs always give the same pick.

## 2. The picks

### Armor Bruiser (Petrus)
- **Pick: Decay > Ambition > Justice > Faith > Adamance > Defiance**
  - mean +0.071, worst −0.106, top share 96%.
  - Plays as **Reprimand (Q) bruiser** (37% of its damage from Q); no gap flags.
  - Spikes: 22:00 (5th buy, +0.09). Furthest ahead at 22:00.
- **Why this one:** 28 builds are equally good. It has the highest top share (96%) of the 27 equally clear ones; the 28th is less clear.
- **Glory, with vs without (Muzzy decides):**
  - Best with Glory: Decay > **Glory** > Ambition > Subjugation > Adamance > Defiance. Mean +0.062, worst −0.138, top share 85%, ability-combo bruiser, no flags.
  - Best without: the pick above (+0.071, worst −0.106, top share 96%).
  - Gap −0.010: **a tie**. Glory's build edges ahead in 59% of games but never by more than 0.04 either way.
  - When Glory wins, it is the 2nd buy (94% of those games).
  - Muzzy's Scaling reason ("I'm not near enemies long enough for it to matter") may apply here too. The sim says neither choice is clearly better.
- **Live tab** Decay > Justice > Ambition > Adamance > Defiance > Subjugation: +0.039, top share 48%. Inside the tie group (gap 0.032).
- **Sensitivity:**
  - Under the old Haste maths the 4th becomes Hope (a tie-group member).
  - The pick holds under 5 of 9 judge-weight what-ifs. Duel ×2 or gank ×0.5 flips it to the Glory build; gank off drops our pick out of the tie group.

### Scaling (Petrus)
- **Pick: Strife > Subjugation > Judgement > Decay > Faith > Rebirth**
  - mean +0.031, worst −0.157, top share 100%.
  - Plays as **Reprimand (Q) bruiser** (39%); no flags.
  - Spikes: 18:00 (4th buy, +0.07), 21:00 (5th, +0.04).
- **Why this one:** 13 builds are equally good, all at 100% top share.
  - It has a clearer identity than 10 of them (39% from one source vs at most 33%).
  - Of the 3 equally clear ones, it has the highest mean.
  - The best mean overall is ...Faith > Justice (+0.033, "ability-combo bruiser"): it lost on clarity.
- **Live tab** Strife > Subjugation > Justice > Decay > Rampancy > Faith: −0.007, top share 46%. A tie with the pick (gap 0.038), just outside the group.
- **Sensitivity:**
  - Under the old Haste maths the 6th becomes Stability (tie-group member).
  - The pick holds under 8 of 9 what-ifs; with duel off, only the order of Rebirth and Faith flips.

### Burst (Petrus)
- **Pick: Destruction > Judgement > Rage > Potency > Divinity > Hostility**
  - mean +0.577, worst +0.334, top share 78%.
  - Plays as **ability-combo assassin**; no flags.
  - Spikes: 22:00 (5th, +0.17), 25:20 (6th, +0.16).
- **Why this one:** 8 builds are equally good. It is the only one without a gap flag; the other 7 stack Power (≥50% of their stat vim and ≥2.5× the next stat).
- **The 6th slot is Muzzy's call.**
  - Hostility sits at the edge of the tie group.
  - Destruction > Judgement > Rage > Potency > Divinity > **Wisdom** has the best mean (+0.612) and a 100% top share, but carries the stacked-Power flag.
  - In 5 of the 12 judge-weight what-ifs Wisdom takes over (kill ×2, gank ×0.5, gank off, duel off, reach off).
  - The first five items are stable in every what-if except kill off.
- **Conquest, with vs without** (no requirement; the sim decided):
  - Best with Conquest: Destruction > Judgement > Rage > **Conquest** > Potency > Divinity. Mean +0.451, top share 15%.
  - Best without: the pick (+0.577). Gap −0.125: **not a tie**.
  - With Conquest wins 7% of games (always as the 4th buy). It clearly loses in 85%.
  - **Being critical:**
    - Conquest's 5% move speed does help get the kill. Its builds lead the field on gank (+0.006 vs +0.001 for the pick) and on reach (+0.003).
    - But they lose kill time (−0.06 vs the field), which outweighs that.
    - The vim curve rates Conquest over the curve: its passive measured on plain stats is worth ~1,800 vim vs its 750 price.
    - Inside a build of five burst items it does less. UNSURE why: likely the target dies in ~2 s, so its after-ability burst lands fewer times.
- **Live tab** Potency > Destruction > Judgement > Conquest > Divinity > Rage: +0.348, top share 0%. **Not a tie** (gap 0.229).
- **Haste model:** same pick under both.

### Freia on-hit sustain (example goal)
- **Pick: Ambition > Creation > Voracity > Betrayal > Finesse > Ruin**
  - mean −0.010, worst −0.260, top share 100%.
  - Plays as **on-hit glass cannon with sustain** (84% of its damage from attacks).
- **Flag: no_cc_enemy.** Its lead comes from the duel, and attacks are what crowd control would stop; the sim's duel enemy has no CC. All 12 tied builds carry this flag.
- **Why this one:** 12 builds are equally good, all with the same flag and equally clear. It has the highest mean among the ones at 100% top share.
- **Live build** (not this goal's pool) Voracity > Ambition > Creation > Justice > Zeal > Rebirth: −0.078. Not a tie.
- **Sensitivity:**
  - Same pick under both Haste models.
  - 5 of 9 what-ifs swap the Betrayal/Finesse order. Duel off swaps Ruin for Resonance.

## 3. The vim curve (under / on / over)
- **Item worth** = its stats at the shop's vim rates + its passive's measured worth for this shaper and goal (item minus its stats alone), divided by its price.
- **Over** the curve = above 1.10; **under** = below 0.90. Per goal in `results/sim2_picks.md`; per shaper in `results/vim_values.md`.
- **Burst:**
  - Over the curve: Destruction 1.53, Conquest 1.38, Rage 1.27, Divinity 1.24, Judgement 1.21, Hostility 1.19, Preservation 1.18, Dominance 1.12.
  - The pick's least efficient item is Potency (1.00, required).
  - The pick's efficiency is 1.24; the live build's is 1.27 but it plays worse. Efficiency is per item; the full sim judges the combination.
- **Armor and Scaling:** almost the whole pool is under the curve for Petrus in these judges.
  - Exceptions: Ambition 0.97, Decay 0.91 and Judgement 1.11 (Judgement is in the Scaling pool only).
  - No over-the-curve item was passed over: every alternative is also under.
  - Adamance (0.77) and Defiance (0.73) are required by the goal.
- **Freia:** only Ambition and Creation are on the curve.
- **Where the curve and the sim disagree:**
  - Conquest is over the curve yet loses in the full build (see Burst).
  - The curve check's swap test found nothing to swap: no pick holds an under-the-curve item while passing on an over-the-curve one, except where the goal requires the item.

## 4. Engineering calls (each logged in STEP_B.md with its why)
- **Reach reuses the gank's walk** instead of a new model. Its weight is 0.25 because the gank already counts move speed.
- **MoveSpeed_pct** now has a vim value.
- **Judge-weight what-ifs** reuse the stored per-judge numbers, so no new runs are needed.
- **Tie group by mean** (rule change; the old rule's pick is printed when it differs). One test expectation changed with it (logged).
- **Item studies:**
  - The 4 best builds with the item and the 4 best without join the grid.
  - Burst studies Conquest. Armor studies Glory, which is always studied when the goal may use it.
- **sim2_other_model_n 15 → 10:** keeps each goal's run inside one 10-minute foreground run.
- **Tests:** 130 pass, including new tests for:
  - the weighted grid;
  - the damage-mix file (a missing file errors);
  - reach rewarding move speed;
  - the item curve.

## 5. UNSURE
- **Burst search depth:** stage 1 predicts Burst poorly (rank correlation 0.34 over the judged builds, 0.02 inside the top). The stage-2 winner came from stage-1 rank 775, inside the cut. A better Burst build outside the ~190 judged may exist.
- **Why Conquest drops inside a full burst build:** the proc-count idea is a guess, not measured.
- **Reach in vim terms:** plain stats buy almost no move speed, so 1,000 vim of move speed reads as ~11,000–12,700 vim on the reach judge.
  - Passives and the curve are not affected: the same stats sit on both sides.
  - Stage-1 estimates for move-speed items are, though.
- **Flat-% Haste**, and whether sparks, stones and Defiance share its 40% cap, comes from the engine binary, not the game's scripts.
- **The duel enemy has no CC and the Parasite is not modelled.** The flags show where this matters (Freia).

## 6. Later (not done; code frozen for this report)
- Convert reach with its own move-speed ladder (or cap its vim reading) before stage 1 leans on it.
- Widen Burst's stage 2, or sample stage 2 by item set, because of the weak correlation.
- Measure Conquest's procs per kill inside the Burst build to settle the UNSURE above.
- Test the swap of the least efficient non-required item in the curve check (today a required item can block it).
