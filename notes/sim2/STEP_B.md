# Sim 2.0 step (b): build log

Vim-value layer + two-stage search + robustness grid + goal presets.
Code: `tools/search2.py` (method), `tools/sim2_picks.py` (runner), `data/goals.json` (goals),
knobs block "Sim 2.0 (b)" in `tools/knobs.py`, tests `tools/tests/test_search2.py`.

## Engineering calls (each with its why)
- **Numeraire = "the bundle"**: plain stats in the average legendary's stat mix, scaled so 1 vim of bundle costs 1 vim
  at the shop rates (knobs `stat_vim`). Why: "the same vim spent on raw stats at item price rates" needs one fixed
  stat mix; the average legendary's mix is neutral (no shaper bias). The duel enemy's item stats stay as before
  (late_game.enemy_items).
- **Values read off a ladder** (0..6000 vim of bundle on top of the anchor's context), not one A/B pair. Why: one
  ladder turns every judge (duel, gank, kill, clear) into vim the same way, and shows where a judge is flat.
  The ladder is made monotone (pool-adjacent-violators) and read piecewise-linearly; past its ends with the whole
  ladder's straight-line slope. A straight-line fit alone was tried first: Basko's gank ladder at 15:00 is strongly
  curved (a kill threshold), and the line gave negative values for Health/Armor (-1400). Dropped.
- **Context at each anchor = bundle for the other items** (0 / 5700 / 14250 vim at 9:00 / 15:00 / 25:00). Why: an
  item's worth depends on what else he holds (Enlightenment, Juggernaut); the bundle stands in neutrally.
- **Stacking items measured by buy time**: each item at each "now" anchor bought at every earlier anchor (Prosperity's
  Endless Bounty, Strife's Soul Master read `bought_at` / `soul_master_kills0`). Stage 1 interpolates between them.
- **clear_hp = the LOWEST Health share during a clear**, not Health at the end. Why: with items, regen + Lifedrain
  refill him before the clear ends, so end Health was 100% for almost every build (the ladder was flat from 1500 vim).
  After 15:00 even the lowest point barely moves (ladder range < 0.02): that judge reads "no value" there.
- **Stage-2 yardstick at each buy = a shaper who spent the same vim on the bundle at that minute** (vim curve), and
  the duel enemy has that vim too (x0.85 / 1.15 in the grid). The duel is calibrated so the yardstick ends even.
  Why: power over time needs a "par" at every minute; this is the same par for every build, so scores are comparable.
- **Power over time**: score = mean of the per-buy scores, each weighted by how long that state is held
  (the 6th until 30:00, knobs `sim2_horizon_s`). Before the 1st legendary every build is the same, so not judged.
- **Buy timing scenario** (x0.85 / 1.15) scales our vim curve: buys land later/earlier; level and kills follow the clock,
  and the enemy has the normal vim for that minute. So "late" = poorer than the enemy at each buy, at a higher level.
- **Damage-mix knob** `enemy_magic_share` (knobs.enemy_damage_split): keeps the enemy's TOTAL damage (what
  `enemy_ability_dps_ratio` gives: 2x its basic attacks at ratio 1) and splits it physical/magic. Why: first version
  only turned the magic part up/down (total damage changed with the mix); the test showed Armor's worth did not move
  at all. 0.5 = exactly the old enemy. Read in the duel and both gank models (the lane partner).
- **Stage 1 diversity**: stage 2 takes at most 3 buy orders per item set from stage 1's ranking, so the 50 aren't one
  set in 50 orders.

## Timings
- Vim values: 576 variants x 3 time steps = 1728 sims per shaper, 26-33 s each on 30 workers (all 4 shapers ~2 min).
- Stage 2, 2 builds (6 buys x 3 steps each): 2.3 s including the worker pool start.

## Findings
- Buy times on Petrus's curve (second loop with step (a) income, then 17100 vim at 25:00): 1st legendary ~7:00,
  2nd ~12:00, 3rd ~15:40 (REPORT said ~7:30 / ~13:00). First back 5:19 (the sim's), not 4:35.

## Stage 1 vs stage 2 (first runs, 2026-12-22)
- First version (items added up, no interactions), 50 judged + 40 sampled:
  - Scaling: rank correlation 0.60 over all judged (0.44 inside the top 50); stage-2 winner = stage-1 rank 2.
  - Burst: 0.71 (0.65); winner = stage-1 rank 68 (inside the 50 diverse picks).
  - Armor: 0.30 (0.19); the winner came from the check sample, stage-1 rank 2779. Widened to 150 + sample: 0.23, the
    winner then came from rank 8606. **Miss.** The estimate, not the cut, was the problem.
- Why Armor misses: tank items multiply (Health x Armor = effective Health) and the gank has kill thresholds, so
  "sum of single-item values" ranks tank builds badly. Tried a duel-only / gank-only estimate offline: gank-only is
  better on Scaling (0.75) but no fix for Armor.
- **Fix: pair interactions.** Every pair of the goal's pool measured together at each anchor (Petrus: 625 pairs,
  5625 sims, 68 s); interaction = pair - item a - item b, added for every pair held at each buy. Offline on the
  builds stage 2 had judged: Armor 0.23 -> 0.59 (stage-2 best: rank 545 -> 24 of 641), Burst 0.71 -> 0.84
  (26 -> 7 of 90), Scaling 0.60 -> 0.50 (2 -> 29 of 86; small set, a little worse). Kept (2 of 3 much better).
- Stage 2 cut raised 50 -> 150 (knob sim2_stage2_n): about a minute per goal.
- Second runs (with pairs at full strength): the judged sets' correlation fell again (Armor 0.26, Scaling 0.24,
  Burst 0.59; winners at stage-1 ranks 506 / 314 / 880, all still inside the 150 diverse picks). Winner's curse: the
  builds stage 1 ranks highest are the ones whose noisy pair numbers came out too high.
