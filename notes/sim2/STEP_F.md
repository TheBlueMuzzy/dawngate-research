# Sim 2.0 step (f): Muzzy's answers in, the tree re-run, build picks on top of the tree (2026-12-23)

Branch `dev/sim2-c`. (Being written: measurements land here as they come.)

## Muzzy's answers (2026-12-23) and what they changed in the code
- Parasite solo at 5:00: "solo sometimes, but not usually" -> the tree's default takes **no solo Parasite** (TREE `parasite` False). The solo take stays as the **risky option** reading per cell (`solo_parasite`: its Vim and the Health he keeps).
- Our laners join his ganks: "Often (~60%)" -> knob `v3_our_laners_join` 0.3 -> **0.6**.
- First ward: 1:30, no change.

## Runs (planned, with how long)
- Tree table, 36 cells, default + risky reading: ~75-120 min (gank sims re-run: the knob change is a new cache key). Run in 2-3 processes at once, one jungler group each, `--out` to .scratch, merged after.
- Build picks, tree curves, 4 goals (the only goals in data/goals.json: 3 Petrus + 1 Freia): Armor ~8 min, Scaling ~9 min, Freia ~6 min, Burst (every item set judged) the long one, ~40-60 min cold.
- The same 4 goals on the fixed route (today's code), for a fair "what moved": the same times.

## Measured so far (14:40)
- Proof the old picks path is unchanged: freia_onhit run on the code before step (f) (cd82ed3) and on step (f) with `--fixed-route` (3067ff5), each in its own worktree, cold cache, PYTHONHASHSEED=0: results/sim2_picks.json **948,402 bytes both, the same sha256 with run times taken out** (486b6dcf...); sim2_picks.md the same apart from its "Run time" line.
  - Without a fixed hash seed, two runs of the SAME old code differ: the slot table's order among items with exactly equal shares (e.g. slot 6 "Resonance" vs "Betrayal", both 100%). The pick is the same. This is old behaviour (Python's string hashing changes per run), not step (f).
  - Today's code on the fixed route gives Freia's stored pick (Ambition, Creation, Voracity, Betrayal, Finesse, Ruin): no drift since the stored run.
- The tree's curves for the fixed route ARE search2.make_curves: all 6 junglers x 3 first backs, equal (test_the_fixed_route_curves_are_make_curves).
- Code breaks: 12 made in a separate worktree, 11 caught at first; the missed one ("the first back buys at every back") never shows before 10:00 on these routes, so a direct test was added: **12 of 12 caught** (.scratch/dawngate-f/mutate.py, mutate.log).
- The tree run: Petrus + Freia in one process ran out of memory (5 tree runs + a picks run at once, ~185 Python processes). Re-started in smaller pieces; the cells the picks need (human / human2014) first.

## In flight (15:10) - if this helper dies, finish from here
- Tree pieces in .scratch/dawngate-f/: tree_A (basko, salous), tree_C (desecrator, viridian), tree_1_petrus / tree_1_freia (human / human2014, DONE), tree_2_* (human / bots), tree_3_* (passive + aggressive). Merge: `python .scratch/dawngate-f/merge_tree.py results/first_clear_tree.json` (canonical order; says what's missing). e2b's table: .scratch/dawngate-f/e2b_table.json; compare: compare_tree.py new old.
- Picks: fixed-route baseline on today's code in .scratch/dawngate-f/wt-new (petrus_armor, petrus_scaling running; PYTHONHASHSEED=0). Tree-mode picks (default + --risky) to run in the main repo once memory allows (each run commits ~49 GB of Windows memory: 30 workers; the machine's limit is ~346 GB, and an older pool from 08:04 that isn't mine holds ~49 GB).
- First curves (human / human2014 cell): Petrus default backs 5:25 (fixed 5:18) because the end gank pays with laners joining 60%; its runner-up ties at 8:00 (6 Vim) and is ahead at 7:30 (+42) and 8:30 (+152): "pigs, ugger-wnw, buff-ugger-w, back", first back 4:51, Vim at 10:00 3,942 (fixed 3,625). The tie rule (commit df40d66) picks that one. Freia default: first back 5:37 (fixed 5:26), Vim at 10:00 3,574 (3,453).
- Risky reading curves: Petrus's solo Parasite is safe only with Scaling's first back (Might + Life), not Armor's (Might) or Burst's (Power + Time); Freia's is safe with her Hunger + Clarity (first back 4:57, Vim at 10:00 3,757).

## Tree table re-run (done 15:48; numbers for the final write-up)
- 36 cells, all with Muzzy's answers. Gain over the fixed route at 8:00: +141 to +691, mean +359 (e2b +449). 7:30: mean +281; 8:30: mean +406.
- Same best policy as e2b in 17 of 36 cells. Ties (runner-up < 25 Vim): 10 of 36.
- Petrus mean gain +263 (e2b +580), Freia +353 (+533): the solo Parasite is gone from the default. As the risky option: Petrus +460..+688 (36.1% Health kept), Freia +407..+679 (30.6-31.5%).
- Ganks are back in places, from the 60% join: a mid-clear gank on the best path in 8 cells (e2b: 1); the default end gank (walk to the lane, gank, back) on the best path in 10 cells, worth +134..+836 Vim. Mostly the human2014 pool.
- The risky reading was searched only in the 12 Petrus / Freia cells: in the other 24 the default search tried the take 300-450 times per cell and never once won it (so the search with it allowed is the same search).
- Full table: .scratch/dawngate-f/an_tree.txt (compare_tree.py). Run time: ~95 min wall clock in 5-6 processes (one crashed out of memory and was re-run in pieces).
