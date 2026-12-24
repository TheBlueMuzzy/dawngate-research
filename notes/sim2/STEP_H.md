# Sim 2.0 step (h): matchup builds, "what should this jungler buy against THIS enemy team?" (2026-12-24)

Branch `dev/matchup-builds`. Built by the h-builder helper while Muzzy was away; the main chat's calls are marked **(lead)**, mine **(mine)**.
- Code: d0c45ab (archetypes, reacting enemy, kit-duel judge + calibration, driver, lookup, 17 tests) and the commits after it (`Sim2 (h): ...`).
- Results: results/matchup_builds.json (the table, keyed [shaper][archetype][weights]) and results/matchup_builds.md (readable). Per cell: results/matchup_builds/cells/. Full run records: results/matchup_builds/full/ (not for reading).

## In one look
(filled in as the cells finish; see "Results" below)

## 1. Method
### The enemy team archetypes (lead's call 1)
- The step (e1b) sampler's 40 comps (`enemy_pools.sample_comps("both", 40, seed 1)`: 20 bot teams, 20 human 2014 teams).
- Each enemy shaper is marked by plain rules (data/matchup.json `dealer_rules`), from its kit profile measured against our six (results/coach_threat.json) where it has one, else data/enemy_pools.json:
  - **physical dealer**: in the threat table's physical group (70%+ physical); no profile: 70%+ physical in enemy_pools.json.
  - **magic dealer**: 60%+ magic measured; no profile: 40% physical or less.
  - **burst / cc**: in the burst / cc_heavy group.
  - **tank**: slot tank or bruiser (Desecrator, Raina, Renzo, Cerulean).
- The rules (one line each, data/matchup.json):

| Archetype | rule | comps | why |
|---|---|---|---|
| physical_heavy | 4+ of 5 physical | 15 | the lead's rule; only bot teams reach it |
| magic_heavy | 3+ of 5 magic | 8 | **widened from 4+**: no team either pool can field has 4 magic dealers |
| burst_heavy | 3+ of 5 burst | 8 | a majority |
| cc_heavy | 3+ of 5 heavy CC | 7 | a majority |
| tanky | 2+ tanks / bruisers | 8 | a human team always has exactly 1 tank; only bot teams reach 2 |
| balanced | none of the above | 12 | the rest |

- A comp can fit several (most bot teams are physical-heavy AND tanky or cc-heavy). An archetype = every comp that fits its rule. For one real team, the coach looks up its **primary** archetype: the first it fits in the order tanky > magic > cc > burst > physical > balanced (the ones that move items most come first).
- **(mine)** The 60% magic line, not the group's 70%: only Amarynth, Faris and Fenmore reach 70%, and a team has at most one of them. At 60% the magic dealers are the same set as the pool file's (Amarynth, Desecrator, Dibs, Faris, Fenmore, Mina, Viyana, Zeri).
- **(mine)** The enemy junglers Voluc, Salous and Kahgen have no kit profile: they count by the pool file's physical share only (never burst / cc).

### The fights against an archetype
- **The duel is fought against the archetype's real kits** (PLAN Ideas "the build search's duel enemy = the real enemy team"). The kits weighted by how often each appears in its comps (all 5 slots). The 8 most frequent are kept (**(mine)**: each kit duel is a full fight in every one of the search's sims). What they cover: physical 91%, cc 100%, tanky 100%, burst 78%, magic 70%, balanced 58% (the rest: the unmodelled junglers, and the 9th+ kits).
- **The kits are calibrated to an even duel (mine)**. At equal Vim our jungler crushes every kit: a plain-stat Basko at his 4th buy (17:53) ends the duel with 66-91% Health left (8 kits tried). Step (g)'s average enemy is calibrated so a plain-stat shaper ends even (its damage x dmg_mult). So each kit's hits are multiplied the same way (new: `kit_dmg_mult` in the kit duel, enemy_kits.Fight.dmg_mult), found per kit and per moment (every 1.5 min, 5:00-35:00) by bisection so the plain-stat shaper's mean margin crosses 0. Basko: x1.5-3.4 at 5:00, x2.1-7 at 20:00, x2.7-11 at 35:00 (Dibs the most: a support hits softly).
  - Tried first and dropped: giving the kit extra Vim. It needed +12,000 to +60,000 Vim by 20:00, and that much average-item Vim is mostly Health and Armor: a bag of resists that would make pierce look better for the wrong reason.
  - The kit duel's margin isn't smooth (he wins with a little Health left, or dies with the kit at 20%: it jumps past 0), so "even" is where it crosses 0 (tested).
