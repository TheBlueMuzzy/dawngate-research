# Loadouts (spirit stones, sparks, passives) - from the game files

Date: 2026-12-22. Read-only research for the sim rebuild.

**Sources**
- `dg_scripts/ad_dump/PerkShape/PerkShape.json`: 88 stones (stats, sockets, passive modifier).
- `ad_dump/Shape.json`: 35 outlines plus `maxOwnable` per shape.
- `ad_dump/Gem/Gem.json`: 20 sparks.
- `dg_scripts/data.json` and `dis/modifier_*Perk*.txt`: the passive scripts (values plus Lua bytecode).
- `data/stones_final.json` and `data/spirit_stones.json`: what the sim uses today.
- `tools/sim.py`, `solver.py`, `page_stats.py`: how the sim uses them.

**Helper scripts** (in `.scratch/sim2/`)
- `dump_stones.py`: the full stone table.
- `cmp_passives.py` and `cmp_shapes.py`: the sim's shapes and sockets against the game's.
- `page_value.py`: per-cell price, the maximum of each stat on a page, and what each passive costs.
- `passive_vim.py`: what each passive is worth in vim.

**Vim prices used.** `notes/sim2/items_economy.md` did not exist yet when this was written, so these are fallback numbers.
- From `tools/items.py` VIM_PER_POINT: Power 38, Armor 21.1, MR 17, Haste 28, Health 3.8, Lifedrain 17 per 1%.
- Worked out here from advanced items:
  - Mastery 36 (Force)
  - Penetration 24 (Aggression)
  - Regen 3.4 per point per 5 s (Growth)
  - Move speed 68 per 1% (Motion)
- CDR about 40 per 1%. UNSURE: no item sells plain CDR, so this is 1% CDR read as about 1/coef Haste.
- Re-run `page_value.py '{"Power":..}'` with the economy helper's numbers when they land.

---

## 1. Board rules (all confirmed)

**The grid**
- 4 x 4 cells.
- Each cell splits into 4 quarter-triangles, so 64 quarters in all. Stones may cover any triangle.
- Stones turn in 90° steps and never flip. Mirror shapes (wedge a/b, L/J, S/Z) are separate stones.

**Owning limits**
- `maxOwnable` is set per shape in Shape.json:

| Shape | Max owned |
|---|---|
| Squares, small triangles | 16 |
| Wedges | 10 |
| Big triangles, dominoes | 8 |
| L3 | 5 |
| Bar4, L4, J4 | 4 |
| S, Z, arches | 2 |
| Each passive, Vigor, Bravery | 1 |
| Fervor | 2 |

- This matches the sim's `owned_in_screenshot`.

**Shape names**
- In the game files, the shape's `+0x14` value is its area in half-cells (adventurer 12 = 6 cells).
- The asset name says it too: `A8` = 8 half-cells = 4 cells.

**The sim's shapes match the game**
- All 15 stat-stone shapes and all 11 live passive shapes match the game exactly, checked quarter by quarter (`cmp_shapes.py`, `cmp_passives.py`).
- The passive socket colours match too.

**Activation rule**
- A stone's stats and passive count only when every socket holds a matching spark.
- "Any" (Combo) sockets take every colour.
- This comes from the tutorial. The data has `socketCategory` but no rule field, so the rule is engine-side.

**Several passives on one page are allowed**
- Muzzy checked this in the game (2026-12-19).
- The data agrees: each passive is `Unique` by its own name, so two different passives don't block each other.

## 2. Live passive names vs. internal asset names (watch out)

**The display names don't match the asset names.** These come from shape, area and sockets, which all match:

| Live name | Asset | Script (modifier) | Area / sockets |
|---|---|---|---|
| Ravager | **Berserker** | MediumPerk_FightPowerRamp | 4.5 / G G G any |
| Berserker | **Bravado** | MediumPerk_DamageReductionOnDamage | 6 / R R + 3 any |
| Hoplite | Bulwark | MediumPerk_ArmorToPower | 5 / G R + 2 any |
| Warden | Forcebubble | LargePerk_OutOfCombatShieldHandler | 7 / 5 R + 2 any |
| Outrider | Harrier | MediumPerk_SpeedWhenNotDamaging | 4 / G G + 2 any |
| Duelist | Resonance | LargePerk_MagicDamageOnSequentialHits | 10 / G G + 5 any |
| Rogue | Lurker | LargePerk_SneakAttack | 6 / 3 G + 3 any |
| Adventurer, Brawler, Reaper, Scavenger | same names | BushSpeed, DefensePerNearbyEnemy, BonusPowerOnKill, BloodiedEnemyMovementSpeed | 6 / 5 / 5.5 / 5.5 |

