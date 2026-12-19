# Dawngate: jungle, map and objectives (sources)

Data files: `data/jungle.json`, `data/map_and_objectives.json`. Images: `images/`.
Researched 2026-12-19.

## Patch reflected
- Target: **final live patch 37.1 (2014-11-04)**. Servers closed in February 2015.
- Main numbers come from the **2014 client files (build 1.0.903.854)**, as read by the OpenDawngate fan wiki.
- The build matches the patch notes up to 37.1. Checks:
  - Tactician melee proc is 20. Patch 37.1 set it to 20, down from 40.
  - Guardian numbers match Patch 28.1: attack 300, Fissure 220 dmg/s, Beam 280 dmg/s, Barrage 275, +6 Power per minute.
  - Core respawn is 8:00 (Patch 29).
  - Binding damage is 165, 200 and 250, +4 per minute (Patch 29).
  - Jungle XP matches Patches 26 and 26.1: buff monsters 240 +3, fish 20 and 135, ugger 40 and 160.
  - Parasite numbers match Patches 26.1 and 36: attack 50/85/120, health 4000, 8500 and 15000, rewards per evolution, Striders for 4:00.
  - Hunter is 25% for 30 vim (Patch 11). Hunter heal is 2.5% (Patch 26).
  - Worker XP is 15 +1 (Patch 26.1).
- Caveat: OpenDawngate is a fan project. Its numbers are read from the files; it does not have the original server code. It marks some values "approximate" (buff-monster stats, buff names, fountain and tower-charge readings, well bounty). Those flags are carried into the JSON or its notes.

## Sources

### Primary (game-file data)
- OpenDawngate wiki: creatures and objectives. https://opendawngate.com/wiki/creatures/ (live, fetched 2026-12-19)
- OpenDawngate wiki: map. Covers camps, timers, wells, Cores, Bindings and the in-game tutorial tips. https://opendawngate.com/wiki/map/ (live, fetched 2026-12-19)
- OpenDawngate map data file. Holds coordinates, buff durations, Core specials, well settings, waves, tower and respawn data. https://opendawngate.com/assets/map-data.6223d317c8.json (live, fetched 2026-12-19)
- OpenDawngate wiki: roles. https://opendawngate.com/wiki/roles/ (live, fetched 2026-12-19)

### Official patch notes (dawngate.com, through the Wayback Machine)
Read in full: patches 1–9, 11, 12, 14–29 (including 26.1 and 28.1, and a hotfix), 30–35 (including 32.1, 33.1, 34.1 and 35.1), 36, 36.1, 37 and 37.1.
- URL pattern: `http://web.archive.org/web/2015/http://www.dawngate.com/releaseNote/detail/<slug>`.
- The URL list came from the Wayback CDX index of dawngate.com.

Key notes used:
- Patch 26 (2014-02-27): `closed-beta_-patch-26---notes_20114`. Big economy and map rework:
  - Role numbers and minion vim.
  - Wells unlock at 15:00; workers gather 1.5 vim.
  - Bindings no longer respawn; the Guardian gets one health bar.
  - Spawn times: minions 1:00, camps 1:30, pigs 3:30.
- Patch 26.1 (2014-03-05): `closed-beta_-patch-26_1---notes_20282`. Buff XP 240 +3, Parasite health ranges and attack, worker XP, respawn formula.
- Patch 28.1 (2014-04-24): `closed-beta_-patch-28_1---notes_22231`. Guardian damage numbers and the +2 s per downed Core.
- Patch 29 (2014-05-06): `closed-beta_-patch-29---notes_22472`. Core respawn 8 min, Binding rework, jungle tether and evade.
- Patch 36: `beta_-patch-notes---36_29446`. Parasite rewards per evolution and Striders for 4 minutes.
- Patch 37.1 (2014-11-04): `beta_-patch-notes-37_1_32920`. Tactician melee proc 20 on its own cooldown.
- Patches 1, 3, 4, 5, 7, 8 and 11 supplied the role, XP, well and Parasite history shown in the JSON `history` fields.

