# STATE — Dawngate research

## ▶ RESUME HERE (2026-12-19, six saved pages compared)
- Muzzy's 6 saved pages (BrawlerWardenHaste, AdventurerHoplite Armor, Lifesteal, Warden AR/Pwr/Drain, RavHop, AdvRav) scored for Basko from their in-game totals: `python tools/compare_six_pages.py` → results/six_pages.json. Improved versions keeping each passive pair: tools/six_pages_improve.py → results/six_pages_extra.json.
- Ranking (combined early+late): Warden page 4 ≈ recommended (tie) > Lifesteal 3 > RavHop 5 > Brawler/Warden 1 > Adv/Hop 2 ≈ AdvRav 6. The pages with no Lifedrain are about 0.1 worse early: clear +20–30 s, about 300 less Health left.
- **Petrus now simulated** (2026-12-19): `setup["shaper"] = "petrus"` (default "basko"; `sim.make_engine` picks the engine). Kit numbers in tools/petrus.py, `sim.PetrusEngine`, assumptions as `petrus_*` knobs in knobs.py, tests in tools/tests/test_petrus.py. `python tools/compare_pages_petrus.py` → results/petrus_pages.json (his own order QEWQQ, own empty-page reference, own duel calibration, extra level-8 mid-game duel). Uses Basko's items and route for now.
  - Petrus ranking (early + late): Lifesteal 3 > Warden 4 > RavHop 5 > Warden HP,PWR 7 > Brawler/Warden 1 > Adv/Hop 2 ≈ AdvRav 6. On early + mid (level 8): the same top 2.
  - Next for Petrus: his own item search; a route check.
- **Salous now simulated** (2026-12-19): `setup["shaper"] = "salous"`. Kit in tools/salous.py, `sim.SalousEngine`, `salous_*` knobs, tests in tools/tests/test_salous.py. `python tools/compare_pages_salous.py` → results/salous_pages.json (same 7 pages and columns as Petrus; order WQWEW; own reference + duel calibration; prints each page's early score per time step). Basko's items and route.
  - Salous ranking (early + late): Warden 4 ≈ Lifesteal 3 > RavHop 5 > Warden HP,PWR 7 ≈ Brawler/Warden 1 > AdvRav 6 ≈ Adv/Hop 2. On early + mid (level 8): Lifesteal 3 first, then RavHop 5 ≈ Warden 4.
  - His AI uses every ability when ready (no "worth it" cut-offs). Early-score spread across steps ≤ 0.031 (page 7: steady step-size drift, the two fine steps agree within 0.01).
  - Next for Salous: his own item search; a route check.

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

## Decided by Muzzy (2026-12-19)
- **No team-fight simulator.** Too many unknowns (every shaper's items and choices). Don't propose it again unless he asks.
- Petrus **cannot** basic-attack while spinning (E): `petrus_e_can_attack=False` is confirmed, not a guess.
- Bruisers are judged mostly on mid game (power curve B); see data/muzzy_strategy.md.
- His favourite shapers list comes later, once the sim testing is solid.

## Gaps
- Petrus early score swings between time steps (Lifesteal 0.385 / 0.386 / 0.305). Cause found 2026-12-19: one camp's fight flips from 10 s to 14 s at the 0.0125 step (an E-spin decision near its threshold), costing about 180 Health. Fix idea: make the spin rule smoother (e.g. compare spin damage with the camp's Health left) instead of a hard cut-off. Gaps under 0.05 in Petrus's early score are ties until then.
- Where the tall grass is (knob 25%).
- The gank target doesn't use abilities; no allies or assists.
- Late game is one duel model.
- Starting vim, XP curve and income are assumed knobs.
- The game data files (B:\Dawngate, EA DBPF packages) are not unpacked.
