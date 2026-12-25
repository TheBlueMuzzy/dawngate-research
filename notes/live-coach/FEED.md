# Live Coach: getting data out of a running match

Started 2026-12-25 on the laptop, branch `dev/live-feed`. Research and setup only; the coach itself isn't being built yet (Muzzy: "we're not building teh bot, just doing research and setting up whatever we need to make this work").

**Status:** set up and tested on a made-up match. NOT yet proven on a real one: needs one bot match on This PC.

## Where the data comes from (This PC, bot matches)
Folder: `Dawngate-Data\logs\hosts\<match>\`

| File | What | Saved to disk |
|---|---|---|
| `matchrec_*.txt` | all 10 players 5x a second (place, Health, Vim, level, target, who sees them); every command, purchase and kill; once a second: waves, towers, camps + respawns, wells, Parasite, wards, every minion and creature | every 5 s of match time (`matchrec.cpp:36`) |
| `dgsim.log` | the host's log: every hit (damage, crit, Health after), plus much more | every line at once (`log.cpp:63`) |

From the source code, not measured yet: the recorder is 0-5 s behind; the log should be close to instant. About 350 KB per match minute, double with the minion list; the recorder stops at 64 MB.

## Settings (v1.4, `Start-Server.ini` next to `Start-Client.exe`)
```ini
match_record = on
server_flags = --gms-options match_record_units=1;damage_log_limit=200000
```
- The launcher reads the file only when it starts.
- v1.4 reads `match_record` for This PC (`thispc.go:717`). Muzzy's PC had v1.2, which ignored it.
- `damage_log_limit`: default 200 hits, then every 100th. On the PC it was raised to 20000 by editing `dgsim.ini`; this line does the same without editing game files. 200000 so a long match fits (minion hits count too).

## Tools (`tools/live_feed/`, Node, nothing to install)
- `node tools/live_feed/probe.mjs` waits for the next match, prints a live line every 5 s, writes `results/live_feed/match_<n>.json` (kinds of data, amounts, delays)
- `node tools/live_feed/probe.mjs --latest` reports on the newest finished match
- `node --test tools/live_feed/feed.test.mjs` checks the reader
- `feed.mjs` is the reader a coach would import; `fairView(team)` is what the coach may use
- `data/game_ids.json` turns the recorder's hex ids into item and shaper names (every item in `items.json`, 56 shapers; the last 14 items came from the server code's own table)

## Rules for the coach
- The recorder sees through the fog of war: the coach reads only `fairView(team)` (Muzzy, 2026-12-25: "yes, hide enemies my team can't see"). Left out for now because the recorder doesn't say who sees them: enemy minions, enemy wards, enemy purchases. The raw hit log has no who-sees-it either: use only hits with our own player in them.
- Recordings, logs and the probe reports (`results/live_feed/`, git-ignored) can hold account numbers and names: never commit them (this repo is public).
- Main server: its terms ban programs that "give you an advantage" or "read what you shouldn't see". No live coach there without Aisoga's yes. After a match, the public page `https://opendawngate.com/api/site/games/<id>` (list: `/api/site/games?player=TheBlueMuzzy`) has purchases with times, damage by source and Vim by source, no login or token needed.

## Still to find out
1. The measured delays, and which log lines are useful (first real match)
2. Do the hits carry enough to follow one player when both teams have the same shaper?
3. DECIDED: 5 s is fast enough (Muzzy, 2026-12-25: "that' sfast enough for sure")

## What the repo already taught us (read 2026-12-25: STATE.md, coach_lookup.py, branch dev/matchup-builds)
- **The feed can answer what the lookups ask for.** Shaper, enemy picks and time: from the recorder's start lines and clock. Level and Vim: snapshots. Items owned: add up his own buys and sells. Checked on 3 real main-server matches (1098 Salous, 1096 Petrus, 1081 Basko): every purchase got a name, and every legendary he bought is in his shaper's worth table.
- **Gap 1:** the worth table has only finished legendaries. Building toward one (Might -> Strife) needs the build paths in `data/items.json`.
- **Gap 2:** tables cover 6 shapers (Basko, Petrus, Salous, Freia, Desecrator, Viridian).
- **Gap 3:** the lookups are Python and the laptop has none installed. The tables are plain JSON, so a Node reader works too.
- **Matchup builds** (`dev/matchup-builds`, still running on the PC): `matchup(shaper, [5 enemies])` names the enemy team's type and gives the build. Both teams' picks are known at the start, so the coach can call it at 0:00. His line for a change: gain >= 0.05, else a tie.
- **Log slots:** 3 = Q, 4 = W, 5 = E, 6 = R (seen in his logs; the recorder's slot numbers are unchecked).
- **Camp fights:** the log's `leash: fight: ... fought <id> (t a-b s)` lines give each camp's start and end, so clear speed can be compared with the sim live (it matched his clears within about 1 s on most camps).
- **Per-minute Vim/XP and damage by source** land in `accounts.db` after the match (`matches.timeline`, `match_seats.stats`): good for the review, not for live.
- **Bots flatter the numbers:** he leads by 4-7 levels from 10:00 on. Judge coaching by the first clear, first back and early buy times.
- **Real logs to test on:** 4 Petrus matches on the PC, `B:\Dawngate\logs\hosts\1-4\dgsim.log` (v1.2, no recorder files, hits cut off at 200). The server deletes logs after 30 days by default, so about 2027-01-20: copy them somewhere if we want them.
- **Coach ideas he already gave:** ROADMAP Ideas (Vim now vs expected, camp / Parasite / well pings, next item) and, on `dev/matchup-builds`, the S+ to F build grade.
