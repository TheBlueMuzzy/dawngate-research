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

## Add-on B: the Haste model knob (2026-12-22)
- ONE helper for every Haste -> cooldown: `basko.haste_cooldown(base_cd, stats)`. `basko.ability_cooldown` and
  `freia.ability_cooldown` call it; every engine (Basko, Petrus, Salous, Freia) already went through those two.
  The coefficient is `stats.cdr_coef`, set by `compute_stats` from the shaper's own base stats
  (`cdr_pct_per_haste_point` in data/shapers_*.json), so nothing is hard-coded.
- ONE helper for Haste -> attack interval: `basko.haste_attack_interval` = base / (1 + as_coef x Haste / 100),
  floored at `fastest_attack_s` 0.4 s (verified: the floor was already in compute_stats; it now lives in the helper).
  The knife generator is not modelled for any shaper (no change).
- Knobs: `haste_model` "flat_pct" (default) / "ratio"; `haste_cut_cap` 0.4 (None = no cap; applies to both models);
  `haste_cap_attacks` False (True would also cap the attack-interval cut; off by default = the brief).
- flat_pct: cd x (1 - min(cap, coef x Haste / 100 + CDR)). Loadout/spark/stone CDR and Defiance's +50% add to the
  same total before the cap. **UNSURE** (engine binary): whether CDR shares the cap with Haste.
- ratio: cd x 100 / (100 + coef x Haste) x (1 - CDR), never more than `cap` off.
- Tests: 5 new (flat_pct, ratio, the cap in both, Freia uses the same helper, attack interval shape + floor).
  **Changed expectations in old tests: none.** The 115 old tests all pass unchanged under flat_pct: the cooldown
  tests (test_freia 213, test_sim2_economy 103/119) compare against `ability_cooldown` itself, and the others
  run at level 1-3 with little or no Haste.
- The worker pool lives across runs, so the per-worker ref cache (`search2._REF`) now keys on haste_model,
  haste_cut_cap, rage_pierce_creatures and the ref's stat page too (else a what-if would reuse stale refs).

## Add-on A: playstyle layer + gap flags (2026-12-22)
Code: `search2.py` section 5 (pure functions + `detail_job`), `sim2_picks.playstyle_layer`. Knobs `sim2_identity_*`
.. `sim2_field_extra`. Calls and why:
- **Identity** = biggest damage source in the even level-16 duel (each hit's calling function is traced, opt-in
  `trace_sources`, only in these detail runs) + body (effective Health vs the bundle shaper: >= 1.2x tank,
  <= 0.9x glass) + tempo (kill time vs the bundle shaper: >= 1.25x faster = fast). On-hit item damage counts
  with the attacks. A single source must be >= 35%, else the family (abilities >= 60% -> "ability-combo").
- **"Clearer"** = a bigger share of damage from one source (one thing to press to win). Only a gap over 5 points
  counts, so jitter near a threshold does not decide a pick.
- **Power spikes** = the 2 buys where the build's score jumps most vs the field median (every stage-2 build's
  curve, ~220); plus the minute it is furthest ahead.
- **Stacked stat** = >= 50% of the build's stat vim in one stat AND >= 2.5x the next. Why: the average
  legendary's biggest stat is a third (Power 33%), so half in one line at 2.5x the next is a one-stat build,
  far from the mixes the vim values were measured in.
- **Lead from a weak part**: lead = centre score (mix 0.5, enemy even, on time, 3 time steps) minus the field
  median; field = the finalists + 30 stage-2 builds spread over its ranking (the finalists alone are mostly
  near-copies of the pick: first try had all leads ~0). Flag when the other reading of an UNSURE part takes
  away > 50% of a lead >= 0.02. Readings: the other Haste model; Armor/MR vim rates x1.5 and /1.5; Rage
  piercing creature defences (new knob `rage_pierce_creatures`, only run when a goal judges a creature fight
  and a field build holds Rage; none of the 4 goals triggered it).
- **No-CC enemy** (proxy, no CC model): lead mostly (>= half) from the duel judge AND >= 60% of its damage is
  attacks or spin.