**Not live**
- Invigorate (HealOnCast, 10 + 1 per level heal on cast) is the "18th" passive. It was likely never live.
- Six lowercase stones were never released:
  - colossus: +23-58 basic damage, −30% attack speed
  - marauder: +4% attack speed per hit on the same target, up to 8 stacks
  - piledriver: every 4th basic attack pierces in a line for 26-100 + 15% Power
  - savant: −25% cooldowns for 1.5 s, every 20 s
  - spellweaver: shield of 25% of burst damage, cap 60 + 18 per level
  - vanguard: allies far from you take 8% less damage
- These are in the data only, so ignore them for guides.

## 3. Exactly what each live passive does (scripts)

L = shaper level.

| Passive | Exact rule from the script | Sim today |
|---|---|---|
| **Ravager** | Any damage you deal (camps included, self-damage excluded) starts a buff with 1 stack. +1 stack every 1 s, up to 10. Each stack = 0.6 + 0.1·L Power, so 7 at L1 and 26 at L20 (= 6 + L total). Each new hit resets a 3 s timer; with no hit for 3 s, everything is lost. | Linear ramp from 0 over 10 s. The game is front-loaded: 10% at the first hit, full at 9 s. The sim is about 0.5-1 stack low all the way. **Small undervalue.** |
| **Warden** | You get the shield (7% of max Health at that moment) at spawn and on revive. Any damage taken starts a 10 s timer, then a fresh full shield replaces the old one. Dealing damage doesn't matter. The shield doesn't expire. A change to max Health while no timer runs starts the timer (UNSURE what it does while the shield is up). | Adds a shield only when none is up, so a half-used shield stays half forever. The game refills it to full 10 s after the last hit. **Undervalues Warden in clears.** |
| **Hoplite** | Power += 10% of **total** Armor (base + items + page + buffs), updated whenever Armor changes. | Matches. |
| **Berserker** | Dealing damage to a **shaper** (not items, spells or self) gives 5% damage reduction for 2 s. | Matches. |
| **Brawler** | +(2.842 + 0.158·L) Armor **and** MR per enemy shaper inside 18 m (612 units), so 3.0 at L1 and 6.0 at L20. Recounted when enemies enter or leave. | Count of nearby shapers from knobs. No radius, but OK. |
| **Outrider** | +10% move speed. Lost on dealing or taking any non-self damage, then back after 5 s quiet. Active at spawn. | Matches, but the move-speed **soft cap is missing** (see sim gaps). |
| **Adventurer** | +8% move speed in tall grass, plus a separate +8% for **1 s after leaving** grass. | Spread over a 25% grass share. The 1 s linger is missing (tiny). |
| **Scavenger** | +10% move speed (refreshed for 1.5 s) while an enemy **shaper** you can see within 36 m (1224 units) is under 40% Health. Checked every 0.2 s. | No range or vision check (small). |
| **Reaper** | +30 Power for 10 s when a **shaper** dies and you are the killer or on the assist list. Flat, no level scaling. | Kills only. Assists are missing, so it is a lower bound. |
| **Rogue** | The Sneak Attack is ready at spawn, and again every time you are **not visible** to the enemy team (checked every 0.5 s; no 5 s charge, matching patch 30). Your next basic attack on a **player** deals 8.684 + 3.316·L + 10% Power magic damage (12 at L1, 75 at L20). | Once per gank. The game re-arms on every fog or brush break (small). |
| **Duelist** | Each on-hit applies a mark (max 3, 4 s). Damage per stack = 4.526 + 0.474·L + 3% Power magic (5 at L1, 14 at L20). The per-hit logic sits in `modifier_PerkTriggered_MagicDamageOnSequentialHits`, which is **missing from the extract**; the sim follows the tooltip. Uses `ShouldProcOnHit`, so it likely works on creeps too (UNSURE). | Tooltip model, all targets. |

## 4. Stat stones: the "price" of a cell

**The full stone table** is in `dump_stones.py`. All values match the sim (see audit_kits §6). The three socket fixes from that audit still stand.

**How a stone's stat budget works**
- One page unit per cell ≈ 0.7 Power, 1.3 Armor or MR, 9.2 Health, or 0.7 Haste. That is a square whose socket colour matches its own stat group.
- **Off-colour bonus:** the same stone with a socket of another colour gives about +15-23%. Power square 0.8, Armor 1.6, Health 11, Haste 0.8.
  - This is a tax on stacking one stat group: a matching socket would let you add the same group's spark.
