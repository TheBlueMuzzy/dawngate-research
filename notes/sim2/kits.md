# Shaper kits from the game's own scripts: Basko, Desecrator, Freia, Petrus, Salous, Viridian (2026-12-22)

Read-only research for the sim upgrade. Sources: the game's Lua scripts (disassembled, `.scratch/dg_scripts/dis/<name>.txt`),
their data tables (`.scratch/dg_scripts/data.json`), base stats (`ad_dump/ClassAttributes`, `ad_dump/PlayerClass`).
Helper scripts and condensed pseudo-code: `.scratch/sim2/condense.py`, `.scratch/sim2/cond_<Class>.txt`, `.scratch/sim2/data_<Class>.txt`.
Builds on `dg_scripts/audit_kits.md` (Petrus, Freia, Haste: not redone here).

**Scale:** script distances are metres; sim units = metres x 34. Speeds in m/s x 34 = units/s.
**"Script name"** in brackets = where the number comes from. **UNSURE** = not in the extracted Lua (engine code or a missing script).

## Internal names

| Shaper | Internal class | Abilities (P / Q / W / E / R) |
|---|---|---|
| Basko | Enforcer | `modifier_Enforcer_Passive` / `Q_Bash` / `W_Chains` / `E_ForwardSlash` / `R_Hookshot` |
| Desecrator | Desecrator | `modifier_Desecrator_Passive` / `Q_Graves` / `W_FrozenAura` / `E_GrabHands` / `R_Mortar` |
| Freia | Survivor | `modifier_Survivor_PassiveIcon` / `Q_Bleed` / `W_Dash` / `E_SlowStun` / `R_Execute` |
| Petrus | Artificer | `modifier_Artificer_Passive` / `Q_Demi` / `W_DelaySwing` / `E_Spin` / `R_HyperPunch` |
| **Salous** | **Penitent** | `modifier_Penitent_Passive_Icon` / `Q_ChakraStrike` / `W_Orbs` / `E_HealthStrike` / `R_Absolution` |
| **Viridian** | **DeepOne** | `modifier_DeepOne_Passive` / `Q_HomingKnife` / `W_StreamRide` / `E_Crush` / `R_Predator` |

Source: `ad_dump/PlayerClass` (PC_Penitent nameLocaleKey "Salous", PC_DeepOne "Viridian").

