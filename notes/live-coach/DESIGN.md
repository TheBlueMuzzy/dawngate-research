# Live Coach: the design so far

Started 2026-12-25. Wireframe stage: nothing here is built into a live app. Earlier feature ideas: ROADMAP.md (Ideas) and, on `dev/matchup-builds`, the S+ to F build grade.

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
| Objectives | bindings + spirit wells our team took (1 each) |

- **Letters:** S+ 95, S 85, A 65, B 40, C 20, D 8, F. Every grade is his place among real junglers at that minute (Objectives: our team's place among their teams).
- **Report card:** letters = average over the match; bars = the final numbers; best stretch; what to work on; final build.

## The yardstick: humans.json
- 79 human Hunters from the 40 newest all-human main-server matches of 20+ minutes (2026-12-25). Per minute to 37:00. No names kept. The pages are cached in results/live_feed/pages/ (git-ignored).
- **Guessed part:** public pages don't say when assists happen, so a jungler's final assists are spread over his teammates' kills.
- **Left out:** Parasite. Public pages don't show who took it, so it can't be compared and isn't in the Objectives grade.
- **"Usual" is a stand-in:** his 3 server matches (1081, 1096, 1098) are practice games with 7-9 bots each, so no match of his against people is known yet. The real coach needs two averages: vs bots and vs people.

## Known weak spots
- Many shapers have no damage profile (coach_threat.json has 16), so the magic share is a guess for some teams. The guide has defence swaps for Basko, Freia and Petrus only.
- "Sell X for Y" needs six finished legendaries; neither recording got there. Forced with five, it stayed silent (nothing left was worth more to him) and only spoke with the margin switched off. The margin (300 Vim of worth) is a guess.
- "Consider X spell" always names the guide's pick, not one chosen for this enemy team.
- The yardstick mixes shapers, winners and losers, and thins out after 20:00.
- Vision is not graded: neither recording has ward records.

## Files (`wireframe/`)
- `humans.mjs` fetches the yardstick (about a minute, one request a second) · `grade.mjs <match folders>` grades recordings and builds `index.html` from `page.html` · `build.mjs` = items, the guide's build and the five graded numbers · all first-guess numbers are in RULES at the top of `grade.mjs` · the page loads its icons from `site/public/img`, so open it from inside the repo · his 3 match pages sit in results/live_feed/his/ (git-ignored).
