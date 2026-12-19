# Sources: Shapers L–Z

Data file: `data/shapers_L-Z.json` (20 shapers: Lillin, Marah, Mikella, Mina, Moya, Nissa, Petrus, Raina, Renzo, Ronan, Sakari, Salous, Tess, Varion, Vex, Viridian, Viyana, Voluc, Zalgus, Zeri)

## Patch reflected
- **37.1** (official notes dated 2014-11-04). It was the last balance patch. The shutdown announcement (news id 32964) followed it, and the archived news index holds no later patch notes.
- Primary numbers come from the **2014 game files, build 1.0.903.854**, as read by OpenDawngate. The official patch notes 32 → 37.1 back this up: every L–Z change in 36.1, 37 and 37.1 matches the game-file values.

## Roster check
- The final roster has 34 shapers (OpenDawngate shaper index; the gamepedia shaper navbox, Feb 2015; the official "Meet the Shapers" news posts).
- L–Z is 20 of them. Kensu, King of Masks and Flin are in the A–K file.

## Sources used
| Source | Archive / fetch date | Used for |
|---|---|---|
| https://opendawngate.com/wiki/shapers/{name} (20 pages) | live, fetched 2026-12-19 | **Primary.** Ability text, every rank value, cooldowns, costs, titles, role tags, resource |
| https://opendawngate.com/assets/wiki-stats.604b3fb0a3.json | live, fetched 2026-12-19 | **Primary.** Base stats + per level (keys: h health, r regen/5s, a armor, m MR, d [AD, AD/lvl, AD→Power ratio], t attack interval, s AS%/lvl, g range, v move speed, p Power, e Haste, res resource) |
| http://dawngate.gamepedia.com/{name} via Wayback, e.g. https://web.archive.org/web/20150217114439/http://dawngate.gamepedia.com:80/Marah | snapshots 2015-02-08 → 2015-02-22 (Tess: 2014-10-20 only). Page edits 17 Nov 2014 (Viridian 21 Nov; Tess 15 Oct) | Secondary. **Ability ranges** (OpenDawngate shows none), Haste ratios, cross-check |
| Wayback timestamps for each gamepedia page | Lillin 20150217234459 · Marah 20150217114439 · Mikella 20150217075001 · Mina 20150208120250 · Moya 20150220192751 · Nissa 20150217022714 · Petrus 20150217165308 · Raina 20150220192755 · Renzo 20150222054347 · Ronan 20150217044209 · Sakari 20150221203857 · Salous 20150218091626 · Tess 20141020074724 · Varion 20150221191859 · Vex 20150217053755 · Viridian 20150218023209 · Viyana 20150220192800 · Voluc 20150218012729 · Zalgus 20150218012733 · Zeri 20150217061845 | |
| Official patch notes, www.dawngate.com/news/detail/… via Wayback (archived 2014-08-15 → 2014-11-05) | 32 (2014-07-08), 32.1 (07-17), 33 (07-29), 33.1, 34 (08-19), 34.1 (08-27), 35 (09-11), 35.1 (09-19), 36, 36.1, 37 (10-21), 37.1 (11-04). E.g. https://web.archive.org/web/20141105065727/https://www.dawngate.com/news/detail/beta_-patch-notes---37_1_32920 | Bringing numbers to the final patch; settling conflicts |
| https://dawngate.fandom.com/api.php (old wikia wiki, live) | fetched 2026-12-19 | Roster and role tags only. It has no numbers |
| 2020 Dawngate revival (Studio Wayfinder Kickstarter): massivelyop.com, mmobomb.com coverage | web search 2026-12-19 | Found no published shaper data |

## Conflicts (game files vs gamepedia; the game-file value is in the JSON)
- **Ronan E On The House**:
  - Game files: 40/65/90/115/140 min, 60/95/130/165/200 max.
  - Gamepedia: 35/50/65/80/95 and 50/80/110/140/170, the values before patch 36.1.
- **Ronan R Reckoning**: 50/75/100 in the game files vs 35/60/85 on gamepedia (also pre-36.1).
- **Ronan Q Bolt**: the game-file text gives 25/30/35/40/45% and then a second line of 25/29/35/39/45%. Patch 37.1 says 25/30/35/40/45%.
- **Marah R Force of Nature**:
  - Game files: +150/275/400 max health (ratio −7.1/−13.1/−19 + 4.8% max Health).
  - Gamepedia: 150/300/450 (+5% max Health).
  - Patch 32 confirms 150/275/400.
