# Live Coach: the design so far

Started 2026-12-25. Screen approved, version 1 built (tools/live_coach/). Earlier feature ideas: ROADMAP.md (Ideas) and, on `dev/matchup-builds`, the S+ to F build grade.

## Decided (Muzzy, 2026-12-25, his words)
- **Ping:** "an audible ping that says "look at me" when a state changes would be good."
- **Look:** "treat it visually (loosely) as a reportcard"; "i don't want it to ACXTUALLY look like a report card (yet maybe)".
- **Top box:** "a 'do this now' box with the simplest icon/graphic of what i should do RIGHT NOW."
- **Below it:** "horizontal categories of things that I'm being graded on."
- **At the end:** "end of match report card with overall rank".
- **Yardstick:** never bot matches. "that match was against bots and i was absolutely trouncing them ... that's likely not wha tyou should be basing values against".

### His notes on wireframe 1 (2026-12-25)
- **Where:** second monitor. Dark mode. No A-G tags ("it's distracting").
- **Pace:** "i'd be checking in every 5 seconds, a lot can change suddenly." So everything must pass a glance.
- **Layout:** categories side by side ("i kind of like the side by side better"), "then under that would be the build + ability leveling chart you made in the artifact" (= the live guide's, site/).
- **Looks:** "barely any visual hierarchy, some fonts are so small and won't pass the glance test. You're not using Dawngate Icons and font colors where you should." The up/down arrows were unclear; the bars should be much clearer.
- **Three-way comparison on each grade:** this match, "my usual score", and "where other players are on average", all at once.
- **Split the top box:** left = what to do now; right = "start thinking about this" (e.g. Parasite coming up soon).
- **Build:** "full build with proper icons and hoverstates like in the other artifact". Dynamic, "changing to show me what I should be aiming for". 3 items are core ("like a yellow outline or something"), "the other 3 are usually the flexible ones."

### His notes on mock-up 2 (2026-12-25)
- **No orders** (replaces "do this now"): "I don't think I want it to tell me to go in, or go back or anything like that ... this is measuring your performance and letting you know what you can do to improve it. not tell you when to 'back off'."
- **Ranks:** "sans serif, thick".
- **One bar:** low and high bound; fill = now, vertical line = you usually, a quieter line = others.
- **Build:** small basic + advanced icons above each legendary; the white border goes on the one his Vim can buy at that moment. "Next" bold, the item not; "Need XXXX Vim".
- **Abilities:** show the spells (learned at 1, 10 and 20: that is why 10 and 20 have no ability point).
- **Categories:** "I'm not sure these are all the right categories ... let's define them first." Icons come after that (his ideas: hammer = Build, flame = Vim, fist = Fights, minion silhouette = Farm).

### His picks (2026-12-25), after seeing the lists
- **Messages, only these:** Take Parasite · Take a spirit well · Buy X · Farm more · X buff up · Consider X spell · Sell X for Y. "if I didn't call it out. then i didn't like it from your list. mostly because the things you were syaing were all pretty visible elsewhere."
- **Items** (was Build): "how many items you 'should' have at any time ... you should have 3 Legendary, but you only have 2 legendary and a basic, so you're behind, and thus some grade is given."
- **Vim:** "should be around this vim value at this point ... essentially equivalent to Items in a way. so maybe we try it for now, but it might go."
- **KDA** (was Fights): "Assists can just count nearly the same as kills ... supports don't always get kills, but they do participate. KDA = successful fight participation".
- **Farm:** "good as is i think."
- **Objectives:** keep, it's the team's: "the grade may make you realize you need to help, or get the team to go for something. Again, measured against what other games have accomplished by this time."
- **Icons:** "much simpler icons ... some are too detailed, and don't even match" -> five plain solid shapes drawn as one set (hammer, flame, fist, minion, flag). The flag is my pick.

### His notes on mock-up 4 (2026-12-25)
- **Never blank:** "There's ALWAYS something to do though. Farm, Objectives, Gank, etc. figure it out."
- **Names:** This Game, Your Average, Community Average.
- **Dropped:** "Consider X spell". **Kept:** "Sell X for Y" ("it COULD show in longer games").
- **His ideas, both proven:** tell who took Parasite from the Vim it gives; tell when an assist happened from the Vim it pays.
- No games against people on the main server yet, so don't look his account up; asked and closed.

## After the first real match (2026-12-25): BUILT, waiting for his next match
His words: "zero messages about the enemy state going forward ... just guide us on obvious map situations and build flow" · "buy > Wells > parasite > buffs is a better order" · "the goal is for the coach to give the 'best option' in the moment, not just the best option overall" · "the Objectives section should tell the player when they are behind on something".
- **Messages:** no ganks, nothing about enemies, no "Take Parasite / a well / a binding". Parasite only spawns or evolves. Every well unlock is told, whoever holds it. Dead: only shopping.
- **Coming up -> Do this now:** what happens becomes news, 12 s each, in his order; older than 45 s = dropped. Small camps are only the filler. Money Pigs count as a buff (my call).
- **Vim to go instead of a time:** five ways to guess the time, backtested on 3 matches, were often more than 15 s off.
- **Build row = advisor.mjs** (its top explains the rating; TUNE has every number). The guide's six stand unless this match or his own buys speak for something else: a plain rating of single items would have rewritten tested builds in normal matches.
  - Uses the enemy picks, their kills and their items as last seen, silently.
  - Off-plan legendary: takes the place of the open item most like it, flexible first. Off-plan advanced: the best legendary it builds into. Basic: "Also holding".
  - Sell: bag full with a leftover in the way, or a full build with an item that is wasted in this match (600+ better, and 600+ of it because of this match).
  - His own sales (2026-12-26): quiet for 20 s while he shops, his purchase takes that place, the coach never says to sell an item he picked himself and never suggests one he sold.
- **Grades:** letters = where he is now, at the end = where he finished. Match Average = the five averaged, S+ only when all five are S+. "Best stretch" is gone.
- **Objectives** says what he is behind on: bindings (new: usual count per minute, humans.json), first binding, workers.
- My numbers, not his: 12 s, 45 s, all of TUNE.
- **Viridian's kill build: DECIDED and BUILT 2026-12-25** (tools/live_coach/kill_builds.json; the guide site keeps its own build). Destruction > Conquest > Judgement > Decay > Potency > Dominance. **Changed 2026-12-26:** Passion 4th, then Potency, Dominance, no Decay (his call); Freia (on-hit) and Salous (kill) have their own builds there too.
  - No "behind" mode: "15% behind is probably fixable by playing smarter - going for the right kills, so I'm not concerned."
  - The coach's own swaps may only bring in Rage, Pain, Divinity, Wisdom or Hostility (my call). What he buys himself still counts, whatever it is.
- **Enemy items: DECIDED and BUILT 2026-12-25.** His words: "you can see the most up to date information based on the last time you saw them not in teh fog of war. if they go into the fog of war with 28 farm, then they may come out with more ... same for items. so you should only be able to operate on information from the last time they were visible."
  - So: per enemy, keep what was true at the last moment his team saw them (items, level, farm). Purchases made in the fog stay unknown until they are seen again. This replaces "enemy purchases are left out".
  - How: E item lines give every enemy buy; hold them back per seat and release them when that seat's S line passes visibleTo(his team). Then advisor.mjs match() can weigh their items too. Kills stay live (I assumed the game announces them; he hasn't confirmed).
  - Still no message about enemies: it only moves the item ratings.
  - **Built** (seen.mjs keeps what was last seen; advisor.mjs match() weighs it). Two effects, both my call:
    - More Armor than usual makes Rage better and flat penetration (Destruction) worse; a soft team the other way round. Only Desecrator looks at their Magic Resistance. "Usual" = what the same Vim buys on average, so buys hidden in the fog never make an enemy look soft.
    - Enemies with clearly more items count for more, like the ones with kills.
  - Vim value: from the sim's measured worth of 30 penetration (Destruction's passive), per shaper. At most 1500 for one item.
  - A dead enemy doesn't count as seen, though the recorder marks them so. Farm isn't used: the ratings have no use for it.
  - Fixed on the way: after one swap, any high-rated item could follow with no reason from the match. Every change is now measured against the guide's item for that place.
  - Not weighed yet: enemy Health and healing items (Ruin, Decay, Pain, Corruption).
  - On the 3 recordings the build row is the same as before. An all-tank team is only tested as a made-up team. His team learns of a buy about 20-25 s later, at worst 7 minutes.

