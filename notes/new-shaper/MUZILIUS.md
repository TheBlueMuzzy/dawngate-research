# Muzilius: kit + first balance pass (2026-12-26)

Kit by Muzzy, numbers by Claude. PAPER numbers: compared with the roster's data (`node notes/new-shaper/muzilius_calc.js` from the repo root), not simulated, not played.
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
- [M] Over 50% Health = buff for allies (him included). Under 50% = debuff on enemies. (His message said "below" twice; read from his later "over 50, under 50" list.)
- [M] Each pillar whose circle you stand in adds the full amount again. No cap: 5 pillars is the most there can be, x2 with W = 10 times.
- [M] Counts BONUS stats, never base or level-up growth (Muzzy 2026-12-26: "Let's use Bonus hp instead of Max ... like Kaisa from LoL, where building a stat improves an ability"). Without that, Health grows 530 to 1,856 by level 18 and lights it for free.
- Bonus = items + loadout page + permanent stacks (Strife, Prosperity). [C] Not potions, flasks or short buffs. Sell the item, lose the aura (Kai'Sa's rule too, LoL wiki). The first draft counted items only, so what changed is the page: up to +108 Health on the starter page.
- [C] After a switch it holds at least 2 s, so it can't flicker around 50%.

| Lights at (bonus) | Allies, per pillar | Enemies, per pillar | Most (5 pillars + W) |
|---|---|---|---|
| 400 bonus Health | +5 (+0.75 per level) regen / 5 s | -6% healing received | 185 regen (level 18) / -60% |
| 35 Haste | +5% attack speed | -5% attack speed | 50% |
| 35 Power | +2 (+0.25 per level) physical on-hit | -2 (-0.25 per level) Power | 65 (level 18) |
| 60 Armor + Magic Resistance together | attackers take 3 (+0.4 per level) magic per basic attack | being hit = -3% Armor and MR for 3 s, refreshes, doesn't add up per hit | 102 (level 18) / -30% |

Why these thresholds: about one legendary each. First aura with the 1st legendary (real median 10.8 min); earliest case = Vigor (350, 900 Vim) + a page with 50+ Health, around the first trips back, usually a second with the 2nd (17 min), three by the 3rd or 4th, all four only with a mixed build at the 4th or 5th. A pure Power build only ever gets one.

## Q: drop a pillar
| Rank | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Landing damage (+25% Power) | 40 | 60 | 80 | 100 | 120 |
| New pillar every (s, Haste shortens) | 12 | 11 | 10 | 9 | 8 |
| Most standing | 2 | 3 | 3 | 4 | 5 |
| Basic attacks to destroy | 3 | 3 | 4 | 4 | 5 |
- Range 700, falls 0.5 s after the cast, hits within 200, pushes 75 (about half a melee range).
- [C] Holds 2 unused pillars. Each stands 60 s. One over the limit = the oldest crumbles, no damage.
- Body = a round wall, 60 radius; dashes cross it. [M] Blocks EVERYONE, his own team and himself too (2026-12-26: "no, they block everyone. too bad"). His way out: explode the one in the way.
- [M] A standing pillar can't be moved. Only R repositions them, all that are out.
- Only shaper basic attacks hurt it. Destroyed = no explosion.

- [M] Shockwave: a DIRECT hit sends a wave out around the pillar that slows, severe near the middle, moderate at the edge.
| Rank | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Slow at the middle | 50% | 55% | 60% | 65% | 70% |
| Slow at the edge | 20% | 25% | 30% | 35% | 40% |
  - [C] Direct = lands within 90 of a shaper or jungle creature (not lane minions, or any wave sets it off). Wave radius 350, slow 1.5 s, a second wave refreshes it, never adds up. No extra damage.
  - [C] 1 s between drops, so 2 stored pillars = at most about 2.5 s of slow.
  - Only Q makes the wave, not R's landings. W doesn't widen it.
  - Same shape as Kahgen's Quicksand (60-79% middle, 25-45% edge, 4 s) and Salous' R (80-40%, 2 s); shorter because Q comes back faster.