### Community wikis (through the Wayback Machine)
- Gamepedia: Jungle. Buff duration 2:30; minor camps respawn in 3 min, majors in 5 min. https://web.archive.org/web/20191019025054/https://dawngate.gamepedia.com/Jungle (snapshot 2019-10-19)
- Gamepedia: Parasite / The_Parasite. Older stats, used as conflicts only. https://web.archive.org/web/20191019025054/https://dawngate.gamepedia.com/Parasite (2019-10-19), https://web.archive.org/web/20170427213024/http://dawngate.gamepedia.com/The_Parasite (2017-04-27)
- Gamepedia: Guardian. Ability descriptions and the Core list. https://web.archive.org/web/20191019025111/https://dawngate.gamepedia.com/Guardian (2019-10-19)
- Gamepedia: The_Dawngate. Map overview; well max of 18 workers; 4-minute lock. https://web.archive.org/web/2017/http://dawngate.gamepedia.com/The_Dawngate (closest snapshot 2017-04-24)
- Gamepedia: Bindings. Tier numbers, same as the files. https://web.archive.org/web/2017/http://dawngate.gamepedia.com/Bindings (closest snapshot 2017-05-30)
- Gamepedia: Green_Buff_Fish, Blue_Buff_Shroom, Orange_Buff_Ugger, Bacon_Buff_(Money_Pigs). Older numbers and the "Sigil of the …" buff names. https://web.archive.org/web/20140126163723/http://dawngate.gamepedia.com/Green_Buff_Fish (2014-01-26; the others are snapshots of the same date)
- Fandom (dawngate.wikia.com): Dawngate. Role texts with the pre-37.1 Tactician 20/40. https://web.archive.org/web/2023/https://dawngate.fandom.com/wiki/Dawngate (2023-era snapshot)
- Fandom: Guardian. Older Guardian stats and Core HP/armor. https://web.archive.org/web/2023/https://dawngate.fandom.com/wiki/Guardian
- Fandom: Spirit_Wells. https://web.archive.org/web/2023/https://dawngate.fandom.com/wiki/Spirit_Wells

### Reviews and guides
- Lane-Pushing Games, "Dawngate, Part 1" (Softmints, 2015-01-29). Map structure, wells, Parasite, Guardian, Power/Haste rules. https://lanepushinggames.com/article/dawngate-part-1 (live)
- Lane-Pushing Games, "Dawngate, Part 2" (2015-02-05). Roles. https://lanepushinggames.com/article/dawngate-part-2 (live)
- dewwell.wordpress.com, "Welcome to Dawngate: Part 1" (2014-03-21). Roles, described without numbers. https://dewwell.wordpress.com/2014/03/21/welcome-to-dawngate-part-1/

### Images (all downloaded from the Wayback Machine)
- `images/map_dawngate_gamepedia_camps.png`. The Gamepedia minimap with a legend of camps, buffs, pigs, Parasite and wells. https://web.archive.org/web/2020/https://gamepedia.cursecdn.com/dawngate_gamepedia/thumb/4/43/Map.png/599px-Map.png
- `images/map_dawngate_terrain_lanepushinggames.png`. A simplified terrain diagram showing lanes, Bindings, Cores, Guardian, Locus, wells and Parasite. https://web.archive.org/web/20260305113750/https://lanepushinggames.com/sites/default/files/inline-images/Dawngate_1.png
- `images/spirit_well_locked_hud.png` and `images/spirit_well_unlocked_hud.png`. Gamepedia images of the well HUD: https://gamepedia.cursecdn.com/dawngate_gamepedia/e/e5/Locked_Spirit_Well.png and …/a/af/Unlocked_Spirit_Well.png (through the 2020 Wayback)
- Not used: OpenDawngate's top-down map render. It is a modern fan render, not an archive image.

