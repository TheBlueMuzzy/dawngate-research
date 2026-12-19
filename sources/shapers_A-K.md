# Sources: shapers A–K

Data file: `data/shapers_A-K.json`. It holds 15 shapers: Amarynth, Ashabel, Basko, Cerulean, Desecrator, Dibs, Faris, Fenmore, Flin (& Sgt. Buttersworth), Freia, Kahgen, Kel, Kensu, Kindra, King of Masks. Full roster: `sources/shaper_roster.md`.

## Patch the data reflects
- **37.1 (2014-11-04)**. This was the last patch before shutdown.
- The main numbers come from OpenDawngate, which reads the final client files (build 1.0.903.854).
- I checked these numbers against the official patch notes for 30–37.1. There were 48 numeric "changed to X" lines for A–K shapers, and every one matches OpenDawngate. The 4 lines that don't match as text were later replaced by another patch or are worded differently.
- Every archived Gamepedia page except Kindra's was last edited 12–17 Nov 2014, after 37.1. Kindra's archived copy has no edit date. Flin's Q cooldown 9/8.5/8/7.5/7 matches the 37.1 change on Gamepedia too.

## Sources used
| Source | What it gave | URL | Date |
|---|---|---|---|
| OpenDawngate fan wiki (primary) | stats + growth, resource pools, every ability's text, ranks, ratios, cooldowns, costs, archetype, style dots, age, vitality, affiliation | https://opendawngate.com/wiki/shapers/<name> (e.g. `/kel`, `/flin-sgt-buttersworth`, `/king-of-masks`); raw stats in https://opendawngate.com/assets/wiki-stats.604b3fb0a3.json | fetched 2026-12-19 (live site) |
| Dawngate Gamepedia (archived) | ability range in game units + targeting shape, Haste ratios (attack speed per Haste, CDR per Haste), attack/damage type, bio (place of birth, full title), overview text, second set of numbers for checking | `https://web.archive.org/web/20191017<time>/https://dawngate.gamepedia.com/<Name>`; the exact URL per shaper is in each JSON entry under `sources` | archived 2019-10-17 (Kindra: 2015-02-22) |
| Official patch notes (dawngate.com, archived) | patch history per shaper, last balance change, numeric check | `https://web.archive.org/web/2015/https://www.dawngate.com/releaseNote/detail/<slug>` (e.g. `beta_-patch-notes-37_1_32920`). The text was pulled by the patch-notes helper into the shared scratch folder | captures 2014–2015 |
| Dawngate fandom wiki (live, older) | archetype label (`archetype_fandom`) only | https://dawngate.fandom.com/wiki/<Name> | page edits 2014 (2020 for Amarynth/Basko) |

