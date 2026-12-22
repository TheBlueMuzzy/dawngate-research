# Sim 2.0 step (e1): ganks and duels against real enemy kits (2026-12-22)

Branch `dev/sim2-c`. Code: `tools/enemy_kits.py`. Tests: `tools/tests/test_enemy_kits.py` (31; 246 pass in all, after the review fixes).
Table: `python tools/enemy_kits.py --table` (about 2 s). No build searches run, site untouched, goals.json untouched.

## What changed
- Before: the gank target and the duel enemy were one stat block, "Average shaper" (roster-average Health/Armor/MR, no kit).
  It ran to its tower but never hit back, never stunned, never dashed.
- Now a gank or a duel can name an enemy. It then uses its real kit:
  - damage by type (physical through Armor, magic through MR)
  - crowd control on our jungler: stun / knock-up / fear (no casts, no basics, no moving), root (no walking, dashing or leaping; he still casts his other abilities and basic-attacks), slow, silence (no abilities, basics still go)
  - its dash to get away
- Wired in: `sim.best_gank(setup, level, enemy=None)`, `sim.run_gank(..., enemy=None)`, `late_game.duel(setup, check, dt, enemy=None)`, `late_game.run_duel(..., enemy=None)`.
- **The old enemy is still the default.** `enemy=None` runs the old code untouched.

## Proof the old results did not move
- Dumped before any change and after: all 6 junglers' first clear, second loop to 15:00, `best_gank` at levels 3/4/6, and `duel` at the core and full phases (two damage multipliers).
- The two dumps are **byte-for-byte the same** (`cmp`: identical). Script: `.scratch/dawngate-e1/dump_old.py`.
- A test checks exact numbers saved from the code before e1 (commit 7fec8a3): `best_gank` for 3 junglers, `duel` for 2, the first clear for 2 (`test_default_enemy_gives_the_numbers_from_before_e1`).
- After the review fixes the reviewer's own dump (`.scratch/dawngate-e1-review/dump.py`: also raw `run_gank` at 2 speeds and raw `run_duel`) was re-run on the 7fec8a3 code and on the fixed code: **identical** (`cmp`).

