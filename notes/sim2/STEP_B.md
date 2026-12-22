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
