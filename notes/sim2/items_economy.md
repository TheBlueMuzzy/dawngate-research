# Item economy: why every item costs what it costs

Written 2026-12-22 for the sim2 rebuild. Prices are from the final patch (37.1) game files.
- Data: `.scratch/dg_scripts/items_game.json`; passive mechanics: `.scratch/dg_scripts/audit_items.md`.
- Scripts: `.scratch/sim2/item_economy.py` (all tables below) and `.scratch/sim2/roundness.py` (soft-stat check).
- Vim = gold. "Power-eq" = vim ÷ 30, i.e. how many points of Power the same vim would buy.

## Headline
- The user's hunch is right. Advanced and Legendary prices are **stats × a fixed vim rate + a passive budget**. There is no recipe fee and no tier bonus.
- Eight pure-stat items cost exactly their stat value, at 100%: Clarity, Motion, Aggression, Consumption, Force, Growth, Supremacy and Fluidity.
- Passive budgets come in **steps of 150 vim (= 5 Power)**. This shows clearly on every item made only of "hard" stats (Power, Haste, Mastery, Penetration, Move speed).
- **The game has its own vim table inside Basko's kit** (Underdog, `modifier_Enforcer_Passive` and `_Buff`). It is *not* the final price table; see "Is Basko's table the designers' price table?" below. Use it for Underdog only.

## 1. Vim per stat point

| Stat | Vim per point | How it was found | Confidence |
|---|---|---|---|
| Power | **30** | Supremacy 90 P = 2700. Clarity/Fluidity/Force/Aggression/Destruction all close exactly with 30 | exact |
| Haste | **30** | Clarity 30 H = 900. Motion, Fluidity | exact |
| Mastery | **60** | Force 30 P + 10 M = 1500 | exact (one item, but every Mastery item then lands on the 150-vim grid) |
| Defense Penetration | **40** | Aggression 30 P + 15 Pen = 1500. Destruction's +30 Pen passive is priced at exactly 30 × 40 | exact |
| Move speed % | **60 per 1%** | Motion 20 H + 5% = 900. Fluidity 35 H + 15 P + 10% = 2100 | exact |
| Lifedrain | **45 per 1%** | Consumption 35 P + 10% = 1500 | one item. UNSURE ±5 |
| Health | **2.0** | Best fit. Under 2.57 because Vigor's passive can't be negative. Hostility (aura priced as its stats) gives 2.14. At 2.0 every Health item's passive lands on round steps | fitted. UNSURE: 2.0–2.5 |
| Health regen (per 5 s) | **18** | Growth closes exactly at Health 2.0 | one item. UNSURE: 13–18 |
| Armor | **15** (range 15–21.6) | Integrity's 55 Armor for 900 caps it at 16.4. Desire (no passive) needs 21.6. 15 is the highest round value that leaves no item with a negative passive | **UNSURE** |
| Magic Resist | **10** (range 10–17) | Conviction (200 HP + 35 MR for 900) caps it at about 14. Resolve agrees. 10 gives round passives everywhere | **UNSURE** |

How well it fits:
- Pure-stat Advanced/Legendary items come out at 100% of price. The one exception is Desire, at 86% when Armor = 15.
- On the items that have only hard stats plus a passive, the passive budget is a multiple of 150: Command 300, Control 450, Inspiration 300, Abolition 300, Energy 150, Impulse 900, Rage 1200, Chaos 600, Conquest 750, Duress 1650, Pursuit 600, Destruction 1200, Finesse 1200, Ruin 1200, Wisdom 1200, Potency 600, Divinity 450, Resonance 450, Dominance 600, Insight 2250. Assimilation's 650 is the one outlier, so Lifedrain may really be 40 or 50.
- **Basic items don't follow the rule.**
  - Power: 10 P for 380 is 79% efficient (a 27% premium).
  - Time: 15 H for 420 is 107% (a bargain).
  - The other basics are mostly passive: Hunger is 67% passive (Life Leech ≈ 310). Will's Void ≈ 140, Resilience's Toughness I ≈ 110, Life's Consume I ≈ 90.
  - Basic prices look hand-set for first-back timing, not formula-set.

