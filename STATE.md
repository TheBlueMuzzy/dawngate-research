# STATE — Dawngate research

## ▶ RESUME HERE (2026-12-19, six saved pages compared)
- Muzzy's 6 saved pages (BrawlerWardenHaste, AdventurerHoplite Armor, Lifesteal, Warden AR/Pwr/Drain, RavHop, AdvRav) scored for Basko from their in-game totals: `python tools/compare_six_pages.py` → results/six_pages.json. Improved versions keeping each passive pair: tools/six_pages_improve.py → results/six_pages_extra.json.
- Ranking (combined early+late): Warden page 4 ≈ recommended (tie) > Lifesteal 3 > RavHop 5 > Brawler/Warden 1 > Adv/Hop 2 ≈ AdvRav 6. The pages with no Lifedrain are about 0.1 worse early: clear +20–30 s, about 300 less Health left.
- Petrus / Salous: the sim models Basko's kit only. Their ranking was reasoned from their kits, NOT simulated. Next step if Muzzy wants it: a kit model per shaper (sim.py is Basko-specific).

## Earlier resume notes (2026-12-19)
**Next thing Muzzy wants:** "compare a few pages against each other". He'll send in-game screenshots of loadout pages.
- **How:**
  1. Decode each screenshot. Stones and turns come from the shapes; sparks from the icons: shield = Armor, sword = Power, clock = CDR (Celerity).
  2. Check the decode against his "Loadout Statistics" totals.
  3. Rebuild each page with `build_page()` in tools/muzzy_page_compare.py (see how his pages were done there).
  4. Score them with tools/late_game.py: early sim + late duels, 3-step average. Mark ties (≈).
  5. Report a side-by-side table with clear, Health left, gank dealt/lost, and early, late and early+late scores.
- **Goal (Muzzy):** the best Loadout pages and item builds for jungle (Hunter) shapers. Basko is the test case.
- **His rules:** no internet for ideas; "analyze everything and determine it yourself" (2026-12-19). Data gathering is done.

## Where things stand
- Data (patch 37.1, final): 35 shapers, 92 items, jungle + map, loadout rules, 15 sparks.
- Stones: data/stones_final.json (38 stat stones, 70 colour versions) plus 11 passives in data/spirit_stones.json, all exact shapes, confirmed by Muzzy.
- Muzzy's in-game rules: several passives allowed if they fit. Every socket MUST hold a spark, or the stone gives nothing. No other spark limit.
- Tools (tools/, Python, 13 tests in tools/tests):
  - solver (ILP + sim, objective "early" or "early_late")
  - sim: clear around terrain walls, chase gank, Hunter bonuses
  - item search
  - late_game duels (levels 11/16, even/tank enemy)
  - compare scripts
  - Run: `python tools/run_all.py` (or `--quick`). Knobs not in the data are in tools/knobs.py.
- **Basko results (current answer):**
  - **Page:** Warden (turn 3 at 0,0; 7 Armor sparks) + 2× Draining (turn 1 at 0,1 and 2,1; Power, Power, Armor in the any socket, Power) + top-right cell (3,0) = a green Armor square with a Power spark (or a red Health square with an Armor spark; a tie). Totals: Armor 10.6, LD 4, Power 2.8. Picture: results/basko_page_main_top4.png.
  - **Why:** best on early + late (equal weight). 4× Draining is best on early only.
  - **Order:** Q E W Q Q, R at 6.
  - **Items:** start Hunger + 1 potion; first back Life + Might; core Destruction + Decay; full Destruction, Divinity, Justice, Resonance, Dominance, Judgement.
- **Findings Muzzy has seen:**
  - Lifedrain beats Armor and Haste early. Without Lifedrain, Basko must pull camps one creature at a time (about +25 s).
  - CDR sparks are nearly worthless.
  - "Few stats, driven up" is NOT supported (stats add up).
  - "Armor lasts, early Power falls off" IS supported per point.
- Reports: results/basko_hunter.md, compare_haste_armor.md, muzzy_page_compare.md, muzzy_page_v2_and_late_game.md.
- Muzzy's screenshots: images/loadout/muzzy/.

## Ask Muzzy (open)
1. Early vs late weighting. Claude's pick: equal.
2. Which shaper after Basko. Claude's pick: his next favourite jungler.

## Gaps
- Where the tall grass is (knob 25%).
- The gank target doesn't use abilities; no allies or assists.
- Late game is one duel model.
- Starting vim, XP curve and income are assumed knobs.
- The game data files (B:\Dawngate, EA DBPF packages) are not unpacked.
