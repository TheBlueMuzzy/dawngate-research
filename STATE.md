# STATE — Dawngate research

## ▶ RESUME HERE (2026-12-21): Freia is finished and live on the guide site (https://thebluemuzzy.github.io/dawngate-research/#freia):
- Page: his Duelist page. Route: start at the green buff. Levels: Q E W Q Q, then max Q > W > E (his call; the sim calls W vs E a tie).
- Items (Sim's pick): Hunger + Clarity at the first back. Core: Voracity > Ambition > Creation. Full: + Justice, Finesse, Betrayal.
- "Alt final (only if needed)" row: sell > buy + "If you need …".
- Stat colours sampled from his in-game tooltips; item hover pop-ups; items 3 a row.
- WAITING ON MUZZY: (1) test the other 3 shapers' max orders too (their levels 6-18 still come from an untested shortcut)? (2) a tooltip screenshot of an item with Magic Resist (Stability, Betrayal or Momentum) to sample the MR colour (now a guess, #c08bff). Then: how the Justice build plays, or the next shaper.
- Every site change: `python tools/guide_data.py`, smoke pass (`node ~/.claude/config/bmuz/hooks/smoke-pass.mjs`, commit .planning/smoke-pass), push = deploy. The round-by-round detail is in the bullets below.
- Muzzy's rule for her: "she has to have an attack speed and on-hit focused build. so not the traditional freia build. sustain, not burst." And: "I think Duelist loadout is likely the best option" (his page: Duelist + 2 stones, 13 Power sparks, Power 10.3; screenshot decoded into site/src/guide.ts PAGES.duelist; the screenshot says 4 stones, only 3 shapes visible; bottom-left square may be 2).
- Kit: tools/freia.py, sim.FreiaEngine, freia_* knobs (all assumed: Rage +5/s below 50, recast window 4 s, recast priority Q>W>E, Fury refresh-all, Wrath bonus linear in missing Health, Wrath on shapers only), tests/test_freia.py. basko.py compute_stats/base_line take bs= for other base stats. Not modelled: recasts on a 2nd enemy, fear making targets run, W recast as a pure escape.
- Search: `python tools/freia_pipeline.py` (~30 s) -> results/freia.json/.log. POOL = 17 legendaries with on-hit / Lifedrain / Haste+Regen (no pure Power, no ability-proc items like Conquest/Decay/Justice). item_builds.py first_back/core/full got optional allowed=/pool= args (other shapers unchanged).
- Results: order QEWQQ from the fish (green) buff. EWWEW scored best (.433 vs .414, tie) only through a kill-bonus cliff in the level-6 gank, so CHOSEN_ORDER = QEWQQ (faster clear, more Health, better level-3 gank). Pages all tie on early+mid; Duelist kept (his call; fastest clear 176 s vs ~200, best late). Items vs the traditional build (Adamance > Ambition > Ruin ...): first back Hunger + Clarity (.218; Desire .162 builds into Ambition); core Rebirth > Vengeance > Ambition (+.205 over suggested); full Rebirth, Vengeance, Ambition, Creation, Betrayal, Voracity (+.183). Ambition is the best single first legendary.
- Site: Freia tab; Game's pick = traditional, Sim's pick = sustain build. FIRSTBACK freia = Form (toward Adamance).
- ROUND 2 (Muzzy): "you didn't focus haste and on hit as much as I want. I wanted to go fulllll onhit/haste/sustain, so that she attack crazy fast and heal through damage." -> POOL now = items giving 2 of {Haste, on-hit, Lifedrain} (+ Creation for its +30% Lifedrain); run-1 pool kept as OLD_POOL, run-1 output results/freia_run1.json. New core Ambition > Voracity > Creation. Search's best full (Haste 140, .577) is no faster than the game's (145), so tools/freia_haste_check.py scored faster builds: above ~180 Haste her duels collapse (Power too low: 230 Haste -> duel16 -0.77). Site full = "Haste + sustain, keep Finesse": Ambition, Voracity, Creation, Fate, Resonance, Finesse (Haste 180, 2.75 attacks/s at 16 before Fury, LD 20%; .507 vs game .491 tie; best jungle phase). guide_data.py FAST picks it. First back Hunger + Clarity now builds into Fate.
- Page drawing fixed (Muzzy): bottom-left 2x2 is TWO triangles (split bottom-left corner -> centre). Item hover pop-ups added (same .tip as abilities; full passive/active text in guide.json items[].effects).
- DECIDED (Muzzy "140"): site full build = the search's best, Ambition, Voracity, Creation, Betrayal, Finesse, Ruin (Haste 140, wins fights more), NOT the 180-Haste one. guide_data.py uses FR pick full.
- ROUND 3 (2026-12-21): Muzzy likes the core; Fate = situational (split push), Resonance feels worse than Impulse (dash sticks to runners), Zeal (attacks cut cooldowns of dash/slow), Justice (+20% Haste, some Health), Ruin (% max HP vs tanks): "you should test them". Added Impulse's Zealous Charge to FreiaEngine's gank chase (knob zealous_charge_range 600 assumed; test in test_freia.py). tools/freia_item_test.py: core + every 3 of 8 -> results/freia_item_test.json. Best: Justice > Finesse > Betrayal .709 (traditional .595); Justice in 9 of the 11 tied builds; Impulse best .645 (Freia's W leap + recast + E slow already stick, dash adds little, costs damage); Zeal best .668 (just outside the tie). Site full = core + Justice, Finesse, Betrayal. His in-game screenshot (lvl 19, Fate/Ambition/Voracity/Creation/Resonance + Resilience): Haste 170 = items 150 + Ambition's Desperate Thirst ~22 (72% Health missing); Power/basic attack 194 and Armor 117 also match the sim's formulas. Green "85" = Power (Muzzy): Ambition 25 + Voracity 50 + page 10.3 = 85.3, so every HUD stat matches the sim. Muzzy (2026-12-21): "dont' assume. find the information online." Looked up: Mounting Fury 5.3 (+0.3 per level) per stack, 3 s, max 6 (opendawngate.com/wiki/shapers/freia = sim); Haste = 0.5 move speed a point (opendawngate glossary = sim); Impulse range NOT published (opendawngate item page, OpenDawngateServer code; fandom pages refuse automated reads). Checked whether it matters: Impulse build 0.644/0.645/0.645/0.645 at range 300/600/1200/5000 (setup key zealous_charge_range), so the verdict doesn't rest on the guess.
- ROUND 4 (2026-12-21): (a) Defence row, Muzzy: "assassins like freia ... would only get them if they are needed ... rebirth, momentum (against high CC teams) or Stability, equilibrium, betrayal." tools/freia_defence.py -> results/freia_defence.json: each item swapped into each non-core slot (duel enemy hits half physical, half magic). Full .709; Rebirth sell Finesse .774, Equilibrium sell Finesse .749, Stability sell Betrayal .721, Momentum sell Finesse .692. Anti-CC (Tenacity, Unshakable, Swift Recovery) NOT modelled (sim enemies never stun). Betrayal already in the build. Site: "Defence / only if needed" row under Sim's pick (Freia only so far) with "sell X" + when. (b) Stat colours, Muzzy: "Haste = blue text, power = green text, etc." App.tsx tint(): Power green, Haste blue, Health red (wiki item colours), Armor orange, MR purple (his HUD); Lifedrain/Mastery/Regen plain (colour unconfirmed). Used on item stats, pop-ups, ability text, loadout totals.
- ROUND 5 (2026-12-21): colours from Muzzy's in-game tooltip screenshots (pixel-sampled): Power #55fe55, Haste #5555fe (site #7070ff for readability), Armor #fe8800, Lifedrain #f7df54 (yellow), Move speed #55d8fe, Mastery #befed3, Health #fe2929, Regen #fe5561, "Unique Passive" label #9696fa, passive name #f4f493, Power ratio "(+120%)" green. MR still from his HUD (#c08bff; no tooltip sample). Pop-ups now read "Unique Passive - Name: text" like the game. Defence row -> "Alt final (only if needed)": [sell item] > [buy item] + "If you need AR (Armor)" / "MR (Magic Resist)" / "lots of CC" / "keep getting burst down" (guide_data.py NEED), no lineage (his ask). CSS gotcha: class "alt" is already the band section class; the row uses .swaps/.swap.
- ROUND 6 (2026-12-21): items 3 a row (.tiles: 3 / 2 under 900px / 1 under 560px) so 6 = two rows of 3 (his ask). Max order: Muzzy "i don't understand why you have freia maxing E second. her dash is so much more important to reduce CD". Cause: basko.ranks_at shortcut (most points at level 5, ties by first taken) never tested; QEWQQ tie E/W went to E only because E came first. Added ranks_at(order, level, max_order) + setup["max_order"]. tools/freia_max_order.py -> results/freia_max_order.json: Q>E>W .742, Q>W>E .734 (tie), W-first/E-first .70-.71. Site: Freia max Q > W > E (guide_data MAX_ORDER; his call on a tie). The other 3 shapers still use the untested shortcut after level 5. Gotcha: late_game.calibrate's straight-line fit breaks against a heavy-Lifedrain build (she ends near full Health at both test strengths): calibrate duels on the traditional build.
- Rage fill MEASURED by Muzzy: "like 1 per second" -> freia_rage_regen_per_s = 1 (was 5). Re-run: same 6 items, buy order now Voracity > Ambition > Creation, then Finesse, Ruin, Betrayal (full .747). Order QEWQQ kept (EWWEW still the kill-cliff tie). Pages: Warden .313 / Ravager .295 / Duelist .277 e+mid, all inside the 0.04 tie, so Duelist stays (his call) but only just. Tooltip confirmed +5 Rage a hit, 5.3 Haste a stack, max 6, 3 s. Asked: does 5.3 become 5.6 at level 2 (sim's +0.3/level)?
- Ask Muzzy: (1) how fast does Rage fill when idle below 50 (sim guesses 5/s)? (2) is the bottom-left of his Duelist page one stone or two?

## (earlier) guide site approved ("This works"), https://thebluemuzzy.github.io/dawngate-research/ ; more shapers get added as Muzzy plays them. Old artifact deleted (his 1.a). NOW: item build search after the first clear (Muzzy: "explore the best possible build to see if it's different from the base suggested builds after the clear"). Start fixed (Resilience + 3 potions); per shaper on the guide's page/route/order: best first back, core, full vs the game's suggested build, same judges. DONE (commit 8c42581, `python tools/item_builds.py`, ~8.5 min): sim's best differs from the suggested build in every phase for all 3 (only tie: Salous 1st legendary Decay vs Vengeance). First back: Might + one basic (Time/Hunger/Life/Will tie) — but the suggested first back (buy toward core 1) leaves ~1000 vim unspent for Basko/Salous, so that gap is partly unfair. Decay in every best core/full (Spirit Burn 6% max HP, cap 320 vs creatures; Soul Collector Farm stacks); Prosperity, Strife, Rebirth common. Best cores: Basko Decay > Vengeance > Prosperity; Petrus Decay > Potency > Prosperity; Salous Decay > Prosperity > Rebirth. Muzzy (1.b, 2.a): put it on the site now as a switch; check the burn items first. Checked: Decay Spirit Burn, Glory Blazing Aura, Pride Blaze, Vengeance Hellfire follow their text. FIXED a bug: Soul Collector (Might, Decay) counted every kill since 0:00, so a first-back Might got ~30 free stacks (commit f3f2797, tests/test_soul_collector.py). Re-run: first back barely moved (Basko .293 -> .290), Might still wins; core/full unchanged (those phases assume Might was bought at the first back, so full stacks). Site has "Game's pick | Sim's pick" (guide_data.py reads results/item_builds.json; Sim's pick = first back, core triple, full 6). Next: Muzzy tries the Sim's pick in game.

## Guide site (2026-12-20, replaces the guide/ artifact)
- Muzzy: make it a GitHub Pages site with official images (map, items, spells, portraits, ability icons, loadout parts). Repo made PUBLIC on his pick (free plan: Pages needs public).
- site/ = React + TS + Vite. Content: site/src/guide.ts (pages, spells, scores, picks); data: site/src/data/guide.json from `python tools/guide_data.py`; art list site/src/data/art.json (copy of site/public/img/manifest.json, map -> map/render-1600.jpg). Credits: site/public/img/CREDITS.md.
- Deploy: push to main -> .github/workflows/pages.yml. The BMUZ push guard needs `npm run smoke` (root package.json -> site/smoke.mjs) via `node ~/.claude/config/bmuz/hooks/smoke-pass.mjs`, commit .planning/smoke-pass. Big pushes: `git -c http.postBuffer=524288000 push`.
- Official map render covers the same world square as the old map, so the route coords (720 px space) are drawn on it unchanged.
- Missing art: Ravager spirit stone, Health spark (and other sparks but Power/Armor), stat-stone pictures (drawn as coloured shapes), buff HUD icons. Muzzy could screenshot them in his client.
- Old artifact (slug 678564ed-2f59-46dd-8bf2-4a9add55b3ec) still exists; not updated any more.
- Notes round 1 done + live (2026-12-20), Muzzy's asks: spells = icon + name + level only, as a "Spells" row under R (1, 10, 20); 20 level columns (19-20 have no point: 5+5+5+3 = 18); hover the Q/W/E/R icons for ability text; no Max line; map same size for every shaper (one frame for all); map stops = pills (number + creature icon), hover = creature picture, time to kill, walk time; gold glow = Vanquish used there (from the sim); no key under the map; loadout drawn with in-game art (stone texture + spark orbs cut from his screenshots), beside it only the passive name + totals (no score bars/notes); items: Lineage | Simple toggle, each item on one line basic > advanced > item.
- Times to kill / Vanquish stops: sim.run_clear on each shaper's picked page (guide_data.py PICK, same as guide.ts PICK). Health spark art is a soft 26 px crop from a 2014 video until Muzzy screenshots one.

## Jungle guide page (2026-12-20) — what Muzzy wants now
- Muzzy: "I don't want to dev the second loop. all I want to do is get a graphic of the map, then i can select a shaper, and it shows me the first jungle path, and the loadout, and the build path, including which spells to take, and order of unlocking and maxing abilities."
- Built: guide/ (index.html + data.json from tools/guide_data.py + map.png). Artifact "Dawngate jungle guide" https://claude.ai/artifact/DnRmFNLzWVg1sd5vkXV6XD (slug 678564ed-2f59-46dd-8bf2-4a9add55b3ec). Publish from a scratchpad copy (publish_files can't read the dev folder).
- Picks: Basko Warden page, Petrus Ravager, Salous Warden (ties noted). Spells (Muzzy 2026-12-20): Vanquish 1, Blink 10, Blitz or Wither 20 (only Vanquish simulated). Artifact version 1797746875-3081. Items = game's suggested build. Max order after level 5 = sim rule (untested).


## (done) the 3 Loadouts: COMPLETE (Muzzy built all 3, Adventurer swapped to Power sparks)
- `python tools/three_loadouts.py` (`--score` reuses results/three_loadouts_candidates.pkl). Solver per passive per shaper (passive required, top 8 each), pooled, every page scored for all 3 shapers: early (3 steps) + mid8 duel; winner = best average (early+mid)/2. Table in results/three_loadouts.log, numbers in results/three_loadouts.json.
- **Warden** (results/loadout_warden.png): Warden + 2 Draining (Power sparks) + green Health square. Totals Health 34.5, LD 4, Power 4.4. Avg e+mid .241. Ties: all 13 Warden pages .197-.241; Armor versions (Armor 10, LD 4, Power 3.2) .239 and his page 4 .235.
- **Ravager** (results/loadout_ravager.png): Ravager + 2 Draining + Health square + 2 Health triangles. Totals Armor 3, Health 35.8, LD 4, Power 4.8. Avg .236; all 25 pages .217-.236 (ties); his page 2 last (.217). One half-cell left empty.
- **Adventurer** (results/loadout_adventurer.png): Adventurer + 2 Draining + 2 red Power squares, Armor sparks in every any/red socket. Totals Armor 8, LD 4, Power 4.8. Avg .201 (~.04 behind the other two, at the tie line). His old AdvRav page 6: .124 (really worse).
- Every page's core: 2 Draining (LD 4). Health beat Armor as filler on Warden/Ravager by a hair (ties).
- Muzzy built them (2026-12-19). Adventurer exact. Warden: 2 Warden "any" sockets got green Penetration sparks (Power 3.6 + Pen 0.6 instead of Power 4.4) -> told him to swap to Power. Ravager: he filled the empty half-cell (2 Health squares w/ Health sparks + Armor stone): Armor 5.8, Health 27.8, LD 4, Power 4 -> avg e+mid .235 vs .236, tie, keep his (tools/check_ravager_variant.py).
- Lifedrain worth: 4% heals ~460-635 Health over the clear (about 15,000 damage dealt). Ravager page without the Draining stones: Health left after the clear Basko 847 -> 442, Petrus 349 -> -109 (dies / must back), Salous 764 -> 154.
- **2026-12-19 later: Muzzy challenged the sim's basics.** Checked: Power scaling, attack speed, creature stats, ability unlock by level from camp XP, fixed 10-camp route, Lifedrain (all damage; area x0.33) are all modelled. MISSING were: Vanquish and the real start. Done:
  - Vanquish added (sim.Engine.vanquish, knobs vanquish_*): 300 + 30 x level true damage, 75 s cd, at camp start on the biggest creature; no Lifedrain/Hunter bonus/procs (assumed). Test tools/tests/test_vanquish.py. Saves ~13-15 s and ~250-300 Health per clear.
  - data/suggested_builds.json: game's suggested start Resilience + 3 potions (= 500 vim) and each shaper's suggested build (OpenDawngate wiki). Muzzy: Hunger start felt weak in play.
  - three_loadouts.py now uses those (re-run in flight). His built pages are the yardsticks.
  - Known: run_clear "lowest_hp" is a wrong report field (unused in scores). run_clear returns no dealt_by when he dies.
- **Re-run with Vanquish + Resilience start + suggested builds (results/three_loadouts.log/json):** his built pages vs best: Warden .246 vs .253 (tie; Armor 9-10 versions lead by a hair), Ravager .249 vs .258 (tie), Adventurer .190 vs .217 (tie by the 0.04 rule, but Petrus .173 vs .230). Told him: keep Warden + Ravager; on Adventurer swap the 6 Armor sparks in the multi-colour sockets to green Power (same stones; Armor 2, LD 4, Power 7.2). 2 Draining stones still in every top page.
- Vanquish rule now Muzzy's (2026-12-19): big camps only (buff, money pigs, Parasite), biggest creature (knob vanquish_camp_types). Re-scored: Warden his .244 vs .246, Ravager .248 vs .259, Adventurer .189 vs .218 (Power-spark swap page). Same advice. Asked: does he take the money pigs in his first clear? (route has none.)
- Money pigs (Muzzy 2026-12-19): NOT in the first clear (too tough without a leash, which is unlikely); taken after the first clear + gank. The sim's 10-camp route is right as is.
- **Own route + order (2026-12-19, tools/route_order.py -> results/route_order.json/.log)**, his 3 built pages, Resilience start, Vanquish on big camps; 126 orders, then top 5 x 10 first camps at 3 steps:
  - Basko: keep QEWQQ from the fish buff (already best, .405).
  - Petrus: keep EQWQQ from the fish buff (.319); QEWQQ .324 is a tie (+60 Health, 10 s slower).
  - Salous: CHANGE to start at the fungus (Haste) buff: fungus buff, fungus-w, ugger buff, 2 ugger, 2 fungus, fish-s, fish buff, fish-se. Order WQWEW kept. .295 vs .255 (+0.040, at the tie line, but better on all 3 pages; 669 vs 495 Health left, 14 s slower). three_loadouts.py still uses Basko's route for all; switch Salous's base route if pages are searched again.
- **Second loop (2026-12-20, tools/second_loop.py, tests/test_second_loop.py; per page: tools/second_loop_pages.py -> results/second_loop.json):** after the first clear: 15 s at lane for the gank, recall + shop towards core item 1 (components first), then money pigs + every camp as it respawns (soonest start first), Vanquish on big camps, recall if a camp would kill him, stop at 10:00. Results on his 3 pages: Basko level 8, 63-66 kills, ~3500-3570 vim; Petrus level 8-9, 80 kills, ~3900 vim (16 camps in loop 2); Salous level 8, 66 kills, ~3570 vim. Pages barely differ here. Checks the level-8 duel's guessed inputs (level 8, 75 kills, ~3500 vim at 10:00): close. Not modelled: 2nd gank, Parasite, invades; shops only once (later vim unspent until a recall). Salous still on Basko's route in these runs.
- (done) Next: each shaper's own ability order + route check (all use Basko's route); later, the money pigs after the gank (second loop).
- (old) Next: Muzzy builds them in game and sends "Loadout Statistics" screenshots to check; then each shaper's own items.


## (done, see above) "Build the 3 Loadouts" plan
**When Muzzy says "Build the 3 Loadouts"** (his exact plan, 2026-12-19): he is deleting ALL his saved pages. Give him exactly **three pages to create in the game**: one built around **Warden**, one around **Ravager**, one around **Adventurer**. Each is ONE page shared by his bruiser junglers (Basko, Petrus, Salous), not one per shaper.
- **Judge them by early + mid** (level 8 duel), equal weight — his bruisers aim for power curve B (data/muzzy_strategy.md). Show late too. Gaps under 0.04 are ties.
- **What already exists:**
  - Warden: page 4 = Warden + 2 Draining (Armor 11.3, LD 4, Power 2.4); also "recommended" (Armor 10.6, LD 4, Power 2.8). Best Warden page for Basko and Petrus. Warden's gank value is only about half real (he sometimes waits in the brush, sometimes goes straight in).
  - Ravager: solver's best Ravager-only pages in results/ravager_best_{basko,petrus,salous}.png (tools/ravager_best.py). Claude's pick for the shared one: Petrus's version (Ravager + 2 Draining + Armor filler: LD 4, Power 4.8, Armor 9). Muzzy hadn't answered "shared vs per shaper" yet; his "one for each passive" plan means shared.
  - Adventurer: NOT searched yet on its own. Only the Adventurer + Ravager pair exists (results/advrav_best.png). Run the solver with Adventurer required (alone, and maybe with Draining), the same way as tools/ravager_best.py.
- **How:** for each passive, run the solver per shaper (required passive), take the top few pages from all three shapers, score every candidate for all three with the compare_pages_petrus.py machinery (patch PAGES/SHAPER, see tools/ravager_best.py and the scratch pattern), and pick the page with the best average early+mid across the three. Draw it (draw.draw_page) and check the picture by eye.
- **Hand him:** per page, the picture path, a stone-by-stone list (stone, colour, where, turn) and the spark in every socket, the in-game totals he should see in "Loadout Statistics" (so he can check his build), and a one-line "use it when". Commit results + tools.
- After that: each shaper's own items (all three still use Basko's).

## Earlier notes (2026-12-19, six saved pages compared)
- **New gank model (2026-12-19):** walk to the brush, chance of being seen, chase to the tower, escape, tempo. Rankings unchanged; movement passives still ties. Details at the bottom: "Gank model, approach version". Every table below was made with the old gank model; the new early scores are 0.002–0.013 higher.
- Muzzy's 6 saved pages (BrawlerWardenHaste, AdventurerHoplite Armor, Lifesteal, Warden AR/Pwr/Drain, RavHop, AdvRav) scored for Basko from their in-game totals: `python tools/compare_six_pages.py` → results/six_pages.json. Improved versions keeping each passive pair: tools/six_pages_improve.py → results/six_pages_extra.json.
- Ranking (combined early+late): Warden page 4 ≈ recommended (tie) > Lifesteal 3 > RavHop 5 > Brawler/Warden 1 > Adv/Hop 2 ≈ AdvRav 6. The pages with no Lifedrain are about 0.1 worse early: clear +20–30 s, about 300 less Health left.
- **Petrus now simulated** (2026-12-19): `setup["shaper"] = "petrus"` (default "basko"; `sim.make_engine` picks the engine). Kit numbers in tools/petrus.py, `sim.PetrusEngine`, assumptions as `petrus_*` knobs in knobs.py, tests in tools/tests/test_petrus.py. `python tools/compare_pages_petrus.py` → results/petrus_pages.json (his own order EQWQQ since the spin fix (was QEWQQ), own empty-page reference, own duel calibration, extra level-8 mid-game duel). Uses Basko's items and route for now.
  - Petrus ranking (early + late, after the spin fix): Lifesteal 3 > Warden 4 > Warden HP,PWR 7 ≈ RavHop 5 > Adv/Hop 2 ≈ Brawler/Warden 1 > AdvRav 6. On early + mid (level 8): the same top 2. (Before the fix 5 was ahead of 7 and 1 ahead of 2; both gaps are under 0.01, ties.)
  - Spin fix (2026-12-19): E waits for W if W comes back within the spin (knob petrus_e_wait_s), and spins only when it beats his basic attacks over the same 3 s; plus a rounding guard so every spin tick can trigger Life Leech. Early-score spread across steps is now ≤ 0.024 on 6 of 7 pages (Lifesteal 0.080 → 0.009); page 1 Brawler/Warden 0.037 — see Gaps.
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
- (2026-12-20) Starts: "salous could start green or blue. basically no one starts orange really." Route searches: only green (fish/Power) or blue (fungus/Haste) buff as first camp. Salous keeps blue (sim .295 vs green .255).
- (2026-12-20) After the first gank he goes BACK to base before the money pigs (second_loop.py already does this).
- Wording (2026-12-20): call creature/minion kills "Farm" in reports, never "kills" (kills = enemy shapers). The sim's "kills"/"creature_kills" are jungle creatures only (no lane minions).
- **No team-fight simulator.** Too many unknowns (every shaper's items and choices). Don't propose it again unless he asks.
- Petrus **cannot** basic-attack while spinning (E): `petrus_e_can_attack=False` is confirmed, not a guess.
- Bruisers are judged mostly on mid game (power curve B); see data/muzzy_strategy.md.
- His favourite shapers list comes later, once the sim testing is solid.

- His saved pages now (2026-12-19): 1 Warden HP,PWR · 2 AdvHop · 4 Warden AR,Pwr,Drain · 5 RavHop · 6 AdvRav. **Page 3 (Lifesteal) was deleted**; the Brawler/Warden/Haste page was replaced by Warden HP,PWR. Lifesteal was Petrus's best page and Salous's best early+mid; asked him whether to bring it back.

## Gaps
- Shared-engine swing-timer drift (creature next swing counted from the slice, not the due time): tried a fix 2026-12-19; it made the recommended Basko page swing 0.044 at the 0.0125 step, so it was rejected (kept in `git stash`, "rejected: creature swing-timer drift fix"). Treat early-score gaps under 0.04 as ties for all shapers.
- Fixed 2026-12-19: Petrus's early score swung with the time step (Lifesteal 0.385 / 0.386 / 0.305). True cause: he started the spin a split second before W came back, so W waited 3 s and every cooldown after shifted (one camp 10 s → 14 s); and rounding made Life Leech skip some spin ticks at some steps (~10 Health a camp). Both fixed (sim.PetrusEngine.spin_now, spin_tick).
- Left: Petrus page 1 (Brawler/Warden) early 0.032 / -0.005 / -0.003 (spread 0.037). Not his AI: fights last the same at every step; at the 0.05 step creatures swing a little later each time (the shared engine restarts the swing timer from the step), so a camp's last swing sometimes misses (~30 Health, 3 camps). Same cause as Salous page 7 (0.031). Fixing it means changing the shared engine, which changes Basko's numbers too — a separate decision. Gaps under 0.04 in early scores are ties.
- Where the tall grass is (knob 25%).
- The gank target doesn't use abilities; no allies or assists.
- Late game is one duel model.
- Starting vim, XP curve and income are assumed knobs.
- The game data files (B:\Dawngate, EA DBPF packages) are not unpacked.

## AdvRav fix + Warden check (2026-12-19)
- Muzzy deleted page 2 (AdvHop); wants to keep the Adventurer + Ravager idea. Solver's best Adv+Rav page (same for all 3 shapers): Ravager + Adventurer + 1 Draining + 1 small Regeneration stone; Armor 6, LD 2, Power 3.6, Regen 1.4. Picture results/advrav_best.png, numbers results/advrav_best.json (tools/advrav_best.py). Early score vs his page 6: Basko 0.331 vs 0.232, Petrus 0.128 vs 0.067, Salous 0.216 vs 0.109. Still below page 4 (Warden).
- Muzzy finds Warden the least interesting and expected the 10 s wait to hurt more. Warden alone is worth +0.065 (Basko), +0.104 (Petrus), +0.052 (Salous) early: CORRECTED (Muzzy was right): walks between camps are 2.6-9.8 s in the sim; Warden is up at only 3 of 10 camps (the first camp and the two ugger camps after a section change), plus at the gank start (he walks to lane). Basko page 4: Warden adds about 60 Health to the clear and cuts gank Health lost 26% -> 22%; the gank is most of its value. Not modelled: poke in lane, long fights, team fights.
- His deleted Lifesteal page = images/loadout/muzzy/muzzy_page_full_lifesteal.png (4 Draining stones, Power sparks, Armor in the 4 any sockets).

## Passive swap on page 4 (2026-12-19, tools/passive_swap.py, early score only)
- Muzzy asked: does the Warden correction change its value; is a movement passive better? The sim already modelled Warden correctly (only my explanation was wrong; shield up at 4 of 10 camps — the "3 of 10" line above is off by one).
- Same page-4 stats (Armor 11.3, LD 4, Power 2.4), passive swapped. Early score:
  - Basko: Warden .394 > Duelist .374 > Ravager .356 > Hoplite .351 > ... Outrider .333, Adventurer .331, none .329.
  - Petrus: **Duelist .313** > Warden .232 ≈ Hoplite .232 > Ravager .222 > ... none .128, Adventurer .123, Outrider .118.
  - Salous: **Duelist .361** > Warden .306 ≈ Ravager .306 > Hoplite .292 > ... Outrider .256, Adventurer .255, none .254.
- Duelist (basic attacks stack a mark, up to 3, +5-14 magic each) works on jungle creatures: about +25% basic-attack damage on long camp fights. Contradicts Muzzy's "Duelist is just for ADCs" assumption — tell him.
- Movement passives: about 1 s faster clear. Walking is ~57 s of a ~214 s clear; Outrider is off for the first 5 s after each camp; Adventurer only in grass (25% knob). The gank model starts at the reveal distance, so getting to lane sooner is only counted as clear time — a gap. (Closed 2026-12-19: see "Gank model, approach version" below.)
- Not yet checked: duels/mid8 with Duelist; a solver page with Duelist + Warden (+ Draining).
- Ravager on page 4: Basko fastest clear of all passives (201 s vs Warden 214 s); Salous ties Warden; Petrus switches to one-at-a-time pulls (slower, more Health left).

## Gank model, approach version (2026-12-19, now the default)
- Muzzy: "definitely need to value ganks properly". Built in tools/sim.py (`gank_approach`, `run_gank`, `escape`, `best_gank`), scored in tools/evaluate.py (`gank_part`). Knobs: `gank_*`, `partner_range_units`, `partner_attack_windup_s` in knobs.py. Old model kept as `KNOBS["gank_model"] = "classic"` (`run_gank_classic`, `best_gank_classic`). Tests: tools/tests/test_gank.py.
- **Audit (why Outrider/Adventurer did nothing):** move speed WAS applied in the old chase, but (1) every kit closes the 500-unit start gap with a dash (Basko Q/E/R, Petrus W leap, Salous Q lunge), so Outrider only got him there ~0.1 s sooner; (2) the target could never get away (fixed 5 s window, no tower), so speed never decided anything; (3) the walk to lane, being seen and the escape weren't in the gank at all. Real bug fixed: Adventurer only worked out of combat; its text has no combat rule (it now works in grass any time — no change to clears).
- **The model:**
  1. Approach: walk last camp → nearest lane (terrain path, ~103 m, ~9 s). Outrider off the first 5 s; Adventurer in the grass share. Then 2 s wait in the brush (knob). Outrider/Warden at the gank start now depend on walk + wait (Warden needs 10 s: 9.0 + 2 = 11).
  2. Seen: the last 25 m in sight (minus grass) → P(seen) = 1 − exp(−0.15/s × seconds). ~22% today; seen = laner backs off, worth 0.
  3. Chase: target runs from the lane middle to its outer Binding; safe at 800 units (knob; data has no Binding range) → ~1360 units, ~4-6 s. Damage capped at 100%; a kill ends it, +0.5 bonus.
  4. Escape: 600 units to the jungle edge + 300 into the brush (Adventurer counts there), partner chases at the roster average speed, hits within 300, stops 0.25 s per swing. Petrus spins (+15%), Salous casts W (Haste) if ready.
  5. Value per gank = dealt + kill bonus − Health lost (chase + escape); EV = P(not seen) × value. Tempo: × (reference trip / this trip); trip = 2 × walk + wait + chase + escape + 45 s farming.
- **Passive swap, old → new early score** (tools/passive_swap.py → results/passive_swap.json):
  - Basko: Warden .394→.399, Duelist .374→.380, Ravager .356→.362, Hoplite .351→.357, Rogue .343→.348, Brawler .336→.345, Berserker .335→.344, Outrider .333→.342, Adventurer .331→.340, none .329→.335.
  - Petrus: Duelist .313→.318, Warden .232→.237, Hoplite .232→.237, Ravager .222→.227, ... none .128→.132, Adventurer .123→.129, Outrider .118→.122.
  - Salous: Duelist .361→.364, Warden .306→.310, Ravager .306→.309, Hoplite .292→.294, ... Outrider .256→.261, Adventurer .255→.261, none .254→.257.
  - Same order as before for all 3 shapers. Outrider/Adventurer now beat "none" by +0.004–0.007 (was +0.002–0.004): ties.
- **Muzzy's claim measured:** move speed now counts, but it is small. Outrider: walk 9.00 → 8.63 s, seen 21.7% → 20.0%, trip 72.8 → 72.1 s; chase damage unchanged (damage is limited by cooldowns, and the target reaches its tower at ITS speed); escape unchanged (in combat). With knobs set to favour speed (50 m in sight, 2× spot rate, 20 s farming, 50% grass, longer escape) Outrider is still only +0.006. Kit speed matters more: Salous's passive is worth EV +0.034 → +0.118 per gank (dealt 54% → 61%); Petrus's spin barely (chase 4.92 → 4.87 s).
- **Warden now hinges on the brush wait:** wait 0.5 s instead of 2 → Warden's gank value drops to 0 (score −0.026 Basko, −0.032 Salous, −0.036 Petrus). Ask Muzzy how long he waits in the brush.
- Page rankings (six pages, Petrus 7, Salous 7): unchanged; every early score up 0.002–0.013. "lost" in those tables is now chase + escape (~42% vs ~21% before).
- Stability: every spread ≤ 0.039; the largest (Salous + Adventurer 0.039, Petrus page 1 0.038) come from the clear (known creature swing-timer drift), the gank part moves ≤ 0.003.
- Doubts: all new numbers are guesses (sight 25 m, spot rate, Binding range 800, escape 600, brush wait 2 s, farming 45 s). The lane partner still hits from 0.5 s whatever the distance (old assumption), which ends Outrider early. Ganks start at full Health. Petrus's level-3 gank is a losing trade, so faster trips make his score slightly worse.
- Next: solver pages with Duelist / Ravager / Warden, scored early + mid + late.

## Health Regen worth (2026-12-19, tools/stat_values_page4.py, page 4 + Warden, new gank model)
- Muzzy asked if 3 Regen/5 s is "meh". Score x1000 per point (Regen / Armor / Power / LD% / Health): Basko 1.1 / 1.1 / 6.4 / 2.1 / 0.7 (page 4 already ends the clear near full Health, so all sustain is nearly wasted); Petrus 17.4 / 8.6 / 23.7 / 31.0 / 0.9 (each Regen point = +40 Health by the end of the clear); Salous 9.0 / 3.3 / 6.0 / 20.0 / 0.7 (tankier -> he pulls whole camps, clear 6.6 s faster per point).
- Rule of thumb: Regen per 5 s x (clear seconds / 5) = Health; 3 per 5 over a 200 s clear = 120 Health (~1.6% Lifedrain for Petrus). Per board cell a Regeneration wedge is close to a Draining stone for Petrus. Regen pays only for a shaper who would otherwise run low.

## Ravager pages (2026-12-19)
- Muzzy on Warden's brush wait: "sometimes it's just straight in based on the fight" — both happen; keep gank_brush_wait_s = 2 and remember Warden's gank value is about half real.
- Muzzy prefers Ravager (takes less room). His new page 2 "Rav - Drain,Regen,HP,PWR": LD 4, Regen 3, Power 4.4, Health 10.6, Ravager.
- Scores (early / mid8 / e+mid) vs page 4 Warden: Basko .367/.131/.249 vs .399/.171/.285; Petrus .230/.070/.150 vs .237/.148/.192; Salous .318/.186/.252 vs .310/.143/.227. Weak spot: no Armor, so the duels are weak.
- Solver's best Ravager-only page (tools/ravager_best.py, results/ravager_best_*.png): always Ravager + 2 Draining, fill differs. Basko: + Health stones (LD 4, Power 4.8, Health 49.9), e+mid .274. Petrus: + Armor stones (LD 4, Power 4.8, Armor 9), early .260 (best Petrus early except Lifesteal), e+mid .174. Salous: + Health + Regen (LD 4, Power 6, Health 23.4, Regen 1.4), e+mid .265 > page 4 .227.