- **Moya W Shock**: bonus damage is 15/20/25/30/35 in the game files vs 10/20/30/40/50 on gamepedia.
- **Moya passive**: 32% (+2 per level) attack speed in the game files vs "33–80%" on gamepedia and in the patch 32.1 notes.
- **Petrus W**:
  - Game files: "Force Slam", 55/80/105/130/155.
  - Gamepedia detail: "Force Wave", 55/80/105/140/165.
- **Petrus R**: "Maridian Education" in the game files and patch 37, but "Hypersonic Punch" in the gamepedia detail.
- **Mina**:
  - Passive move speed: 24 in the game files vs 25 on gamepedia.
  - Key to the Heart shields: 30/47/65/82/100 and 6/9/13/16/20 in the game files vs 30/48/65/83/100 and 6/10/13/17/20 on gamepedia.
  - Spite: patch 34 prints 40/80/120/**170**/200, but both the game files and gamepedia say 160.
- **Tess Q Overdrive**: 87/131/175/218/262 and cone 52/78/105/131/157 in the game files vs 88/…/263 and 53/…/158 on gamepedia (rounding).
- **Raina W**: rank 4 damage reduction is 21.2 in the game files vs 21.3 on gamepedia.
- **Per-level passives**: the game files give "X (+Y per level)" where gamepedia gives "A to B (based on level)". The game files are in the JSON.

| Shaper | Game files | Gamepedia |
|---|---|---|
| Mikella | 20 (+4/lvl) | 20–100 |
| Raina | 11 (+1/lvl) | 12–40 |
| Renzo | 12 (+2/lvl) | 12–50 |
| Tess | 10 (+3/lvl) | 10–67 |
| Viridian | 0.72 (+0.12/lvl) | 0.72–3 |

- **Sakari**:
  - Black Ice max: +37.5% Power in the game files vs +25% on gamepedia.
  - Ice Lance Frost restore delay: 6.5 s in the game files vs 6 s on gamepedia.
- **Viridian**:
  - Knife Toss cooldown: 0.75 in the game files vs 0.8 on gamepedia.
  - Base armor: 19.5 in the game files vs 19 on gamepedia.
- **Zeri E Desaturate** silence: 1 (+0.2% Power) s in the game files vs 1.25 on gamepedia.
- **Voluc passive** cap vs non-shapers: 46 (+6 per level) in the game files vs a flat 46 on gamepedia.
- **Salous passive**: "8% to 20%" in the game files, while gamepedia lists 8/11/14/17/20.
- **Raina base attack damage per level**: 2.85 in the game files vs 2.8 on gamepedia.
- **Vex W Grievous Wounds**: the gamepedia summary says physical damage. The gamepedia detail and the game files say magical.
- **Viyana**: the heal and shield ratios scale off **Bonus** Health in the game files. Gamepedia writes "% Health".

## Gaps
- **Ability ranges, radii and widths** come only from gamepedia's last edit (Nov 2014, or Oct 2014 for Tess). OpenDawngate does not show them. Patch 37.1 changed Lillin's Q range to 650, and gamepedia agrees. Other ranges are not checked against the game files.
- **Crit**: no base crit value in any source → null.
- **Power and Haste**: 0 at level 1 and no growth (OpenDawngate). The Haste conversion ratios are only on gamepedia, in `base_stats_notes`.
- **Resource regen**:
  - Energy, Focus and Discipline: from OpenDawngate, marked "approximate" there.
  - Frost, Inspiration and Rage: none listed.
- OpenDawngate itself notes that its numbers "haven't been compared with the game's own display yet".
- **Titles**:
  - Lillin ("the Old Guard") is from gamepedia only; OpenDawngate's page header has none.
  - Raina ("the Archivist") and Vex ("the Beast") come from OpenDawngate only.
- **Date last changed per ability** is not tracked. `date_last_changed` is the date the gamepedia page was last edited. Per-ability changes are cited in the notes where patch notes cover them.
- Some patch notes before 32 (closed beta 11–31) were downloaded but not mined; they don't affect final values.
