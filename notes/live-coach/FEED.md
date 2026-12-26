# Live Coach: getting data out of a running match

Started 2026-12-25 on the laptop, branch `dev/live-feed`. Research and setup only; the coach itself isn't being built yet (Muzzy: "we're not building teh bot, just doing research and setting up whatever we need to make this work").

**Status:** proven on two real bot matches, live delays measured. The watcher followed match 2 from start to end.

## Measured delays (2026-12-25, match 2, 31:31, watched live on the laptop)
| Source | Typical | Slow (1 in 20) | Worst |
|---|---|---|---|
| Hit log, behind its own quickest line (our 0.1 s check included) | 0.06 s | 0.11 s | 0.13 s |
| Recorder: how long a line waits before it is saved | 2.0 s | 4.3 s | 5.0 s |
| Recorder: time between two saves | 4.1 s | 5.0 s | 5.1 s |

- So: hits and his health are as good as instant; Vim, level, camps, kills and purchases are 0-5 s old. He called 5 s fast enough.
- Safe copy: results/live_feed/raw/match_2_20261225-0231/ (git-ignored, laptop only).

## First real match (2026-12-25, match 1, Salous, 36:26, on the laptop)
- Everything was recorded, start to end: all 10 players 5x a second (longest gap 0.26 s), 35,279 hits, 44 kills, every purchase, no unknown lines. Pausing did no harm.
- Hits with Muzzy in them: 4,135 (3,025 dealt, 1,110 taken). He kept one id in the hit log all match, through 2 deaths.
- Size: recorder 28.4 MB (about 0.8 MB a match minute, so the 64 MB stop is at roughly 85 min), dgsim.log 61.7 MB.
- Safe copy: results/live_feed/raw/match_1_20261225-0135/ (git-ignored, laptop only).
- Same shaper on both teams (High Huntress): the hit log gives each its own id, so they can be told apart.
- Delays missing in this match: the watcher never saw it. It waited for a NEW folder, but the game reused folder 1, left from a launch that closed before it started. FIXED the same night: it goes by the recording file, not the folder, and can join a match already running (a live match caught: match 2; the reused folder and joining late: tested on a made-up match only).
- probe.mjs --latest said hitsWithMe 0 because it read the hits before it knew who he is. FIXED: it now says 4,135.

## Feeding a coach while the match runs (Muzzy asked, 2026-12-25; not built)
- The watcher already reads each new line as it lands and keeps the match state. A coach would import feed.mjs and be handed events: from the hit log (hits, his health) and from the recorder (his buys, kills, camps, Vim; up to 5 s late, measured).
- Only fairView(team) and hits with him in them may reach it (rules below).

## Where the data comes from (This PC, bot matches)
Folder: `Dawngate-Data\logs\hosts\<match>\`

| File | What | Saved to disk |
|---|---|---|
| `matchrec_*.txt` | all 10 players 5x a second (place, Health, Vim, level, target, who sees them); every command, purchase and kill; once a second: waves, towers, camps + respawns, wells, Parasite, wards, every minion and creature | every 5 s of match time (`matchrec.cpp:36`) |
| `dgsim.log` | the host's log: every hit (damage, crit, Health after), plus much more | every line at once (`log.cpp:63`) |

Measured: the recorder is 0-5 s behind, the log about 0.1 s (table above). About 350 KB per match minute, double with the minion list; the recorder stops at 64 MB.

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
- The recorder sees through the fog of war: the coach reads only `fairView(team)` (Muzzy, 2026-12-25: "yes, hide enemies my team can't see"). Left out for now because the recorder doesn't say who sees them: enemy minions, enemy wards, enemy purchases. Enemy purchases do reach the coach since 2026-12-25, but only once that enemy is next seen (tools/live_coach/seen.mjs). The raw hit log has no who-sees-it either: use only hits with our own player in them.
- Recordings, logs and the probe reports (`results/live_feed/`, git-ignored) can hold account numbers and names: never commit them (this repo is public).
- Main server: its terms ban programs that "give you an advantage" or "read what you shouldn't see". No live coach there without Aisoga's yes. After a match, the public page `https://opendawngate.com/api/site/games/<id>` (list: `/api/site/games?player=TheBlueMuzzy`) has purchases with times, damage by source and Vim by source, no login or token needed.

## Still to find out
1. ANSWERED: the delays (table above). Useful log lines so far: the hits; the rest of the log is not sorted through yet.
2. ANSWERED (first real match): yes, every player has their own id in the hit log. The reader still matches by name, so it has to use the id before a coach relies on it.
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
