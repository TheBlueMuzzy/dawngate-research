# Map, camps, Parasite and vim timing (for sim 2)

Date: 2026-12-22. Read-only research; the sim was not changed.
Builds on `.scratch/dg_scripts/audit_jungle.md` (creature stats, buffs, XP table, Hunter, recall: all checked there, not repeated in full).

## Sources (short names used below)
- **RT** RewardsTuning · **LGT** LevelGameplayTuning · **BGT** BattlegroundsGameplayTuning · **ROLE** RolesTuning · **CRD** CharacterRewardData · **NPC** NonPlayerClass · **CA** ClassAttributes · **NOUN** Noun (camp timers) · **MARK** Markerset · **LVL** Level (all in `.scratch/dg_scripts/ad_dump/`)
- **DIS** = `.scratch/dg_scripts/dis/<script>.txt` (Lua tables of the 2014 client)
- **GMS** = the fan server's code, `.scratch/ods/repo/gms/core/...` (what Muzzy actually plays on; "[assumed]" there = rebuilt rule)
- **LOG** = Muzzy's 4 practice matches as Petrus/Hunter, `B:/Dawngate/logs/hosts/1-4/dgsim.log` · **DB** = `B:/Dawngate/data/accounts.db` (per-minute vim/XP, vim by source)
- **TER** = `tools/terrain.py` paths (fan terrain picture) · helper scripts: `.scratch/sim2/*.py`
- Units: 34 units = 1 m. Map is 525 x 525 m, origin = centre (LVL levelSize).

---

## 1. The map

| Thing | Where (m) | Source |
|---|---|---|
| Mortal fountain / heal zone | (-250,-250), radius 40 m | MARK design, DIS modifier_base_regen |
| Mortal respawn points | 5 around (-229,-229), 17 m walk from fountain | MARK design |
| Shops | 2 per base, e.g. (-208,-254), (-253,-208); you buy only inside base or while dead | MARK design; GMS docs/playing.md |
| Parasite | (-3.4, 3.2), map centre | MARK, LOG director |
| Spirit Wells | W (-182,28) S (28,-183) Mortal · N (-28,183) E (183,-28) Spirit | map_and_objectives.json, LOG |
| Bindings (towers) | 3 per lane per team, positions in map_and_objectives.json | MARK towers |
| Lanes | 2 (top NW, bottom SE), ~532 m long; minions walk 325 u/s (9.6 m/s) | map JSON |
| Tall grass | **28 patches**, each ~11-20 x 9-20 m (list: `.scratch/sim2/v5_markers.json`) | MARK generated_grass |
| Camps | 22 + Parasite = "23 camps" | LOG director |

Mortal side (the sim's 10 camps): buff-fish-s (Power), fish-se, fish-s, fungus-ssw, buff-fungus-sw (Haste), fungus-wsw, fungus-w, ugger-w, ugger-wnw, buff-ugger-w (Armor). Pigs: boar-nw and boar-se (one near each side's top/bottom).

