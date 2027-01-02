# The Coach reads your playstyle: the material so far (Ideate, 2027-01-02)
Gathered in Ideate. /define decides the rest. What Muzzy already picked is under "Picked".

## Picked (Muzzy, 2027-01-02)
- **No poke arm** ("1.b"). In its place, his idea: "maybe we put farm in that place? or objectives can somehow fit? (structure damage, spirit well workers killed, wells capped, parasite damagage?) idk if these are any good or can just be visualized as numbers elsewhere. you decide what works".
  - My decision: a sixth arm, **Map pressure** = damage to structures, the Guardian, wells and workers, per minute. Farm stays a grade.
  - Why not farm: it mostly says which role you play (bots, creeps a minute: laners 2.1, Hunter 2.5, the two support-like roles 0.9 and 0.4), and the Coach grades it already.
  - Why not the game's own `damageToObjectives`: its label is "To buff creatures and the parasite", so it is mostly jungle buffs (Hunter 665 a minute, others 21 to 103).
  - Checked on 27 bot seats in 3 matches, so it's a small test. The mix moves partly with damage (0.47) and little with the other arms (0.19 or less).
  - Named Map pressure because the Coach already has a grade called Objectives (the team's takes). This one is the player's own share.
  - Parasites, wells capped and workers killed are shown as plain numbers beside the radar.
- **Arms, in this order:** Damage, Burst, Map pressure, Control, Helping allies, Toughness. Middle ring = the usual player of the same role.
- **Burst** = the average of the five best 3 second windows on one enemy shaper, as a share of their Health (Muzzy asked for 3 seconds). Needs every hit in the log: damage_log_limit=200000 (notes/live-coach/FEED.md on main).
- **When:** after the match, "during the report card portion of the Coach".
- **Where:** "in the Coach window".
- **Who for:** "it's going to be a mod that people can load in to the client's mod system". Not possible as it stands: the official mod format holds no code or screens.
- **Sliders:** five arms match one. Map pressure has no slider, so it is shown but doesn't change the build. The poke slider keeps the playstyle's own value.

Where it stands: an idea from Muzzy, plus a lot of ready data and code. The Coach itself is built and on this repo's `main` (tools/live_coach, notes/live-coach/DESIGN.md), with a report card screen. This branch is 92 commits behind main, so build this on a new branch from main.

## Core loop
- Already clear: "what if it analyzed your playstyle, and modified those sliders accordingly, and then modified your build (keeping in mind what you've already bought)"
- Your ideas: a radar chart, "tells the player their playstyle, and the communities average playstyle or something"
- Still open: is it read during a match, after it, or over many matches?

## Things in play
- Already clear: six jobs (damage, burst, poke, toughness, helping allies, control), 12 playstyle goal sets, the build (3 core, 2 offensive, 2 defensive), what you already own.
- Already clear (2027-01-02), on the goal sets: "those are good enough for now. I like your assumptions, but we'll test it against live matches at some point and they can be modified then, or we'll have the community give their input"
- Still open: how a playstyle differs by shaper. His view: "every shaper can be played in multiple ways depending on the build".

## What a finished match records (first-hand: B:\Dawngate\data\accounts.db, 3 matches, 30 seats, 1 human)
| Job | Stat that could stand for it (my reading) | How good |
|---|---|---|
| Damage | damageToShapers per minute | good |
| Toughness | damageTakenFromShapers + damageAbsorbed, per death | good |
| Helping allies | healingDone minus healingSelf | partly: shields on allies not seen as their own number |
| Control | ccCausedStunMs, ccCausedSlowMs and the rest | needs cleaning: one seat has 670 s in a 42 minute match, so it seems to add up every target, maybe jungle creatures too |
| Burst | largestHit | weak: one hit, not a 3 second burst |
| Poke | nothing direct | missing |
- Also there: every purchase with its time, and Vim, XP, level and last hits for every minute, for all ten players.
- Only matches on his own server are stored here. Matches on the main server are not.

## What exists to build on
- `dawngate-balance/model/items-suggest.mjs`: a build for one shaper + goals + enemy team in about 1 second. Needs a "these are already bought" option.
- `tools/coach_lookup.py`: next buy, what answers these enemies, swaps. Six junglers only.
- The two don't share an engine. Balance plays 10 second fights, this repo plays longer stretches of a match. They have not been compared.

## Frame (platform, when, who)
- Already clear: the Live Coach watches his match and suggests (ROADMAP north star).
- Settled: see Picked.

## The community average
- Already there: tools/live_coach/humans.json on main, 79 real Hunters, for the five grades only. Its source, the public match pages, should have the totals for five arms (not checked field by field). Burst needs single hits, which those pages don't have.
- Still open: robots.txt on opendawngate.com closes /api/ to automated reading, so ask its maker before collecting more. Burst needs players' own recordings.

## Feelings & hopes
- "I love radar charts and it would be cool to see that in the coach"
- "functionality/display/speed beats the Coach experience we've been building" and "consolidate some of it in clean ways"
- Still open: what he hopes a player feels or does after seeing their own shape.

## Sketch list
- S01 The radar: does your shape next to an average read at a glance, with numbers beside it?
- S02 The live build: does a changing suggestion help mid-match, or distract?

## The questions that matter most for /define
1. One match, or the average of your last few? One match says more about that game than about you.
2. Does the Coach follow how you play, or push you towards how that role should be played?
3. Where does the community average come from?
