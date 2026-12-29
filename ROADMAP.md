# ROADMAP — Dawngate research

North star (Muzzy, 2026-12-23): the **Live Coach** is a big separate step later. "Any work we do now should be in support of building a foundation for that."
Live Coach = an app that watches his match and suggests the next item, when to back, when to go for a milestone (Parasite, spirit well), against the enemy team's state. Heavy sims run ahead of time into tables; the live part only looks things up (+ a few sims under 1 s).

So every step below is judged by one question: **does it give the coach a table it can look up, or a sim it can trust?**

## ✅ Done — live on the guide (thebluemuzzy.github.io/dawngate-research)
- Loadout page solver + the 3 loadouts (built in game)
- Basko — the sim's pick = his cooldown-engager build
- Freia — guide page
- Petrus — 3 build tabs (Armor Bruiser / Scaling / Burst) on Sim 2.0
- ✅ released 2026-12-26: 20 playstyles, one tab each, the same builds as the Live Coach; tested starting items
- ✅ released 2026-12-24: Salous, Desecrator, Viridian on their basic builds; Basko/Petrus/Freia refreshed with the sim's picks on the game's cooldown formula; "What the sim can't see" notes

## ✅ Done — on the work branch `dev/sim2-c` (not on the site yet)
Coach foundation: a sim that plays the early game like a real match.
- (c) Desecrator + Viridian kits — 6 junglers in the sim
- (d, d2) Parasite, all 3 stages, solo + team takes
- (e1, e1b) real enemy kits, 2 enemy pools (bots / 2014 humans), 3 behaviour presets, team-comp sampler
- (e2a, e2b) ward/vision model + first-clear decision tree (beats the fixed route in all 36 cells)
- (f) Muzzy's answers applied; build picks start from each jungler's best opening
- (g) basic build for all 6 on the game's real cooldown formula (approved 2026-12-24); coach lookup tables (worth, threat, item types) + tools/coach_lookup.py; Petrus Fluidity checks

## 🔨 Now — value engine (notes/VALUE-ENGINE-AUDIT.md)
- ✅ step 1 searched 2026-12-26, 4 build changes OK'd (STATE.md) · ✅ step 2, item values per playstyle in the coach (2026-12-26) · ✅ both released 2026-12-26
- Steps 3-5 proposed 2026-12-26, not approved yet: group fights · Vim into win chance (covers Next #3 and #4) · missing enemy kits (feeds Next #2)

## ⏭ Next — more foundation (order = my pick, Muzzy can reorder)
1. ✅ (2026-12-24) `/deliver` — Salous, Desecrator, Viridian on the guide; refresh the other 3
2. Matchup builds — "what to buy vs this team" per shaper (the threat table, used in the build search) → the coach's core lookup
   - Muzzy's notes for it (2026-12-24, his words condensed): human players buy Armor heavier when an enemy physical shaper is "popping off" (MR the same vs magic), but still inside their role — an ADC buys Armor that also has Power; a tank buys Health + resistances, sometimes Haste with them. Rage is bought in answer to armor stacking ("rarely bought unless the enemy tankiness is a problem"). Junglers duel more than most (counter-jungling, meeting the other jungler, a laner rotating to push them off), so dueling matters for a jungler overall — maybe why Conquest earlier feels right.
   - So: the enemy's items react to the threat (by role), pierce items (Rage etc.) are judged against that enemy at each buy time, and each goal's duel weight gets a look for junglers.
3. Back-timing table — when a back pays (Vim carried, minute, Health) → the coach's "back now?"
4. Milestone table — when Parasite / spirit wells pay, solo or with a laner → the coach's "go now?"
5. Playstyle builds — only for playstyles Muzzy names (e.g. on-hit Salous)
6. ✅ (2026-12-25) Starting items: Muzzy picked Resilience + 3 potions for everyone, Power + 3 for Viridian (tools/starting_items.py → results/starting_items.txt; data: picked_start). In the Live Coach mock-up; on the guide site at the next /deliver.
   - **Every new shaper gets this test before its start is shown** (Muzzy). tools/tests/test_starting_items.py fails and the coach refuses the shaper without it.
   - Hunger + 1 is the close second for some, not picked: "I don't mind hunger if it's actually a healthy clear, but it doesn't really look like it". Viridian ends near full Health with any start.
   - Time + 2 on Salous (Muzzy's idea: Time brings W back sooner, W gives Haste): the fastest clear (266 s vs 280 s) but he dies in it. W's Haste doesn't compound with Time: Time saves 11.4 s of fighting with W's Haste on, 12.4 s with it off.
   - Life + 3 for Desecrator (the wiki's start) loses to Resilience: same clear time, 335 vs 610 Health left.
   - Not checked against a real clear on Salous, Desecrator or Viridian.

## 🚀 Live Coach — version 1 defined 2026-12-25 (notes/live-coach/DESIGN.md, "Version 1"), next: build it on `dev/live-feed`
- First hurdle: getting live data out of the game (self-hosted match logs: dgsim.log + matchrec_*.txt; finished main-server matches are public, see notes/live-coach/FEED.md)
- ✅ live data proven, screen approved, version 1 scope set
- 🎛️ version 1 built 2026-12-25 (tools/live_coach/), waiting for his first real match with it

## Ideas
- 2026-12-29 — WEAVER, an unreleased shaper whose whole kit (scripts and numbers) is still in the game files, but not the model. Muzzy played them at the office visit: "that might have to be the next shaper we do". Plan: notes/new-shaper/WEAVER.md.
- 2026-12-26 — KIT WRITTEN DOWN: Beryl, notes/new-shaper/BERYL.md. A new shaper (Muzzy: "i have an idea for a general kit already"; kit not written down yet). Claude's suggested route: an existing shaper's body with changed abilities + a custom skin; Muzzy designs the kit, Claude balances it in the sim against the 6 junglers, bots on This PC to test. From the fan server's v1.4 files, nothing tried: skins are supported (skins/README.txt), changed ability scripts per match look supported (host/lua/dgsim_mods.lua), a truly new shaper (own slot, model, animations) = no support found. Main server only with Aisoga's OK. The sim can't judge feel, skillshots or 5v5 (audit steps 3 and 5 help).
- 2026-12-23 — Live Coach features (Muzzy): expected Vim now vs actual → ping to farm more / money pigs / spirit well caps; expected farm now vs actual; Parasite evolution timers; buff camp spawn pings; spirit well unlock + cap pings; next item to buy, updating live; "whatever is possibly useful and helpful for the player based on all the data". Data we already have for it: expected Vim curves per jungler + opening (first-clear tree, step f), camp/Parasite timings (notes/sim2/map_vim.md), next buy + swaps (coach_lookup, step g). Missing: spirit well timings as a table, a 'behind by X → do Y' table, live match data.

## 🙋 Open on Muzzy's side
- One logged real clear each on Desecrator and Viridian (later Basko, Salous, Freia)
- Freia Defiance bug (from step c)
