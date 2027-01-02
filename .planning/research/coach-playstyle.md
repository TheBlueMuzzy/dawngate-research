# The Coach reads your playstyle: the material so far (Ideate, 2027-01-02)
Nothing here is decided. /define decides.

Where it stands: an idea from Muzzy, plus a lot of ready data and code. No Coach screen was found on this PC or on GitHub, only its tables and lookups.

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
- Still open: where he looks at it while playing, and whether it is for him or for other players too.

## The community average
- Still open: where it comes from. opendawngate.com's robots.txt closes /api/ to automated reading, so it needs their OK, or players who share their own matches.

## Feelings & hopes
- "I love radar charts and it would be cool to see that in the coach"
- "functionality/display/speed beats the Coach experience we've been building" and "consolidate some of it in clean ways"
- Still open: what he hopes a player feels or does after seeing their own shape.

## Sketch list
- S01 The radar: does your shape next to an average read at a glance, with numbers beside it?
- S02 The live build: does a changing suggestion help mid-match, or distract?

## The questions that matter most for /define
1. Is the playstyle read live, after a match, or over many?
2. Does the Coach follow how you play, or push you towards how that role should be played?
3. Where does the community average come from?
