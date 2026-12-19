# STATE — Dawngate research

## ▶ RESUME HERE (2026-12-19)
- Goal (Muzzy): find the best Loadout pages and item builds for jungle (Hunter) shapers.
- Data gathered (patch 37.1, the final one): 35 shapers, 92 items, jungle and map, loadout rules, sparks.
- Stones: `data/stones_final.json` = 38 stat stones (70 counting colour versions), read from Muzzy's screenshots of the OpenDawngate client. 11 passives are in `data/spirit_stones.json`, all with exact shapes.
- Check images (drawn from the data): `images/loadout/check_all_stones_every_colour.png`, `check_triangles_rebuilt.png`.
- Muzzy has the game installed (B:\Dawngate, OpenDawngate launcher) and an account. Ask him for in-game screenshots when data is missing; it's faster than the web.
- The game's own data files are EA "DBPF" compressed packages. Unpacking them was judged a long side project and set aside.

## Ask Muzzy (open)
1. Do the stone drawings match the game? The every-colour image now shows all 70 stat stones and all 11 passives in one picture. Muzzy had noticed 9 passives missing from the earlier version.
2. Should the Hunter work start with all 35 shapers ranked (Claude's pick), or only the ones he plays?

## Next
- Once he answers: plan the loadout solver (fit stones on the 4 × 4 page with 64 quarter-cell triangles, turning but never flipping, then fill sockets with sparks), plus Hunter build scoring.
- Optional: names for the 12 unnamed stones that have two stats, or a % bonus (hover them in game).
