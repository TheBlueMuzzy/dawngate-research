# Image credits

All Dawngate art in this folder belongs to its original owners, Waystone Games and Electronic Arts (EA). Dawngate shut down in 2015. The art is used here only for a non-commercial fan guide. This project claims no rights to any of it.

Collected 2026-12-20. Files were converted to PNG (Pillow) or cropped from sprite sheets. Nothing was redrawn.

| Folder | Source | URL pattern |
|---|---|---|
| `map/` | OpenDawngate wiki map page, rendered by OpenDawngate from the 2014 game's level files (build 1.0.903.854) | `https://opendawngate.com/wiki/map/` → `/assets/map-data.<hash>.json` lists `/assets/map-render-{1024,2048,4096}.<hash>.webp`, `/assets/map-minimap-512.<hash>.webp` (the game's own minimap picture) and `/assets/map-tile-<row>-<col>.<hash>.webp` (an 8192 px render cut into 4 x 4 tiles, not downloaded) |
| `items/` | 56 icons: OpenDawngate item pages. 36 icons: Dawngate Fandom wiki at 256 px (the same art, bigger) | `https://opendawngate.com/wiki/items/<slug>` → `<img class="item-icon" srcset="/assets/items-<slug>-128.<hash>.webp 2x">`; Fandom: `https://dawngate.fandom.com/api.php?action=query&list=allimages` → `https://static.wikia.nocookie.net/dawngate/images/x/xx/<Name>Icon.png/revision/latest?format=original` |
| `spells/` | OpenDawngate spell pages | `https://opendawngate.com/wiki/spells/<slug>` → `/assets/items-<slug>-128.<hash>.webp` |
| `abilities/` | OpenDawngate shaper pages: 64 px cells cut from each shaper's ability sheet. The page order gives passive, Q, W, E, R and the alternates | `https://opendawngate.com/wiki/shapers/<slug>`; the sheet is `/assets/sheet-abilities-<slug>.<hash>.webp` (4 x 3 grid, 64 px cells, 2 px gap), named in `/assets/wiki.<hash>.css` (`.a-<slug>`, `.ab0`–`.ab11`) |
| `portraits/` | OpenDawngate face sheet, 240 px cells (`/assets/sheet-faces-2x.<hash>.webp`, positions `.f-<slug>` in wiki CSS) | `portraits/launcher-128/` holds the 128 px copies from the local OpenDawngate launcher (`B:/Dawngate/launcher/art/portraits/PC_<Codename>.png`). They show the same art, smaller. Each codename was matched to its shaper by image comparison |
| `loadout/` | `stone-*.png`, `spark-*.png`, `board-example-page.png`: cropped from Muzzy's own screenshots of the game client (`images/loadout/muzzy/passives_list.png`, `muzzy_page_full_lifesteal.png`). `stat-*.png`: OpenDawngate stat sheet `/assets/sheet-stats.<hash>.webp` (32 px; the same icons as Fandom's `Stat_*Icon.png`) | — |
| `camps/` | Creature icons and minimap icons: OpenDawngate misc sheet `/assets/sheet-misc.<hash>.webp` (64 px cells, positions `.m-c-creep-jungle-*` in wiki CSS). `scene-*.png`: Dawngate Gamepedia wiki screenshots via the Wayback Machine, cropped to remove the stats box | `https://web.archive.org/web/2015id_/https://gamepedia.cursecdn.com/dawngate_gamepedia/<x>/<xx>/<Name>.png` (Sahuagin_General, Sahuagin_Warriors, Mushroom_Giant, Blue_Mushrooms, Tribal_Leader, Ancient_Tribesmen, Money_Pigs) |

OpenDawngate (https://opendawngate.com, repo https://github.com/Aisoga) is an unofficial revival project and is not affiliated with EA or Waystone. It took these pictures from the original game files.

`manifest.json` maps each in-game name to its file.

Added 2026-12-20 for the loadout board:
- `loadout/stone-texture.jpg`: a patch of stone cut from Muzzy's screenshot `images/loadout/muzzy/muzzy_page_hoplite_ravager_v2.png`, mirrored 2 x 2 so it tiles without seams.
- `loadout/spark-health.png`: the Health spark (red orb, white cross) from the 2014 video frame `images/loadout/yt_sk0cH3-6z3w_2014-09_sparklist.png` (about 26 px, enlarged, so it is soft), set in the socket ring of `spark-power.png`.
- `loadout/socket-empty.png`: the socket ring of `spark-power.png` with its orb filled dark.
