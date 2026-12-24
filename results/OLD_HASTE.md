# Results made on the OLD Haste formula - RE-RUN 2026-12-24 (see results/ENGINE_RERUN.md)

**Status (2026-12-24): every goal below is re-run on the engine formula.** What changed, per live build: results/ENGINE_RERUN.md.
- Over the old files (engine versions now): sim2_picks*.json/.md, vim_values.*, alt_sells.json, ground_truth_rerun.md (new section), basko_his_build / last_slot / third / alt, item_builds.json, freia_item_test / last_slot / defence, first_clear_tree.json (36 cells), haste_models.*, compare_haste_armor.*.
- Kept aside in results/engine_rerun/ (the old files stay because the guide or later tools read them as INPUTS; why in ENGINE_RERUN.md): basko_cooldown.json, freia.json, petrus_identity / tabs / tabs_detail / burst / scaling_alt / no_glory.json.
- Not re-run: petrus_round3 (crashes on today's searches; its question is superseded).
- Missed in the first re-run, added by the review (2026-12-24):
  - item_builds.json (Salous's Sim's pick): had been written over; **put back** (the 22b9072 file); engine re-run in results/engine_rerun/item_builds.json.
  - first_back_in_build.json (12-21, Salous's first back on the guide): re-run, kept aside in results/engine_rerun/first_back_in_build.json.
  - route_order.json (12-19, every shaper's route + order on the guide): re-run, kept aside in results/engine_rerun/route_order.json.
  - petrus_pages.json (12-19): not re-run. The guide doesn't read it (the live tabs' pages come from later tools).
  - What moved and why: results/ENGINE_RERUN.md, "Salous" and "Guide inputs the first re-run missed".
- first_clear_tree_sens.json: re-run at the current knobs (join 0.6) - see ENGINE_RERUN.md.

The text below is the original list (2026-12-23).


g review of Sim 2.0 step (g), 2026-12-23. The game's engine code (Dawngate.exe, host 1.0.903.854) settled the Haste formula:
- cooldown = cd x (1 - CDR) / (1 + coef x Haste / 100), never below 1% (no 40% cap);
- basic attacks add level attack speed and Haste into one sum;
- move speed + Haste / 68 m/s (the sim already had this).

That is the sim's default now (tools/knobs.py `ENGINE_HASTE`). Every result below was made on the OLD set (`OLD_HASTE`: flat_pct, a 40% cooldown cap, attack speed as a product). They are kept as they were, and they **must be re-run on the engine formula before /deliver**. To reproduce one byte for byte, run its tool with env `DG_HASTE=old`.

| What | Files |
|---|---|
| Petrus's 3 live tabs (Armor, Scaling, Burst) and freia_onhit: the Sim 2.0 picks | results/sim2_picks.json/.md (fixed route), results/sim2_picks_tree.json/.md (tree), results/sim2_picks_risky.json/.md (risky reading), results/petrus_*.json, results/ground_truth_rerun.md, results/alt_sells.json |
| Basko's live picks | results/basko_his_build.json, basko_last_slot.json, basko_third.json, basko_cooldown.json, basko_alt.json, item_builds.json |
| Salous's Sim's pick, first backs, routes (added 2026-12-24, missed in the first list) | results/item_builds.json, first_back_in_build.json, route_order.json; also results/petrus_pages.json (not read by the guide) |
| Freia's live picks | results/freia.json, freia_last_slot.json, freia_item_test.json, freia_defence.json |
| The first-clear tree table (its policies feed every curve "from the tree") | results/first_clear_tree.json, first_clear_tree_sens.json |
| The Haste study (step b) | results/haste_models.json/.md, compare_haste_armor.json/.md |
| The old worth table | results/vim_values.json |

Not on the old formula any more (re-run in the g review): results/vim_values_g.json, results/basic_builds/*, results/basic_builds.*, results/coach_worth.*, results/coach_threat.*.

Known effect already seen: Petrus's risky solo-Parasite policy after a Life + Might first back (step f) is no longer safe on the engine formula (his cooldowns are longer); the tests that pin it run on the old set (tools/tests/conftest.py `old_haste`).