- Offline on those judged sets, pair interactions x f: f 0 -> 0.69 / 0.79 / 0.82, f 0.25 -> 0.75 / 0.89 / 0.85,
  f 0.5 -> 0.74 / 0.83 / 0.82, f 1 -> 0.26 / 0.24 / 0.59 (Armor / Scaling / Burst). On the first runs' sets f 0 was
  the bad one for Armor (0.23 vs 0.59). **Picked f = 0.5** (knob sim2_pair_shrink): good on both sets, a standard
  shrink for noisy interaction terms.
- Third runs (pairs x 0.5), stage-2 judged sets: Armor 0.53 (stage-2 winner = stage-1 rank 25), Scaling 0.47
  (rank 281, inside the 150 diverse picks), Burst 0.73 (rank 227, inside), Freia 0.82 (rank 3). No misses, no
  widening needed. Inside each top-150 the correlation is lower (0.27-0.75): the top builds are near ties.

## Runs (results/sim2_picks.md; 30 workers)
| Goal | Stage 1 | Stage 2 (~190 builds) | Grid (16-22 finalists x 81) | Total |
|---|---|---|---|---|
| Armor Bruiser | 514,800 orders, 1.4 s | 42 s | 159 s | 3.4 min |
| Scaling | 5,712 orders, <0.1 s | 39 s | 126 s | 2.8 min |
| Burst | 1,563,120 orders, 4.3 s | 10 s | 37 s | 0.9 min |
| Freia on-hit | 514,080 orders, 1.3 s | 44 s | 124 s | 3.0 min (+12 s pairs) |
- Vim values: ~2 min for 4 shapers; Petrus pairs (625) 68 s, Freia pairs (65) 12 s.
- Grid: not cut. All 81 scenarios (3 mixes x 3 enemy x 3 timing x 3 time steps) on every finalist.

## Results (pick vs live; mean / worst / top share over the 81)
- Armor: pick Decay > Glory > Faith > Justice > Adamance > Defiance +0.075 / -0.156 / 85%;
  live Decay > Justice > Ambition > Adamance > Defiance > Subjugation +0.060 / -0.161 / 49%. Mean gap 0.015 = a tie.
  Glory is in the pick (Muzzy rejected Glory on Scaling). Best Glory-free finalist: Decay > Faith > Ambition >
  Justice > Adamance > Defiance +0.074 / -0.177 / 83%. Slots 4-6: Justice/Ambition + Adamance + Defiance; their
  order is a tie. Subjugation (live 6th) is in a top build in only 42% of games.
- Scaling: pick Strife > Subjugation > Judgement > Decay > Faith > Rampancy +0.061 / -0.154 / 100%;
  live (Justice 3rd) +0.005 / -0.228 / 16%. Gap 0.056 = not a tie: Judgement 3rd instead of Justice. Slots 4-6: every
  order and most swaps tie (Decay, Faith, Rampancy, Justice, Stability...). Only the core matters here.
- Burst: pick Divinity > Destruction > Judgement > Rage > Potency > Wisdom +1.280 / +0.736 / 85%;
  live Potency > Destruction > Judgement > Conquest > Divinity > Rage +0.809 / +0.553 / 0%. Not a tie. Potency
  drops from 1st to 5th; Conquest out; Divinity first. Rage 4th and Potency 5th confident; 6th Wisdom (Potency/Wisdom
  order a tie; Supremacy/Hostility 67%).
- Freia on-hit (example goal): pick Ambition > Creation > Voracity > Betrayal > Finesse > Ruin -0.002 / -0.287 / 100%;
  live Freia build (Voracity > Ambition > Creation > Justice > Zeal > Rebirth, not this goal's pool) -0.083 / 2%.

## Vim values: the surprises (Petrus, fight value = duel + gank)
- Conquest: passive worth ~1540 vim vs its 750 price (2.0x); Basko 2.0x, Salous 1.7x.
- Justice (Power Overwhelming): worth ~0-260 vs 800 (0.1-0.3x) for Petrus.
- Prosperity (Endless Bounty): ~0 if bought late, ~930 at 25:00 if bought at 9:00, vs 1950 (0.5x at best).
- Strife: 0 when just bought, ~1900 at 25:00 if bought at 9:00 (1.9x): Soul Master is all about buying it early.
- Glory: ~1290 at 9:00, ~200 at 25:00 (vs 1300): an early item in the sim.
- Faith: ~1400 vs 1550, steady at every moment (the magic shield is full at the start of every fight).

## UNSURE (assumed, not read)
- Divinity's Prodigy = +7.5 percentage points of ability damage (= 15 Mastery). The Burst pick leans on Divinity 1st.
- The kill judge moves in steps (kill time is set by attack/ability timings): several items show the same kill
  value. Only the time-step jitter smooths it.
- Vim curve after 10:00 = a straight line to 17,100 at 25:00 (the old full-phase number), not simulated.
- Buy-timing scenarios move only the buys; level and kills follow the clock.
- Stage 2 holds only the legendaries (no starting Resilience, no parts in progress between buys).
- Armor 15 / MR 10 vim per point (items_economy.md range 15-21.6 / 10-17) set the bundle and the passive prices.
- The duel enemy's items are still late_game.enemy_items (Health/Power/Armor/MR only).
