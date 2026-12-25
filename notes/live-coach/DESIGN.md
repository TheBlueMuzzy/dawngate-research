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

## First guesses, waiting for his notes
| Grade | Measured by | Compared with | Weight |
|---|---|---|---|
| Build | worth of the items held (coach_worth) | the sim's basic build at this minute | 25% |
| Vim | total Vim earned | real junglers at this minute | 25% |
| Fights | kills minus deaths | real junglers at this minute | 20% |
| Farm | creatures + minions killed | real junglers at this minute | 15% |
| Objectives | team share: Parasite 3, well 2, binding 1 | even split = the middle | 15% |

- **Letters** = place among real junglers: S+ top 5%, S 15%, A 35%, B 60%, C 80%, D 92%, F the rest. Build and Objectives sit on their own 0-100 scale with the same cut-offs.
- **Report card** = the average over the whole match, plus best stretch and what to work on.
- **Do this now**, first match wins: dead > buy (at base) > low Health > can afford the next buy > Parasite just up > wells just unlocked > nearest own camp > look for a fight. A change must hold 5 s before it pings: 30 and 33 pings in the two sample matches, about one a minute.

## The yardstick: humans.json
- 79 human Hunters from the 40 newest all-human main-server matches of 20+ minutes that the public match pages gave (2026-12-25). Per minute, 1:00 to 37:00: spread of Vim, creep score, kills minus deaths. No names kept. The matches are listed as custom games.
- Typical (middle) Vim: 5:00 2,086 · 10:00 4,123 · 15:00 6,636 · 20:00 8,928 · 25:00 11,085 · 30:00 13,070.

## Known weak spots
- The order rules are rough guesses: no sim or table says when to back or take an objective yet (ROADMAP Next 3 and 4). The buy order follows the basic build, not matchup builds.
- The public pages have no assists over time, so Fights leaves assists out. They have no Parasite events either, so Objectives has no human comparison.
- The yardstick mixes all Hunter shapers and both winners and losers. After 20:00 fewer matches are left, so it gets shakier.
- Vision is not graded: neither sample match has any ward records, so there is nothing to check it on.

## Files (`wireframe/`)
- `humans.mjs` fetches the yardstick (about a minute, one request a second) · `grade.mjs <match folders>` grades recordings and builds `index.html` from `page.html` · all first-guess numbers are in RULES at the top of `grade.mjs`.
