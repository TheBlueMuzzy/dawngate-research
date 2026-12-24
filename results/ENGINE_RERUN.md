# Old-Haste results re-run on the engine Haste formula (2026-12-24)

Branch `dev/sim2-c`. What this is: every result in results/OLD_HASTE.md re-run on the game's own cooldown formula (the sim's default since the g review). The old ones stay in git history and come back with env `DG_HASTE=old`.

## Progress (updated as runs finish)
- 02:01 started the first-clear tree for Petrus and Freia (their human / 2014-humans cell, the one the build picks read) + the old worth table (results/vim_values.json, done 02:06).
- 02:14 both tree cells done (below). 02:07 fixed-route picks running; 02:23 tree picks running; Basko's tree table running.
- 03:25 done: fixed-route Armor, Scaling, Freia on-hit; tree Armor, Scaling, Freia on-hit. Running: both Burst picks (the long ones), Basko's tree table (4 of 6 cells, ~13 min a cell).
- First look (tree picks = the live tabs): Armor slot 4 Subjugation -> Justice, but the live build has the best mean on the new grid (+0.108 vs the pick's +0.091): the tie-break chose Justice. Scaling slot 6 Rampancy -> Justice, gap 0.0006 (coin flip, as before). Full tables when all are in.
- Next: risky picks, the rest of the tree table, Basko, Freia, the Haste study.
- The machine: CPU at 100% with 3 runs (32 cores, 90 workers), memory near the commit limit: 3 at once stays the cap.
- Throwaway logs: `.scratch/dawngate-engine-rerun/` (under Documents/dev).

## Found so far
- **Tree, Petrus (human / 2014 humans)**: best opening changed. Old: fungus-wsw early, blue buff, pigs (3,596 Vim at 8:00). Engine: pigs first, ugger-wnw, blue buff, back (3,585). The fixed route lost 113 Vim (3,376 -> 3,263): his cooldowns are longer, so clears are slower.
  - Risky reading: the solo Parasite is gone for Petrus (the risky best = the normal best). Same as the g review saw.
- **Tree, Freia**: same opening (blue buff, pigs), 3,609 -> 3,516 Vim. Risky reading still takes the solo Parasite after a back.
- **Petrus's old Sim-1 tab tools** (petrus_identity, petrus_tabs, petrus_tabs_detail, petrus_burst, petrus_scaling_alt, petrus_no_glory): re-run, kept in `results/engine_rerun/`, NOT copied over the old files. Why:
  - these are the 2026-12-21 searches; the live tabs' items now come from the Sim 2.0 picks, and the guide reads only one thing from them: the Armor and Burst **first back**;
  - re-run today they search whole new tabs (e.g. Armor: Passion > Decay > Ambition ...), so their first backs belong to builds that aren't live;
  - petrus_round3 no longer runs (its Glory swap finds nothing: the new Scaling search already has Glory).
- **Surprise: the live Armor and Burst first backs don't fit their own builds - and it isn't Haste.** Checked with the petrus_tabs rule (first back = parts of the first 3 items only) on the live builds (script `.scratch/dawngate-engine-rerun/scripts/live_fb.py`):
  - Armor (Decay, Vengeance, Ambition): best Hunger + Might +0.155; the live Might alone +0.103 (gap 0.052, past the 0.04 tie).
  - Burst (Destruction, Judgement, Rage): best Aggression +0.112; the live Power + Time isn't in the top 5 (Time builds into none of the first 3).
  - Same answer on the old Haste (+0.155 / +0.112): so this is older than the Haste fix. The picks keep the live first backs (so old vs new compares Haste only). For Muzzy at publish time.