### Is Basko's Underdog table the designers' price table?
- **No. At best it's an older version of it, and only partly.**
- What it is: Underdog multiplies each stat by these rates and boosts whichever comes out biggest. The rates are in the script data of `modifier_Enforcer_Passive` and `modifier_Enforcer_Passive_Buff`.
- How it compares with final prices:

| Stat | Basko table | Fitted from final prices | Ratio |
|---|---|---|---|
| Power (total) | 32.5 | 30 | 1.08 |
| Haste (total) | 33 | 30 | 1.10 |
| Health (bonus) | 2.6 | 2.0 | 1.30 |
| Armor (bonus) | 22 | 15 (up to 21.6) | 1.0–1.47 |
| MR (bonus) | 22 | 10 (up to 17) | 1.3–2.2 |
| Lifedrain (per 1%) | 150 | 45 | 3.33 |

- Power, Haste, Health and Armor sit about 8–30% above final prices, in roughly the same proportions. That fits a table taken from an *earlier* price list (before 37.1 "normalised" prices into bands) and never updated.
- MR and especially Lifedrain are far off. Priced at 150 per 1%, Consumption would be worth 2638 vs its 1500 price; Desire 2075 vs 1200. So Lifedrain at 150 is a deliberate **weight** (it makes the rarely-built "Hunger" pick reachable), not a price.
- Checked against items: Basko's table puts Will at 129% of price, Conviction 143%, Integrity 134%, Consumption 176%, Desire 173%. No designer would price items like that, so it isn't the live shop rule.
- For the sim: use the Basko table **only** to decide which stat Underdog boosts, and STAT_VIM below for everything else.

## 2. The pricing rule per tier
- **Patch 37.1 snapped prices to bands** (data/stats_and_economy.json):
  - Advanced: 900 / 1200 / 1500
  - Legendary: 2100–3600 in steps of 300
  - Stats and passive size were then fitted inside the band.
- **Price = Σ(stat × rate) + passive budget**, the same rate at Advanced and Legendary. You pay nothing extra for upgrading and get no bonus for completing.
  - Unlike LoL, a finished item is *not* more stat-efficient than its parts.
- How much of the price is stats, on average (Health 2, Armor 15, MR 10):

| Tier / band | Stat share of price | Read |
|---|---|---|
| Advanced 900 | 89% | "early" items: mostly stats, small passives |
| Advanced 1200 | 69% | utility passives (Brilliance, Tenacity, Frost, Transfusion) |
| Advanced 1500 | 86% | stat-heavy |
| Legendary 2100 | 83% | cheap legendaries, little passive |
| Legendary 2400–3300 | 61–68% | about a third of the price is the passive |
| Legendary 3600 (Dominance) | 83% | |

- **Some passives are priced as the stats they give:**
  - Guard Break = 30 Pen = 1200
  - Ablative Armor = 25 Power = 750
  - Violence Aura ≈ 15 P + 10 M = 1050 (fit 1080)
  - Rising Hunger = 35 Power = 1050. Its Lifedrain part is free.
  - Enlightenment = 1200 = 20% of 200 Power, so it breaks even at 200 total Power.
- **Some passives are priced at 0:** Mortal Strike (Pain, Corruption) and Spirit Walk (Fluidity). They are bonuses on stat-priced items.
- **An upgrade can drop its component's passive, with no refund.** In those cases the legendary is still priced on its own stats and passive:
  - Command's Surge is lost in Supremacy, Wisdom and Justice.
  - Energy's Shock is lost in Chaos, Potency and Resonance.
  - Pride's Blaze is lost in Glory.
  - Purity's Transfusion is lost in Harmony and Pestilence.
  - Control's Frost I is lost in Pursuit.
  - Resolve's Shield Wall is lost in Hope and Empathy.

## 3. Passive vim values and a jungle read
- "Vim" is the designers' price of the *new* passive: item price − stat value − any passive carried over from the component.
- Ranges in brackets come from the Armor/MR/Health uncertainty.
- Creature scale for reference: a major camp creature has 1350 HP (+125 per level). Creatures deal physical damage with basic attacks.
- Jungle reads are hand estimates at mid game (about 100 Power, 2000–2700 HP).
- Verdict: **GOOD** = worth more than its price to a jungler, FAIR, POOR = paying for something clears never use.