## Version 1: DEFINED 2026-12-25
Muzzy: "you can just move forward ... we're not changing anything". So this is the short define: no pillars or pitch, the approved screen (mock-up 6) already settles them. The scope calls below are Claude's.

**How it should feel** (his picks)
- Main: "I always know what's next" and "I'm beating my own average". A little of "I'm getting better, and I can see where".
- "This is a coach. you're not bossy, you're informative."
- It works when: he uses its messages without the pings annoying him, and he looks at This Game against Your Average on his own.

**In one line:** the approved screen, running by itself on the second monitor during a real This PC match.

| Must | Why |
|---|---|
| Mock-up 6's screen fed by the running match, up to 5 s late | the point of it |
| One double-click starts it; it waits for a match, follows it, then waits for the next | no commands to type |
| The ping, with its on/off button | he looks over when something is new |
| Report card when the match ends | his "end of match report card" |
| Every finished match goes into Your Average | "I beat my average" needs his own real matches |
| Only what his team can see | his rule; the mock-up still reads some things raw (well, Parasite, binding and camp states): check each one |
| The 6 shapers with a guide; any other gets a plain "no guide for X yet" | build, camps and start come from the guide |

- **Should:** grades only (no build or camps) for the other shapers · a list of past report cards.
- **Could:** voice instead of a ping · hits and Health from the instant log.
- **Won't, for now:** main-server matches (its terms; needs Aisoga's yes) · orders like "go in / back off" · vision grade · phone page.
- **Vim grade:** stays in; decide after real matches ("maybe we try it for now, but it might go").