- **No Parasite** (proxy): its damage per second vs the tanky check (Health x2) is < 90% of the field's median.
- **Tie-break**: tied = top share within 10 points and mean within 0.04 of the robust pick. Fewest flags, then
  the clearer identity, then top share and mean.
- Identity word jitter: Petrus's Q share sits at 34-39% in every build, so "Reprimand (Q)" vs "ability-combo"
  flips around the 35% line. Cosmetic; the 5-point clarity margin keeps it from deciding picks on its own.

## Re-run under flat_pct (2026-12-22; vim values + pairs re-measured first)
| Goal | Pick (flat_pct) | Mean / worst / top share | Before (old ratio, no cap) | Under 'ratio' + cap |
|---|---|---|---|---|
| Armor | Decay > Faith > Ambition > Justice > Adamance > Defiance | +0.077 / -0.150 / 91% | Decay > Glory > Faith > Justice > Adamance > Defiance (+0.075 / 85%) | same as flat_pct |
| Scaling | Strife > Subjugation > Judgement > Decay > Faith > **Rebirth** (tie-break) | +0.053 / -0.159 / 100% | ... > Faith > Rampancy (+0.061 / 100%) | Rampancy, = the robust pick before the tie-break |
| Burst | Divinity > Destruction > Judgement > Rage > Potency > Wisdom | +1.215 / +0.707 / 96% | same (+1.280 / 85%) | same |
| Freia on-hit | Ambition > Creation > Voracity > Betrayal > Finesse > Ruin | +0.002 / -0.272 / 100% | same | same |
- Armor: the change (Glory 2nd -> Ambition 3rd) is NOT the Haste formula's shape: the same finalists under
  'ratio' + cap give the same pick. It is the new vim values / cap moving a near-tie (the old run had this
  exact build at +0.074 / 83%, one point behind).
- Scaling: robust pick is still ...Faith > Rampancy (+0.058); the tie-break picks Rebirth (+0.053, same 100%
  top share, both 0 flags) for clarity 39% vs 30% ("Reprimand (Q) bruiser" vs "ability-combo tank").
- Flags: Burst - 13 of 17 finalists stack Power (the goal itself is all-in Power; the pick is flagged too).
  Freia - 13 of 14 lead through the duel with 84% attack damage: no_cc_enemy on the pick. Armor - 13 of 25
  finalists' leads shrink with Armor/MR priced x1.5 (not the pick). Scaling - none.
- Live Basko cooldown build / Freia live build (results/haste_models.md): Basko 155 Haste at level 16, cap at 67
  under flat_pct -> 88 Haste past the cap (44 under ratio + cap); rank 6/16 in both models (10/16 under the old
  maths: the cap hurts the field's Haste-heavier 6ths more). Freia 150 Haste, cap at 200 (her 0.2 coefficient)
  -> nothing wasted; rank 37/52 in all three.

## Whole-item judging, damage-mix file, Conquest study (2026-12-22, Muzzy's answers)
Muzzy: "judge the entirety of the item ... that 5% movespeed is pretty valuable to make sure the kill is gotten,
or that I can get to the fight in the first place ... If you measured the VIM to Stat ratios, you should be able to
tell if an item is under, on, or over the curve". Engineering calls and why:
- **Move speed already reached the gank** (checked first-hand): `compute_stats` puts item MoveSpeed_pct and
  0.5 x Haste into `stats.move`; the gank's walk (`gank_approach`), chase, escape and tempo all use it.
  Petrus level 11: no items 390 move, walk 9.0 s; Pursuit (25 Haste) 402, 8.72 s; Conquest (25 Haste + 5%) 420, 8.35 s.
- **New judge "reach"** = the ref's walk time / its own - 1 (the walk from the last camp to the lane brush,
  `sim.gank_approach`, Outrider and grass included): arriving at fights that are not ganks. Reuses the gank's walk
  instead of a new model. Weight 0.25 in every goal: the gank already counts move speed, and the fight itself
  decides more than arriving 5% sooner.
- **MoveSpeed_pct** joins the vim layer's stat steps (it had no vim value before).
- **Burst judge** = kill 1 + gank 0.5 + duel 0.25 + reach 0.25 (goals.json judge_why, one line each): kill time is
  the build's point; gank = getting the kill on a target that runs and escaping; duel = not dying doing it; reach =
  getting there. Freia: + reach 0.25. Armor / Scaling: + reach 0.25.
