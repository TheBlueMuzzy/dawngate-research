# Enemy damage mix (physical vs magic) a jungler faces

Written 2026-12-22 by the research helper (dg-mix-research). Replaces the sim grid's guess (70/50/30% physical, equal weights).
Scratch scripts: `~/Documents/dev/.scratch/dawngate-mix/` (seats.py, hash.py, kit.py, analyze.py, sens.py, table.py, wb.py).

## The answer
- Recommended grid (share of enemy SHAPER damage that is physical):
  - **75% physical, weight 0.35** = physical-heavy team (one magic shaper)
  - **55% physical, weight 0.40** = mixed team (two magic shapers)
  - **45% physical, weight 0.25** = magic-heavy team (three or more magic shapers)
- Weighted mean = 59.5% physical. The old grid's mean was 50%, and its 30% case never showed up in any team found (lowest: 41%).
- The 90% from match 3 is NOT the enemy shapers' mix: it counts jungle creatures, minions and towers too (see below).

## Why the 90% misleads
- accounts.db, match 3, Muzzy's seat: damageTaken 25,766 = physical 23,095 + magic 2,670; **12,005 of it came from NPCs** (damageTakenFromNpcs), 13,760 from shapers.
- If NPC damage is all physical (jungle creatures and minions hit with basics; UNSURE for towers), shaper-only damage was 11,090 physical vs 2,670 magic = **81% physical**.
- The same sum for the other matches: match 1 = **53%**, match 2 = **49%** (shaper-only). All three matches together: 57%.
- Cross-check: match 3's enemy team (Mikella, Renzo, Vex, Amarynth, Freia) scores 81% from the kit table too, so the method lines up.
- For the sim: creature damage is already modelled by the camps; the grid should only cover enemy shapers.

## Evidence, strongest first
1. **His own matches** (first-hand; B:\Dawngate\data\accounts.db, tables match_seats.stats/noun; read-only)
   - Shapers per seat decoded: `noun` = FNV-1 32-bit hash of the lower-case `<code>.noun` name (artificer.noun = 1571336350 = Petrus). Code names -> real names from B:\Dawngate\data\content.json `shapers[].title`.
   - Match 1 enemies: Vex, Desecrator, Mikella, Zeri, Freia. Match 2: Nissa, Desecrator, Vex, Cerulean, Freia. Match 3: Mikella, Renzo, Vex, Amarynth, Freia.
   - Shaper-only damage he took: 53% / 49% / 81% physical (NPC-all-physical assumption, UNSURE).
   - Caveat: these are bots. The bot draft follows the game's own 5-slot plan (B:\Dawngate\logs\hosts\3\dgsim.log, line "Tuning.BotPlan"): [carry/ranged] [mage or magical assassin] [tank or melee support] [ranged support] [bruiser or physical assassin], drawn from only ~11 shapers with bot profiles. So his matches show the bot pool, not the 2014 player meta.
   - Each bot's own damage split (damageDealtPhysical/Magical, all targets) agrees with the kit estimates below: Desecrator 19-23% physical, Amarynth 24-30%, Zeri 36%, Mikella 86-99%, Nissa/Cerulean/Raina/Renzo 98-100%.
2. **Real 2014 end-of-game scoreboards** (archived Dawnscout game pages; solo-queue games, blind pick)
   - 4 games, 8 teams, Dec 2013 - Feb 2014: https://web.archive.org/web/20140108082007/http://dawnscout.com:80/Game/36028797020922884 · https://web.archive.org/web/20140109222002/http://dawnscout.com:80/game/36028797021007722 · https://web.archive.org/web/20140303193259/http://www.dawnscout.com:80/Game/36028797021145387 · https://web.archive.org/web/20140312022126/http://www.dawnscout.com:80/Game/36028797021451415
   - Team mixes (kit table, equal weight per shaper): 41, 41, 52, 52, 55, 66, 69, 83% physical. Mean 57%.
   - 22 of the 40 picks were magic-main shapers (counting Voluc as mixed/magic). Most picked: Nissa 4, Amarynth 4, Voluc 3, Fenmore 3, Mikella 3, Faris 3.
   - Only 8 teams: a small sample (UNSURE as a rate), but they are real player drafts.