- **The enemy's resist items react (lead's call 2)**, data/matchup.json `reaction`:
  - x1 until 9:00, then a straight line to its peak at 25:00, flat after.
  - Peaks by role (Muzzy's notes): tank / bruiser x1.6, jungler (Freia) x1.4, carry x1.3 (an ADC's Armor comes with Power), mage / ranged support x1.2. **Against the tanky archetype every enemy reaches x2** (the lead's "x2 by 25:00 for tanky").
  - What reacts: item Armor when our jungler's damage is physical, item MR when it's magic: full at 70% of his damage, none at 30%, a line between. So Basko, Petrus, Salous, Freia, Viridian get Armor reactions; Desecrator (75% magic) gets MR reactions only.
  - The knobs: `enemy_item_armor_mult` and its MR twin `enemy_item_mr_mult` (it already existed from the engine re-run), set per kit at each moment inside the duel and put back after.
  - **The calibration runs with the reaction on**, so the extra Armor is paid for: a reacting enemy hits softer and takes longer to kill, it isn't stronger overall. That's what makes a pierce item worth more against it, not a stronger enemy.
- **The gank** meets the archetype's damage mix (the roster-average lane, as in step g); **reach** is unchanged.
- **The grid**: the archetype's own damage mix x enemy behind / even / ahead (0.85 / 1 / 1.15) x our buys late / on time / early x 3 sim steps = 27 states (step g's grid had 3 mixes = 81; here the archetype IS the mix).

