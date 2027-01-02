# ROADMAP — Dawngate research

North star (Muzzy, 2026-12-23): the **Live Coach** is a big separate step later. "Any work we do now should be in support of building a foundation for that."
Live Coach = an app that watches his match and suggests the next item, when to back, when to go for a milestone (Parasite, spirit well), against the enemy team's state. Heavy sims run ahead of time into tables; the live part only looks things up (+ a few sims under 1 s).

So every step below is judged by one question: **does it give the coach a table it can look up, or a sim it can trust?**

## ✅ Done — live on the guide (thebluemuzzy.github.io/dawngate-research)
- Loadout page solver + the 3 loadouts (built in game)
- Basko — the sim's pick = his cooldown-engager build
- Freia — guide page
- Petrus — 3 build tabs (Armor Bruiser / Scaling / Burst) on Sim 2.0
- ✅ released 2026-12-24: Salous, Desecrator, Viridian on their basic builds; Basko/Petrus/Freia refreshed with the sim's picks on the game's cooldown formula; "What the sim can't see" notes

## ✅ Done — on the work branch `dev/sim2-c` (not on the site yet)
Coach foundation: a sim that plays the early game like a real match.
- (c) Desecrator + Viridian kits — 6 junglers in the sim
- (d, d2) Parasite, all 3 stages, solo + team takes
- (e1, e1b) real enemy kits, 2 enemy pools (bots / 2014 humans), 3 behaviour presets, team-comp sampler
- (e2a, e2b) ward/vision model + first-clear decision tree (beats the fixed route in all 36 cells)
- (f) Muzzy's answers applied; build picks start from each jungler's best opening
- (g) basic build for all 6 on the game's real cooldown formula (approved 2026-12-24); coach lookup tables (worth, threat, item types) + tools/coach_lookup.py; Petrus Fluidity checks

## 🔨 Now — step (h) Matchup builds (Next #2), on dev/matchup-builds

## ⏭ Next — more foundation (order = my pick, Muzzy can reorder)
1. ✅ (2026-12-24) `/deliver` — Salous, Desecrator, Viridian on the guide; refresh the other 3
2. Matchup builds — "what to buy vs this team" per shaper (the threat table, used in the build search) → the coach's core lookup
   - Muzzy's notes for it (2026-12-24, his words condensed): human players buy Armor heavier when an enemy physical shaper is "popping off" (MR the same vs magic), but still inside their role — an ADC buys Armor that also has Power; a tank buys Health + resistances, sometimes Haste with them. Rage is bought in answer to armor stacking ("rarely bought unless the enemy tankiness is a problem"). Junglers duel more than most (counter-jungling, meeting the other jungler, a laner rotating to push them off), so dueling matters for a jungler overall — maybe why Conquest earlier feels right.
   - So: the enemy's items react to the threat (by role), pierce items (Rage etc.) are judged against that enemy at each buy time, and each goal's duel weight gets a look for junglers.
3. Back-timing table — when a back pays (Vim carried, minute, Health) → the coach's "back now?"
4. Milestone table — when Parasite / spirit wells pay, solo or with a laner → the coach's "go now?"
5. Playstyle builds — only for playstyles Muzzy names (e.g. on-hit Salous). Named 2026-12-24: Desecrator = DoT + lots of Haste + tanky, to CC a lot; Viridian = burst assassin, squishy, so survival + fast kills → step (h2) right after (h)

## 🚀 Later — the Live Coach (separate project step)
- First hurdle: getting live data out of the game (self-hosted match logs: dgsim.log + matchrec_*.txt; the main server's API needs a token)
- Then: read the match state → look up the tables → suggest. Design it in /ideate → /define when we get there.

## Ideas
- 2026-12-23 — Live Coach features (Muzzy): expected Vim now vs actual → ping to farm more / money pigs / spirit well caps; expected farm now vs actual; Parasite evolution timers; buff camp spawn pings; spirit well unlock + cap pings; next item to buy, updating live; "whatever is possibly useful and helpful for the player based on all the data". Data we already have for it: expected Vim curves per jungler + opening (first-clear tree, step f), camp/Parasite timings (notes/sim2/map_vim.md), next buy + swaps (coach_lookup, step g). Missing: spirit well timings as a table, a 'behind by X → do Y' table, live match data.

- 2027-01-02 — Coach reads your playstyle (Muzzy): bring the best of dawngate-balance's Items tab into the Live Coach "in clean ways" (Muzzy: its "functionality/display/speed beats the Coach experience we've been building"; it is "a big sprawling thing", so consolidate). "what if it analyzed your playstyle, and modified those sliders accordingly, and then modified your build (keeping in mind what you've already bought)". Plus a radar chart: your playstyle next to the community's average ("I love radar charts"). For later, "when we work on that". Data and code we have for it: the 6 jobs + 12 playstyle goal sets (dawngate-balance/model/roles.mjs); a build for one shaper + goals + enemy team in about 1 s (model/items-suggest.mjs, needs a "these are already bought" option); per-player damage dealt/taken of his finished matches (match_seats.stats, see notes/sim2/damage_mix.md). Missing: which stats stand for burst / poke / control / allies; a community average (needs other people's match stats, per role); a check of the 1 s builds against this repo's tables before the coach trusts them (that engine is 10 s fights, not a whole match). Radar notes: fixed axis order, one scale, two shapes at most, compare with the same role, numbers beside it.

- 2026-12-24 — Coach build grade S+ to F (Muzzy): rate the build you hold now against the best build possible at this minute, for 1-6 items; the grade falls as the game clock moves on if you haven't bought (an S+ 3-item build goes down when you "should have more stats by that time"). Also a grade per aspect: KDA, Vim, creep score, etc. (needs more match data). "a fun way to get a ranking from your coach to drive your decisions". Talk more later. Data we have for it: per-shaper item worth + buy times per slot (step g/h), expected Vim curves per jungler (step f tree).

## 🙋 Open on Muzzy's side
- One logged real clear each on Desecrator and Viridian (later Basko, Salous, Freia)
- Freia Defiance bug (from step c)
