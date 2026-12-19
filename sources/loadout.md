# Sources: Loadout system (Spiritstones and Sparks)

These sources back up three data files:
- `data/loadout_system.md`
- `data/spirit_stones.json`
- `data/sparks.json`

**Final patch:** 37.1 (2014-11-04). The servers shut down in February 2015.

**What the data reflects:**
- Most stone and spark numbers were read from the in-client lists in a video uploaded **2014-09-06**. That video shows Community Beta after patch 32.1.
- Patches 33 to 37.1 change no Loadout numbers (checked; see §3).
- So those values are treated as final.

## 1. Best sources, ranked

1. **OpenDawngate server source code**, https://github.com/Aisoga/OpenDawngateServer. Read via raw.githubusercontent in Dec 2026. It is written against the real build **1.0.903.854** game files.
   - `content/board.go`, `content/board_test.go`: the 4 × 4 board, the quarter-cell coverage model, the rotation and anchor rule, and the Fervor outline and socket point.
   - `content/starter.go`: the default page (Vigor, Bravery and 2 × Fervor). It gives their asset names, shape names and page totals.
   - `perktext.go` and `perktext_test.go`: passive tooltip text. It gives the Hoplite ("Bulwark") final text: "10% of your Armor". The tests count 18 perk shapes with passive modifiers.
   - `docs/playing.md`: the page-activation rule and the 6 unreleased passives. `docs/reference.md`: `--start-pages`, a 10-page maximum, and page names up to 24 characters.
   - `docs/data/assetdata_types.txt`: the asset schema for Shape, PerkShape, Gem, Socket and LoadoutPage. Its sample JSON data is fake test data and was not used.
   - The coordinator's second tip pointed to this same repo. Everything above came from it.
   - **It does not contain the per-stone catalog.** The repo reads the real catalog from a user's own game install (`content.json` / `loadoutart`), which is not included.
2. **Official Waystone tutorial video, "Dawngate Tutorial – Customized Loadouts"** (patch 22, Jan 2014, client v1.0.809), https://www.youtube.com/watch?v=zc7kbeQiT7s.
   - Viewed at 1080p, frame by frame.
   - Gives the rules, the colour and activation rule, right-click rotation, auto-socketing, crafting, ownership limits and the Jan 2014 prices and stats.
   - Gives the Rogue's exact shape.
3. **"A Look at Loadouts"** (Samuel Kuo, uploaded 2014-09-06, Community Beta client), https://www.youtube.com/watch?v=sk0cH3-6z3w.
   - Only 480p was available.
   - Gives every Spark with its Sep 2014 value and price (110).
   - Gives the Offense, Health and Mitigation stone lists with prices, the passive prices, the passive tooltips, the Collection cards, and the page price (385 WP / 1,200 Destiny).
4. **Official patch notes, dawngate.com** (Wayback). Each entry is the archive snapshot date and URL.
   - CB 22: 20140819184445 https://www.dawngate.com/news/detail/closed-beta_-patch-22---notes_19066
   - CB 23: 20140815140815 …/closed-beta_-patch-23---notes_19164
   - CB 24: 20140815132848 …/closed-beta_-patch-24---notes_19436
   - CB 26: 20140817102906 …/closed-beta_-patch-26---notes_20114
   - CB 27: 20140815144720 …/closed-beta_-patch-27---notes_20538
   - CB 29: 20140815140102 …/closed-beta_-patch-29---notes_22472
   - Beta 30: 20140815152655 …/beta_-patch-30---notes_23456
   - Beta 31: 20140815140724 …/beta_-patch-31---notes_24577
   - Beta 32.1: 20141105065619 …/beta_-patch-32_1-notes_25841
   - Beta 33.1 hotfix: 20141105065623 …/beta_-patch-33_1-hotfix---notes_26386
   - Beta 37.1: 20141105065727 …/beta_-patch-notes---37_1_32920
   - Tournament realm (all content unlocked): 20141105070027 …/tournament-realm-info-access-requ_30138
   - Also read: CB 1, 3, 11–21, 25, 26.1, 28, 28.1, 32, 33, 34, 34.1, 35, 35.1, 36, 36.1 and 37. They had no Loadout number changes, apart from CB 13/17/18/20 Destiny-per-game changes.