3. **How a 2014 team was built** (several sources agree)
   - r/dawngate, Feb 2014: "the typical setup is just 2-1-2, with at least one carry and at least one mage"; another reply: "one lane with adc-support/tank and then a mage/assassin with a support/tank in the other lane. And then a jungler." https://web.archive.org/web/20140226013116/http://www.reddit.com/r/dawngate/comments/1ywhhy/what_is_the_current_meta/
   - Same thread: "there is still physical and magical damage where mages deals magical and adc's deal physical damage"; "Hopefully my team has physical, magical damage, CC/front line and a jungler."
   - MOBA-Champion tier list (April 2014, "for the statistics ... visit our Dawnscout Statistics page") splits shapers into exactly those slots: Jungle, Melee DPS, Melee Tank, Mage/Assassin, Support, Ranged Carry. https://web.archive.org/web/20140726044250/http://www.moba-champion.com:80/tierlist/
   - The game's own bot plan (above) uses the same 5 slots.
   - That standard team, using the tier 1-2 shapers of each slot: jungle 93%, ranged carry 98%, support 36%, mage/assassin 20%, melee 87% -> **67% physical**. Supports the 75% case getting the biggest-but-one weight.
4. **Competitive play, mid/late 2014**
   - Aug 2014 tier list by a top-team player (Band of Baddies), "at the highest level of dawngate competitive play currently with picks/bans in mind": lane tier 1 = Mina, Dibs, King of Masks, Amarynth (all magic); jungle tier 1 = Kahgen, Basko, Salous (all physical). https://web.archive.org/web/20140823231406/http://www.reddit.com:80/r/dawngate/comments/2e3dce/a_real_tier_list_for_dawngate
   - One player's opinion (the thread argues about it), but it shows strong teams ran 2-3 magic laners: the reason the magic-heavy case stays at 0.25.
   - June 2014, a tournament player (FDaT): Marah "banned essentially 100% of the time" in scrims and tourneys; Desecrator "high priority"; Mina "Delivery Systems" with Faris, Kindra, Varion. https://web.archive.org/web/20140726132936/http://www.reddit.com:80/r/dawngate/comments/29gkb2/the_lack_of_meaningful_balance_changes_for
   - Official Race to the Gate recap (Oct 2014) names picks: Voluc x2, Faris x2, Zalgus x2, Mikella x2, Kensu x2, Dibs x2, Desecrator, Ashabel, Viridian, Varion, Flin, Vex. Partial drafts only. https://web.archive.org/web/20141105065621/https://www.dawngate.com/news/detail/race-to-the-gate---tournament-recap_32044