### Legendary passives (highest vim first)
| Passive (item) | Vim | Power-eq | What it does | Jungle verdict |
|---|---|---|---|---|
| Eagle Eye + Puncture (Insight) | 2250 | 75 | +20% basic range, +10% basic damage as true damage | POOR. The priciest passive in the game, and range is near useless vs creatures |
| Consume III + Endless Bounty (Prosperity) | 1950 (1450–1900) | 65 | +25 HP/3 Armor/2 MR every minute for 10 min (≈1150 vim at full), heal on nearby deaths | FAIR if bought early. Bounty takes 10 min to pay out |
| Avatar (Hope) | 1700 (1000–1600) | 57 | Under 50% HP: +50% Armor/MR, 10% DR, 3–6 s, 30 s cooldown | POOR for clears (rarely triggers). Gank/teamfight item |
| Devotion Aura (Devotion) | 1575 | 52 | +15 Armor/MR to you and allies, ally heal | POOR (support) |
| Windstrike Aura (Furor) | 1550 | 52 | 25% chance of an extra 50%-damage basic, for you and allies | POOR–FAIR. Only ≈ +12.5% basic damage for yourself, but on-hit items fire again |
| Symbiosis (Harmony) | 1450 | 48 | Ally regen + your cooldowns from allies' damage | POOR (support) |
| Arcane Aegis (Faith) | 1400 (1000–1500) | 47 | Magic-only shield, 25 every 3 s up to 375 | POOR for clears (creatures are physical) |
| Netherbind (Duress) | 1350 | 45 | Root on the 3rd constrict, shapers only | POOR for clears, strong in ganks |
| Blazing Aura (Glory) | 1300 (800–1250) | 43 | 20 + 1.5% max HP magic damage per second, around you | **GOOD** for tank junglers: ≈50–60 AoE damage per second at 2000–2700 HP |
| Consume III + Juggernaut (Rampancy) | 1300 (1000–1300) | 43 | Power = 1.5% max HP | FAIR: 2500 HP → 37 P ≈ 1125 vim. Grows with Health |
| Furious Assault (Rage) | 1200 | 40 | Ignore 50% of *bonus* Armor/MR | POOR vs creatures (0 bonus). UNSURE: their per-level defences may count as bonus |
| Guard Break (Destruction) | 1200 | 40 | +30 Penetration | FAIR (priced exactly as stats) |
| Exploit Weakness (Finesse) | 1200 | 40 | +20 per basic, and up to +25% *all* damage on the target | **GOOD** vs buffs and Parasite (single target, long fights) |
| Giant Killer (Ruin) | 1200 | 40 | +20 + 2% max HP (≤225) + 8% bonus HP per basic | **GOOD** on big camps (≈47+ per hit on a 1350-HP creature), weak on small creatures |
| Enlightenment (Wisdom) | 1200 | 40 | +20% total Power | POOR early (100 P → 20 P = 600 vim), FAIR from 200 Power |
| Consume III + Cornered Beast (Defiance) | 1200 (700–1200) | 40 | Under 25% HP: Q/W/E reset, +50% CDR | FAIR. Clears rarely go under 25% |
| Hellfire (Vengeance) | 1150 (700–1100) | 38 | Burn on basics, and a 75 + 0.3 P nova every 3rd hit | FAIR–GOOD for multi-creature camps |
| Plague Host (Pestilence) | 1150 | 38 | Ally buff | POOR (support) |
| Collateral Damage (Fate) | 1100 | 37 | Basics throw 3 shards at 40% to nearby enemies. Shards fire on-hit items | **GOOD** on 3–4 creature camps |
| Fast Forward (Zeal) | 1100 | 37 | −0.25 s on every cooldown per basic vs creatures (R too) | **GOOD** for ability junglers who auto between casts |
| Frost II (Inevitability) | 1100 (800–1100) | 37 | Slows on damage | POOR for clears, good in ganks |
| Last Stand (Valor) | 1100 | 37 | Up to +40 Power at low HP, a 350 shield under 30% | FAIR |
| Violence Aura (Hostility) | 1080 | 36 | +15 Power and +10 Mastery to you and allies | FAIR (priced as stats; allies are a bonus) |
| Power Lock (Subjugation) | 1075 (450–950) | 36 | −10 Power and −10% damage dealt on the target | FAIR. Cuts creature damage by 10% and more |
| Rising Hunger (Voracity) | 1050 | 35 | 5 stacks on basics: +35 P and +5% Lifedrain | **GOOD**: priced as the Power only. The Lifedrain is free, and stacks stay up in clears |
| Mage Slayer (Retribution) | 1050 | 35 | Stores 10% of magic taken, released on your basic | POOR for clears |
| Life Link (Empathy) | 1050 (0–850) | 35 | Takes 10% of allies' damage | POOR (support) |
| Ashborn (Rebirth) | 1000 (800–1100) | 33 | Under 30% HP: heal 30% max HP over 5 s, 120 s cooldown | FAIR safety for an invade |
| Soul Master (Strife) | 1000 (850–1000) | 33 | Per kill: geometric HP/Power, up to 600 HP / 50 P | **GOOD**: 100 kills ≈ 236 HP + 20 P (≈1060 vim), 200 kills ≈ 1700 vim |
| Zealous Charge (Impulse) | 900 | 30 | 450-unit dash to shapers | POOR for clears, gank tool |
| Spirit Burn (Decay) | 850 | 28 | Ability hits burn 6% max HP over 3 s (≤320 vs creatures), and re-hits refresh it | **GOOD** for AoE ability junglers (Basko W): 81 per creature per 3 s at 1350 HP |
| Contempt (Betrayal) | 850 | 28 | +40 magic damage per basic | FAIR–GOOD for fast attackers |
| Power Overwhelming (Justice) | 800 | 27 | After an ability: +10% P, +20% H/M, +10% move speed (near-permanent) | **GOOD**: at 100 P / 60 H / 20 M that's ≈900 vim of stats plus 10% move speed (≈600) |
| Ablative Armor (Preservation) | 750 | 25 | +25 Power until enemy shapers hit you | **GOOD** for clears: a flat 25 P (exact price) that creatures can't strip |
| Lockdown (Adamance) | 750 | 25 | AoE slow after 5 shaper physical hits | POOR for clears |
| Blood Fever (Passion) | 750 (400–700) | 25 | 15% Lifedrain on abilities (one third on AoE) | FAIR |
| Toughness III (Order) | 750 (150–600) | 25 | Basic damage taken −20% | **GOOD**: creatures only basic-attack, so clear damage −20% |
| Commanding Presence + Unstoppable (Influence) | 680 | 23 | Ally move speed, slow resistance | POOR |
| Undying Storm (Assimilation) | 650 | 22 | Heal on shaper takedown | POOR for clears |
| Zephyr Aura (Grace) | 650 | 22 | Move speed on takedowns | POOR for clears |
| Subdue (Equilibrium) | 600 (70–500) | 20 | −10 Power and −30% attack speed on the target | **GOOD**: −30% creature attack speed ≈ −30% damage taken |
| Despair Aura (Oppression) | 600 | 20 | −15 MR to nearby enemies | FAIR for magic damage |
| Chain Lightning (Chaos) | 600 | 20 | 75 + 10% of the damage to 4 targets every 6 s | GOOD on camps |
| Stormcall (Potency) | 600 | 20 | Single-target ability: 20 + 0.5 P + 5% max HP (≤320), 6 s cooldown | GOOD vs buffs and Parasite |
| Relentless (Pursuit) | 600 | 20 | Move speed on damage | POOR for clears |
| Unshakable (Momentum) | 600 | 20 | CC shield every 30 s | POOR for clears |
| Obliterate (Dominance) | 600 | 20 | +50% crit damage | FAIR with 40+ Mastery |
| Swift Recovery (Stability) | 550 | 18 | Move speed after CC | POOR |
| Aftermath (Conquest) | 450 | 15 | Next basic after an ability: +70 + 1.2 P (3 s cooldown) | **GOOD**: at 100 P that's 190 every 3–4 s, worth far more than 15 P |
| Prodigy (Divinity) | 450 | 15 | +7.5% overload | GOOD *if* the unit is percentage points: equal to 15 Mastery = 900 vim. UNSURE |
| Static Discharge (Resonance) | 450 | 15 | 15 + 0.1 P per basic, and the arc hits 50% of the basic | GOOD on camps |
| Sundering Strikes (Judgement) | 400 (250–400) | 13 | −5% Armor/MR per stack, up to 4 | GOOD: −20% creature Armor, cheap |
| Desperate Thirst (Ambition) | 375 (200–350) | 12 | Up to 30 Haste and 10% Lifedrain at low HP | FAIR |
| Vital Blessing (Creation) | 360 | 12 | +30% healing (regen UNSURE) | FAIR for sustain junglers |
| Wellspring (Vibrance) | 340 (100–550) | 11 | Regen × (1 + missing HP %) | FAIR |
| Mortal Strike (Pain, Corruption) | 0 | 0 | −50% healing on the target | free (gank only) |
| Spirit Walk (Fluidity) | 0 | 0 | Walk through units | free |