- **Awkward-shape bonus:** bigger or odd shapes give more per cell.
  - Big triangle +21%; wedge +23%; small health triangle +15%.
  - Haste bar4 is 1.0 per cell, +43%.
  - The multi-stat 4-cell stones and Vigor are the densest.
- **Sparks:** about 1 socket per cell on most stones. Wedges have 0.67 per cell; Vigor, Bravery and Fervor 0.5. So **a page holds at most 16 sparks**, worth 15-21 vim each.

**Page prices vs. item prices.** These don't follow item prices. Per matching square cell at item prices:

| Stat | Vim per cell |
|---|---|
| Health | 35 |
| Armor | 27 |
| Power | 27 |
| MR | 22 |
| Haste | 20 |

- Pages are **cheap in Health** (1 Power = 13 Health on a page, 10 on items).
- Pages are **dear in Haste** (1 Power = 1 Haste on a page, 1.36 Haste on items).

**Best vim per cell, stone + best spark** (`page_value.py`):

| Stone | Vim per cell |
|---|---|
| Z4 Health + CDR | 74 |
| Vigor | 69 |
| Small Health triangle | 61-63 |
| L3 Health + Power | 63 |
| Speed J4 | 61 |
| S4 Power + Haste | 60 |
| J4 Armor + Haste, Power triangle (red) | 59 |

- Worst: Regeneration (13-17), the %-growth arches and the income stones (18-21, valued at 0 here), and Draining (25).
  - Draining is priced at the item Lifedrain rate; the sim values its sustain far higher in the jungle.

**One full page (no passive) ≈ 1,100 vim** of stats at item prices, about 2 starting purchases (start vim 500).

**Maximum of each stat on one page** (stones + sparks, no passive, ownership caps, exact solver):

| Stat | Max | Stat | Max |
|---|---|---|---|
| Power | 20.0 | Haste | 22.4 |
| Penetration | 13.3 | CDR | 16.4% |
| Mastery | 14.8 | Move speed | 10% (no MS sparks in the sim) |
| Lifedrain | 8% | Vim per 5 s | 5.1 |
| Health | 245 | XP | 10% |
| Regen per 5 s | 15.3 | Power % | 16% |
| Armor | 36.8 | Health % | 12.4% |
| MR | 36.8 | Armor % / MR % | 24.4% |
| | | Haste % | 34% |

**Five sparks are in the game data but not in the sim:**
- Lifedrain +0.3%
- Crit damage +2%
- Move speed +1.5% (blue)
- Out-of-combat speed +1
- XP +0.5%

They are not in the 2014-09 crafting list, so they were probably not sold (UNSURE). If the move-speed spark was sold, 16 of them = +24% speed: far the best spark (about 100 vim each vs. 21).

## 5. Passive value in vim for a jungle bruiser

**Base stats used:** Basko, Petrus and Salous share them (HP 515 + 77 per level, Armor 19 + 3.4 per level, speed 390). Freia, Desecrator and Viridian are within 5%.

**Items assumed:** L6 ≈ +200 HP and +18 Armor from items; L11 ≈ +600 HP and +50 Armor.

**Two columns:**
- "on" = what it is worth while it is working.
- "avg" = a rough jungle uptime.

| Passive | When it works | L3 on / avg | L6 | L11 |
|---|---|---|---|---|
| Ravager | any fight, **camps too** | 342 / 188 | 456 / 251 | 646 / 355 |
| Warden | each fight that starts after 10 s unhurt | 178 | 293 | 501 |
| Hoplite | always | 98 | 205 | 391 |
| Berserker | trading with shapers only | 134 | 220 | 377 |
| Brawler | per enemy shaper near | 126 | 144 | 175 |
| Outrider | walking (5 s after combat); capped +9.3% | 631 / ~220 | same | same |
| Adventurer | grass (+1 s) | 522 / ~80 | same | same |
| Scavenger | chasing a shaper under 40% | 631 while on | | |
| Reaper | 10 s after a takedown | 1140 while on | | |
| Duelist | +15-18 / 22 / 29 magic damage per basic attack at 3 stacks | ≈ that much "basic-attack Power" | | |
| Rogue | +19 / 29 / 45 damage once per stealth | ≈ nothing | | |

**What each passive costs in page stats** (same solver; stats given up vs. the best no-passive page, 1,094 vim):

| Passive | Cost (vim) |
|---|---|
| Outrider | 220 |
| Brawler | 261 |
| Ravager | 265 |
| Berserker | 308 |
| Adventurer | 310 |
| Hoplite | 321 |
| Rogue | 329 |
| Reaper | 346 |
| Scavenger | 371 |
| Warden | 397 |
| Duelist | 579 (10 cells) |