## Review fixes (2026-12-22): what moved and why
An independent review found 9 things; all fixed, each its own commit ("Sim2 (e1 review): ..."). The tables below are the fixed numbers.
- **Our roots are roots** (Salous E, our Desecrator's E). Before, they froze a kit enemy like a stun: no casts, no shots. Now it can't run or dash, but it still casts and hits back.
  - Moved: every Desecrator row (Vex now kills him at 3 and 6; vs Amarynth 60% -> 50% dmg at 3; vs enemy Freia 25% -> 14% dmg at 3), Salous at 4-6 vs Vex / Desecrator / Zeri (Salous vs Zeri L6: 99% -> 91% dmg).
  - The hold table's Desecrator row moved too (see there).
- **An enemy root stops his dashes and leaps**, not just his walk (Basko Q/E/R, Petrus W, Salous lunge, Freia W, Viridian W/R wait for it to end). In Dawngate, as in most MOBAs, a root blocks dashes; nothing in the game files said otherwise.
  - Moved: one cell, Basko L6 vs Desecrator (31% -> 21% hp, 62% -> 74% dmg: he can't burn his gap-closers into the root, and uses them once it ends).
- **Physical kit hits get the Avatar / Power Lock 10% cuts; -10 Power debuffs reach kit abilities.** No guide setup has those effects, so nothing moved.
- **Hold only when the enemy has its dash** (and he has the held ability). No number moved; the hold label went off where nothing was held (Salous L3, Viridian L3-4).
- **Death penalty** (knob `gank_death_penalty`) and **outcome "died"** when he dies in the escape. The table text did not move; the 3 death rows now score about -2.3 instead of -0.3.
- **`gank_result`**: `start_health` (gank at 40%?), the same keys for every enemy, `hold` follows the knob. Nothing moved.
- **Kit duel**: raises on `dmg_mult` / `hp_mult` (they were ignored). The duel first look did not move.
- Did not move: the old enemy (dump identical), the sensitivity numbers, the duel first look, every Basko / Freia / Petrus / Viridian row except the one above.

## The enemy set and why
- Rule: one enemy per slot of the game's own bot plan (`dgsim.log` "Tuning.BotPlan"), picked from the enemies in his 3 matches (damage_mix.md), most frequent first.
- Slot -> shaper (archetype from `B:\Dawngate\data\content.json`):

| Bot-plan slot | Pick | Why | Others he met in that slot |
|---|---|---|---|
| carry / ranged | **Vex** | enemy in 3 of 3 matches | Mikella 2, Nissa 1 |
| mage or magical assassin | **Amarynth** | the only mage he met (match 3) | none |
| tank or melee support | **Desecrator** | enemy in 2 matches | Renzo 1 |
| ranged support | **Zeri** | the only ranged support he met (match 1) | none |
| bruiser or physical assassin | **Freia** | enemy in 3 of 3 matches | Cerulean 1 |

- Only **2 of the 5 have a dash**: Amarynth (Waverider) and Freia (Blinding Speed). Vex, Desecrator and Zeri can only slow, stun or shield.

## Each enemy's kit as simmed
Sources: `data/shapers_*.json` + the game scripts (`.scratch/dg_scripts/data.json`); script metres x 34 = units.

**Vex** (ranged carry, physical; 520 Health +77, 370 speed, 550 range, 58 attack, 1.4 s)
- Q Skewer: 60-200 + 50% Power physical, range 950, 12-8 s. If he is slowed / rooted / stunned when hit: -15% Armor for 5 s.
- E Jagged Volley: 50-190 + 30% Power physical, range 900. Lands 0.75 s later (wind-up + drop). Leaves a 269-radius zone for 4 s: 30-50% slow while he stands in it.
- W Grievous Wounds: every 3rd basic adds 3-5% of HIS max Health as magic (off while W cools down). Cast: all basics do it for 8 s. 20-16 s.
- R Splintering Spines: +30/45/60 basic damage for 8 s. (The splash and +20% range do nothing in a 1v1.)
- No dash.

**Amarynth** (burst mage, magic; 450 Health +67, 380 speed, 550 range). The scripts call Tidal Prison "W" and Waverider "E"; the shaper file swaps them. I follow the shaper file.
- Q Feeding Frenzy: 50-230 + 70% Power, range 625, 10-6 s. While he is in the Prison: a bite every 0.5 s (12.5-42.5 + 15% Power) for what is left of it.
- E Tidal Prison: 35-55% slow for 2.5 s, then a 65-265 + 75% Power burst. Range 950, 13-9 s.
- W Waverider: **dash 510** (15 m at 35 m/s). Used to escape; in a duel it is used for its damage (65-245 + 60% Power). 18-10 s.
- R Riptide: 200/325/450 + 80% Power and a **0.75 s knock-up**. Range 1000, 130-110 s.
- Passive Momentum: an ability's damage takes 1 s off her other cooldowns.

**Desecrator** (tank, magic abilities; the same numbers our Desecrator uses, `tools/desecrator.py`)
- Q: **0.75 s knock-up** from 985; the big number (90-290 + 80% Power) inside 374, else 55-215 + 40%.
- E: lands 1 s after the cast: 75-235 + 70% Power, **1 s root**, then a 30% slow zone for 3 s.
- W: 15-35% slow for 2 s within 450.
- Passive: a basic adds 12 + 3 x level + 50% Power magic and a **0.75 s silence**, once per 5 s.
- R: a cloud on him: 3/5/7% of his max Health a second for 8 s (lands 1.05 s after the cast); the next cloud as one ends, up to 3 in 14 s.
- No dash.

**Zeri** (ranged support, magic; 440 Health +65, 380 speed, 550 range)
- Q Spatter: 65-245 + 55% Power, range 1000. MR -15..35 (+12.5% Power) for 3 s. A 25-45% slow fading to 0 over 3 s. 11-7 s.
- E Desaturate: 55-235 + 60% Power, range 600, **silence 1 s** (+0.0025 s per point of Power, the script's durationCoefficient; the shaper file says +0.2% Power). 10 s.
- W Muse: +8-24 Power (passive). The ally buff is not used (no ally in a 1v1).
- R Prismatic Vortex: on herself, **+300/400/500 bonus Health for 5 s** (+115% Power).
- No dash.

**Freia** (assassin/bruiser, physical, melee; numbers from our Freia, `tools/freia.py`)
- W: **dash 600** onto an ally minion toward her tower (escape), then the recast (50 Rage) for +60% speed 3 s.
- E (melee 170): 40-120 + 25% Power, 40% slow 3 s; recast at once for a **1 s stun** (50 Rage).
- Q (melee 170): bleed 65-260 over 3 s; recast (50 Rage) for 50-210 + 60% Power more.
- R: **1.5 s fear** on him within 340 (counted as a stun).
- Rage: starts at 50, +10 per ability hit, +5 per basic.

**All enemies:** level = gank level (knob `enemy_level_offset` 0), no items in a gank (as the old target), Power 0 (Zeri: her W).
Ability order (knob `enemy_kit_orders`; no bot skill orders in the game files): main damage ability at 1, the CC at 2, the third at 3, max the damage ability, R at 6.

## Behaviour rules (knobs in `tools/knobs.py`)
When ganked, every slice, in this order (after the 0.5 s reaction):
1. Stunned, or busy casting / swinging -> nothing.
2. **Escape**: dash ready and our jungler within **250** units (`enemy_dash_gap_units`) or its Health at **40%** or less (`enemy_dash_below_hp`) -> dash toward its tower.
3. **Shield**: a self-shield (Zeri R) ready and Health at **50%** or less (`enemy_shield_below_hp`).
4. **CC**: a CC ability ready and our jungler in its range -> cast it on him.
5. **Damage**: a damage ability ready and in range -> cast it.
6. **Fight back**: our jungler within **200** units (caught; `enemy_fight_back_gap_units`) -> basic attack. It stops running for each swing.
7. Otherwise it runs to its tower, as the old target did.
- Each cast or swing stops it running 0.25 s (`enemy_cast_time_s`, `enemy_attack_windup_s`).
- A dash ignores slows and moves it at the dash's speed.
- Skillshots land (`enemy_skillshots_land` True). Ground zones are aimed at him.
- Duel: no running, no escape; every ability on cooldown, a basic on every swing.
- The lane partner is unchanged (roster-average basic + magic, as before).
- The Parasite is not touched: a gank never involves it.

## The gank table (hold off; hp = our jungler's Health at the end, after the escape; dmg = share of the enemy's Health he took off)
"got away" = the enemy reached its tower. ttk = time to kill. Full rows incl. hold: `--table --json <file>`.

**Basko**

| Enemy | L3 | L4 | L6 |
|---|---|---|---|
| Vex | got away, 8% hp, 68% dmg | got away, 8% hp, 68% dmg | got away, 6% hp, 85% dmg |
| Amarynth | got away, 54% hp, 22% dmg | got away, 47% hp, 24% dmg | got away, 27% hp, 5% dmg |
| Desecrator | got away, 48% hp, 3% dmg | got away, 49% hp, 2% dmg | got away, 21% hp, 74% dmg |
| Zeri | got away, 27% hp, 64% dmg | got away, 27% hp, 66% dmg | got away, 22% hp, 95% dmg |
| Freia | got away, 76% hp, 9% dmg | got away, 78% hp, 12% dmg | got away, 68% hp, 2% dmg |
| Average shaper | got away, 62% hp, 53% dmg | got away, 64% hp, 55% dmg | got away, 65% hp, 68% dmg |

**Desecrator**

| Enemy | L3 | L4 | L6 |
|---|---|---|---|
| Vex | **Desecrator DIES**, 63% dmg | got away, 1% hp, 62% dmg | **Desecrator DIES**, 70% dmg |
| Amarynth | got away, 21% hp, 50% dmg | got away, 21% hp, 50% dmg | got away, 23% hp, 30% dmg |
| Desecrator | got away, 26% hp, 25% dmg | got away, 27% hp, 27% dmg | got away, 39% hp, 28% dmg |
| Zeri | got away, 15% hp, 63% dmg | got away, 11% hp, 75% dmg | got away, 16% hp, 83% dmg |
| Freia | got away, 58% hp, 14% dmg | got away, 54% hp, 16% dmg | got away, 59% hp, 27% dmg |
| Average shaper | got away, 51% hp, 45% dmg | got away, 54% hp, 53% dmg | got away, 59% hp, 53% dmg |

**Freia**

| Enemy | L3 | L4 | L6 |
|---|---|---|---|
| Vex | got away, 2% hp, 81% dmg | got away, 6% hp, 82% dmg | **KILL 4.9 s**, 22% hp |
| Amarynth | got away, 51% hp, 19% dmg | got away, 48% hp, 20% dmg | got away, 29% hp, 9% dmg |
| Desecrator | got away, 28% hp, 20% dmg | got away, 29% hp, 26% dmg | got away, 37% hp, 20% dmg |
| Zeri | **KILL 5.7 s**, 8% hp | **KILL 5.7 s**, 9% hp | **KILL 5.6 s**, 20% hp |
| Freia | got away, 79% hp, 13% dmg | got away, 81% hp, 13% dmg | got away, 84% hp, 7% dmg |
| Average shaper | got away, 50% hp, 70% dmg | got away, 54% hp, 68% dmg | got away, 59% hp, 87% dmg |

**Petrus**

| Enemy | L3 | L4 | L6 |
|---|---|---|---|
| Vex | got away, 25% hp, 35% dmg | got away, 23% hp, 37% dmg | got away, 25% hp, 53% dmg |
| Amarynth | got away, 46% hp, 31% dmg | got away, 45% hp, 33% dmg | got away, 26% hp, 32% dmg |
| Desecrator | got away, 26% hp, 26% dmg | got away, 23% hp, 28% dmg | got away, 31% hp, 21% dmg |
| Zeri | got away, 10% hp, 61% dmg | got away, 11% hp, 61% dmg | got away, 11% hp, 78% dmg |
| Freia | got away, 69% hp, 26% dmg | got away, 71% hp, 28% dmg | got away, 70% hp, 27% dmg |
| Average shaper | got away, 53% hp, 45% dmg | got away, 56% hp, 46% dmg | got away, 61% hp, 61% dmg |

**Salous**

| Enemy | L3 | L4 | L6 |
|---|---|---|---|
| Vex | got away, 21% hp, 63% dmg | got away, 8% hp, 69% dmg | **Salous DIES**, 73% dmg |
| Amarynth | got away, 53% hp, 15% dmg | got away, 51% hp, 13% dmg | got away, 23% hp, 25% dmg |
| Desecrator | got away, 29% hp, 20% dmg | got away, 30% hp, 18% dmg | got away, 7% hp, 64% dmg |
| Zeri | got away, 29% hp, 57% dmg | got away, 14% hp, 67% dmg | got away, 9% hp, 91% dmg |
| Freia | got away, 71% hp, 12% dmg | got away, 73% hp, 10% dmg | got away, 77% hp, 8% dmg |
| Average shaper | got away, 60% hp, 39% dmg | got away, 54% hp, 48% dmg | got away, 54% hp, 69% dmg |

**Viridian**

| Enemy | L3 | L4 | L6 |
|---|---|---|---|
| Vex | got away, 23% hp, 63% dmg | got away, 21% hp, 62% dmg | got away, 20% hp, 86% dmg |
| Amarynth | got away, 53% hp, 8% dmg | got away, 49% hp, 7% dmg | got away, 14% hp, 56% dmg |
| Desecrator | got away, 31% hp, 20% dmg | got away, 31% hp, 18% dmg | got away, 26% hp, 36% dmg |
| Zeri | got away, 25% hp, 54% dmg | got away, 24% hp, 48% dmg | got away, 30% hp, 99.9% dmg* |
| Freia | got away, 72% hp, 7% dmg | got away, 74% hp, 6% dmg | got away, 77% hp, 5% dmg |
| Average shaper | got away, 61% hp, 21% dmg | got away, 63% hp, 19% dmg | got away, 62% hp, 52% dmg |

\* 99.9% of her base Health; her R (+400 bonus Health, cast at 2.3 s) kept her alive to the tower.

### What the table says
- **Solo ganks almost never kill** (same as the old model: 0 kills for all six vs the average shaper). Kills only where the enemy has no escape and stands to fight: Freia vs Zeri (3/4/6), Freia vs Vex (6).
- **Real enemies hurt more than the old stat block.** He ends lower vs nearly every enemy; the exception is enemy Freia (she runs, hits little).
  - Vex and Zeri are the worst: they stop to shoot back once caught, the chase runs ~1.5 s longer, and the lane partner keeps hitting. Basko ends at 6-8% vs Vex.
  - Desecrator and Amarynth are "can't reach her" enemies: their knock-up / root / slow keep most junglers off them (Basko 2-3% damage vs Desecrator at 3-4).
- **Freia (our jungler) gets the only kills** and the most damage vs Vex and Zeri. Vs Amarynth, Desecrator (our jungler) does the most at 3-4 (50%): his Q reaches 985. At 6, Viridian does the most (56%).
- **Vex kills two junglers**: Desecrator at 3 and 6, Salous at 6. All three die in the escape, after Vex got away (85-87% of his Health gone in the chase). Desecrator at 4 lives on 1%.
- **Enemy Freia is the easiest to survive and the hardest to hurt**: she fears or dashes away; nobody takes more than 28% off her.
- **Biggest lever (sensitivity, Basko/Petrus/Freia at L3 vs Vex/Zeri/Desecrator):**
  - If the enemy never stops to fight back (`enemy_fight_back_gap_units` -1): our Health at the end goes from 2-27% up to 35-47%; Freia no longer kills Zeri.
  - If skillshots miss (`enemy_skillshots_land` False): vs Desecrator, Basko's damage goes 3% -> 65%.
  - Without the lane partner (`gank_enemies_near` 1): he ends at 70-96%. The partner is still most of the damage he takes.

## Hold an ability to bait their dash (Muzzy's idea)
- Knob `gank_hold_bait` (off). He keeps his catch ability (`gank_hold_slots`) until the enemy has used its dash, or 3 s have passed (`gank_hold_max_s`), then plays as normal.
- Picks (the ability that stops or ties the target): **Basko W** (chains; a dash breaks them), **Desecrator Q** (knock-up), **Freia E** (slow + stun), **Petrus W** (leap stun), **Salous E** (root), **Viridian R** (impale; nothing to hold at 3-4).
- Only Amarynth and Freia have a dash. Against the other 3 the hold is skipped (tested: identical gank).

Result (6 junglers x 2 dashers x levels 3/4/6 = 36 ganks): **holding never turns a gank into a kill.** "Score" = the sim's gank value (damage share + kill bonus - Health lost).

| Jungler | vs Amarynth | vs Freia |
|---|---|---|
| Basko (W) | L3/L4: worse (dmg 22-24% -> 12-13%). L6: **better** (5% -> 29% dmg, 27% -> 35% hp) | worse every level: she never dashes, he never reaches her (dmg -> 0%) |
| Desecrator (Q) | **better at every level** (dmg 50% -> 65% / 77% at L3 / L4, Health 21% -> 7-8%; L6: 30% -> 48%, Health the same 23%) | L3/L4 slightly worse (same dmg 14-16%, a little less Health); L6 slightly better (Health 59% -> 66%) |
| Petrus (W) | L3 small gain (31% -> 37% dmg); L4 slightly worse (more dmg, less Health); **L6 much worse** (32% -> 0%) | worse every level (L6: 27% -> 0%) |
| Freia (E) | no change | no change |
| Salous (E) | no change (L3: no E yet, nothing held) | no change (L3: nothing held) |
| Viridian (R) | no change (L3/L4: no R yet, nothing held) | no change (L3/L4: nothing held) |

- Why no change for Freia, Salous, Viridian: their gap-closer puts them on top of the enemy before it reacts, so the enemy dashes at once (0.55 s; the table prints 0.5) and the hold ends before it costs anything.
- Why it hurts Petrus and Basko vs Freia: the held ability IS their way in (Petrus's W leap, Basko's W reach). Holding it means walking in; the enemy never feels pressured enough to dash, the 3 s run out, she is gone.
- Where it helps: when the jungler has another way in and the bait works (Desecrator vs Amarynth: she dashes at 2.0 s, then the knock-up lands).
- **Verdict:** keep it off by default. Worth it for Desecrator vs Amarynth-type mages (better at every level now, most at 4: score -0.29 -> -0.15) and Basko at 6 vs Amarynth.
- The hold now only happens when the enemy has learned its dash (Amarynth from 3, Freia from 2) and he has learned the held ability.

## Duel against a kit (`late_game.duel(..., enemy="Vex")`)
- Same duel, but the enemy is the named shaper at the check's level, with the old enemy's item stats for the same vim (`late_game.enemy_items`), and no damage calibration (the kit's own damage).
- First look (Basko, Petrus, Freia, Desecrator; guide setups with starting items only; core phase L9; unchanged by the review fixes): all four win vs every enemy; margins 0.22-0.69 (old average enemy: 0.42-0.73). Enemy Desecrator's R (% max Health clouds) is the hardest: Basko loses to it at the full phase (L16).
- Not used by any judge yet (search2 still calls the old duel).
- **Never rank a kit-duel margin next to an old-duel margin.** They are on different scales:
  - kit duel: stops when either one dies; a loss = minus the enemy's Health left
  - old duel: fights on below 0; a loss = how far short he was
- The old duel's calibration (`dmg_mult`, `hp_mult`) does not apply to a kit: anything but 1 now raises an error (it used to be ignored without a word).

## For step (e2): the function to call
```
enemy_kits.gank_result(setup, enemy_name, level, hold=None, approach=None, start_health=None) -> dict
```
- `enemy_name`: "Vex", "Amarynth", "Desecrator", "Zeri", "Freia", or None (the old average shaper at the roster's average speed).
- Keys (the same for every enemy and for None; None gives empty lists / 0 for what the old target never does): `killed`, `ttk` (s or None), `hp_end` (share of his max), `pct` (damage share), `outcome` ("kill" / "safe" / "time" / "died"), `died`, `enemy_escaped`, `dash_used_at`, `net` (gank value), `chase_s`, `escape_s`, `lost_pct`, `policy` (R opener / finisher at 6+), `cc_on_jungler`, `enemy_casts`, `enemy_dealt`, `hold`, `hold_slot`, `hold_released_at`.
- `outcome` is "died" whenever he dies, also in the escape after the enemy got away (`enemy_escaped` still says it got away) or after a kill (`killed` stays True).
- `net` has a death penalty: a death takes off all a gank can earn (1.0 damage + `gank_kill_bonus`) and then knob `gank_death_penalty` (0.5) more. So a death always scores below any gank he survives (about -2.3 vs at worst about -1 for a survival).
- `hold`: None = knob `gank_hold_bait` (as `sim.best_gank`); True / False forces it.
- `start_health`: None = full Health; a share of his max (0.4 = he starts at 40%), capped at 1; 0 or less is an error. The setup passed in is never changed.
- `approach`: pass `sim.gank_approach(setup, level)` to reuse the walk (it depends only on the route).

## Simplifications
- The gank is still 1v1 + the roster-average lane partner; no ally laner helps us (old model too).
- After the chase, the escape is the old one: the target at its tower does nothing more; its zones and slows don't follow him into the escape.
- One cast time (0.25 s) for every enemy ability; scripts say 0.15-0.4 s.
- Amarynth's Spirit is not counted (a gank costs ~200 of her 480+).
- Not modelled: Desecrator W's attack-speed slow on our jungler; Zeri R's Power drain on him; Vex R's splash; Freia's Mounting Fury; enemy Freia R's Wrath bonus damage on her basics (her R only fears here).
- Slows on him stack by multiplying (40% and 50% = 70% slower, not 90%).
- A root on him in a duel (melee, no gap) only holds his dashes and leaps (they would do their damage without moving).
- A silence holds Q/W/E/R timers; Freia's (our jungler's) recast windows are not held by it.
- No tenacity / CC reduction.
- Enemy CC on our jungler during his own channels (Petrus spin, Basko W ticks): they keep ticking.

## UNSURE (guessed; what would settle it)
- **Behaviour knobs** (`enemy_dash_gap_units` 250, `enemy_dash_below_hp` 0.4, `enemy_fight_back_gap_units` 200, `enemy_shield_below_hp` 0.5): guesses. Settle: the bot AI scripts (`AIDefinition`, bot behaviour Lua) or watching bots get ganked in his matches. The fight-back one moves Health at the end the most (see sensitivity).
- **Enemy ability orders** (`enemy_kit_orders`): no bot skill orders found in the asset dump. Settle: his match logs (level-up events per bot) in `B:\Dawngate\logs`.
- **Freia's escape dash needs an ally minion toward her tower**: assumed always there. Settle: lane wave positions in a gank.
- **Skillshots always land; zones aimed at him.** Settle: can't from files; `enemy_skillshots_land` False gives the other end.
- **Amarynth Tidal Prison**: its ability script is missing (only the slow modifier exists); range 950 and cooldown 13-9 are the shaper file's. Travel time not modelled (it lands at the cast).
- **Amarynth slot names**: scripts and shaper file disagree (W/E swapped); numbers match by name, so it does not change the sim.
- **Desecrator R cooldown start**: counted from the first cast here (the script pays it after the third cast; kits.md UNSURE).
- **Vex E landing time** 0.75 s = wind-up 0.15 + drop delay 0.35 + drop 0.25 (script), read as one sequence.
- **Enemy level = gank level.** Laners are often a level ahead early; knob `enemy_level_offset`.
- **Read loosely from the scripts (review, section C):**
  - Desecrator E: 1 s root + 3 s slow zone = 4 s; the script's duration is 3. Unclear whether the 3 s includes the root (our Desecrator reads it the same way).
  - Vex Q's Armor shred lands before Q's own damage; in the script it is an on-hit modifier, so probably after (Q gets about 15% of the shred's worth extra). Small.
  - Vex W passive "off while W cools down": not backed by the script read; casting W clears the stacks, and the 3-basic counter is not reset on a cast. Small.
  - Zeri Q slow "fades to 0 over 3 s": the script's AttributeInterpolate arguments (value, 0.01, 0.5, 5) were not decoded.
  - Desecrator R "lands 1.05 s after the cast": not traced; the script has timeToHit 0.35 and Mortar_Marker 0.98.
  - Settle: read the ability scripts for these in `.scratch/dg_scripts/data.json` line by line.