### Advanced and Basic passives
| Passive (item) | Vim | What it does | Jungle verdict |
|---|---|---|---|
| Transfusion (Purity) | 700 | Heals the lowest ally 30 HP every 15 s | POOR |
| Will Thief (Balance) | 600 | ±3 MR a stack | POOR for clears |
| Frost I (Control) | 450 | Small slows | POOR for clears |
| Blaze (Pride) | 450 | 30 magic over 3 s per basic, 3 stacks | FAIR |
| Tenacity (Freedom) | 350 (175–325) | −30% CC duration | none in clears |
| Shield Wall (Resolve) | 350 (0–270) | Under 50%: +35 Armor/MR for 4 s | FAIR |
| Life Leech (Hunger) | 310 | Heal 5 every 0.5 s when dealing damage | **GOOD**: ≈10 HP/s in combat, more than most items' regen |
| Surge (Command) | 300 | +10% Power for 4 s after an ability | FAIR–GOOD for spell-weavers |
| Brilliance (Inspiration etc.) | 300 | −10% *spellbook* cooldowns (Vanquish 75 → 67.5 s) | FAIR. About one extra Vanquish every 11 minutes |
| Precision (Abolition) | 300 | +20 per basic | **GOOD**: worth 20 P on basics for a 1.0-ratio shaper (Freia, Petrus), 25 P for 0.8 (Desecrator) |
| Inner Peace (Discipline) | 300 | −10 target Power | small vs creatures |
| Vanguard (Form) | 300 | +10% of your Armor on each ability hit (one third on DoTs) | FAIR. At 100 Armor, +10 per hit |
| Consume II (Vigor) | 200 | 66% chance to heal 7 (×2 melee) on nearby deaths | small |
| Shock (Energy) | 150 | 20 + 0.5 P every 10 s | FAIR (cheap) |
| Soul Collector (Might) | 150 | +4 HP / +0.5 P per kill, up to 30 | **BEST BUY**: full stacks = 120 HP + 15 P ≈ 690 vim for a 150 price, and a jungler fills it in about 2 clears. It also carries into Strife/Decay |
| Fervor (Conviction) | 150 | 40 HP over 10 s when a shaper hits you | gank only |
| Void (Will) | 140 | −10% magic damage (max 10 a hit) | gank only |
| Toughness I (Resilience) | 110 | −3 per basic hit | GOOD in clears (many small creature hits) |
| Consume I (Life) | 90 | small heal on deaths | small |
| Toughness II (Integrity) | 75 (−290 to 0) | −10% basic damage taken | **BEST BUY**: a big clear-damage cut for almost free; Integrity's stats alone may cover its price |