## Conflicts (both values kept; the JSON uses the first one)
| Item | Value used | Other value(s) |
|---|---|---|
| Jungle buff duration | 150 s (game files; Gamepedia 2:30) | 210 s (lanepushinggames) |
| Guardian Core respawn | 8:00 (Patch 29, files) | 6 min (Gamepedia The_Dawngate, pre-29); "four? minutes" (Gamepedia Guardian); about 5 min (lanepushinggames) |
| Eidolic Prison disable | null | 1 s knock-up (Gamepedia Guardian); 1.75 s stun (Gamepedia The_Dawngate); "a couple of seconds" (fandom) |
| Guardian base stats | 300 dmg + 100% Power, +6 Power/level, from 10:00, max level 30 | fandom: 320 AD, +5 AD and +5 Power per minute, 465 AD / 145 Power at level 30 (pre-28.1) |
| Parasite stage 1 | 4000 HP, 20 armor, 33 MR, attack 50/85/120, 150 vim (+5/lvl), 300 XP (+15/lvl) | Gamepedia: 3775 HP, 48 attack, 18 armor, 32 MR, 300 vim, 270 XP +30/lvl |
| Parasite stage 2 buff | 25 Power + 3% max HP regen, 120 s | Gamepedia: +30 Power, 1.5% max HP HP/5 |
| Parasite stage 3 buff | 50 Power + 3% max HP regen, 180 s | Gamepedia: same Power and %, no duration |
| Lane minion base vim | melee 4, ranged 3 (files) | Patch 26: melee 3.5, ranged 2.5 |
| Money Pigs first spawn | 3:30 (Patch 26, spawner) | 2:00 (the level's map markers); 3:00 (Gamepedia, Jan 2014) |
| Minor camp respawn | 3:00 (spawner; Gamepedia Jungle) | 1:00 (the level's map markers); 2 Fungus camps have markers for a 1:50 spawn |
| Binding first level-up | 4:00 (Patch 29, files) | 3:00, max level 30 (Gamepedia Bindings) |
| Tactician harass in Patch 26 text | melee 40 / ranged 20 (fandom; confirmed by 37.1's "melee … down from 40") | Patch 26 says "20 and 40 (melee and ranged, respectively)"; probably a typo in the notes |
| New well owner's first worker | one every 15 s (files) | starts after 90 s (lanepushinggames) |
| Number of camps | 22, counted from the per-camp list | 23 (OpenDawngate map page header) |

## Gaps (null in the JSON)
- **Jungle creature abilities.** No source lists any special abilities for normal or buff camps. Set to null.
- **Parasite abilities.** Spirit Bombs / Orb Launcher and Ground Fire / energy breath have no damage or cooldown numbers. The Lesser Spirit Fire stack cap and the Mortal Strike duration are also missing.
- **Binding attack range** and the exact percent-health damage Bindings deal to minions.
- **Eidolic Prison disable time** and the Valkyrie Barrage slow percent.
- **Base shaper kill bounty** and the passive vim income per minute. Patch 26's wording is ambiguous ("increased by 100 Vim per minute, up from 40").
- **Spirit Well income unit.** The 1.5 is per worker; "per minute" is OpenDawngate's reading, because the patch note gives no time unit.
- **Map name.** "Mistforge" was not found in any source. The map is called "The Dawngate" (and "The Battlefield" on Gamepedia).
- **Final-patch timer markers.** OpenDawngate says the level's marker timers differ from the spawner timers, and it is unknown which the live game used. The JSON uses the spawner timers, which match the Patch 26 notes and Gamepedia.
- **Patch 13 notes** could not be downloaded (Wayback timeouts). Later notes override everything they could have changed for this topic.
- **No numbers on reddit, solomid or dawngatedb.** r/dawngate and those sites gave no numbers in search results, so they were not used.