## How each shaper's split was worked out
- Source: data/shapers_A-K.json, data/shapers_L-Z.json (ability descriptions, "physical damage" / "magical damage" / "true damage").
- Basic attacks counted as physical (the bots' measured splits agree: even mages deal 20-35% physical).
- Share of a shaper's damage from basics (UNSURE, a rough guess): ranged carry 60%, carry bruiser 45%, ability bruiser / assassin 30%, tank / melee support 25%, mage / ranged support 15%.
- The rest is split evenly across the abilities that deal damage, by type.
- Each shaper in a team counts the same (equal weight). Check: weighting carries and mages 1.3x and tanks/supports 0.7x moves the 8 live teams by -4 to +8 points; the mean barely moves (57% -> 58%).

## How the 3 mixes were set
- Pool: the 8 live teams + his 3 enemy teams (shaper-only figures) = 11 teams: 41, 41, 49, 52, 52, 53, 55, 66, 69, 81, 83.
- Physical-heavy (65%+): 4 teams, average 75% -> **75%**, 4/11 = 0.36 -> **0.35**.
- Mixed (50-64%): 4 teams, average 53% -> rounded to **55%**, 0.36 -> **0.40** (the standard 2014 team sits between this and 75%).
- Magic-heavy (below 50%): 3 teams, average 44% -> **45%**, 0.27 -> **0.25**.
- Solid: the shaper-only figures from accounts.db, the 8 scoreboards, the bots' measured splits.
- Estimates (UNSURE): basics share per class; NPC damage being all physical; equal weight per shaper; 11 teams is a small sample, so the weights are rounded, not exact.

## Could not find
- Pick rates or ban rates. Dawnscout's Statistics page (https://web.archive.org/web/20140726092607/http://www.dawnscout.com:80/Statistics) loads its table by script, so the archive holds an empty table; its note says data froze on April 1st, 2014.
- Full tournament drafts. The DGSL used dawnscout.com/draft screenshots emailed to the league (https://web.archive.org/web/20140728005549/http://www.reddit.com:80/r/dawngate/comments/2belbn/the_dgsl_season_2_championships_are_approaching/); none found online. The Race to the Gate VODs were not watched.
- Live reddit and the Reddit archive APIs: reddit.com search blocked automated requests; arctic-shift returned "Technical difficulties"; pullpush sits behind a Cloudflare check. Only archived thread pages were used.
- The Internet Archive was briefly "Temporarily Offline" mid-session; retries worked.

## Shapers: damage type, popularity, his matches
| Shaper | Main type | Est. physical share (kit) | Bots measured (his matches) | Dawnscout 2014 games (of 40 picks) | MOBA-Champion Apr 2014 | r/dawngate Aug 2014 comp. tiers | Race to the Gate Oct 2014 | His matches (enemy/ally) |
|---|---|---|---|---|---|---|---|---|
| Amarynth | Magic | 15% | 24-30% | 4 | Mage/Asn T1 | Lane T1 | - | 1/2 |
| Ashabel | Magic | 15% | - | 0 | - | Lane T3 | named 1x | - |
| Basko | Physical | 83% | - | 0 | - | Jg T1, Lane T4 | - | - |
| Cerulean | Physical | 100% | 98-99% | 1 | Jg T2, MeleeDPS T1 | Jg T3, Lane T3 | - | 1/1 |
| Desecrator | Magic | 25% | 19-23% | 1 | Jg T3, Tank T2 | Jg T3, Lane T4 | named 1x | 2/1 |
| Dibs | Magic | 15% | - | 2 | Sup T1 | Lane T1 | named 2x | - |
| Faris | Magic | 30% | - | 3 | Jg T3, Mage/Asn T2 | Jg T2, Lane T2 | named 2x | - |
| Fenmore | Magic | 15% | - | 3 | Mage/Asn T2 | Lane T5 | - | - |
| Flin & Sgt. Buttersworth | Physical | 100% | - | 0 | - | - | named 1x | - |
| Freia | Physical | 100% | 93 (+7 true)% | 2 | Jg T2, MeleeDPS T2 | Jg T3, Lane T5 | - | 3/0 |
| Kahgen | Physical | 100% | - | 0 | Jg T2, Tank T2 | Jg T1, Lane T5 | - | - |
| Kel | Physical | 100% | - | 0 | Jg T2, Tank T1 | Jg T4, Lane T4 | - | - |
| Kensu | Physical | 87% | - | 0 | - | Lane T2 | named 2x | - |
| Kindra | Magic | 30% | - | 2 | Jg T3, Mage/Asn T1 | Lane T4 | - | - |
| King of Masks | Magic | 15% | - | 1 | Mage/Asn T2 | Lane T1 | - | - |
| Lillin | Magic | 15% | - | 0 | - | - | - | - |
| Marah | Physical | 100% | - | 2 | - | Jg T4, Lane T2 | - | - |
| Mikella | Physical | 100% | 86-99% | 3 | RC T1 | Lane T3 | named 2x | 2/2 |
| Mina | Magic | 15% | - | 0 | - | Lane T1 | - | - |
| Moya | Physical | 100% | - | 2 | Jg T2, MeleeDPS T2 | Jg T2 | - | - |
| Nissa | Physical | 100% | 100% | 4 | RC T1 | Lane T3 | - | 1/2 |
| Petrus | Physical | 100% | - | 1 | Jg T2, MeleeDPS T2 | Jg T2, Lane T4 | - | - |
| Raina | Physical | 100% | 100% | 1 | Jg T3, Tank T1 | Lane T5 | - | 0/2 |
| Renzo | Physical | 100% | 100% | 0 | Jg T3, Sup T2 | Lane T2 | - | 1/0 |
| Ronan | Physical | 100% | - | 0 | - | - | - | - |
| Sakari | Magic | 15% | - | 0 | - | - | - | - |
| Salous | Physical | 100% | - | 1 | Jg T1, MeleeDPS T1 | Jg T1, Lane T5 | - | - |
| Tess | Physical | 100% | - | 0 | - | Lane T3 | - | - |
| Varion | Physical | 100% | - | 0 | RC T1 | Lane T2 | named 1x | - |
| Vex | Physical | 90% | 81-92% | 1 | RC T2 | Lane T3 | named 1x | 3/2 |
| Viridian | Physical | 100% | - | 0 | - | Jg T4, Lane T5 | named 1x | - |
| Viyana | Magic | 15% | - | 2 | Sup T1 | Lane T4 | - | - |
| Voluc | Mixed | 45% | - | 3 | Jg T1, MeleeDPS T1 | Jg T2, Lane T5 | named 2x | - |
| Zalgus | Magic | 15% | - | 1 | Mage/Asn T1 | Lane T4 | named 2x | - |
| Zeri | Magic | 15% | 36% | 0 | Sup T1 | Lane T4 | - | 1/0 |

- Main type: Physical at 70%+ physical, Magic at 30% or less, Mixed between (only Voluc).
- MOBA-Champion column: only jungle tiers 1-3 are listed (tiers 4-5 there are carries and mages who should not jungle).
- His matches: the enemy count is out of 3 matches; Muzzy (Petrus) is not counted.