- **Judge-weight sensitivity**: the grid now keeps each judge's number per game (`judge_grid` "comps"), so every
  goal is re-picked with each judge x0.5, x2 and off, with no new runs. The report lists the what-ifs that change the pick.
- **Vim curve** (`search2.item_curve`): worth = stats at the vim rates + the passive's measured worth (item with
  its passive minus its stats alone, goal-weighted, mean of the 3 moments) / price; over > 1.1, under < 0.9
  (knob sim2_curve_band). Build efficiency = the same over all six items. In vim_values.md (fight weights
  1/1/0.25) and per goal in sim2_picks.md (its own weights), plus a column in each finalist row.
- **Curve check** (`curve_checks`): each under-the-curve item in the pick (or, if none, the pick's least
  efficient item) is swapped for the 2 best over-the-curve items it passed on; the full sim judges each swap at
  the centre; the reason is put in words: synergy (pair value with the rest of the build > 150 vim more), timing
  (worth most early and bought early), or "the full sim values it above the per-item estimate".
- **Item studies** (goals.json "study"; Burst: Conquest. Glory is always studied when the goal may use it, i.e.
  Armor): the best 4 stage-2 builds with the item and the best 4 without join the grid (more are judged from
  stage 1 if stage 2 had too few). Report: the pick of each side (tie group + tie-break), the mean gap, the
  share of games where the best with beats the best without (and clearly, by more than 0.04), and the slot it
  sits in when it wins. Conquest has no requirement either way.
- **Damage mix from data/damage_mix.json** (written by the damage-mix research, never by this code):
  `search2.load_damage_mix`, knob sim2_damage_mix_file. Grid = the file's mixes x enemy x timing x 3 time steps;
  mean, top share and slot shares are weighted by the mix weights. The centre game (stage 2, vim values, detail
  runs, what-ifs) uses the weighted mean mix. Missing file -> a clear error. Tests use
  tools/tests/damage_mix_placeholder.json (the old 30/50/70 grid, equal weights).
- **Tie group and pick (rule change)**: tie group = every finalist whose (weighted) mean is within 0.04 of the
  best mean. The pick comes from it: fewest gap flags, then the clearer identity (5-point margin), then top
  share, then mean. The report prints the whole group and the reason in words. The old rule (highest top share)
  is still printed when it differs. The same inputs give the same pick: nothing in the sim is random.
- **Changed test expectations**: `test_tie_break_prefers_fewer_flags_then_clarity` rewritten for the new tie
  group (before: tied = top share within 10 points AND mean within 0.04 of the robust pick, so a 40%-top-share
  build was out; now only the mean counts). New tests: weighted top share/mean, the damage-mix file drives the
  grid (and a missing file errors), reach rewards +5% move speed, item curve + build efficiency. 130 pass.
- Smoke runs (placeholder mix, small sizes, results not kept): Burst and Freia run end to end. Burst on the new
  judges moved toward Destruction > Pain > Judgement > Rage > Potency > ...; real numbers come from the full run.

## Finals on the real damage mix (2026-12-22, data/damage_mix.json 45b62bf)
- Full report: notes/sim2/STEP_B_REPORT.md. Picks: Armor Decay > Ambition > Justice > Faith > Adamance > Defiance;
  Scaling Strife > Subjugation > Judgement > Decay > Faith > Rebirth; Burst Destruction > Judgement > Rage > Potency >
  Divinity > Hostility (Wisdom 6th has the best mean but the stacked-Power flag); Freia unchanged.
- tie_reason rewritten after the run to follow the tie-break's steps exactly (the first wording said "highest mean"
  for Scaling, whose pick won on clarity); reasons recomputed from the saved tie groups, the pick itself unchanged
  (asserted), md regenerated. No re-run needed.
- sim2_other_model_n 15 -> 10 to keep each goal inside one 10-minute run.
- Runs: values 1.5 min; Burst 5.0, Armor 6.9, Scaling 4.8, Freia 5.4 min.