**Risks, and the cheapest test**
- Bots flatter Community Average (real players): the two recordings average 87 and 77 overall, and end at 98 and 91. So Your Average is the bar to watch against bots; his average is made of bot matches too.
- Pings: 25 and 36 news messages in the two recordings (some are silent repeats). Test: one real match, then ask which ones annoyed him.
- Live must equal the mock-up: feed a recording in piece by piece, and the grades and messages must match mock-up 6, apart from what the fair view hides.
- Runs on the laptop first. The PC last had launcher v1.2, which doesn't record: it needs v1.4 and the two Start-Server.ini lines (FEED.md).

## Mock-up 6 (2026-12-25): BUILT, approved
### 1. Grades: on the expected value = A
- His words: "i see F when i start the game, for VIM, but technically i'm A (equal to the expected value at that moment). when i get behind, my rank drops, when i go above, my rank increases. that kind of functionality is what I want all of the categories to do really. if we're ahead on spiritwell workers, my grade goes up, if we're behind on when the first binding is taken, then my rank goes down. you should be able to grasp that and extrapolate functionality across the rest."
- **Built (score.mjs, 5 tests):** expected = the middle half of real junglers at that second, averaged; 0:00 = 500 Vim and nothing else. On it = 75 points (A). One normal-sized lead = +20, one deficit = -32; "normal-sized" is how much real junglers differ then, with a floor so one kill or camp early on doesn't swing it. No blank grades.
- **Objectives = three leads added:** taken (bindings + wells + Parasites) against the usual count by now (x0.6) · our workers against a usual team's (x0.5) · our first binding against the usual 13:48 (x0.5), also behind while they have one and we don't. Its bar shows that total lead, middle = usual.
- **Usual workers = 30** (8 more a minute until then), worked out from real teams' well Vim at 1.5 a minute per worker. Enemy workers are not used: they can be in the fog.
- My numbers, not his: 75 / 20 / 32, the floors, and the x0.6 / x0.5 weights.

### 2. Which camp to clear, instead of "Farm more"
- His words: "until the first camps spawn. it says 'farm more'. it should say which camp to go for - which is specific to each shaper. after the buff clear, it should say either 'clear all blue/green/red camps' or clear Blue/Green/Red camp. basically, you've created the guide for which camp to clear already for some shapers. so just tell me which ones at the approximate right time since you know when they clear. then you'll have approximate timers for them to let me know when they come back up."
- **Data:** `route` per shaper in site/src/data/guide.json (6 shapers, bottom-left side only: mirror it for the other side; end = gank or back). Salous starts at the Blue buff, the other five at the Green buff. fungus = Blue, fish = Green, ugger = Orange, boar = Money Pigs.
- **Timers are exact:** the recording has each camp's death and return time (small camps 3:00, buffs and pigs 5:00; both recordings agree).
- **His answers:** Ugger = Orange ("i mistakenly called it red"). "i don't want it to say wrong way ... players can choose to not follow your advice because of many reasons. let them do that, but suggest the 'right' thing. stick to the guides route, but also, it's okay if they deviate - this is a game of reactions".
- **Built:** "Start at Blue buff" + countdown · "Clear Blue camps" (3 left), "Clear Blue camp" where the route splits a colour · if he goes another way it finishes the colour he is on, then returns to the route, and never mentions it · route done: gank or shop · after 8:00 the fullest, nearest colour · "Blue camps are back" (two small ones up) · countdowns per colour. Buffs are named by colour too.
- Not seen in a recording: the gank / shop line at the end of the route (he never finished it inside 8:00), and the mirrored side (both matches were bottom-left).

