# Sim 2.0 step (d): the Parasite in the sim (2026-12-22)

Branch `dev/sim2-c`. Numbers: `data/parasite.json` (each with its source: `notes/sim2/map_vim.md` section 3 + the game's own scripts).
No build searches, no new playstyle builds, site and guide untouched.
Re-run the judge: `python tools/parasite.py` (add `--no-refresh` for the other fire reading).

## What was built
- **The Parasite as an enemy** (`tools/parasite.py`, class `Parasite`), stage 1 (5:00-15:00) in full:
  - Level from the MATCH TIME: 1 at 5:00, 2 at 5:30, +1 every 30 s, 20 at 14:30.
    It does not level up during a fight (game data: `levelIncreaseInCombat false`).
  - Health / Armor / Magic Resist / Power per level (4000 at 5:00 ... 8275 at 14:30).
  - Basic attack every 1.6 s on the jungler: 50 + its Power, physical (goes through Armor).
  - Fire stacks ("Lesser Spirit Fire"): each swing puts a stack on him (3 s, max 30).
    A swing on someone already burning adds magic damage = stacks x 10 (goes through Magic Resist).
    So the 1st swing adds nothing, the 2nd +20, the 3rd +30 ... the 17th +170.
  - **Mortal Strike** (50% less healing) while he burns: potions, regen, Lifedrain, Rage heal all halved.
  - Kill: 150 + 5 per level vim to every teammate (jungler's share = that; team total = 5x), 300 + 15 per level XP.
  - Stage 2 and 3 numbers are in the data file only (their breath / orb attacks are not modelled). (Step d2: now modelled, see "Stages 2 and 3".)
- **Small shared-engine hooks** (`tools/sim.py`), nothing else changes:
  - an enemy may have its own swing (`swing_at`), used only by the Parasite;
  - healing checks a heal cut (Mortal Strike);
  - Hunter's creature bonuses go through `hunter_on(enemy)` (the Parasite can switch them off).
- **Ultimates on the Parasite**: knobs `freia_r_camp_types` and `desecrator_r_camp_types` now = `["parasite"]`.
  No jungle camp has that type, so every clear is unchanged. Basko, Petrus, Salous and Viridian keep R for shapers only (their code).
  Ultimates only from level 6 (tested).
- **Hook for step (e)**: `parasite_take(setup, minute, start_health, items, level, ...)` or `parasite_take(engine=..., from_place=...)`.
  Returns win/die, fight seconds, Health left, vim, team vim, XP, fire peak, damage split, take seconds, vim per minute, "safe".
  Also `AGGRO_RANGE_M = 27` (2014 data) and `AGGRO_ON_SIGHT = False`: on the fan server Muzzy plays on it fights only its attackers
  (`objective_aggro_on_sight` defaults to 0, experiment.cpp:1045; his host's parasite files agree). So step (e) should NOT make ganks through the centre pull it.
- **`tools/second_loop.py`**: optional build list (shops each item in order), returns the engine, his place and unspent vim; log rows carry vim.
  Old calls give the same numbers (checked).
- **Tests**: `tools/tests/test_parasite.py`, 31 tests. **189 pass in all** (158 before).
  First clears and the second loop to 10:00 for all six shapers are identical before and after (clear time, Health, vim, level, items: compared to the digit).

## What the game scripts settled (new)
- **Fire stacks DO refresh on each hit.** `modifier_Parasite_Fire` OnStackModifier = IncrementStackCount + ResetDuration:
  every new stack gives the whole pile a fresh 3 s. With a swing every 1.6 s the pile never drops in a solo fight.
  Default `parasite_fire_refresh = True`. (map_vim.md had this as UNSURE.)
- **Mortal Strike is in the scripts**, inside the fire debuff: the fire's Activate requests `modifier_StatusEffect_MortalStrike`
  (reductionValue 0.5) and removes it when the fire ends. map_vim.md said "not found": it was one file deeper. Knob `parasite_mortal_strike`.
- The fire's damage rule: the stack count is read BEFORE the hit; only if he was already burning does the hit add stacks x 10.
- Hunter: every Hunter bonus checks `IsCreep(target)`. The 2014 scripts don't say; the fan server does: `IsCreep` covers "the buff creatures, the parasite" (gms/core/stats/gold.h:70). So Hunter applies (settled by the review).
- Mortal Strike cuts regen and lifesteal too (fan server regen.h, pipeline.h:290). Every heal in the sim goes through `Engine.heal()`, so all are halved.
- Vanquish targets any enemy non-player (`EnemyNPCs`): it works on the Parasite.

## How the judge sets up each take
- Each shaper's current setup (`search2.shaper_setup`: page, ability order, route).
- **Two ways in** at each minute:
  - **farm** = as he stands after farming to that minute (second-loop model): his Health, his items, walking from his last camp.
    The second loop only backs when a camp would kill him, so "farm" carries a lot of unspent vim (thin items).
    Before his first back (5:00, sometimes 6:00) he is taken straight from the first clear at the lane edge (instead of the gank).
    So the early "farm" columns are really later takes: Salous's 5:00 and 6:00 farm cells are the SAME take, starting 6:14;
    Desecrator's 6:00 farm cell starts at the fountain just after a recall.
  - **back** = he recalls first (8 s + 10 s shop), full Health, potions refilled, spends ALL his vim, walks from the fountain (389 m, ~35 s).
- Items bought, in order: the guide's first back (Petrus Life + Might, Freia Hunger + Clarity), then the game's suggested core + offensive items
  (`data/suggested_builds.json`). Not the guide's tabbed builds: for the big picture all six use the same rule.
- **Safe** = wins with at least 25% Health left (room for the enemy jungler showing up; knob `parasite_safe_hp_share`, my call).
- Vim per minute of the take = his vim / (recall + shop on a back + walk in + any wait for 5:00 + fight + walk out to the lane, 109 m).
  Farm vim per minute = his jungle kills (+ Hunter bonus) per minute in the farm model around that minute (passive and wells left out on both sides).

## Solo-take table (fire refreshes = the game scripts' reading)
Cell = result, Health left share; "dies (P 30%)" = he dies with the Parasite at 30% Health.
- **Re-run 2026-12-22 (step d2): the Parasite is now immune to stuns / knockups / fear** (game files: modifier_Parasite_Passive.txt:351-405; knob `parasite_cc_immune` default True). Before, Petrus W, Freia E/R, Basko E, Desecrator Q (+ W's stretch), Salous R, Viridian R pushed its next swing back. What moved: Freia's farm takes at 6:00 (safe -> win), 10:00 and 14:00 (win -> dies, P 1-2%), back 10:00 (win -> safe) and 12:00 (safe -> win); Desecrator's farm wins at 7:00 and 10:00 (-> dies, P 1-2%); Petrus back 14:00 48% -> 40%; the rest moves 0-5% of Parasite Health, same result. Camp clears and the second loop are byte-for-byte the same (only the Parasite changed). The old table: `python tools/parasite.py --no-cc-immune` (what-if).
- **Re-run 2026-12-22 (d2 review fixes): Desecrator's W attack-speed slow now also stretches a swing already under way on the Parasite** (an attack-speed slow is not crowd control: modifier_Desecrator_W_TargetSlow has no IsSlow descriptor, so the immunity doesn't block it). What moved: Desecrator only, farm 10:00 dies (P 1%) -> win 16%, back 8:00 safe 36% -> 47%, P Health left 0-3%. Everyone else unchanged.

**farm (as he stands)**

| Shaper | 5:00 | 6:00 | 7:00 | 8:00 | 10:00 | 12:00 | 14:00 |
|---|---|---|---|---|---|---|---|
| Basko | dies (P 33%) | dies (P 47%) | dies (P 33%) | dies (P 30%) | dies (P 19%) | dies (P 38%) | dies (P 47%) |
| Petrus | dies (P 29%) | dies (P 6%) | win 19% | dies (P 6%) | **safe** 39% | dies (P 17%) | dies (P 20%) |
| Salous | dies (P 60%) | dies (P 60%) | dies (P 43%) | dies (P 23%) | dies (P 35%) | dies (P 36%) | dies (P 41%) |
| Freia | dies (P 57%) | win 18% | **safe** 27% | **safe** 31% | dies (P 2%) | dies (P 6%) | dies (P 1%) |
| Desecrator | dies (P 49%) | dies (P 43%) | dies (P 1%) | dies (P 4%) | win 16% | dies (P 23%) | dies (P 34%) |
| Viridian | dies (P 42%) | dies (P 46%) | dies (P 28%) | dies (P 33%) | dies (P 17%) | dies (P 31%) | dies (P 45%) |

**back (full Health, all vim spent)**

| Shaper | 5:00 | 6:00 | 7:00 | 8:00 | 10:00 | 12:00 | 14:00 |
|---|---|---|---|---|---|---|---|
| Basko | dies (P 23%) | dies (P 27%) | dies (P 36%) | dies (P 33%) | dies (P 17%) | dies (P 25%) | dies (P 20%) |
| Petrus | dies (P 5%) | dies (P 12%) | win 7% | **safe** 34% | win 20% | win 23% | **safe** 40% |
| Salous | dies (P 27%) | dies (P 27%) | dies (P 41%) | dies (P 27%) | dies (P 18%) | dies (P 20%) | dies (P 12%) |
| Freia | dies (P 9%) | win 8% | **safe** 37% | **safe** 31% | **safe** 25% | win 23% | **safe** 65% |
| Desecrator | dies (P 40%) | dies (P 43%) | dies (P 3%) | **safe** 47% | **safe** 47% | **safe** 47% | **safe** 60% |
| Viridian | dies (P 26%) | dies (P 26%) | dies (P 36%) | dies (P 33%) | win 20% | dies (P 12%) | dies (P 11%) |

- The take starts later than the minute: the walk (farm ~10-30 s, back ~50 s), so the Parasite is usually 1-2 levels up on the clock minute.
- Fights last 10-36 s (10.4 s = Freia 5:00 farm). The fire peaks at 7-21 stacks. In the losses the fire is ~53-75% of the damage he takes (e.g. Basko 8:00 back: 530 physical, 1094 fire).
- Wins and losses are not smooth by minute: his start Health and items jump (a back, a level), the Parasite gains 225 Health every 30 s.

## Earliest solo take, per shaper
- **Every Desecrator solo win (all stages) is UNSURE**: it rests on attack-speed slows (Equilibrium, his W) working on the Parasite — likely, not proven (engine binary). Review run with them off: every Desecrator solo win becomes a death (stage 1 back 8-14:00, stage 2 15/20:00, stage 3 28/32:00), the 28:00 smallest safe group becomes Freia + Petrus; teams stay safe; Freia unchanged (.scratch/dawngate-parasite2-review/slow_off.txt).
| Shaper | Fire refreshes (scripts): farm win / safe | back win / safe | Fire does NOT refresh: farm / back safe |
|---|---|---|---|
| Basko | never / never | never / never | 5:00 / 5:00 |
| Petrus | 7:00 / 10:00 | 7:00 / **8:00** | 6:00 / 5:00 |
| Salous | never / never | never / never | 8:00 / 5:00 |
| Freia | 6:00 / **7:00** | 6:00 / **7:00** | 6:00 / 5:00 |
| Desecrator | 10:00 / never | 8:00 / **8:00** (then safe every minute) | 6:00 / 5:00 |
| Viridian | never / never | 10:00 / never | 5:00 / 5:00 |

- (2026-12-22, step d2, CC immunity: Freia's earliest safe 6:00 -> 7:00 farm; Desecrator never wins from the farm now (was 7:00). The rest is the same.)
- **The fire reading decides everything.** With refresh (the scripts) a solo take is a damage race the tanks lose:
  Basko and Salous never take it alone before 15:00, Viridian only once. Without refresh every shaper takes it safely from about 5:00.
- With refresh, the solo takers are the fast killers (Freia from 7:00, Petrus from 8:00 with his first back) and Desecrator from 8:00 after a back
  (Deathfog's 3 clouds; his Q/E hit it like a camp). These three are the ones step (e) should weigh a solo take for.

## Vim per minute: take vs farm (best way in that wins; jungler's share only)
Cell = take vim/min / farm vim/min at that minute; "-" = no win.

| Shaper | 5:00 | 6:00 | 7:00 | 8:00 | 10:00 | 12:00 | 14:00 |
|---|---|---|---|---|---|---|---|
| Basko | - / 195 | - / 183 | - / 170 | - / 247 | - / 305 | - / 241 | - / 237 |
| Petrus | - / 215 | - / 190 | 269 / 252 | 137 / 267 | 337 / 309 | 152 / 295 | 177 / 274 |
| Salous | - / 209 | - / 189 | - / 195 | - / 258 | - / 248 | - / 283 | - / 288 |
| Freia | - / 211 | 252 / 183 | 232 / 241 | 259 / 257 | 159 / 272 | 172 / 286 | 194 / 296 |
| Desecrator | - / 195 | - / 189 | - / 182 | 128 / 259 | 270 / 315 | 144 / 269 | 164 / 252 |
| Viridian | - / 204 | - / 181 | - / 174 | - / 241 | 151 / 287 | - / 274 | - / 251 |

- (Review fix, 2026-12-22: a "back" take now also pays for its 18 s recall + shop, and any wait for 5:00 counts. Only the back-only cells dropped; who wins is unchanged.)
- (2026-12-22, step d2, CC immunity: Freia 10:00 270 -> 159 and 14:00 343 -> 194, Desecrator 7:00 278 -> none and 10:00 270 -> 138: their farm-straight wins became deaths, only the slower back takes win.)
- **For the jungler alone a solo take pays about the same as farming, or worse** (125-340 vs 170-315 vim/min): taken straight from the farm it is a bit better; after a back clearly worse (recall + shop + the 35 s walk from the fountain).
- **For the team it is 5x**: 750-1225 vim to the team per take (+300-585 XP to him). One take = about 1-1.5 minutes of the whole team's passive + Spirit Well income (5 x 154/min).
- The camps don't run away while he is at the centre (they wait to be taken), so the farm he "loses" is less than the table says.
- Not counted: walking home after a low-Health win (a back costs ~1 min of farm), the risk of the enemy jungler, the 5:00 it is down after.
- Farm vim/min here (170-315) is below map_vim.md's steady 295-335 because the second loop waits on respawns and walks; realistic.

## The Parasite's later phases (Muzzy 2026-12-22: "keep in mind that there are multiple phases to the parasite")
- Step (d) judges **stage 1 only** (5:00-15:00). Stages 2 (15:00-25:00) and 3 (25:00+) are in data/parasite.json as numbers only; no fight uses them.
- Missing for stages 2 and 3 (all in the game scripts, .scratch/dg_scripts/dis):
  - Breath (`ability_Parasite_PersistentFire`, stage 2+) and Orb Launcher (`ability_Parasite_OrbLauncher`, stage 3).
    ~~Both put on a second burn, `modifier_Parasite_GreaterFire`~~ - WRONG (step d2, read in full): both store it as `fireMod` (dis/ability_Parasite_PersistentFire.txt:84-86, dis/ability_Parasite_OrbLauncher.txt:94-96) and never use it: Breath's hits are a plain TakeDamage with no modifier (PersistentFire.txt:281-298), the Orbs' projectile passes nil where a basic passes its fire (OrbLauncher.txt:322-323 vs RangedBasic.txt:256-260 `{fireMod}`), and their landing is a plain TakeDamage (OrbLauncher.txt:392-397). The only fire any Parasite attack puts on is the basics' modifier_Parasite_Fire (MeleeBasic.txt:219-221, RangedBasic.txt:256-260). Nothing applies GreaterFire; the fan server has no code for it. See "Stages 2 and 3".
  - Its fire stacks hit harder (20 / 30 per stack) and its basic 85 / 120.
  - Ranged basic (`ability_Parasite_RangedBasic`, 30 m) when nobody is in melee.
  - The team reward: Minor buff (stage 2: +25 Power, regen, 120 s), Major buff (stage 3: +50 Power, the same 3% regen, 180 s), Large Striders (stage 3, 4:00).
  - The stage change waits while it is in a fight (RankUpTimer `IsInCombat` loop), and a stage 2/3 take is a team fight, not a solo one.
- Evidence for the fire reading: the game's own bots back off at **more than 4 fire stacks** (`condition_Bot_TooMuchParasiteFire`, maxFireStacks 4) - the designers expected the pile to build up.
- Its attack pattern (fan server `gms/engine/lua/dgsim_npct.lua:7-8`, `gms/tests/test_brain.cpp:439-474`): stage 2 = four basics, then Breath; stage 3 = four basics, then Orbs and Breath in turn; ranged basics when nobody is in melee.
- Plan: a step (d2) for stages 2 and 3 (team takes, not solo), before or after step (e) - Muzzy's call. DONE: see "Stages 2 and 3" below.

## UNSURE list
- ~~Fire refresh~~: SETTLED from the files (2026-12-22, Muzzy: "something you can derive from the files"), four sources agree:
  1. the 2014 script: `modifier_Parasite_Fire` OnStackModifier = IncrementStackCount, then ResetDuration;
  2. the game engine: a modifier has ONE start time, and `nModifier.ResetDuration` sets it to now (fan server `gms/core/damage/pipeline.h:72-73`, from the game's own code at 0x008C7650) - so the whole pile gets a fresh 3 s, there are no per-stack timers;
  3. the fan server's tests use the same rule for other stackers (`gms/tests/test_damage_edge.cpp:58, 602-607`: shields, King of Masks' stacker);
  4. the game's own bots back off past 4 fire stacks (`condition_Bot_TooMuchParasiteFire`).
  The `--no-refresh` run stays only as a "what if" (knob `parasite_fire_refresh`).
- ~~Hunter on the Parasite~~ and ~~Mortal Strike on regen~~: settled by the review from the fan server's code (see above).
- ~~Level after a respawn~~: SETTLED in step (d2) - by match time, not half (see "Stages 2 and 3"; `respawn()` in tools/parasite.py).
- Potions refill for free on a back (same rule as the second loop; small).
- **Wind-up**: its 0.15 s hit delay is not modelled (creatures have none either); its first swing comes like a camp's (knob `creature_first_swing_s`).
- **Items at a minute** (my set-up): the second loop's buys (it only backs when forced) and "spend it all on a back" are the two ends; a real player is in between.
- **"Safe" = 25% Health left**: my call.
- **Ultimates**: only Freia's and Desecrator's are used on it (Basko's, Petrus's, Salous's and Viridian's R are coded for shapers). A real Petrus/Basko R on the Parasite is untested.
- ~~Stage 2/3 attacks (breath, orbs) and the team buff: data only, not in fights.~~ Built in step (d2) (team fights; the buff is reported, not yet put on the engines).
- ~~Stuns on the Parasite~~: SETTLED and FIXED (step d2, 2026-12-22): immune to stuns, roots, fear, knockback, silence, slow (modifier_Parasite_Passive.txt:351-405). The stage-1 tables above are re-run with it (knob `parasite_cc_immune` default True; False = what-if).
- Other stage-1 immunities checked (step d2): none missed. The Passive adds only those + Untargetable / HideHealthBar while it spawns + the out-of-combat regen (Passive.txt:351-405, 519-523); ImmuneToDebuffs only while it changes stage (RankUpTimer.txt:255, 437), so item debuffs (armor shred, Power down) work in a fight; Vanquish targets any EnemyNPC with no cap (ability_Item_Vanquish.txt:51); the %-max-Health item caps (e.g. Giant Killer's 225) apply to anything not player-controlled (modifier_Item_Legendary_OnBasic_PercentDamage.txt:213-221) - the sim already caps them for every non-shaper, the Parasite included.
- **Attack-speed slows on it** (Equilibrium's Subdue -30%, Desecrator W, Adamance Lockdown): still applied. They are the attribute AttackSpeedDecrease, not the Slow status it is immune to (modifier_Item_Legendary_OnDamage_AttackSpeedSlow_Slow.txt main.1, modifier_Desecrator_W_TargetSlow.txt main.2); whether ImmuneToSlow also blocks them is in the engine binary: UNSURE. (A slow cast while a swing is under way no longer delays that swing; the next interval is still longer.)

## What a logged real Parasite take should check
- (Refresh is settled from the files, see above; no need to check it in game.) If a damage log is ever handy: does the magic number on each swing = stacks x 10?
  First swing: no fire damage? (damage log, "Parasite" source, physical vs magic lines).
- The physical hit: 50 + 2 per Parasite level (before Armor).
- Mortal Strike: is the potion's tick halved while burning?
- Hunter: does damage to the Parasite show the +10% (like Vanquish's "base 330 ... outgoing 363" on camps)?
- Its Health at the take's start time (5:30 = 4225, 8:00 = 5350, 10:00 = 6250) and the vim each teammate gets (150 + 5 per level).
- The fight time: e.g. Freia (Duelist, QEWQQ) at ~7:00 after a back with Hunger + Clarity: sim says ~19 s, ending at ~37% Health;
  Basko at ~8:00 after a back with Pride: sim says he dies after ~27 s with the Parasite at ~33%.

## Stages 2 and 3 (step d2, 2026-12-22)
Branch `dev/sim2-c`. Numbers: `data/parasite.json` (new keys breath, orbs, greater_fire, pattern, targeting, stage_change, respawn, leash, cc_immune, reward.buffs).
Scripts = `.scratch/dg_scripts/dis/`; fan server = `.scratch/ods/repo/gms/`.

### What the files settled
- **GreaterFire is never applied.** Breath and Orbs store `modifier_Parasite_GreaterFire` as `fireMod` and never use it (stored: PersistentFire.txt:84-86, OrbLauncher.txt:94-96; Breath's hit = plain TakeDamage, PersistentFire.txt:281-298; Orbs pass nil for it, OrbLauncher.txt:322-323); the only fire any attack puts on is the basics' `modifier_Parasite_Fire` (MeleeBasic.txt:219-221, RangedBasic.txt:256-260). No fan-server code for it. So no second burn, no extra Mortal Strike (its numbers stay as data: 0.5 s ticks, 0/1/1 per stack + 0.1 Power per stack, 30 stacks).
- **Breath** (stage 2+): a fire zone where its target stood, 5 m, 8 ticks 0.5 s apart (0.15 s ... 3.65 s), each 60 / 100 + 0.1 Power magic to every player inside; the Parasite is free again after 2.15 s (PersistentFire.txt pc 6-78, Tick pc 86-194).
- **Orbs** (stage 3): one orb at EVERY enemy player within 30 m of the map centre, landing 2 s later where he stood, 4 m, 450 + 0.25 Power magic to everyone inside (two orbs' zones = hit twice) (OrbLauncher.txt pc 14-102, main.0, main.2).
- **Pattern**: stage 2 = 4 basics, Breath, again; stage 3 = 4 basics, Orbs, 4 basics, Breath, in turn, Orbs first; counter reset when first hit (conditions EnemyInMelee/EnemyInRanged attackMax 4, EnemyInRangedExcludeMelee, AggroOnDamage; fan server test_brain.cpp:342-474).
- **Who it hits**: basics (and so all the fire and Mortal Strike) = the NEAREST player within 8 m (condition_Parasite_EnemyInMelee: cone 280, sorted by distance); nobody in melee -> ranged basic (same damage + fire, 30 m) on the nearest. Breath = a RANDOM player within 30 m of the centre, the nearest twice as likely (math.random(1, n+1) falls back to its current target). It does NOT switch to whoever hits hardest; it fights only once someone hit it (fan server brain.h:241-262, aggro.h:49-56).
- **Stage change waits for the fight**: it starts 1.33 s before 15:00 / 25:00 and checks every 0.2 s for alive AND ready AND NOT in combat (RankUpTimer.txt Tick pc 148-227); then a NEW full-Health object, untargetable 1.33 s more (Passive rankTwo/ThreeTransTime). So a take arriving 14:58.7-15:01.3 waits and meets stage 2; one that started before keeps stage 1 to the end (`stage_for_fight`).
- **Respawn**: 300 s after the kill, same object, full Health (ability_Parasite_Death respawnTime 300, ResurrectObject), untargetable 2 / 5 / 5 s (Passive rank spawn times); a stage change due meanwhile happens then. **Level = by match time, not half**: NPC data `levelIncreaseOnlyOnSpawn false`, and the fan server sets every NPC's level from the clock once a second with the game's own function (match.cpp:273-286, game.h:1093-1096) (`respawn()`).
- **Leash**: when everyone leaves it gets +2000 Health regen per 5 s (400/s) until hit again (Passive.txt:519-523): no taking it in pieces.
- **Immune to stuns, roots, fear, knockback, silence, slows** (Passive.txt:351-405). Step (d)'s first stage-1 fights ignored that; fixed, tables re-run (2026-12-22).
- **Buffs**: Minor (stage 2) +25 Power, Major (stage 3) +50 Power, BOTH + 3% max Health regen per 5 s, 120 / 180 s, on every LIVING player of the team (MinorBuff/MajorBuff.txt; regen units: fan server regen.h:4-7). Large Striders: 240 s (EmpoweredMinions.txt).
- **XP**: the creature split, 100 / 65 / 43 / 33 / 26% EACH for 1-5 near (map_vim section 4; fan server economy_rules.h:16-18 keeps classic experience for the Parasite).

### What was built
- `team_fight(engines)` (tools/parasite.py): 1-5 of our shapers fight it together, any stage. Each member keeps his own engine (kit, items, heals, ultimates); they step together 0.05 s at a time; the Parasite acts on its own clock:
  - basics + fire + Mortal Strike on the nearest member (knob `parasite_front`, default the tankiest = most Health x Armor; the next one when he dies);
  - stage 2/3 specials after every 4 basics (pattern above), Breath ticks and orb landings as timed events;
  - immune to stuns / knockups / fear by construction (its clock ignores them).
  - Only the first member (the jungler) has Vanquish and Hunter; each member's damage-over-time items stay his own.
- `parasite_team_take(members, minute)`: each member as the farm model has him at that minute, after a back (full Health, all vim spent on `build_list`: step (d)'s "back" rule), walks from the fountain; the fight starts when the last one arrives.
- `parasite_take` (step d's hook) now works at any minute: from a stage change on it runs the team fight with one member. Stage 1 runs the old code: **the stage-1 table is identical** (checked line by line).
- `stage_for_fight(t)`, `respawn(kill_t, stage)`, `zone_share`, `buff_vim(stage)`.
- Judge: `python tools/parasite.py --stage 2` / `--stage 3` (stage 2: 15/18/20/24 min, stage 3: 25/28/32). `--no-cc-immune` runs the stage-1 table without the immunity (what-if only).
- Tests: 23 new in tools/tests/test_parasite.py (Health by level, pattern order, stage change waits, respawn, front-only fire, zone shares, knobs, rewards, buff), + 3 from the review fixes. **215 pass** (189 before).

### Zones: how many stand in one (my calls, knobs)
- `parasite_zone_crowd` = 2: a Breath (5 m) covers its target + 1 neighbour; each member takes 2 orbs (his + a neighbour's). Why: our six are all melee, so they crowd its front (basic reach 8 m, 280 degree cone; a melee basic is 3.8 m) - a 5 m circle on one of them reaches about one other.
- Breath picks a random member, the nearest twice as likely (files); the sim uses the expected share, not one random roll (`zone_share`: 5 members = 0.5 for the front one, 0.375 each other).
- Two ways to play, both in the tables: **stand** = stays in the Breath all 8 ticks, never steps out of an orb (worst case, the default); **dodge** = leaves the Breath after 2 ticks, steps out of every orb (they show a circle 2 s before landing).

### Team picks (and why)
- Jungler = **Freia** (fastest stage-1 solo taker, step d). +1 **Petrus** (the tankiest of the duo: stands in front, takes the basics + fire; in some 4- and 5-player teams Basko is tankier and stands in front instead). +2 **Desecrator** (magic damage: stage 3 has Armor 140 vs MR 95; a tank). +3 Basko, +4 Salous (the other bruisers). Viridian left out (weakest solo).
- Items at the minute: step (d)'s back rule (guide first back + the game's suggested core + offensive, all vim spent). Six item slots (review fix, knob `item_slots`): when the bag overflows, the first-back items are sold first (no sell refund counted). Before the fix Petrus and Freia held 7 at 32:00.
- Each member is the jungler farm model (laners get jungler items and levels): simplified.

### Stage 2 (15:00-25:00), after a back (cell = result, Health left)
**Solo, stand**: nobody safe; Desecrator wins at 15:00 (16% left) and 20:00 (21%); everyone else dies (Parasite 20-69% left).
**Solo, dodge**: Desecrator SAFE at 15:00 (41%) and 20:00 (43%); dies at 18:00 / 24:00 (P 10-14%); Freia dies with P at 6-30%.

| Team (stand) | 15:00 | 18:00 | 20:00 | 24:00 |
|---|---|---|---|---|
| Freia + Petrus | SAFE 13 s [94% / 42%] | SAFE 18 s [91% / 27%] | SAFE 17 s [100% / 39%] | SAFE 25 s [100% / 28%] |
| + Desecrator | SAFE 8 s [100 / 91 / 100%] | SAFE 11 s [97 / 79 / 100%] | SAFE 10 s [100 / 86 / 100%] | SAFE 14 s [100 / 81 / 99%] |
| + Basko | SAFE 7 s | SAFE 10 s | SAFE 8 s | SAFE 13 s (arrived 25:03: **stage 3**, lvl 1) [97 / 70 / 87 / 89%] |
| + Salous (5) | SAFE 6 s | SAFE 8 s | SAFE 8 s | SAFE 11 s (stage 3, lvl 1) [68 / 74 / 85 / 87 / 85%] |

- Nobody dies in any team. Smallest safe group: **2 (Freia + Petrus) at every stage-2 minute**; dodging, Desecrator alone at 15:00 and 20:00.
- Petrus (front) ends at 27-42% in the duo: he takes all the basics and the fire (fire peak 8-13). Freia only takes Breath and heals it back.
- The 24:00 four/five-player takes reach it after 24:58.7 (Basko's farm run ends later), so they meet the new stage 3 at full 15000. That is the sim's "wait for the slowest member" rule, not the game: Freia + Petrus arrive at 24:54.5, and a team that started hitting then would keep stage 2 at level 20 (the stage change waits while it is in a fight). A modelling choice; step (e) should start a team fight at the first arrival.

### Stage 3 (25:00+), after a back
**Solo, stand**: Desecrator SAFE at 28:00 (29%) and 32:00 (39%), dies at 25:00 (P 21%); Freia dies (P 25% / 19% / 3%); the rest die with P at 40-69%.
**Solo, dodge**: Desecrator SAFE 28:00 (65%) / 32:00 (74%); Freia win at 28:00 (23%), SAFE at 32:00 (44%).
(32:00 cells re-run after the six-slot fix, 2026-12-22.)

| Team (stand) | 25:00 | 28:00 | 32:00 |
|---|---|---|---|
| Freia + Petrus | SAFE 18 s [100% / 27%] | SAFE 18 s [100% / 31%] | SAFE 17 s [100% / 34%] |
| + Desecrator | SAFE 11 s [74 / 74 / 86%] | SAFE 11 s [78 / 77 / 87%] | SAFE 10 s [100 / 91 / 100%] |
| + Basko | SAFE 10 s | SAFE 10 s | SAFE 9 s |
| + Salous (5) | SAFE 9 s | SAFE 8 s | SAFE 8 s |

- Smallest safe group: 2 at 25:00; **Desecrator alone from 28:00** (stand or dodge); Freia alone at 32:00 if she dodges.
- Why the trio ends lower than the duo's Freia at 25/28:00: the trio's first Orbs land at ~10.7 s, just before the kill (11 s), so nobody has time to heal them back; in the 18 s duo fight Freia heals her Orbs + Breath back. At 32:00 the trio kills it at 10.1 s, before its Orbs land (Desecrator's slows stretch the 4 basics to 8.7 s).
- Why Desecrator solos it and Petrus can't: Desecrator's Equilibrium (-30% attack speed) + W (-25..35%) stretch its swings past 3 s, so the fire pile keeps dropping (peak 3 stacks). That rests on attack-speed slows working on it: **likely yes** (review, from the scripts: the movement slows carry the IsSlow descriptor that the immunity and slow-cleanses look for — modifier_Desecrator_W_Slow:14-16 — but the attack-speed parts don't: modifier_Desecrator_W_TargetSlow, Equilibrium's OnDamage_AttackSpeedSlow_Slow, Wither_AttackSlow; and a Titan gives itself both ImmuneToSlow and an attack-speed cut, modifier_BaseTitan_V5_Passive. The fan server can't settle it: immunity lives in the native engine).

### Rewards per member (each take that wins)
| | Vim, EVERY teammate (team = 5x) | XP each, 2 / 3 / 4 / 5 near | Buff, every living teammate |
|---|---|---|---|
| Stage 2, level 2 / 8 / 12 / 20 | 255 / 285 / 305 / 345 | lvl 2: 400 / 264 / 203 / 160 (of 615) | Minor: +25 Power, 3% max Health per 5 s, 120 s |
| Stage 3 (any level) | 350 | 585 / 387 / 297 / 234 (of 900) | Major: +50 Power, same regen, 180 s; + Large Striders 4:00 |
- Buff vim reading (`buff_vim`): +25 Power = 950 vim of shop Power per player (+50 = 1900), while it lasts; the regen has no shop price in that table (left out). It is rented for 2-3 minutes, so it is not the same as owning items.
- The buff is reported, not yet put on the engines (step e can add it).

### Stage 1 with the immunity (now the default, 2026-12-22)
- Main's call: the files say immune, so it is a bug fix: knob `parasite_cc_immune` default True, the stage-1 tables above re-run (what moved is dated there). Old reading: `python tools/parasite.py --no-cc-immune`.
- Freia's farm takes at 10:00 and 14:00 and Desecrator's at 7:00 and 10:00 turn from wins into deaths (P 1-2% left); Freia's earliest safe solo is 7:00 both ways. Stage 2/3 tables unchanged (those fights were immune already). Camp clears + second loop byte-for-byte the same as before step d2 (all six shapers).

### Simplified (what the team fight leaves out)
- One position model: no walking, no positions; the "nearest" member is a knob, the zones use expected shares.
- Ranged basic never fires (all six are melee); its numbers are the melee basic's anyway.
- Members don't swap who stands in front to drop the fire (a real tank swap could).
- The special comes 0.5 s after the 4th basic (my guess, knob `parasite_special_after_basic_s`); cooldowns (Breath 3 s, Orbs 6 s) never bind.
- XP: the creature split applied to everyone in the take.
- No enemy team; nobody leaves mid-fight (the +2000 regen makes leaving a reset anyway).

### UNSURE (the files can't answer)
- Whether attack-speed slows (Equilibrium's Subdue, Desecrator W) work on it: **likely yes** from the scripts' descriptors (see stage 3 notes); only the engine binary could prove it. Adamance's Lockdown IS flagged IsSlow (blocked) but never triggers from the Parasite in the sim anyway.
- Edge cases left (review, small): a stun landing before the Parasite's first swing is scheduled can delay that first swing (parasite.py next_swing setter); Breath's fallback target is the aggro list's best target (fan server [assumed]), not exactly "the nearest", and its 2 m cutoff is measured from the Parasite itself.
- The think delay before a special (0.5 s, my guess).
- "How many stand in a zone" (2) and "stand vs dodge": player behaviour, shown both ways.
- Respawn spawn animation (2 / 5 / 5 s) assumes the Passive is put back on at the resurrect (it ends on death; the NPC class re-adds its passive: not read).
