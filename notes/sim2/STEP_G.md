# Sim 2.0 step (g): a basic build for all six junglers + the coach-basis tables (2026-12-23)

Branch `dev/sim2-c`. WORK IN PROGRESS (this note is committed as the runs land; the final version replaces this line).

## Status
- Code: 89e422a (tags, pools, basic goals, swap / suggested / coach code, 29 tests), 0e0f7c5 (the swap climb, 32 tests).
- Worth refreshed for all 6 (results/vim_values_g.json): done.
- Goal runs: basko, freia, salous done (first pass, before the climb); petrus, desecrator, viridian running.

## Findings so far
- Refreshed worth on today's sim = the old worth exactly for Petrus, Salous, Freia (mean change 0.000 in efficiency); Basko moves a little (his tree curve puts him at level 7, not 8, at 9:00: Wisdom 0.79 -> 0.90, Preservation 0.99 -> 1.09).
- Stage 1 (worth ranking) predicts the fights badly on these big pools: rank correlation with stage 2 = -0.23 (Basko), +0.15 (Freia), -0.03 (Salous). Salous's stage-2 winner was stage-1 rank 72,475.
- First pass (search pick vs the game's suggested build, grid mean): Basko +0.25, Freia +0.15, Salous +0.16: all three beat it by far more than the tie (0.04).
- Basko's search pick (Conquest, Fluidity, Ambition, Judgement, Finesse, Justice): slot 2 Fluidity -> Strife wins the whole grid by +0.09 (99% of scenarios). The climb takes swaps like that.