Checked and not useful:
- OpenDawngateServer on GitHub (https://github.com/Aisoga/OpenDawngateServer). It is a server emulator and holds no shaper data files.
- The 2020 revival Kickstarter. It published no game data I could find.
- The official dawngate.com shaper pages. The only archived item is `/shaper/getShaperAbilities`, and it is an empty `[]`.

## Conflicts (OpenDawngate vs Gamepedia)
The JSON keeps OpenDawngate's value and lists both values under `conflicts`. Gamepedia misses that the patch notes settle:
- **Amarynth E (Tidal Prison) damage.** OpenDawngate: 65/115/165/215/265. Gamepedia: 65/130/180/230/280. Patch 34 says 65/115/165/215/265, so Gamepedia is out of date.
- **Desecrator Q (Forgotten Tombs) cooldown.** OpenDawngate: 13/12.5/12/11.5/11. Gamepedia: 13/12/11/10/9. Patch 31 matches OpenDawngate.
- **Ashabel E, Storm Stance cooldown.** OpenDawngate's "alternate form" entry: 10/9/8/7/6, which matches patch 30. Gamepedia lists only the Slipstream cooldown (12/11/10/9/8).

Typos on Gamepedia:
- Fenmore E cost: rank 5 is "00"; OpenDawngate has 110.
- Dibs E duration: rank 3 is "15"; OpenDawngate has 1.5.
- Basko Q: rank 3 is "86"; OpenDawngate and patch 33 have 85.

Unresolved (both values kept):
- **Amarynth Q bonus tick.** OpenDawngate: 12/20/27/35/42 every 0.5 s. Gamepedia: 13/20/28/35/43 every 1 s. Basko W shows the same pattern (12/20/27/35/42 vs 13/20/28/35/43).
- **Kensu E max damage, rank 4.** OpenDawngate: 275. Gamepedia: 270. The pattern suggests 270, but that is not confirmed.
- **Kahgen W max slow, rank 5.** OpenDawngate: 79%. Gamepedia: 80%.
- **King of Masks E, last rank.** OpenDawngate: 1.25. Gamepedia: 1.5.
- **Cerulean R.** Gamepedia gives 1.5/3.0/4.5 and 4/8/12, which do not appear in OpenDawngate's text.
- **Ashabel Q, Storm Stance damage.** Gamepedia gives 94/144/194/244/294. OpenDawngate shows only the base 75/115/155/195/235 plus the +25% Storm bonus from W.
- **Ashabel basic attack Power ratio.** OpenDawngate: 0.2. Gamepedia: 0.8.
- **Rounded stats on Gamepedia:**
  - Attack damage growth: Gamepedia 2.8 vs OpenDawngate 2.85 (Desecrator, Flin, Kahgen, Kel).
  - Kensu attack damage: 46 (+2.2) vs 46.4 (+2.16).
  - Freia Magic Resistance growth: 1.3 vs 1.25.
  - Kindra Armor: 19 vs 19.5.
  - Faris Health regen: 7 vs 7.5.
- **Freia's recast costs.** Gamepedia lists "Cost: 50 Rage on Recast". OpenDawngate shows no cost line, but its text says the recast costs 50 Rage.
- **Fandom (older wiki) values** differ for some shapers: movement speed 385 vs 380, attack range 95 (before the patch 7 change to 130). These are old values and were not used.

## Gaps
- **Resource pools.**
  - Amarynth's Spirit pool (480, +75 per level) is marked "approximate" by OpenDawngate.
  - Regen is per 5 s only where the game files give it (Kahgen: Focus 15 per 5 s). Amarynth's Spirit regen is a formula in her passive.
  - Rage (Freia) is a 100 pool and builds through combat.
  - Kensu's "Inspiration 2" in the game files is his arrow count, not a resource; Gamepedia lists him as a Pure Shaper.
- **Ability ranges and targeting** exist only on Gamepedia. They are never in OpenDawngate. Some Gamepedia entries are "N/A / Self-Cast".
- **Some numbers depend on level** (e.g. Desecrator's passive 15–72, Freia's Haste per stack). OpenDawngate gives them as formulas or marks them "approximate". One Kensu passive line "needs a running match" and is not shown.
- **Lane roles** (Gladiator/Tactician/Hunter/Predator) are picked per match, so `lane_roles` is null. Kahgen's and Kensu's Gamepedia overviews suggest roles; those are in `lane_roles_suggested_in_gamepedia_overview`.
- **`last_balance_change`** comes from scanning the patch notes I had: patches 1–9, 11–37.1 (patch 10 is missing). It skips lines about bug fixes, tooltips and visuals. It is a best effort. For example, Fenmore's last numeric change found is patch 26. His patch 36 Heart Eater cost fix is a bug fix, so it was not counted.
- **Per-ability change dates** are not given separately. `patch_history` holds the raw patch-note lines for each shaper.

## Housekeeping
While fetching patch notes I overwrote some of the patch-notes helper's raw `.html` files in the shared scratch folder `pn/`: patches 34, 35, 36 and 36.1. Their extracted `.txt` files are intact. Re-download those `.html` files if they're needed.