5. **Gamepedia wiki**, dawngate.gamepedia.com: pages Loadout, Spark, Spirit_Stone, Passive_Spirit_Stone, and each passive page. Wayback snapshots from 2014-08-03 to 2019.
   - Gives passive texts around patch 29–30.
   - Gives "32 45-45-90 triangles".
   - Gives "same-group sockets give weaker stats".
6. **lanepushinggames, "Review: Dawngate part 2"** (published 2015-02-05), https://lanepushinggames.com/article/dawngate-part-2 (also lanepushinggames.wordpress.com/2015/02/05/review-dawngate-part-2/).
   - The images are the best source for **shapes**:
     - Dawngate_10: the empty board
     - Dawngate_12b: Vigor and Duelist in high resolution
     - Dawngate_15: 12 stone thumbnails with text
   - **Caution:** its Duelist text is a copy of Hoplite's.
7. **Shapers Guild, "Introduction to Loadouts in Dawngate"** (2014-04-24), https://www.youtube.com/watch?v=kHLZeEHYXuI.
   - Gives the new-player package: the default page, Duelist and 2 green Power Sparks, 2 blank pages, and up to 7 more pages for sale.
8. **Others:**
   - Dorfer's review (2014-03-05), https://dorfersgamesreview.wordpress.com/2014/03/05/moba-review-dawngate-eas-newest-moba-game/: client v1.0.823 screenshot, 5 pages, "650+ Destiny".
   - mmoreviews: https://www.mmoreviews.com/dawngate/
   - Engadget (2014-03-14): https://www.engadget.com/2014-03-14-hands-on-with-moba-dawngates-closed-beta.html
   - Fandom wiki dawngate.fandom.com: 2013 premade loadouts, revision of 2013-07-31.
   - Waystone forum "Dawngate Monetisation First Look" (thread 2172; Wayback 20131016123448): the Destiny and Waypoints philosophy.
   - Forum threads 3274 (loadout tutorial) and 3407 (Destiny cost changes): the archives only show the "forums offline" page.
9. **Reddit r/dawngate** (via the arctic-shift archive):
   - 2ff2m1 "We need some small half-block sized triangle spiritstones"
   - 2jfa4q "Spiritstone of OCD": leftover half-cell gaps
   - 2jjl8m "Blue sparks" (2014-10-17): totals implying 16 sparks per page
   - 2la9yg / imgur nwU8gh2: page for 1 WP / 1 Destiny (Nov 2014)
   - 2gkv0u: 1,900 Destiny per page
   - 2gkv0u, 2kugy0, 2k859n: crafting currency
   - imgur wwmLROh: in-game loadout buff tooltip
   - imgur 04i7Ca5: Duelist and Hoplite page with gaps, 6 pages plus "+"

## 2. Conflicts (both values kept)

| Topic | Value A | Value B | Used |
|---|---|---|---|
| Hoplite | 10% of Armor (patch 30 + build-854 data) | 8% (lanepushinggames, 2015) | 10% |
| Hoplite before patch 30 | 12% (patch 30 note) | – | history |
| Rogue damage | 30–110 (+15%), 5 s delay (Jan 2014 tooltip) | 12–75 (+10%), no delay (Sep 2014 tooltip) | 12–75 (+10%). Patch 30 covers the delay; **no patch note found for the damage cut** |
| Reaper | 25 (patch 22) | 30 (patch 23 onward) | 30 |
| Duelist Power ratio | "(+3%)" (Sep 2014 client, 480p) | "(+0.03 Power)" (Gamepedia) | same meaning; both kept in text |
| Green Stamina regen before 32.1 | 1.6 (patch 29 set it) | "down from 1.4" (patch 32.1 note) | final = 1 either way |
| Page price | 1,200 Destiny / 385 WP (Sep 2014 popup) | 1,900 Destiny (Reddit 2014-09-16) | both listed; the popup is first-hand |
| Free pages | 5 tabs (Jan–Mar 2014) | default + 2 blank (Apr 2014), 3 (Sep 2014) | changed over time |
| Spark price | 45 Destiny (Jan 2014) | 110 Destiny (Sep 2014) | 110 = final known |
| "Extra bonus for matching colours" | mmoreviews: matching all sparks gives "an extra added bonus" | official tutorial: the stone's bonus only switches on when matched; no extra bonus | official rule |
| Board size in triangles | 32 half-cell triangles (Gamepedia) | 64 quarter triangles (server code) | both true: the code tracks finer pieces than the art shows |
| Fervor colour | starter.go: "_R1", red socket | – | red |

