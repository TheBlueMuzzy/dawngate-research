# Value engine audit (2026-12-26)

"Value engine" = the whole chain: fight sim -> judges -> build search -> worth tables -> Live Coach.
Checked against 276 all-human matches (Nov 1 - Dec 21 2026, about 110 players, fan server; 156 of them with purchase lists) and his 7 recordings (bots).
Muzzy, 2026-12-26: "yes, then clear, then dev it" = save this, he clears, then build step 1 (the real clock). Steps 2-5 are proposed, not yet approved. He sees any build that changes before it reaches the coach or the site.

(With the last pages in, the scripts now count 289 usable matches; the numbers here are from the first 276.)

## What works
- Damage per hit matches his recordings (Viridian, Salous). Average enemy Armor 37 real against 35 at 25:00. Levels at 15:00 and 25:00 (11, 16) are right.

## Gaps
1. **Clock too rich.** knobs `sim2_vim_after_10` = 17,100 Vim to spend at 25:00; real junglers earned 11,016 in total (500 start included).
   - Legendaries 1-6, real median: 10.8 / 17.0 / 22.0 / 27.9 / 31.9 / 38.4 min; share who get there 100 / 95 / 77 / 54 / 33 / 19%. Sim: about 9 / 12 / 15 / 18.5 / 22 / 25.
   - Median match 29.6 min. Buys 5 + 6 hold about 39% of the score (`checkpoints` weights, `sim2_horizon_s`); by real match lengths about 10%.
   - `sim2_anchors` (where item worth is measured) assume the same rich clock: 5,700 other Vim at 15:00, 14,250 at 25:00.
   - Rescored the 13 rework searches' finalists on the real clock (tools/audit/clock_rescore.py). Coach's build against the best: gap over 0.04 on both clocks for desecrator + petrus speedy-cc-tank, salous + basko dot-tank; only freia:burst newly (0.049). These finalists were FOUND on the rich clock: a full search may find better.
2. **Judges a fight that doesn't happen.** 234 fights in his recordings: 84 were 1v1, 84 against two or more, 0 an even 1v1 with both over 80% Health. Human matches: 54% of kills have 2+ others within 15 s.
3. **The coach values items without his playstyle.** `planFor` in tools/live_coach/build.mjs always reads goal `<shaper>_basic` (duel 1, gank 1, reach 0.25) from results/coach_worth.json, made 2026-12-23, before the later sim fixes. Defiance and Hope read 0.50-0.75 there; the tank builds are made of them.
4. **Passives switched off.** `IGNORED` in tools/items.py: 22 passives, on 19 of 59 legendaries (Tenacity, Unshakable, Swift Recovery, Mortal Strike, ally auras ...). The average enemy (`late_game.make_enemy`) never stuns or heals.
5. **Matchup kits:** 16, and only 45% of human picks are among them. Missing, most picked first: Kensu, Ashabel, Basko, Zalgus, Sakari, King of Masks, Tess, Voluc, Salous, Kindra.
6. **Damage mix:** sim 40% magic; hunters take about 58% (ESTIMATE: counts all creature damage as physical). Check before using it.
7. **No link from Vim to winning.** How often a number at 15:00 picks the winner (50% = coin flip): team Vim lead 90, team kills 89, all five coach grades together 76, his Vim 75, objectives 74, KDA 73, items 63, farm 61.
   - 1,000 team Vim = about +0.5 log-odds at 15:00. Bindings and wells add nothing measurable beyond the Vim they already pay (wide error bars).
   - 28% of kills are followed by a binding / well / guardian for that team within 45 s; 71% of bindings had a kill just before.

## The order (step 1 first)
1. **Real clock:** income curve, anchors, weights by real match lengths (data/human_clock.json), damage mix after checking it; then search all 20 builds again. New behaviour behind a knob, the old numbers must still come out with it off.
2. A worth table per playstyle for the coach, with each style's own judge.
3. A group-fight judge: stuns, healing cuts, allies, then the ignored passives. Follow his "real fight" brief in STATE.md.
4. Vim -> win chance, for "back now?", "Parasite now?", "take the binding"; then look at the grade weights (ask him first).
5. The missing enemy kits, most picked first.

**Weighed:** the group fight is the bigger realism gap, but the clock is a small fix that touches every build, so doing it first avoids searching twice.
**Limits:** small player group; a Vim lead goes with winning, which doesn't prove it causes it. Raw item win rates mislead (people finish expensive items in games they are already winning), so never rank items by them.

## Step 1 built (2026-12-26): env DG_CLOCK=human
- Up to 10:00 the sim was already right. After it: Vim, levels, anchors, match lengths, and last hits (137 at 25:00 against the sim's 250; not in the gaps above).
- Damage mix: 47% magic before defences, not the 58% of gap 6 (that was after his Armor). Results per style: STATE.md.

## Step 2 built (2026-12-26): tools/style_worth.py
- Gap 3 is closed: the coach rates items per playstyle (results/style_worth.json). How and why: the tool's header, results: STATE.md.

## Run it again (from the repo root)
- `python tools/style_worth.py <shaper:style,...>` then `python tools/style_worth.py table`
- `node tools/audit/damage_mix.mjs` -> data/damage_mix_human.json · `python tools/clock_search.py <shaper:style,...|report>` · `python tools/clock_hand.py`
- `node tools/audit/fetch_pages.mjs` more matches (into results/live_feed/pages, git-ignored, holds player names) · `node tools/audit/human_clock.mjs` -> data/human_clock.json
- `node tools/audit/human_check.mjs [folder]` engine against real matches (item lines only make sense on matches with purchase lists) · `node tools/audit/win_check.mjs` Vim and winning
- `python tools/audit/clock_rescore.py <shaper:style,...>` finalists on both clocks (needs PYLIBS, see STATE.md; about 15 s a style, run 3 lanes at once)