**Verdict for Basko, Desecrator, Freia, Petrus, Salous, Viridian (jungle):**
1. **Ravager.** The cheapest strong passive. It works on camps, so it is up for almost the whole clear, and it scales with level. It clearly pays its 265 cost from L3 in fights over about 5 s.
   - Best on Petrus, Salous and Basko, whose Power ratios are high.
2. **Duelist, for basic-attack shapers only** (Freia; Basko/Desecrator basic ratio 1.0 / 0.8).
   - +15 magic damage per hit at L1 ≈ 15 Power on basic attacks, for 580 vim of stats. That is worth it only if basic attacks are most of the damage.
   - Viridian (basic ratio 0.3): Duelist's flat damage is a big share of her basic hit, but most of her damage comes from abilities. UNSURE; needs a sim run.
3. **Warden.** Pays off from about L6, and in every fight that opens from out of combat: ganks, and the first hit on a camp. It is undervalued by today's sim (no refill to full).
4. **Outrider.** The cheapest passive (220). It is worth about 6-9% faster walking between camps, which is pure clear tempo, but the speed cap trims it.
   - Adventurer is the same idea at half the uptime.
5. **Hoplite** grows with Armor: weak early, good on tank builds late.
   - **Berserker** and **Brawler** only matter in shaper fights; skip them for clear-focused pages.
6. **Reaper, Rogue and Scavenger** are snowball or situational. Don't take them on a jungle page for maths reasons.

## Sim gaps (what's wrong or missing today)

1. **Warden shield doesn't refill to full** after 10 s quiet (the game replaces it). Undervalues Warden.
2. **Move-speed soft caps are missing:** above 415 → ×0.8; above 510 → ×0.5.
   - All speed passives (Outrider, Adventurer, Scavenger), the Speed stone and speed items are overvalued by about 7-20%.
   - Example: 390 × 1.1 = 429 → 426.
3. **Ravager ramp shape:** the sim's linear 0→100% over 10 s should be stacks = min(10, 1 + floor(seconds since first hit)).
4. **Reaper ignores assists.**
5. **Rogue arms once per gank,** but the game re-arms on every break of enemy vision (brush, fog).
6. **Adventurer** is missing its 1 s after-grass linger.
7. **Scavenger** has no 36 m range or vision check. **Brawler** has no 18 m radius (it uses a knob count).
8. **Duelist's per-hit script is missing** from the extract. The tooltip model is kept; whether it procs on creeps is UNSURE.
9. **Five sparks are not in sparks.json** (§4). Fine if they were never sold; the move-speed spark would change everything if it was.
10. **The % growth stones, Fortune (vim per 5 s) and Wisdom (XP %)** have no economic value in the solver unless the sim's score reacts to them.
    - Vim per 5 s should be valued as vim earned by time t (0.7 per 5 s = 8.4 per min ≈ 126 vim by 15:00).
    - XP % should be valued as levels sooner.
11. **Engine-side, unknowable from the Lua:** the order of % multipliers (is Hoplite's Power multiplied by Power %?), and how a Stacks modifier refreshes its duration (could Ravager's 3 s timer be refreshed by its own 1 s self-tick? The script's explicit ResetDuration-on-damage suggests not).

## How to value a page (concrete method for the new sim)

1. **Stats → vim.**
   - Page stat value = Σ stat × vim-per-point, using the item-economy price list (the same currency as items).
   - % stats = % × the expected total of that stat at the level being scored.
   - Vim per 5 s = vim it earns by that time.
   - XP % = the vim value of reaching levels earlier (sim-measured).
2. **Shadow-price check.**
   - The sim already measures marginal score per stat (`solver.py` step 1).
   - Divide by the marginal score per vim (give the sim +100 vim at the first back) to get a **sim vim price** per stat for that shaper and plan.
   - Where the sim price differs a lot from the item price (Lifedrain and Health in the jungle, for example), trust the sim price and report the gap. That gap is the shaper's "identity".
3. **Passives → vim.**
   - value = (sim score with it − score without, on otherwise-best pages) ÷ marginal score per vim.
   - Report it beside its **cost** = the stats it displaces (the table in §5: best no-passive page minus best page with it forced).
   - A passive earns its place when value > cost.
   - Do this per phase: first clear, L6, L11. Ravager and Warden change most with level.
4. **Exact page.**
   - Feed the sim prices (stats and passive value) into the existing MILP (`solver.py`). Keep its iterate-and-nudge loop, because the values depend on the page.
   - Score the final 3-5 pages in the full sim across permutations (first clear route × items).
5. **Report each page as:** "X vim of stats + passive worth Y vim (cost Z) = net".
   - This is the same currency as items, so a guide can say "this page = a free Resilience + Power at 0:00".