### Good buys for a jungler (more value than price)
- **Might** (Soul Collector), **Integrity/Order** (Toughness vs creature basics), **Equilibrium** (−30% creature attack speed).
- **Abolition/Conquest** (Precision + Aftermath), **Voracity** (free Lifedrain), **Justice**, **Preservation** (Ablative can't be stripped by creatures).
- **Strife** after 100+ kills, **Decay** for AoE kits, **Glory** for tanks, **Fate/Chaos/Resonance** on multi-creature camps.
- **Hunger** as a start (Life Leech ≈ 10 HP/s in combat).

### Poor buys for clears (paying for shaper-only effects)
- Insight, Rage (unless creature level-ups count as bonus defences), Duress, Furor, Hope, Faith, Retribution.
- Support items: Devotion, Harmony, Pestilence, Purity, Empathy.
- Gank utility: Impulse, Pursuit, Momentum, Stability, Frost items, Will Thief items.
- The vim in these is still real value in ganks and fights. A full-game sim must price that separately (4D).

## 4. Proposal for the sim
**A. One vim table for stats** (replaces `VIM_PER_POINT` in tools/items.py, which used basic-item prices: Power 38, Health 3.8, Lifedrain 17 per 1%):
```python
STAT_VIM = {            # vim per point, final-patch item prices
    "Power": 30, "Haste": 30, "Mastery": 60, "Penetration": 40,
    "MoveSpeed_pct": 60,   # per 1%
    "Lifedrain_pct": 45,   # per 1%
    "Health": 2.0, "HealthRegen": 18,
    "Armor": 15, "MagicResist": 10,   # UNSURE: Armor 15-21.6, MR 10-17
}
```

**B. Underdog must use the game's own table, not item prices** (`modifier_Enforcer_Passive` / `_Buff` data):
```python
UNDERDOG_VIM = {"Health": 2.6, "Armor": 22, "MagicResist": 22,
                "Power": 32.5, "Haste": 33, "Lifedrain_pct": 150}
# Health/Armor/MR use BONUS values (above base); Power and Haste use TOTAL values.
# Lifedrain is the attribute x100 (percent) x 150.
```
- Effect: 10% Lifedrain counts as 1500. That beats about 46 Power.
- So a Basko with Consumption/Voracity/Desire can get Lifedrain from Underdog more often than the current sim thinks.
- The current `underdog_stat` (items.py) uses item prices and overrates Health (3.8 vs 2.6). Cross-check with the kits audit before changing it.

**C. A passive price table** (section 3) as `PASSIVE_VIM[name]`. Use it only as the *designers' price*, never as a value on its own.

**D. Stat-equivalent of a passive. The sim should measure it, not trust the price:**
1. Run a clear (or a duel / buff fight) with the item.
2. Run it again with the item's stats only (passive switched off).
3. Run it a third time with stats plus +10 Power.
4. realised_vim = (gain from passive ÷ gain from +10 Power) × 300.
5. passive_efficiency = realised_vim ÷ PASSIVE_VIM. item_efficiency = (stat vim + realised_vim) ÷ price.
- Do this per shaper and per buy time (8 / 14 / 20 min), because Enlightenment, Juggernaut, Soul Master and Prosperity grow with time or stats.
- Rank buys by item_efficiency; break ties on Power-eq ÷ price.
- For gank/fight-only passives (slows, CC shields, auras), a clear sim gives 0. Keep a separate "fight value" knob, defaulting to PASSIVE_VIM × 0.5 for a jungler (a guess, tune later).

**E. Path cost.**
- A component's passive counts while you hold it, but is sometimes lost on upgrade (Surge, Shock, Blaze, Transfusion, Frost I, Shield Wall), with no refund.
- Sell-back is 50%, so a wrong basic costs half its price.

## Open questions (UNSURE)
- **Armor and MR rates.** Prices only box them in (Armor 15–21.6, MR 10–17).
  - MR items (Will, Conviction, Resolve) look like bargains at any rate near Basko's 22.
  - Possible fix: pre-37.1 prices (patch notes on Wayback, which can't be fetched from this machine) and a fit across patches.
  - The same would test whether Basko's table is the old price list.
- Lifedrain (45) and Regen (18) each rest on one item.
- Divinity's overload unit (7.5% vs 7.5 points) changes Prodigy from 450 to about 900 in real value.
- Rage vs creatures: do per-level creature defences count as "bonus"? This changes Rage from POOR to GOOD.
- The jungle reads in section 3 are hand estimates. The sim's A/B runs (4D) should replace them.
