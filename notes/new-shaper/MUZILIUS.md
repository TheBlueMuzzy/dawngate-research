# Muzilius: kit + balance version 2 (2026-12-26)

Kit by Muzzy, numbers by Claude. PAPER numbers, not simulated, not played. From the repo root: `node notes/new-shaper/muzilius_v2.js` = him, `muzilius_calc.js` = the tanks + version 1.
Support / tank, melee, physical damage (thorns magical), Pure Shaper (no resource).
Marks: [M] = Muzzy's design · [C] = a rule Claude added to make it work, his to veto.

## Base stats = the tank block, unchanged
Desecrator, Flin, Kahgen, Kel and Raina all share it (the game gives stats per class).
| | Base | Per level |
|---|---|---|
| Health | 530 | +78 |
| Health regen / 5 s | 8 | +0.75 |
| Armor | 20 | +3.1 |
| Magic Resistance | 33 | +1 |
| Basic attack damage | 61 (+80% Power) | +2.85 |
| Attack speed | one per 1.5 s | +2.4% |
| Attack range / move speed | 130 / 385 | - |
| Haste | 0.5 attack speed, 0.5 cooldown per point | - |

## Passive: pillar auras
- [M] Over 50% Health (50% counts as over) = buff for allies, him included. Under = debuff on enemies. [C] After a switch it holds at least 2 s.
- [M] Every pillar whose circle you stand in adds the full amount again, no cap. Circle 250.
- [M] Counts BONUS stats ("like Kaisa from LoL, where building a stat improves an ability"): items + loadout page + permanent stacks. Never base, level-ups, potions or short buffs. Sell the item, lose the aura.

| Lights at (bonus) | Allies, per pillar | Enemies, per pillar | 5 pillars + W, level 18 |
|---|---|---|---|
| 400 Health | +4 (+0.5 per level) regen / 5 s | -5% healing received | 130 / -50% |
| 35 Haste | +4% attack speed | -4% attack speed | 40% |
| 35 Power | +1.5 (+0.2 per level) physical on-hit | -1.5 (-0.2 per level) Power | 51 |
| 60 Armor + Magic Resistance together | attackers take 2 (+0.3 per level) magic per basic attack | being hit = -2.5% Armor and MR for 3 s, refreshes | 74 / -25% |
- Thresholds = about one legendary each (400 = also Vigor 350 + 50 on the page). No stat over its line = no aura.
- [C] Shapers on both sides; the enemy side also jungle creatures; never minions or towers.

