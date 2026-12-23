# Sim 2.0 step (e2b): the first clear as a decision tree (2026-12-23)

Branch `dev/sim2-c`. WORK IN PROGRESS: the model and tests are in; the tables come next.

## So far
- `tools/first_clear_tree.py`: beam search over keep clearing / skip ahead / pigs / gank / Parasite / back, every path finished by the default (his route, pigs, gank at the lane, back, second loop to 8:00).
- The root's path = `second_loop.run(setup, None, end_s=480, targets=parasite.build_list(sh))` exactly (tested).
- Enemy map behaviour: `data/enemy_behaviour.json` "map" (invade, counter-jungle, laner dips, collapses), every value with a why.
- Tests: tools/tests/test_first_clear_tree.py (16).
- Old paths: dumps made on a4a1478 before any change (.scratch/dawngate-e2b/old_*.json); compared at the end.
