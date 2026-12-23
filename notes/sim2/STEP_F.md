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