### Walking (TER, shortest path round walls)
- Base speeds (CA, x34): Freia 400 · Viridian 395 · Basko, Petrus, Salous 390 · Desecrator 385 units/s.
- Spawn -> buff-fish-s 337 m (29 s) · -> buff-fungus-sw 263 m (23 s) · -> Parasite 372 m (32 s) · -> either lane middle 365-374 m (32 s).
- Buff-fungus-sw -> Parasite 128 m (11 s) · Parasite -> enemy buff-fungus-ne 130 m (11 s) · Parasite -> lane middle 109-119 m (10 s).
- Full Mortal side, centre to centre, then to top lane: 1113 m (~97 s at 390).
- **Checked against Muzzy's real clears (LOG hosts 1 and 4):** walk gaps between camps imply 11.3-12.7 m/s for Petrus (base 11.48). Terrain distances are right within ~10%; real walking is edge to edge, a bit shorter than centre to centre.
- **Grass on the jungle path: 1-4% of the walk** (grass boxes on the route's paths), 13-19% only on the last leg into lane (`grass_share.py`). Upper bound, the boxes are larger than the real grass.

---

## 2. Camps and timers

| Camp | Creatures | First spawn | Respawn | Vim (lvl 1, no Hunter) | XP | Source |
|---|---|---|---|---|---|---|
| Power buff (fish) | major + 2 minor | 1:30 | 5:00 after clear | 87 | 280 | NOUN, CRD |
| Haste buff (fungus) | major + 2 minor | 1:30 | 5:00 | 83 | 260 | NOUN, CRD |
| Armor buff (ugger) | major + 1 minor | 1:30 | 5:00 | 94 | 280 | NOUN, CRD |
| Fish | medium + 2 minor | 1:30 | 3:00 | 57 | 175 | NOUN, CRD |
| Fungus | medium + 3 minor | 1:30 | 3:00 | 50 | 135 | NOUN, CRD |
| Ugger | medium + 1 minor | 1:30 | 3:00 | 77 | 200 | NOUN, CRD |
| Money Pigs | major + medium | 3:30 | 5:00 | 162 | 215 | NOUN, CRD |

- Live server uses the noun timers, not the marker ones (LOG: "the marker's 90/60 s not used ([host] camp_timers=noun)"). This settles the old conflict for Muzzy's games.
- Buff lasts 150 s, camp respawns in 300 s: **own buffs are up only half the time** unless you take the enemy's.
- One Mortal side = 30 creatures, **682 vim + 225 expected Hunter vim = ~907 vim, 1975 XP** (level 5, 395/620 to 6).
- Creature levels: lvl 2 at 6:00, +1/min, max 30, they level while waiting (NPC). Growth per level is big on HP, small on vim:
  - Side HP: 16,650 (lvl 1) -> 29,600 (15:00) -> 42,550 (25:00).
  - Side vim: +~9% by 15:00, +~18% by 25:00.
  - So jungle farm gets slower to clear but not richer: its share of income falls all game.
- Creatures: aggro range 0 (only fight what hits them), fan-server leash 18 m own / 22 m target, 5 s chase (LOG leash lines); reset = big regen within 5 m of home (DIS modifier_Jungle_Creep_Regen).

### Muzzy's real first clear (Petrus, LOG host 4, Mortal side)
- 1:30 buff-fish-s (17 s) -> fish-se -> fish-s -> fungus-ssw -> blue -> fungus-wsw -> fungus-w -> ugger-w -> ugger-wnw -> armor buff done **4:07**; pigs 4:17-4:37; first shop 4:33-5:04 (DB purchases).
- Fights: first buff 17-24 s, small camps 8-12 s. 106 s fighting + 51 s walking for the 10 camps.

---

## 3. Parasite (centre objective)

| | Stage 1 | Stage 2 | Stage 3 | Source |
|---|---|---|---|---|
| Active | 5:00-15:00 | 15:00-25:00 | 25:00+ | DIS RankUpTimer 300/900/1500 |
| Health | 4000 +225/lvl | 8500 +325 | 15000 +165 | CA (audit) |
| Armor / MR | 20+2 / 33+1 | 60+4 / 53+2 | 140 / 95 | CA |
| Level | 2 at 5:30, +1 per **30 s**, max 20 (14:30) | 2 at 15:30, max 20 | 2 at 25:30, max 30 | NPC |
| Basic attack | 50 / 85 / 120 + 1.0 Power, every 1.6 s, melee 8 m, ranged 30 m | | | DIS Melee/RangedBasic |
| Fire stacks | each basic adds a stack (3 s, max 30); each stack adds 10 / 20 / 30 magic to its attacks | | | DIS Parasite_Fire, magicDamagePerStack |
| Breath (Persistent Fire) | - | 8 ticks x 60 +0.1 Power, 5 m zone, cd 3 s | 8 x 100 | DIS PersistentFire |
| Orb Launcher | - | - | 450 +0.25 Power, 4 m zone, cd 6 s | DIS OrbLauncher |
| Reward, every teammate | 150 +5/lvl vim | 250 +5/lvl | 350 | CRD "team" |
| XP (nearby share) | 300 +15/lvl | 600 +15/lvl | 900 | CRD |
| Team buff | - | +25 Power, regen 3% max HP per 5 s, 120 s | +50 Power, same regen, 180 s | DIS Minor/MajorBuff |
| Extra | - | - | 1 Large Strider per wave, 4:00 | DIS EmpoweredMinions |

- Respawns 5:00 after death; kill gives 8 s vision, 23.5 m radius (DIS Parasite_Death).
- In the 2014 data it aggroes on anyone within 27 m (NPC aggroRange 27, tether 27.1). **But on the fan server Muzzy plays on that is OFF** (`objective_aggro_on_sight` = 0: it fights only its attackers; STEP_D.md, 2026-12-22) - so gank paths through centre do NOT pull it.
- Stage-1 value grows fast: 5:00 = 4000 HP, 150 vim each; 8:00 = 5350 HP, 180 each; 10:00 = 6250 HP, 200 each; 14:30 = 8275 HP, 245 each.
- A stage-1 kill = 750-1225 team vim + 300-585 XP to whoever is near.
- Level after a respawn: SETTLED by match time, not half (STEP_D.md "Stages 2 and 3", 2026-12-22: NPC data levelIncreaseOnlyOnSpawn false + the fan server's once-a-second NPC_UpdateLevelForMatchTime). Fire stacks: SETTLED in STEP_D.md (2026-12-22) - the script refreshes the whole pile on each hit, so a solo fight ramps hard.
- Mortal Strike (50% heal cut) on its target: IS in the scripts, inside the fire debuff, and cuts regen + lifesteal too (STEP_D.md, 2026-12-22; this line used to say "not found").

---

## 4. Vim rules

| Source | Rule | Source |
|---|---|---|
| Start | 500 (Muzzy spends it at 0:05-0:08: Resilience + 3 potions; Vanquish is free) | RT; DB purchases; Item.json (spells cost 0) |
| Passive | 100/min from 1:00 (DB: 4110 in a 42.1-min game = exactly (42.1-1) x 100) | RT, DB |
| **Spirit Wells** | +1 worker per well every 15 s from 0:00, max 18 (full at 4:30); each worker pays **1.5 vim/min to every player** of the owner. 2 wells = **54/min each** once full; ~142 by 5:00, ~412 by 10:00 | LGT, GMS wells.h; DB 2226 (game 1) vs model 2145 |
| Well capture | locked until 15:00, 50 vim each capturer team player + 50% of mined bounty; 4:00 lock after; 16/14/12/10/8 s by 1-5 players | LGT |
| Workers | 6 +0.1/lvl vim, shared nearby; Predator x2 | CRD, ROLE |
| Jungle creature | all to the last hitter; XP split near (537 units = 15.79 m): 100/65/43/33/26% each | RT, CRD |
| Hunter | +30 vim on 25% of creature kills (DB: 1110/30 = 37 procs in 137 kills = 27%) | DIS Role_Hunter, DB |
| Lane minions | melee 4, ranged 3 (+0.025/lvl); last hitter gets **3x**, everyone else near (1119 units = 32.9 m) gets 1x; Gladiator last hit x2, Tactician near x2 | CRD, RT, ROLE, GMS rules.h |
| Shaper kill | bounty 300; victim on a streak 350/400/450/500; victim on a death streak 270, 189, 132, 93, 65, 46, 32, 22 | RT, GMS kills.h [assumed formula] |
| Assist | 70% of the bounty split among assisters; Predator kill x1.5, assist x2 | RT, ROLE |
| First blood | +100 | RT |
| Kill XP | 60% of the victim's current level step, shared near (1650 units), x0.38-2.15 by level gap | RT, GMS |
| Binding | 150 to every player of the team | CRD (DB: 900 = 6 towers) |
| Death timer | 15 s + 0.5 s x level + 1.25 s x minute (10:00, lvl 9 = 32 s) | LGT |
| Recall / heal | 8 s channel; fountain heals 20% max HP per s; leaving base gives a 6-8 s speed bonus (size UNSURE) | DIS returntobase, base_regen, Base_Movespeed |
| Spell points | 1 at level 1, +1 at 10 and 20 (3 spells) | LUT (audit) |

---

## 5. Vim timing for a jungler (farm only, no kills, no Parasite)

Model (`.scratch/sim2/vim_curve.py`): Muzzy's real first-clear times, own side + own pigs re-taken when they respawn (upper bound) or 60 s late (realistic), passive, 2 wells, Hunter at 7.5 per kill, creature levels from 6:00.

| Time | Passive | Wells | Jungle + Hunter (upper / realistic) | Total earned incl. 500 start (upper / realistic) | Muzzy real (game 1 / 2 / 3) |
|---|---|---|---|---|---|
| 2:00 | 100 | 21 | 110 | 730 | 708 / 702 / 708 |
| 3:00 | 200 | 50 | 454 | 1204 | 1173 / 1407 / 1203 |
| 4:00 | 300 | 90 | 798 | 1688 | 1599 / 1892 / 2046 |
| 5:00 | 400 | 142 | 1084 | 2126 | 1933 / 2343 / 2544 |
| 7:00 | 600 | 250 | 1780 / 1326 | 3129 / 2675 | 3285 / 3215 / 3683 |
| 10:00 | 900 | 412 | 2787 / 1893 | 4598 / 3705 | 5150 / 5336 / 5455 |
| 15:00 | 1400 | 682 | 4207 / 3298 | 6789 / 5880 | 8630 / 9466 / 8733 |

- Real games (vs bots) match the model to ~5% until the first kill (DB; game 2 kill at 2:53, game 3 kills at 5:45).
- Per minute:
  - First clear (1:30-4:10): ~450-480 vim/min.
  - Steady farm: own side ~295/min (lvl 1) -> 335/min (20:00) on top of 154/min passive + wells = **~450-490/min at most**.
  - Realistic loops (camps waited on, walks back) ~350-400/min.
- After 10:00 kills, wells and objectives decide it. Muzzy's 42-min game: jungle 2662 + Hunter 1110 out of 24,691 (15%); kills 8552, passive 4110, wells 2226+240.

### When each item tier can be bought (farm only)
- Prices (items.json): basic 340-460 · advanced 900-1500 (median 1200) · legendary 2100-3600 (median 2700).
- 0:00: start 500 = one basic + potions.
- First back, ~4:35 after clear + pig: ~1900-2000 earned, ~1400-1500 to spend = **one advanced item**, or advanced + basic if the start basic builds in.
- First legendary (~2700 more): **~7:00 (upper) to ~8:00 (realistic)**.
- Second legendary: ~12:00-15:00 farm only; a Parasite take (+150-245) or 1-2 kills (300 each) moves it ~1 min earlier each.

---

## 6. Other timings
- Minions: first wave 1:00, then every 30 s, 3 melee + 3 ranged (LGT, map JSON); they meet near mid ~1:28. Levels: lvl 2 at 1:30, +1/min, fixed at spawn (NPC).
- Bindings: no respawn (LGT); aggro 28 m = 952 units.
- Guardian Cores: respawn 8:00 (LGT nubRespawnTime 480).
- Wells: capturable from 15:00 (LGT 900 s).
- Surrender: from 20:00 (LGT).

---

## 7. What the sim models wrong or lacks (vs knobs.py / sim.py)

Biggest first:
1. **Spirit Well income missing.** knobs.passive_vim has only the 100/min. Real: +~142 vim by 5:00, +54/min after 4:30 (~+400 by 10:00). Every first-back and item-timing result is about 140 vim low; later about 54/min low.
2. **Money Pigs off** (`include_money_pigs` False). Muzzy takes his own pig right after the clear: +177 vim and 215 XP before the first back.
3. **No Parasite at all** (second_loop.py, report.py: "not modelled"). Its 5:00 spawn, the 30-s level ramp, the fire stacks, the team reward and the 27 m aggro are all missing. It's the main 5:00-15:00 decision for a jungler.
4. **No second-loop respawn planning.** Small camps 3:00 and buffs/pigs 5:00 after clear; the sim doesn't schedule the loop around them, and buff uptime is only 50%. Needed to test first-clear permutations against when camps come back.
5. **Grass share knob 0.25 is ~6x too high for jungle walks.** The game's 28 grass patches cover ~1-4% of the jungle path, 13-19% of the last leg into lane. Adventurer is overvalued in clear time; keep a separate share for the gank approach.
6. **Spirit-side terrain is broken:** fish-nw is unreachable in results/terrain_paths.json (inf to 50 pairs). Fine for the Mortal-only sim, wrong as soon as Spirit side or invades are simulated.
7. **Start point:** the sim starts at the fountain (-250,-250); you respawn/recall to (-229,-229), 17 m closer. Under 2 s, but it adds up on every back.
8. **Walks are centre to centre** with no attack-range trim: real gaps are ~10% shorter (LOG). Small, but it is systematic.
9. **Kills/assists/streak bounties, minion proximity vim and enemy-worker kills** are absent from the economy, so gank value is only "damage dealt"; a kill is worth 300 (+100 first blood), about a minute of full jungle farm.
10. **Creature leveling while alive** is modelled (sim.py:56-60), but camp HP growth vs flat vim isn't used to value late jungling (HP +78% by 15:00, vim +9%).
11. **Base speed bonus after a recall** and the move-speed soft caps are still missing (audit_jungle). Both are small.
12. **Already fixed** since the audit (knobs.py now): XP table, passive vim from 1:00, recall 8 s, Vanquish numbers.

UNSURE list: Parasite fire-stack refresh and respawn level; the base-speed bonus size; whether the live 2014 game paid well vim to every player (the fan server does, and Muzzy's totals match it); kill-bounty formula details (GMS [assumed]).
