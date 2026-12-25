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