## 3. Patches checked

- **Read:** CB 1, 3, 11–29 (including 26.1, 28.1), Beta 30–37.1 (including 32.1, 33.1, 34.1, 35.1, 36.1).
- **Loadout changes:** only in 22, 23, 24, 26, 27, 29, 30, 31, 32.1 and the 33.1 hotfix.
- **36:** fixed Spiritstone and Spark purchase display at some resolutions.
- **35:** fixed a Collection filter for an announcer pack, not a stone. (My earlier note that it fixed a Spiritstone filter was wrong.)
- **Not found as pages:** CB 2, 4–10, 14–16 hotfixes, 37.2 (if any).

## 4. Gaps

- **Exact outlines and socket coordinates:**
  - Exact (code or high-resolution image): Vigor, Bravery, Fervor, Duelist, Rogue, 1-cell squares.
  - Medium (100-pixel thumbnails): Hoplite, Reaper, Outrider, Adventurer, Brawler, Wisdom, Fortune, Stamina, Celerity, Defense.
  - **Unknown:** Berserker, Warden, Scavenger, Ravager, Draining, Speed, Force, Fortitude, the 5 Growth stones, Piercing, Mastery (Wedge), Power (Triangle), Haste (Triangle), Health (triangle), Regeneration.
  - Where to get them: the real outlines are in the game's asset files (`Dawngate-Data\data\loadoutart`, `content.json`). OpenDawngate's web editor serves them only to a logged-in account.
  - **Not done:** I did not create an account; that would mean sending data and signing up, which was not authorised. A user with an account, or a 2014 client install, could pull the full catalog.
- **Missing stats:** Force, Fortitude, Health Growth and Haste Growth. The 700-Destiny "+2.3 Power +1.4 Mastery" stone and the "+22.2 Health +3.2 MR" stone are both unnamed.
- **Unverified finals:** Celerity, Haste (Square or Triangle) and Defense values are from Jan 2014 only. No later patch changed them, but they were not re-seen.
- **Missing prices:** most Utility and Health-regen stone prices.
- **Unidentified passive:** the 18th passive perk in build 854 (11 live + 6 unreleased = 17).
- **Tiers or rarity:** none exist in any source. Fields are null.
- **Sparks per page:** 16 maximum is implied, not confirmed.
- **Unconfirmed tooltip name:** "Blue Spark of Fortune" is inferred.

## 5. Images (`images/loadout/`)

| File | Shows | From |
|---|---|---|
| lpg_Dawngate_10.jpg | empty board, diagonal guide lines | lanepushinggames |
| lpg_Dawngate_9.jpg | a full page | lanepushinggames |
| lpg_Dawngate_12b.png | Vigor page, Duelist page (exact shapes) | lanepushinggames |
| lpg_Dawngate_15.jpg | 12 stone thumbnails with text | lanepushinggames |
| lpg_Dawngate_15_thumbs_zoomed.png | the same 12 thumbnails enlarged 3x (used for measuring) | made from the above |
| dorfer_dawngate_loadout.png | loadout screen, client v1.0.823 (Mar 2014) | Dorfer's review |
| reddit_nwU8gh2.png | page purchase for 1 WP / 1 Destiny (Nov 2014) | Reddit 2la9yg |
| reddit_wwmLROh.png | in-game loadout buff tooltip | Reddit |
| reddit_04i7Ca5_duelist_hoplite_gaps.jpg | Duelist + Hoplite page with half-cell gaps, 6 pages + "+" | Reddit |
| yt_zc7kbeQiT7s_2014-01_*.png | tutorial frames: default page, Rogue page, crafting lists, owned list | official tutorial |
| yt_sk0cH3-6z3w_2014-09_*.png | default page, page purchase popup, crafting and spark lists with prices, Collection cards, example page | Samuel Kuo video |