**Scripts missing from the extract:** `ability_Desecrator_Basic`, `ability_DeepOne_Basic`, `ability_DeepOne_E_Crush` (Viridian's E),
`ability_Survivor_Basic`, `modifier_Survivor_Q_Bleed`, `modifier_Enforcer_W_Dot` (Basko's W damage). Their numbers come from the wiki (OpenDawngate, game files build 1.0.903.854) and are marked UNSURE where it matters.

**Caution on `data.json`:** tables built by a function call at load time show up as `{}` (e.g. Basko's `stunModArray`). The raw `dis` file has the real content (`modifier_Enforcer_E_Stun`). Read the `dis` file before trusting an empty table.

## Base stats (ClassAttributes)

| Stat | Basko | Petrus | Salous | Freia | Desecrator | Viridian |
|---|---|---|---|---|---|---|
| Health | 515 + 77 | 515 + 77 | 515 + 77 | 540 + 80 | 530 + 78 | 530 + 78 |
| Regen /5 s | 7.5 + 0.65 | 7.5 + 0.65 | 7.5 + 0.65 | 9 + 0.85 | 8 + 0.75 | 7.5 + 0.6 |
| Armor | 19 + 3.4 | 19 + 3.4 | 19 + 3.4 | 19 + 3.1 | 20 + 3.1 | 19.5 + 3.3 |
| Magic resist | 33 + 1 | 33 + 1 | 33 + 1 | 33 + 1.25 | 33 + 1 | 33 + 1 |
| Basic damage | 59 + 2.4 | 59 + 2.4 | 59 + 2.4 | 61 + 2.7 (UNSURE base) | 61 + 2.85 (UNSURE base) | 59 + 2.6 (UNSURE base) |
| Basic Power ratio | 1.0 | 1.0 | 1.0 | 1.0 (wiki) | 0.8 (wiki) | 0.3 (wiki, UNSURE) |
| Attack time | 1.5 | 1.5 | 1.5 | 1.4 | 1.5 (wiki) | 1.5 (wiki) |
| Attack speed /level | 3.1% | 3.1% | 3.1% | 2.5% | 2.4% | 2.6% |
| Basic wind-up | 0.23 s | 0.23 s | 0.25 s | missing | missing | missing |
| Move speed | 11.48 m/s = 390 | 390 | 390 | 11.77 = 400 | 11.33 = 385 | 11.62 = 395 |
| Haste coefficient (abilities) | 0.6 | 0.6 | 0.6 | 0.2 | **0.5** | 0.6 |
| Haste -> attack speed | 0.6 | 0.6 | 0.6 | 1.0 (wiki) | 0.5 (wiki) | 0.3 (wiki) |
| Resource | none | none | none | Rage 100 (starts 50) | none | Rage 100 (starts **0**) |

Sources: `ClassAttributes` PC_Enforcer / PC_Artificer / PC_Penitent / PC_Survivor / PC_Desecrator / PC_DeepOne; basics `ability_<Class>_Basic` (`damage`, `cooldown`, `timeToHit`, `hasteCoefficient`); wiki values from `data/shapers_*.json`.

---

## 1. Basko (Enforcer)

### Passive: Underdog (`modifier_Enforcer_Passive`, `_Passive_Buff`)
- Trigger: in `ModifyDamageFinal`, if (Health - incoming hit) / max Health < 0.5 and the 30 s timer (`effectCooldown 30`) is free.
- Buff 5 s (`_Passive_Buff duration 5`): +35% (`statBonus 0.35`) of ONE stat, added as a flat amount.
- Which stat: the one with the highest **vim value at that moment** = stat x its vim ratio:

| Stat (as read) | Vim ratio | Read as |
|---|---|---|
| Power (total) | 32.5 | `powerVimRatio` |
| Bonus Health (above base) | 2.6 | `healthVimRatio` |
| Bonus Armor | 22 | `armorVimRatio` |
| Bonus Magic Resist | 22 | `mrVimRatio` |
| Haste (total) | 33 | `hasteVimRatio` |
| Lifedrain (per 1%) | 150 | `lifedrainVimRatio` |

- It reads live attributes, so loadout stats, jungle buffs (Power buff +15) and temporary Haste all count.
- **These six numbers are the game's own vim price per stat point.** Useful for the item-cost study.

### Q Revolt (`ability_Enforcer_Q_Bash`)
- Cooldown 3 s flat (all ranks), paid at cast (`PayCooldown` in Activate). Haste coef 0.6.
- Range 8.83 m = 300. If the target is farther than 3.83 m (130), he charges at 35 m/s (1190 u/s), then hits after `timeToHit 0.25`.
- Normal: 45/65/85/105/125 + 40% Power, physical, single target.
- Empowered (if he has `modifier_Enforcer_Q_DamageAmp`): 65/100/135/170/205 + 80% Power, and it **applies on-hit effects** (`AppliesOnHitEffects`).
- The amp buff (3 s) comes from casting **W, E or R** (`modifier_Enforcer_Passive.OnAbilityUsed`). **The empowered Q uses it up** (`MarkForDelete`): one empowered Q per W/E/R cast.

### W Unbreakable (`ability_Enforcer_W_Chains`, `modifier_Enforcer_W_Shield`, `_W_Slow`)
- Cooldown 14/13/12/11/10. Self-cast burst; he **can move while it runs** (`allowsMovement`). It has no cast lock.
- Links **enemy shapers in sight + jungle creatures (`IsCreep`)** within 14.71 m = 500. Each link is a homing chain at 65 m/s. A link breaks past 14.71 + 4.42 = 19.13 m = 650.
- Damage: `modifier_Enforcer_W_Dot` is missing from the extract. Wiki: 12/20/27/35/42 + 17.5% Power magic **per second** per link. UNSURE on tick timing.
- Shield per tick per link: 6/9/12/15/18 + 10% Power (`shieldStrength`, `shieldCoefficient`). The tooltip doubles it ("x2" = per second), so ticks are probably **every 0.5 s**.
- Shield vs non-shapers x0.33. Cap = per-tick x 5 targets x 8 ticks = 240..720 + 400% Power. It is one shield pool that lasts 2 s after the latest tick (`ResetDuration`).
- Slow 25% for 4 s. Total duration `totalEffectDuration 4.75` s.

### E Onslaught (`ability_Enforcer_E_ForwardSlash`, `modifier_Enforcer_E_Stun`)
- Cooldown 10 flat. **Paid at the recast, or when the 4 s window ends** (`PayCooldown` in Tick at activation 2, else in Deactivate).
- Cast 1: dashes up to 7.36 m = 250 toward the target or cursor (35 m/s). Then a **180° cone, radius 10 m = 340**: 50/75/100/125/150 + 50% Power, physical, players and creatures.
- Recast after `reactivationCooldown 0.3` s, within 4 s: leaps up to 11.77 m = **400** in 0.4 s. Then an area of radius 7.36 m = 250: same damage + **0.75 s stun** (`stunModArray` = `modifier_Enforcer_E_Stun`, which shows as `{}` in data.json).

### R Uprising (`ability_Enforcer_R_Hookshot`)
- Cooldown 120/110/100. **Enemy shapers only** (`targetType EnemyPlayers`).
- Hook: a line 29.42 m = 1000 long, 4.5 m wide, at 80 m/s. A hit roots the target, and he charges to it at 78 m/s. The damage lands 0.3 s after he arrives.
- Damage = min + (max - min) x m, with m = min(1, (1 - Health%) / 0.75), i.e. full at 25% Health or less. Min 150/225/300 + 60% Power; max 300/450/600 + 120% Power. Sim formula MATCH.
- Reset: if the target dies soon after the hit, R can be cast again (up to 5 casts, `maxActivationCount 5`) within 10 s of the first reset. The cooldown is paid at Deactivate.

### How he clears
- **AoE:** W ticks on every creature (magic) and E hits twice. Q is single target, but cheap and spammable.
- **Sustain:** the W shield (at 33% vs creatures), Hunter heal, and Underdog as a panic button. No healing in the kit.
- **Rhythm:** W -> empowered Q -> E1 -> (next Q unempowered unless E2/W came first) -> E2 -> empowered Q. Each W/E/R cast buys exactly one empowered Q.
- **Opener:** W at level 1 (AoE on the whole camp, shield, arms Q). Q at 2, E at 3. Max Q first (cheap 3 s cooldown, +20/35 a rank), then W.
- **Ganks/duels:** W from 500 slows 25% and reveals. E2 has a 400 reach + stun. Q's 300 dash. R is a 1000-range execute that resets on kills. Underdog makes him hard to duel below 50%.

---

## 2. Salous (Penitent)

### Passive: Inner Calm, Outer Storm (`modifier_Penitent_Passive_Icon`, `_Marker`, `_Buff`)
- Any non-item, non-spell damage to an **enemy shaper** marks it for 5 s.
- Speed = 5% + 3% x marked shapers (`baseMovespeed 0.05`, `stackingMovespeed 0.03`): 8/11/14/17/20%.
- Shapers only: **never on in the jungle.** Sim MATCH.

### Q Judgment (`ability_Penitent_Q_ChakraStrike`)
- Cooldown 11/10/9/8/7, **paid in Deactivate** (`PayCooldownAndMana` in fn 3): after the last lunge, or when the window ends. If the shot hits nothing, it is paid at once.
- Cast: 0.15 s wind-up. Then a projectile 29.42 m = 1000 long, 5 m (170) wide, at 52.95 m/s (1800 u/s). It deals 30/45/60/75/90 + 30% Power and marks.
- On the first hit, 2 more homing shots jump to enemies **behind** the target (cone 70°, else 120°, within 16 m = 544). Same damage, marks too. Max 3 marked (`numProjectiles 3`). Marks last 4 s.
- Recasts: up to 3 (`maxActivationCount 4`), 0.15 s apart, within 4 s of the first hit. Each lunges to a marked enemy near the cursor (12 m search, reach 27.95 m = 950) at 70 m/s. Lunge: 70/85/100/115/130 + 50% Power. It removes that mark.
- Works on creatures and shapers alike.

### W Spirit Seals (`ability_Penitent_W_Orbs`, `modifier_Penitent_W_Orbs`, `_W_Haste`, `_W_HasteLesser`)
- Cooldown 11/10/9/8/7 (when it starts: not in the script, engine default, UNSURE).
- He gets **+20/30/40/50/60 Haste** for 4 s at once. This is the real Haste attribute (`AddAttributeModifier Haste`), despite the key name `attackSpeedBonus`.
- 3 orbs circle him at 3 m (102 u). Each arms after 0.5 s and triggers on an enemy within 3.68 m (125 u) of the orb, so an enemy within about 6.7 m (227 u) of Salous sets one off.
- Each orb explodes in a radius of 6.58 m (224 u): 30/45/60/75/90 + 30% Power physical to all. Orbs vanish 4.0 s after the cast.
- All 3 broken: his Haste buff restarts for a full 4 s, and allies within 14.71 m (500) get +10..30 Haste for 4 s.

### E Penance (`ability_Penitent_E_HealthStrike`, `modifier_Penitent_E_Root`)
- Cooldown 12/11/10/9/8. Range 5 m = 170.
- Waits 0.25 s, checks the target is still within 8.15 m (277), pays the cooldown, then hits: 50/85/120/155/190 + 50% Power. **Root 1.5 s.** Then 0.1 s more lock.
- A root does not stop a creature's attacks.

### R Absolution (`ability_Penitent_R_Absolution`)
- Cooldown 150/130/110. Wind-up 0.15 s, then locked 0.35 s.
- **Circle of 6 m (204 u) around him:** 150/225/300 + 60% Power + **1.5 s stun**.
- **90° cone, 20 m (680) long:** same damage to those not stunned, plus a slow for 2 s. The slow = 0.80 - 0.4 x (distance - 6 m) / 10 m: 80% at 6 m, 60% at 11 m, 40% at 16 m, **24% at the 20 m edge**.
- Hits creatures too (`EnemyPlayers|EnemyNPCs`).

### How he clears
- **AoE:** strong in short bursts. Q marks a whole 3-creature camp: 3 x 30 + 3 lunges x 70 = 300 at rank 1. W is up to 3 x 30 to everything near.
- **Speed:** W's Haste lifts attack speed and shortens cooldowns (coef 0.6). Breaking all 3 orbs refreshes it, so near-permanent Haste uptime in a camp.
- **Sustain:** none in the kit (Hunter heal and items only).
- **Opener:** W first (Haste + AoE, arms in 0.5 s). Q at 2. E at 3 (single target, mostly for ganks).
- **Max:** Q first (cooldown falls 11 -> 7 and three lunges scale), then W (Haste +10 a rank).
- **Ganks:** Q from 1000 reveals and marks, then lunges close 950. E roots 1.5 s. R's stun circle and big slow cone. Passive +8-20% speed once he lands a hit.

---

## 3. Desecrator (not in the sim: spec to build him)

**Role:** tank, melee, **magic** damage, Pure Shaper (no resource). Haste coefficient **0.5** on every ability (lower than the bruisers' 0.6).

### Passive: Mindrot (`modifier_Desecrator_Passive`, `_Passive_Silence`, `_Silence_Cooldown`)
- Basic attacks add magic damage to the primary target, at most once per 5 s per target (`_Silence_Cooldown duration 5`).
  - vs shapers: 12 + 3 x level + 50% Power, plus a 0.75 s silence.
  - vs non-shapers: **double**, i.e. 24 + 6 x level + 100% Power (`damageNonShaper` = x2). That is 30 at level 1, 48 at level 4.
- The proc logic lives in the missing basic script, so the 5 s per-target limit on creatures is UNSURE (wiki says it applies to every target).
- In a camp, switch targets to proc on each creature.

### Q Forgotten Tombs (`ability_Desecrator_Q_Graves`, `modifier_Desecrator_Q_Knockup`)
- Cooldown 13/12.5/12/11.5/11, paid 0.1 s into the cast.
- Two piercing projectiles start 2.75 m to each side of him and run 28.98 m = 985 at 16.7 m/s (568 u/s). Each enemy is hit once.
- Damage by distance from Desecrator at the hit:
  - within 11 m = 374 u (`firstGraveSpacing 6 + firstGraveRadius 5`): **90/140/190/240/290 + 80% Power**
  - farther: 55/95/135/175/215 + 40% Power
- Every enemy hit (creatures too) is knocked up **0.75 s** (a stun).
- A camp in melee takes the big number on every creature.
- Width: 13 m in data (442 u). The wiki says 380. The lane is about 2 x 2.75 m plus the projectiles' size (UNSURE).

### W Chilling Presence (`ability_Desecrator_W_FrozenAura`)
- Cooldown 10 flat, 0.1 s wind-up, radius 13.24 m = 450, enemies and creatures. No damage.
- Slow: move speed -15/20/25/30/35% and **attack speed -15/20/25/30/35%** for 2 s (`_W_Slow`, `_W_TargetSlow`, kMultiplyAdd).
- vs a camp: about 20% uptime. 2 s of 35% slower creature swings is about -0.7 creature swings per cast at rank 5. Small, but real damage cut.

### E Desecrated Ground (`ability_Desecrator_E_GrabHands`, `_E_Root`, `_E_Slow`)
- Cooldown 12 flat, paid 0.1 s in. Range 22.36 m = 760, radius 6 m = 204.
- **1.0 s delay** (`timeToHit 1`), then 75/115/155/195/235 + 70% Power magic to all in the circle, plus a 1 s root.
- The zone then stays 3 s and slows 30% while inside (re-applied every 0.5 s).

### R Deathfog (`ability_Desecrator_R_Mortar`, `modifier_Desecrator_R_MortarIcon`)
- Cooldown 120/110/100. Up to 3 casts within 14 s (`reactivationTime 14`), 0.2 s apart at least. Range 50 m = 1700. Cloud radius 7 m = 238, lasts 8 s.
- Each cast: 0.35 s wind-up, 0.2 s, then the corpse drops from 30 m at 60 m/s. The cloud lands about 1.05 s after the cast.
- Damage each second, magic: max Health x (3/5/7% + 0.016% x Power), i.e. +1.6 points of % per 100 Power.
- **Cap vs non-players: 125/200/275 per tick.** Clouds don't stack: a 0.98 s marker blocks a second tick.
- The cooldown is paid after the third cast, or when the 14 s window or the ability ends (`cooldownPaid`, Deactivate). Exactly when the engine starts the cooldown is UNSURE.

### Clearing and ganking (for the spec)
- **Clear:** front-loaded AoE. Q (90 + 0.75 s stun on every creature) and E (75 + root, 1 s late) delete small creatures at level 1-2. Then he basic-attacks the big one with the passive proc (30 + 6/level every 5 s).
- **Weak spot:** low sustained single-target damage (no steroid, 0.8 basic ratio, magic). Hunter heal + 8 regen are his only sustain. High base Health/Armor make up for it.
- **R in the jungle** is a real objective tool:
  - one cloud on a 1600-Health buff boss: 48-112/s for 8 s (rank 1-3) = 384-896
  - on the Parasite (Health in the thousands) every tick hits the cap: 125/200/275 x 8 = 1000/1600/2200 per cloud, up to 3 clouds back to back (about 24 s)
- **Opener:** Q at 1 (largest AoE hit + stun), E at 2, W at 3 (gank slow). Max Q (damage + cooldown) then E.
- **Ganks:** the best CC chain of the six:
  - Q from 985 (0.75 s knock-up)
  - then E (root 1 s, but it lands 1 s after the cast: aim it at the knock-up spot)
  - then W slow 35% on movement AND attacks
  - then a basic for a 0.75 s silence
  - No dash: he walks in at 385 and relies on Q's range.

### Spec checklist for the engine
- New class `DesecratorEngine`. The passive proc and every ability are **magic**. His basic is probably physical like every melee basic, but the script is missing (UNSURE). Haste coef 0.5.
- Basic: 61 + 2.85/level, ratio 0.8, 1.5 s, attack speed +2.4%/level, Haste -> attack speed 0.5 (wiki, UNSURE: basic script missing).
- Passive: per-target 5 s proc timer, x2 vs non-shapers, silence vs shapers.
- Q: AoE on every creature in melee (all inside 374 u), first-grave damage, stun 0.75 s (creature `next_swing` pushed back), lock 0.1 s.
- W: creature attack interval / (1 - slow) for 2 s, lock 0.1 s.
- E: damage after a 1.0 s delay (cast lock 0.1 s), root 1 s (no effect on creature swings), slow zone 3 s.
- R: knob for jungle use (Parasite, buff camps). Clouds 8 s, 1 s ticks, % max Health, capped per tick vs non-players, 3 casts in 14 s.

---

## 4. Viridian (not in the sim: spec to build him)

**Role:** assassin, melee, physical, **Rage** (100 pool). At spawn his Rage is set to **0** (`modifier_DeepOne_Passive.Activate`).

### Passive: Adrenal Glands (`modifier_DeepOne_Passive`)
- +10 Rage per basic attack hit (physical basic, not a structure) and per knife hit. Shapers and creatures give the same (`ragePerShaper 10` = `ragePerHit 10`).
- Out of combat (`IsInCombat` false): -1 Rage every 0.25 s = **-4 Rage/s**.
- Each Rage point drained heals 0.72 + 0.12 x (level - 1) + 1% Power (only while hurt).
  - A full bar drained = 72 Health at level 1, 120 at level 5, plus 1 Health per Power.
- E's Rage spend also heals (wiki; the E script is missing, UNSURE).
- **Sim note:** walking between camps turns leftover Rage into healing at 4/s (25 s for a full bar).

### Q Knife Toss (`ability_DeepOne_Q_HomingKnife`, `_Q_AmmoStacks`, `_Q_KnifeGenerator`, `_Q_Marker`, `_Q_DamageIncrease`)
- **Ammo:** up to 2 knives. A new knife every 6 s x (1 - CooldownReductionPercent/100) (`_Q_KnifeGenerator`), so Haste speeds it up through the engine's CDR%.
- **Lockout:** 0.75 s between throws, static (`hasStaticCooldown`: Haste doesn't shorten it).
- **Target:** auto, the nearest enemy within 18.39 m = 625 that has no knife in it. It prefers his basic-attack target (`_Q_BasicAttack_Marker`, 2 s), then shapers (`DistancePrioritizePlayers`).
- **Damage:** homing at 65 m/s: 55/90/125/160/195 + 55% Power physical. +10 Rage.
- **Debuffs on the target:**
  - knife marker 5 s (it can't be knifed again until the marker goes or E pulls the knife)
  - **+5/7.5/10/12.5/15% damage taken from Viridian** per stack, 2 stacks max, 5 s (`ModifyDamageFinal` when the attacker is Viridian)
- Throwing a knife delays his next basic attack by at least 0.25 s (`miniCooldown`).
- Works on creatures.

### W Surge (`ability_DeepOne_W_StreamRide`, `modifier_DeepOne_W_Swim`)
- Cooldown 13/12/11/10/9, **paid in Deactivate**: after the recast or the 4 s window.
- Cast: dash up to 14.7 m = 500 at 55 m/s, then 4 s of +10/12.5/15/17.5/20% move speed.
- The next basic attack in that window deals +40/80/120/160/200 + 60% Power. Where that bonus is added is not in the Lua (UNSURE timing). That hit **unlocks the recast** (`OnDealtDamage` -> `SetReactivationState Active`).
- Recast = same dash + same 4 s buff + another empowered basic.
- In a fight: dash, basic+bonus, dash, basic+bonus.

### E Heartstrike (`ability_DeepOne_E_Crush`: script MISSING; wiki numbers)
- Cooldown 12/11/10/9/8, range 170, single target.
- 55/85/115/145/175 + 75% Power, + up to 65/115/165/215/265 by current Rage (assumed linear to 100 Rage, UNSURE). Consumes all Rage.
- Pulls the knife out of the target: the knife returns to his ammo and the target can be knifed again (2nd amp stack).

### R Deep Rising (`ability_DeepOne_R_Predator`, `_R_Impaled`, `_R_KnockAside`)
- Cooldown 130/120/110. 0.1 s wind-up. The whale and Viridian charge 29.41 m = 1000 in a line at 50 m/s (about 0.6 s). He is immovable meanwhile.
- The **first enemy shaper** in the 6.5 m tip box: 200/325/450 + 70% Power, impaled (stun) and dragged to the end.
- Other shapers touching the sides: knocked aside, 0.5 s stun. Shapers only (`EnemyPlayers` trigger boxes): **no jungle use.**

### Clearing and ganking (for the spec)
- **Clear:** single-target and ramping.
  - Camp start: 2 knives from range (110 at rank 1, +20 Rage), which also amp his damage +5-15%.
  - Basics (+10 Rage each) build to 100 Rage in about 8 basics.
  - E nukes the big creature with full Rage (+65..265), returns a knife, re-knife for the 2nd amp stack.
  - W's two empowered basics add burst.
- **Weak spot:** little AoE. Small creatures die to knives (they auto-target the nearest knife-free enemy, so the 2nd knife hits a small) and basics.
- **Sustain:** Rage drain heals between camps. He should leave a camp with Rage unspent if hurt, or spend it on E for the kill.
- **Opener:** Q at 1 (free ranged damage, Rage, amp), W at 2, E at 3. Max E first (the Rage bonus grows +50 a rank and the cooldown falls) or Q (knife damage +35 and amp +2.5% a rank). The sim should test both.
- **Ganks:** W dash 500 twice (1000 total, with +20% speed) and R's 1000-range impale-and-drag (repositions the target toward his team).
  - Kill combo: knife amp x2 (with E reset), then E at 100 Rage.
  - Rage at 0 after a walk: he needs basics or knives before E is strong.

### Spec checklist for the engine
- New class `ViridianEngine` with Rage (start 0, cap 100, +10 per basic or knife hit, -4/s out of combat, heal per Rage drained or spent).
- Knife ammo (2, regen 6 s x (1 - CDR%), 0.75 s static lockout), auto-target rules (no double knife), amp stacks per target (5 s, 2 max), +0.25 s basic delay after a throw.
- W: two-step with recast unlocked by a basic hit; cooldown from Deactivate.
- E: Rage-scaled damage, knife return.
- Basic: 59 + 2.6/level, ratio 0.3 (OpenDawngate; looks low, UNSURE), 1.5 s, +2.6%/level, Haste -> attack speed 0.3 (wiki). His basic script is missing: check these four numbers in game first.

---

## 5. Petrus (Artificer): see `dg_scripts/audit_kits.md`
- Kit fully audited there. Since then the sim took in:
  - cast times per ability (`petrus_cast_time_s`)
  - E's first tick at cast
  - the R knock-back of 544 u / 0.32 s
- Still open from the audit:
  - E locks Q/W/R to at least 0.5 s on cast
  - E early cancel
  - E's slow-resist (20-40%) and unit pass-through
  - when E's cooldown starts (UNSURE)
- **Clear:** E is his AoE: 6 hits of 40-100 + 30% Power over 2.5 s while moving 15% faster, no basics. Q's 3-15% max-Health damage is his single-target answer to big creatures (capped 100-500 on the %-part vs creatures). W leap + 0.75 s stun.
- **Opener:** E first on 3-creature camps, Q first on 2-creature buff camps (big %-Health target), W by 3.
- **Ganks:**
  - W leap 450 + stun
  - Q
  - R punch 544 u (into a wall: +175-425 + 70% Power; through enemies)
  - every E hit on a shaper cuts his other cooldowns by 0.33 s

## 6. Freia (Survivor): see `dg_scripts/audit_kits.md`
- Audit items 2, 3, 5, 8, 9, 12, 13, 18 are in the knobs now: Rage starts at 50, regen and decay 1.67/s, windows Q3/W4/E3, cooldowns from Deactivate, Q ticks 1 s, E recast damage, Fury formula, Zealous Charge 450.
- Still UNSURE (scripts missing): Rage per basic, Fury stacks per basic, her basic-attack numbers, R's bonus-damage code.
- **Clear:** single target with some AoE. W leap and recast hit everything in 272 u. Q's bleed + recast is her biggest single hit. E slow and recast stun. Mounting Fury Haste stacks (+5.3-11 Haste each, 6 max) make her attack faster as the fight goes on.
- **Opener:** W at 1 on 3-creature camps (AoE twice), Q at 1 on buff camps. The 50 starting Rage pays for one recast at once.
- **Ganks:** W 600 leap, then recast for +60% speed 3 s. E slow 40% -> recast stun 1 s. R fear 1.5 s (on creatures too) and an execute that grows as the target's Health drops.

---

## Sim mismatches to fix (not already in `audit_kits.md`)

| # | Shaper | Sim now | Game scripts | Impact |
|---|---|---|---|---|
| 1 | Basko | E cooldown counts from the first cast (knob comment, sim.py cast_E1) | paid at the recast, or when the 4 s window ends (`ability_Enforcer_E_ForwardSlash` Tick / Deactivate) | **medium-big**: E comes back 0.3-4 s later every cycle |
| 2 | Salous | Q cooldown counts from the first cast (sim.py cast_Q1) | paid in Deactivate, after the last lunge or the 4 s window (`ability_Penitent_Q_ChakraStrike` fn 3) | **medium-big**: Q is his main clear tool; up to 4 s per cycle |
| 3 | Basko | Q is empowered by any W/E/R cast within 3 s, and **every** Q in that time is empowered | one empowered Q per W/E/R cast: the 3 s buff is consumed (`ability_Enforcer_Q_Bash` fn 2 MarkForDelete) | **medium** (grows with Haste: with a Q cooldown under 3 s the sim gives 2 empowered Qs per W) |
| 4 | Basko | Underdog picks its stat from item vim only (items.py VIM_PER_POINT: Power 38, Armor 21.1, MR 17, Haste 28, Health 3.8, Lifedrain 17 per %) | picks the stat with the highest live value x the game's ratios (Power 32.5, bonus Health 2.6, bonus Armor 22, bonus MR 22, Haste 33, Lifedrain 150 per 1%), loadout and buffs included, at trigger time (`modifier_Enforcer_Passive_Buff` Activate) | **medium**: a different stat can win, e.g. Haste pages or the Power buff |
| 5 | Basko | E2 reach 250 (bk.E_RANGE for both casts) | E1 dash 7.36 m = 250; E2 leap 11.77 m = **400** (`jumpDistance`) | small-medium (gank chase) |
| 6 | Basko | W ticks every 1 s from 1 s after the cast, 4 ticks; separate 2 s shields | shield ticks per 0.5 s (tooltip x2), 8 max (`maxTicks 8`), one pool refreshed to 2 s each tick, total 4.75 s. The damage-over-time script is missing (UNSURE) | small (front-loads W by ~0.5 s) |
| 7 | Basko | W puts him in a 0.25 s cast lock | W is a burst that allows movement and attacks (`allowsMovement`, no wind-up) | small |
| 8 | Basko | E recast ready 0.5 s after E1 (knob e_recast_delay_s) | 0.3 s (`reactivationCooldown 0.3`) | small |
| 9 | Basko | R has no reset | R can be recast if the target dies (up to 5 casts, 10 s window) | small (teamfights only) |
| 10 | Salous | R hits shapers only (sim code + docstring "not in the jungle") | R hits creatures too (`EnemyPlayers\|EnemyNPCs`). Using it in the jungle is a choice; it is legal | small (strategy knob) |
| 11 | Salous | R slow 80% near -> 40% at 680, linear from 0 | 80% at the 6 m stun edge, -4% per metre: **24% at 680** (`ability_Penitent_R_Absolution` fn 1); stun ring 6 m = 204 all round, not only in the cone | small (gank) |
| 12 | Salous | W seal radius 255 (gamepedia); one seal breaks every 0.5 s from the cast | orbs arm 0.5 s after the cast; each triggers within 125 u of the orb (orbit 102 u) = about 227 u from Salous; blast radius 224 u around the orb; gone 4.0 s after the cast | small |
| 13 | Salous | every cast locks 0.25 s, damage at once | Q 0.15 s then the shot's flight (1800 u/s), lunges at 2380 u/s 0.15 s apart; E 0.25 s + 0.1 s; R 0.15 + 0.35 s; basic wind-up 0.25 s | small |
| 14 | Basko | Q damage at once, 0.25 s lock | charge at 1190 u/s if > 130 away, then 0.25 s, then the hit | small |
| 15 | All | Haste coefficient and attack-speed-per-Haste shared from Basko's base_stats | Desecrator 0.5/0.5, Viridian 0.6 (abilities) / 0.3 (attacks, wiki), Freia 0.2/1.0 | needed for the 2 new shapers |

Not a mismatch, but worth a knob: Basko's W links lane minions? The script links only `IsCreep` NPCs + shapers. If `IsCreep` means jungle creatures, W does nothing to minions (UNSURE).

## The six as junglers (comparison)

| | Clear AoE | Single target | Sustain in clear | Burst at a gank | CC at a gank | Gap close | Main lever for the sim |
|---|---|---|---|---|---|---|---|
| **Basko** | good (W on all, E x2) | steady (Q every 3 s) | W shield (33% vs creatures), Underdog | medium-high (R execute) | slow 25%, E2 stun 0.75 | Q 300, E 250+400, R 1000 | one empowered Q per W/E/R; E cooldown after the recast |
| **Petrus** | good (E spin, 6 ticks) | high on big creatures (Q %-Health) | none | high (R + wall) | W stun 0.75, R knock-back | W 450 | E spin timing; Q cap |
| **Freia** | medium (W x2) | high (Q bleed + recast, Fury stacks) | none in kit | high (R execute) | E slow 40% -> stun 1, R fear 1.5 | W 600 | Rage economy; cooldowns from Deactivate |
| **Salous** | very good in bursts (Q marks 3 + lunges, orbs) | medium (lunges, E) | none | medium | E root 1.5, R stun 1.5 / slow | Q 1000 + lunge 950 | Q cooldown from Deactivate; W Haste uptime |
| **Desecrator** | best burst (Q + E hit all, Q stuns all) | low (no steroid, 0.8 ratio) | none (tank stats) | low-medium | best: knock-up 0.75, root 1, slow + attack slow, silence | none | passive x2 vs creatures every 5 s/target; R on Parasite |
| **Viridian** | poor | high and ramping (amp, Rage E) | Rage drain heals (4 Rage/s out of combat) | high (E at 100 Rage + amp) | R impale/drag | W 500 x2, R 1000 | Rage at 0 on arrival; knife ammo and amp |

Read: **Salous and Basko** are the cleanest full clearers. **Petrus** is the best at buff camps. **Desecrator** trades clear speed for the strongest gank CC and a Parasite tool from level 6. **Viridian** and **Freia** clear slower on 3-creature camps, but duel and burst best. Viridian also heals between camps.
