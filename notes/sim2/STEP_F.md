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