## W: widen
| Rank | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Cooldown (s) | 16 | 15 | 14 | 13 | 12 |
| Lasts (s) | 2 | 2.5 | 3 | 3.5 | 4 |
- [M] Doubles aura SIZE and IMPACT, for everyone in them, allies and enemies, at every rank (2026-12-26: "yes, it doubles the aura size and impact"; he knows and wants the stacked numbers to get high if played right).
- Radius 250 -> 500 (4 times the ground), explosions too. [C] Ranks now buy time, since size is fixed.
- 5 blasts take 2 s, so even rank 1 fits the full combo if R has landed.

## E: explode the hovered pillar
| Rank | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Damage (+40% Power) | 55 | 90 | 125 | 160 | 195 |
- Range 1,000. 0.5 s between blasts, no other cooldown: pillars are the ammo (as Sakari's Ice Shards).
- [C] Same target again within 3 s: that blast deals 50% (as Faris' and Mikella's repeat hits).

## R: all pillars up, then down in a ring
| Rank | 1 | 2 | 3 |
|---|---|---|---|
| Damage, once per enemy (+70% Power) | 150 | 250 | 350 |
| Cooldown (s) | 130 | 120 | 110 |
- Takes pillars within 1,500; 0.75 s in the air; ring of 300 around him, following him; each lands with 200 reach and pushes 75 inward.
- [C] Fewer than 3 standing: new ones fall to make 3, so R is never empty.
- Ring 300 > normal circle 250, W's 500 reaches past it: the middle of the ring is safe until W, then everyone within 200 of the middle is in all circles.
- Bodies on a ring of 5 leave gaps of about 230: it slows people down, it doesn't lock them in.
- 5 pillars close the ring's landing zone; 3 or 4 leave gaps.

## Against the roster (full combo, one target, everything hits, before Armor)
| | Muzilius (R + all standing + 2 stored) | Tanks (Kel / Flin / Raina) |
|---|---|---|
| Level 6, 0 Power | 420 | 475 / 395 / 352 |
| Level 11, 20 Power | 808 | 736 / 632 / 574 |
| Level 18, 40 Power | 1271 | 1107 / 969 / 797 |
| Rank 5 steady damage per s, 40 Power, no Haste | 43 | 94 / 102 / 71 |
The highest tank burst, paid for with setup (about 40 s to refill 5 pillars) and about half the steady damage.

## Small rules (all [C], filled in 2026-12-26 when Muzzy asked "do we have everything figured out?")
- Ranks: Q, W, E go to 5, R to 3 (levels 6 / 11 / 16). Levels 10 and 20 give no rank, so all is maxed at 19. Order: Q, then E, then W.
- Auras: exactly 50% Health = over. Reach shapers on both sides; the enemy side also reaches jungle creatures; never minions or towers. No bonus stat over its line = pillars have no aura.
- Q: holds 2 at every rank (what grows is how many STAND), starts the match with 2. Refills one at a time, also while the most are standing. 0.25 s cast. Allies under a landing are nudged aside, no damage, no slow. The 1 s between drops and E's 0.5 s don't shrink with Haste; the refill does.
- Pillars: seen by both teams, give no sight. Minions, creatures and towers ignore them. All crumble when he dies (his Health picks the aura side).
- W: instant, usable while moving. Widens every pillar on the map, also ones that land during it.
- E: instant, usable while moving. Uses the pillar nearest the cursor. A falling or flying pillar can't be exploded.
- R: 0.25 s cast, then he can move while they're up. Doesn't use his 2 held pillars. The free ones may go over the standing limit. Landing restarts each pillar's 60 s and its hits.

## Watch
- CC is now one aimed slow (the shockwave). Still no stun or root; if that's not enough, first knob = the slow's length.
- The slow makes the full combo easier to land while his burst is already the highest of the tanks: if too strong, lower E first.
- Weak before the first aura (about 10 min, earlier with a Health start).
- Steady damage may be too low to clear or lane.
- 5 pillars + W: the biggest swing in the kit, first knob = the per-pillar amounts, then W's time. Size x2 makes full stacks much easier to reach than the first draft (325-400).
- Teammates and minions can get stuck on pillars.

## Open questions for Muzzy
Holds 2 at every rank, or growing to 3? (Claude's pick: 2). Then how to test him first: playable sketch (Claude's pick) or the sim.