## Mock-up 5 (2026-12-25). My calls, not his:
- **When nothing is new** the box takes the lowest grade of Farm / Objectives / KDA that can be acted on: Farm more · Take Parasite, a well or a binding · Gank top/bottom. It holds at least 20 s and makes no sound; only news pings.
- **Gank** = an enemy his team can see right now, in a lane, under 60% health or on our half. Under 35% and close by = news.
- "Buy <part>" shows for 20 s, "Buy <legendary>" until bought.

## Starting items (Muzzy, 2026-12-25)
- The big box says "Buy Resilience + 3 potions" (Power for Viridian) from 0:00 to 1:00, then "Start at <buff>". Not shown in the build section.
- Mock-up 6 approved with this: "it's feeling right now. continue".

## Mock-up 3 (2026-12-25), waiting for his notes. My calls, not his:
- **Bar ends:** the lowest and highest of the 79 real junglers at that minute (high end stretched if his usual is above it). Past the end = full bar. Numbers are in the hover card.
- **Trees:** green dot = already held. A part he holds counts for the next item first.
- **Spells:** the guide's picks dimmed until learned, then the one he really took.

## Mock-up 2 (2026-12-25), the calls still in use. My calls, not his:
- **Top:** right of the feedback box: up to 3 things due in the next 2 minutes, counting down. Then clock + overall.
- **Grades:** letter and the number. "Climbing" or "Slipping" = moved more than 4 points in a minute (replaces the arrows).
- **Build:** the guide's build (site/src/data/guide.json). Core = gold border; bought = full colour + tick; the rest dimmed. Items he buys off-plan take a flexible place. The flexible defence swap (Faith / Glory for Basko) follows the enemy team's magic share, weighted by kills: 60% magic or more, 40% or less.
- **Abilities:** solid = points spent, outline = the guide's order for what's left.
- **Ping:** when a message appears.

| Grade (20% each) | Measured by |
|---|---|
| Items | legendaries finished; a part counts as its price's share of a legendary (2,800) |
| Vim | total Vim earned |
| KDA | kills + 0.8 x assists - deaths |
| Farm | creatures + minions killed |
| Objectives | bindings + spirit wells + Parasites our team took (1 each) |

- **Letters:** S+ 95, S 85, A 65, B 40, C 20, D 8, F.
- **Report card:** letters = average over the match; bars = the final numbers; best stretch; what to work on; final build.

## The yardstick: humans.json
- 79 human Hunters from the 40 newest all-human main-server matches of 20+ minutes (2026-12-25). Per minute to 37:00. No names kept. The pages are cached in results/live_feed/pages/ (git-ignored).
- **Parasite (exact who, inferred when):** a page's lowest goldFromObjective on a team = 50 x wells + its Parasite Vim. The minutes that add up to it and match the five players' jumps are the takes. Checked: 4 of 4 right in his recordings (team known there); all 80 public teams add up.
- **Assists (estimate):** an assist pays about 70% of the kill's Vim, split between the helpers. Final assists go to the minutes teammates killed and his Vim jumped: 0.33 assists off on average, against 0.45 when spread evenly (his two recordings).
- **"Usual" is a stand-in:** his 3 server matches (1081, 1096, 1098) are practice games with 7-9 bots each, so no match of his against people is known yet. The real coach needs two averages: vs bots and vs people.

## Known weak spots
- Many shapers have no damage profile (coach_threat.json has 16), so the magic share is a guess for some teams. The guide has defence swaps for Basko, Freia and Petrus only.
- "Sell X for Y" needs six finished legendaries; neither recording got there. Forced with five, it stayed silent (nothing left was worth more to him) and only spoke with the margin switched off. The margin (300 Vim of worth) is a guess.
- The gank rules (health, our half) are first guesses: nothing checks whether the gank would work.
- The yardstick mixes shapers, winners and losers, and thins out after 20:00.
- Vision is not graded: neither recording has ward records.

## Files (now in `tools/live_coach/`; `wireframe/` keeps the approved mock-up 6)
- `server.mjs` follows the game and serves the page · `engine.mjs` was `grade.mjs` · `demo.mjs` plays a recording back as if live. Below: the mock-up's description.
- `humans.mjs` fetches the yardstick (about a minute, one request a second) · `grade.mjs <match folders>` grades recordings and builds `index.html` from `page.html` · `build.mjs` = items, the guide's build and the five graded numbers · all first-guess numbers are in RULES at the top of `grade.mjs` · the page loads its icons from `site/public/img`, so open it from inside the repo · his 3 match pages sit in results/live_feed/his/ (git-ignored).