## Q: drop a pillar
| Rank | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Landing damage (+15% Power) | 30 | 45 | 60 | 75 | 90 |
| Refill, one at a time (s, Haste shortens) | 10 | 9 | 8 | 7 | 6 |
| Held ready to drop | 2 | 2 | 3 | 3 | 4 |
| Most standing | 2 | 3 | 3 | 4 | 5 |
- [M] Held grows: "i want him sending out lots of them to be annoying and interesting". Starts the match with 2, refills also while the most are standing.
- [C] 0.5 s between drops (Haste doesn't change it), 0.25 s cast, falls 0.5 s. Range 700, hits within 200, pushes 75. Allies are nudged aside, no damage or slow.
- [M] Shockwave on a DIRECT hit (within 90 of a shaper or jungle creature, not lane minions): slow 50% in the middle to 20% at the edge, reach 350, 1 s, refreshes, never adds up. [M] Does NOT scale with rank. 4 direct hits in a row = about 2.5 s.
- Body = round wall, 60 radius. [M] Blocks everyone, him too; dashes cross it. [M] Can't be moved, only R repositions them.
- [M] Can't be attacked ("probably not hittable, but they should die over time"), so no gold for one.
- [M] Lasts 30 s (picked 2026-12-26 over 60, since they can't be attacked: a refill every 6 s = exactly 5 in 30 s, so the most up takes constant dropping, "tight like Syndra's timing"). Over the limit = the oldest crumbles. [C] All crumble when he dies. Give no sight.

## W: widen
| Rank | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Cooldown (s) | 20 | 19 | 18 | 17 | 16 |
| Lasts (s) | 2 | 2.5 | 3 | 3.5 | 4 |
- [M] Doubles aura size (250 -> 500) and impact, for everyone in them; explosions 500 too. [C] Instant, usable while moving, all pillars, also ones landing during it.

## E: explode the hovered pillar
| Rank | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Damage (+30% Power) | 45 | 70 | 90 | 115 | 140 |
- [M] No cooldown at all: "it takes precision ... i have to hover each one to make it work. so no cd on exploding due to accuracy gap". So the cursor must be ON the pillar, no snapping to the nearest, one press = one pillar.
- [M] Any landed pillar, R's landings too: "you can STILL explode them once they land, but it's a manual process". Nothing explodes on its own.
- Range 1,000, blast radius 250, instant, usable while moving, not on pillars in the air.
- [C] Same target again within 3 s: 50%.

## R: all pillars up, then down in a ring
| Rank | 1 | 2 | 3 |
|---|---|---|---|
| Damage, once per enemy (+70% Power) | 150 | 250 | 350 |
| Cooldown (s) | 130 | 120 | 110 |
- 0.25 s cast, then he can move. Pillars within 1,500 fly 0.75 s, land in a ring 300 around him that follows him, each hits within 200 and pushes 75 inward. No shockwaves. Each pillar's lifetime restarts. Held pillars aren't used.
- [C] Fewer than 3 standing: free ones make it 3, may go over the limit.
- Middle of the ring is outside the 250 circles; with W everyone within 200 of the middle is in all of them.

Ranks: R at 6 / 11 / 16, none at 10 and 20 (seen in all 7 of his logs), all maxed at 19. Order Q, E, W.

## Version 2 against the tanks (one target, everything hits, before Armor)
Version 1's table missed that held pillars explode too: its real level 18 total was 1,482, not 1,271.
| | R + all standing | Whole stock, held ones dropped and exploded too | Kel / Flin / Raina |
|---|---|---|---|
| Level 6, 0 Power | 240 | 488 (6 pillars) | 475 / 395 / 352 |
| Level 11, 20 Power | 492 | 1,016 (9) | 736 / 632 / 574 |
| Level 18, 40 Power | 834 | 1,522 (9) | 1,107 / 969 / 797 |

Steady, rank 5, 40 Power, no Haste: 41 per s (Kel 94, Flin 102, Raina 71). Refill of 9 pillars: 54 s.

## R + W held for the auras (5 pillars x 2, level 18; carry = plain ranged, 200 Power, no Haste, before Armor)
| | Version 1 | Version 2 |
|---|---|---|
| Ally carry's attack damage, attack speed + Power auras lit | +65% | +51% |
| only the attack speed aura lit | +36% | +28% |
| Enemy carry's attack damage, both lit | -50% | -41% |
| only attack speed lit | -36% | -28% |
| Regen per ally per s | 37 | 26 |
- Exploding gives the auras up: the ult is a choice, blast or hold.
- Why the cut: W works on hand-placed pillars too, no R needed. v1 had it on a third of the time (4 of 12 s), v2 a quarter (4 of 16).

## Watch
- Whole-stock burst is above every tank compared; the defence is aiming. Too strong: lower E first.
- Not attackable + blocks everyone: enemies can only dash, walk around or wait. First knob = how long they last.
- Aura play too strong: per-pillar amounts, then W's time. Still no stun or root.

## Muzzy's notes after playing the sketch (2026-12-26) - NOT built yet, more ideas are coming in his next message
- "this feels pretty good. hard to tell exactly, but it's not bad at all. i like the flow of it for sure." No copied values given; hovering not called fiddly.
- WANTS: the 50% Health switch gone. "i think it just is on for both ally and enemy" = allies buffed AND enemies weakened, always, at any Health.
- WHY: "once I drop a pillar, the enemy just doesn't go near it. so half of the buff/debuff is just useless."
- "that may tweak the values a bit" / "I have to tweak it a little. just take that in and let me send another message with other ideas."
- He asked "are you certain you like the balance?" Claude: no, it's paper math, one target, no Armor; the sim hasn't seen him.
### For whoever continues
1. Wait for his next message, then change kit + sketch in one go (sketch/index.html is the source, edit it directly).
2. Balance to redo: today's numbers assume ONE side at a time. Both at once with 5 pillars + W = your carry +51% AND their carry -41% together, so the per-pillar amounts likely come down.
3. Gone with the switch: the 2 s hold rule, H button in the sketch, "all crumble when he dies" loses its reason (keep or drop: ask only if it matters).
4. His reason also says enemies avoid standing pillars, so the enemy side lands mostly through direct drops, R's ring and W's 500 reach. Judge his new ideas against that.
5. Sketch: http link was blocked (session can't attach project files); it opens from the file. After the kit settles, ask about the sim.