### The search per cell (lead's call 3)
- Per (shaper, archetype, weighting), step (g)'s method, all of it:
  1. Worth on his tree curve against that archetype (vim_values with the matchup knob; results/matchup_builds/worth/).
  2. The two-stage search (stage 1 ranks every legal build by worth, stage 2 plays the fights), with his basic build put on the grid too.
  3. The climb: every one-slot swap tried at its buy time against that archetype; a swap that wins the whole grid by more than the tie is taken; repeat.
  4. The seed check: his basic build + every known build (results/basic_builds/seeds.json: the game's suggested build made legal, step g's builds, the live guide builds) play the same grid; one that beats the climbed build by more than the tie gets its own climb.
  5. **The verdict**: the final build vs his basic build on the same grid. Gain > 0.04 (step g's tie) = **CHANGE**; else **TIE**, and the cell's answer is his basic build.
- **(mine)** Seeds: the lead said "his basic build plus the suggested build"; I used every known build (the suggested build is in it). Costs ~1 min a cell.
- **Two weightings (lead's call 4)**: default (duel 1, gank 1, reach 0.25) and duel-heavy (duel 1.5). Both weightings share one fight cache per (shaper, archetype) (results/_cache/h_<shaper>_<archetype>.jsonl), so the second costs only the fights for builds the first never judged.
- **Pierce items (lead's call 6)**: every Armor / MR cutter: a 'shred' type tag (Rage, Judgement, Destruction, Balance, Betrayal, Oppression, Valor) or Penetration in its stats (Judgement, Decay, Assimilation). Each one in the answer build and in his basic build is moved to every slot, the rest kept in order, and played on the grid. Also against step (g)'s average enemy (no reaction, results/matchup_builds/baseline/). Earlier / later = its best slot vs each.

## 2. Proof the default is unchanged (lead's call 2)
- The matchup knob is never set by default (not even as `None` in knobs.py: an unset knob keeps every cache key the same); `kit_dmg_mult` is only read when it's in the check.
- Worktrees at e4a98b0 (before step h) and d0c45ab (step h's code): `.scratch/dawngate-h/proof_default.py` judges each of the six basic builds and search picks at the centre and on 27 grid states, runs every kit duel (16 kits x 6 shapers) and 3 kit ganks per shaper, and the average enemy's items at 4 Vim levels. Output **98,238 bytes, sha256 4e5333...c912 in both**.
- Tests (tools/tests/test_step_h.py): `test_no_matchup_knob_reproduces_the_stored_basic_build` (Basko's basic build re-judged = the stored per-buy numbers, exactly); `test_kit_damage_multiplier_unset_or_one_is_byte_identical`; `test_enemy_items_default_is_unchanged`.

## 3. Results
(per shaper; filled in as the cells finish)

Interim (18:30, 7 of 72 cells; gain = best found - basic build on that team's grid, tie 0.04):
- Basko vs physical-heavy: default **CHANGE +0.052** (slot 5 Ruin -> Equilibrium); duel-heavy **CHANGE +0.100** (Equilibrium 3rd, then Ambition, Passion, Creation). Basko vs cc-heavy default CHANGE +0.046.
- Petrus vs physical-heavy: default **CHANGE +0.156** (Destruction, Strife, Ambition, Glory, Equilibrium, Rage: 6 slots); duel-heavy +0.221. Vs cc-heavy: +0.126 / +0.198.
- Warning on reading these: part of every gain may be the kit duel itself (real kits instead of step g's average enemy), not the team. The cross table (every archetype's build on every archetype's grid, `--cross`) splits the two; until it's run, compare a cell with the same shaper's **balanced** cell.
- Run times: ~38 min for a first weighting (Basko), ~18 min for the second (shared fight cache); Petrus ~1 h a pair (weave modes).

## 4. Pierce items: earlier or later
(filled in as the cells finish)

## 5. What the sim can't see
- **Team fights**: every fight is a 1v1 duel or a gank on one lane. Against a burst team, the threat is 2-3 of them at once; here it's one kit at a time.
- **The enemy jungler's duel**: Voluc, Salous and Kahgen (human 2014 junglers) have no kit; the bot jungler Freia does and is in every bot team's duel set.
- **What the enemy actually builds**: the reaction is a rule (role peak x phase x our damage type), not a model of each enemy's items. Its only item stats are the average legendary's, with Armor / MR scaled.
- **The gank** doesn't meet the archetype's kits (the roster-average lane with the archetype's damage mix). The kit gank exists (step e1b), but the build search's gank is step g's.
- **Calibrated kits hit 1.5-11x harder than their real kit** so a plain-stat shaper ends even (as step g's average enemy is scaled). Which item is best in an even fight is the question; what a kit really does in a 1v1 is "loses to a jungler".
- **Summoner spells, wards, objectives, being ahead or behind** beyond the grid's 0.85 / 1.15.

## 6. For the Live Coach
(filled in at the end)

## 7. Tests
- tools/tests/test_step_h.py: 17 tests (archetype rules on hand-made and real teams; the reaction by type, role and phase; the default byte-identical; the kit damage multiplier; the matchup duel = the weighted kit duel; reacting Armor makes Rage worth more; the ref cache key sees the new knobs; the calibration crossing; positions; the lookup by archetype, weights and a real team), + 1 that checks results/matchup_builds.json's keys once it's written.
- Full suite at d0c45ab: **465 passed, 1 skipped** (the file check, before the table existed), 20 min (with 3 searches running).

## 8. How to run
- `python tools/matchup_builds.py --archetypes` (the archetypes and their kits)
- `python tools/matchup_builds.py --calib basko` (the even-duel calibration; seconds)
- `PYTHONHASHSEED=0 python tools/matchup_builds.py basko:magic_heavy basko:tanky` (cells, both weightings, resumable: a finished cell is skipped, a half-done one picks up from the fight cache). At most 4 at once.
- `python tools/matchup_builds.py --baseline basko` (pierce slots vs the average enemy)
- `python tools/matchup_builds.py --report` (results/matchup_builds.json + .md)
- Coach: `import coach_lookup as cl`; `cl.matchup("petrus", "tanky")`, `cl.matchup("basko", ["Nissa", "Desecrator", "Faris", "Dibs", "Voluc"], weights="duel_heavy")`, `cl.classify_comp([...])`.
