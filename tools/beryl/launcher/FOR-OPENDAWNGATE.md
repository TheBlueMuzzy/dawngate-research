# New shapers as mods: everything OpenDawngate needs

For the person who looks after OpenDawngate's mod system, and for their Claude. This page stands on its own.
Part 1 is for people. Part 2 is the brief to hand to an AI helper (or to read when you do it yourself).

---

# Part 1: for people

## What this is
We made two new Dawngate shapers, **Beryl** and **Branson**. Each has its own entry in shaper select, and its own
abilities, body, moves, effects, icons and texts. No shipped shaper is replaced.

OpenDawngate's mods can't do that today: a mod holds numbers, maps and skins. So we changed a copy of the launcher until
a mod could add a whole shaper. These are those changes, for you to use.

## What is in this folder

| File | What it is |
|---|---|
| `FOR-OPENDAWNGATE.md` | this page |
| `opendawngate-newshaper.patch` | every line we changed, as one patch on OpenDawngate's public `main` |
| `README.md` | the reference: every option of the new `newShaper` block, every file we touched |
| `example/mods/whitesmith` | the smallest new shaper: one `mod.json`, one script |
| [`../../branson/mod/branson`](../../branson/mod/branson) | the full example: Branson, complete with art |
| [`../mod/beryl`](../mod/beryl) | the second example: Beryl, without her body (it holds a bought head), so she shows as a white Renzo |
| [`../../../notes/new-shaper/HOW-TO.md`](../../../notes/new-shaper/HOW-TO.md) | what we learned about making a shaper: moves, effects, scripts, testing |

## What works, and what doesn't yet

- **Works:** both shapers installed at once, in many matches on one Windows PC.
- **Never tried:** a match with several people online.
- **Would not work yet:** a server handing such a mod to its players. The download code refuses its files.
- **Needs a decision from you:** these mods hold scripts, and scripts are code. Your documents promise players that a mod
  holds no program. See "Decisions" below.

## Decisions only you can make

1. **Are scripts allowed in mods?** Every script a mod brings runs in the match and in every player's game.
   - a. Yes, but only from mods the server's owner picked (our suggestion).
   - b. Yes, and each player is asked first.
   - c. No: then new shapers can only have the abilities of the shaper they start from.
2. **Where may new shapers be played?** Right now an installed one shows up in every game, also in rated ones.
   - a. Only in custom games whose creator picked the mod, as other mods (our suggestion).
   - b. Everywhere on servers that switch it on.
3. **Do you want held keys?** Branson has abilities that last as long as a key is held. The game can't tell the match that
   a key came up, so the launcher has to watch three keys while such a shaper is played. It works without this part;
   those abilities then need a second press.

## Licence
- **The patch and `example/`:** GNU AGPL v3, like OpenDawngate. Take, change, rewrite or leave out what you like; no need to
  ask or to credit us.
- **Branson and Beryl themselves** (their mod folders, art and scripts): not part of that. They stay © MuzzyMade. Use them to
  test with; ask Muzzy before putting them in a release.

---

# Part 2: the brief for your Claude

You are adding a feature to [OpenDawngateServer](https://github.com/Aisoga/OpenDawngateServer): **a mod package may add a new
shaper**. A working version exists as a patch. It was written for two shapers on one PC. Your job is to turn it into a
part of OpenDawngate's mod system. Read this part, then `README.md` in this folder, then the patch.

## 1. Get it running

The patch was made from commit `4b13cf31c4ab08b3f231b03d02d342050b4a9425` (`main`, 2026-12-23, after v1.4).

```
git clone --branch dev/branson https://github.com/TheBlueMuzzy/dawngate-research.git
git clone https://github.com/Aisoga/OpenDawngateServer.git
cd OpenDawngateServer
git checkout -b new-shapers 4b13cf31c4ab08b3f231b03d02d342050b4a9425
git apply ../dawngate-research/tools/beryl/launcher/opendawngate-newshaper.patch
cd server
go build -o ../out/ ./cmd/start-client ./tools/modc ./tools/mapsetup
../out/modc check ../../dawngate-research/tools/beryl/launcher/example/mods/whitesmith
```

If `main` has moved on, commit the patch there first and then rebase or merge: only the small changes in section 3 can conflict.
If the branch `dev/branson` is gone, it was merged: use `main`.

**See it in the game:** copy a mod's folder into the `mods` folder beside `Start-Client.exe`, start the launcher, play on
"This PC". Start with `whitesmith`, then `branson`.

**Checked on 2026-12-30** with a fresh checkout of that commit: the patch applies, everything builds, and all three mods pass
`modc check`. `whitesmith` was also played in the match host: 615 health (Renzo 540), and its own attack hits. The tests of `internal/content`, `setup`, `setup/modc`, `setup/skins`, `setup/mapc`, `moddist`, `web`,
`tools/modc` and `tools/mapsetup` pass. In `internal/launcher`, `TestUserIdle` fails on our PC with and without the patch, and
`TestRunClientRepair` failed once while three test runs shared the PC and passed 4 of 4 alone.

## 2. How it works

A game copy already gets extra records from the setup (custom skins, mod variants). A new shaper uses the same road.

1. **Read:** `modc` reads `mod.json`, finds a `newShaper` block, checks it, and reads the folders `scripts/` and `art/`
   (`setup/modc/newshaper.go`, `content/newshaper.go`).
2. **Copy the base shaper's records** under new names (`setup/skins/newshaper.go`). `from` names a shipped shaper. For key
   `branson` the records are `branson.Noun`, `PC_branson.Noun`, `PC_branson.PlayerClass`, `PC_branson.ClassAttributes`,
   `branson.CollectionItem` and `branson_DollGhost.Noun`. Then the stats, ability names and texts are changed.
   The `skinName` stays the base's, so its skinned effects and sounds go on working.
3. **Add three packages to the copy:** the string table `Locale/en-us/DG_NewShapers.package`, the scripts
   `DG_NewShapersScripts.package`, and the effects. The game reads only ONE added effect package, so ours are merged into the one
   the custom skins use (`setup/customskins.go`).
4. **Tell the server:** `Content.AddNewShapers` adds the shaper to the server's list with its own catalog id, owned by
   everyone. Without this it isn't in shaper select.

Scripts are plain Lua source; the game compiles them itself. Players' copies and match hosts' copies need the same package.

The smallest block (`example/mods/whitesmith/mod.json`):

```json
{
  "format": 1,
  "id": "whitesmith",
  "title": "Whitesmith",
  "newShaper": {
    "key": "whitesmith",
    "name": "Whitesmith",
    "from": "sculptor",
    "white": true,
    "stats": { "baseHealth": 615 },
    "abilities": { "basicAbility": "ability_Whitesmith_Basic" }
  }
}
```

`sculptor` is Renzo's internal name. Everything else (body, moves, effects, icons, held things) is optional and comes on top.
The full table is in `README.md`; the Go types with their comments are in `content/newshaper.go`.

## 3. Where the patch touches existing code

50 files, 6,136 lines added, 6 changed. Nearly all are new files. The changes in existing files, marked `Beryl-Dev`
(a working name, rename freely):

| File | Change |
|---|---|
| `dgserver/dgserver.go` | calls `AddNewShapers` when the content loads |
| `setup/botprofiles.go` | adds the new records to the catalog's sources |
| `setup/customskins.go` | adds the string table; merges the effects |
| `setup/mods.go` | adds the script package |
| `setup/modc/format.go`, `check.go` | the member `newShaper`, its rule, the folders `scripts` and `art` |
| `setup/skins/fire.go`, `fxown.go` | the effect copier also copies ground pictures and ropes, and changes transparency |
| `launcher/client.go`, `game_windows.go` | starts the held-key watcher beside the game |

## 4. What to take, in which order

Each step is useful without the next.

| Step | You get | Files (under `server/internal`) |
|---|---|---|
| 1. Entry, stats, scripts, texts | a playable shaper in its base's body | `content/newshaper.go`, `setup/modc/newshaper.go`, `setup/newshapers.go`, `setup/skins/newshaper.go`, the small changes above |
| 2. Effects and icons | its own colours, pictures, portrait | `setup/skins/neweffects.go`, `newlayers.go`, `newicons.go` |
| 3. Models and body | its own look | `setup/skins/newmodels.go`, `newanims.go`, `newbody.go` |
| 4. Moves | other shapers' animations, poses, things in its hands | `setup/skins/newmoves.go`, `newtwist.go`, `newriders.go`, `newquiet.go` |
| 5. Held keys | abilities that last while a key is down | `launcher/heldkeys*.go` |

## 5. What is missing for a real mod system

Found by reading and testing your code at that commit. In the order we would do them:

1. **Delivery refuses these mods.** `moddist.CheckName` allows only `mod.json`, `card.png`, `maps/` and `skins/`. Branson gives:
   `file name "art/aim_ring.png": a mod holds only mod.json, card.png, maps/<map>/ and skins/<skin>/ (no other file travels)`.
   It needs `scripts/<name>.lua` and `art/<name>.json|png|mesh`, each with its own size limit. As a measure: Branson is about
   43 MB, 41 MB of it PNGs; his largest file is 6.7 MB, his largest JSON 325 KB.
2. **The mod's version doesn't cover scripts or art.** `modc.Build` hashes `mod.json` and the variant records. The scripts and art
   are read beside it, so two players with different scripts have the same version (tried: 60 or 999 damage in the example's script, same
   version). Put both into the hash.
3. **A guard for players who lack the shaper.** Its records are built into each copy. We never tried what a game does when someone in its match plays a
   shaper it doesn't have; expect trouble. Your check for mods and skins at the lobby is the place for this.
4. **It ignores which mod a game picked.** Every new shaper in the `mods` folder is in shaper select in every game. A choice per
   server or per game is missing.
5. **The interface number.** It should go up (it is 4), so that an older launcher says "needs an update" and not "unknown member".
6. **Two mods with the same `key`:** `AddNewShapers` returns an error and the server doesn't start. Leave out the second mod with a
   clear line instead.
7. **English only:** the string table is built from `en-us`.
8. **Held keys are written for Branson:** the keys W, R and Q, the log words `[branson_keys_...]` and the time limits are fixed in
   `launcher/heldkeys*.go`. Better: a block in `mod.json` such as `"heldKeys": { "specialAbility2": 3.5 }`, words made from the shaper's key, and the
   player's own key bindings.
9. **Only Renzo (`sculptor`) was tried as `from`.** Some paths in the tests are his. Borrowed moves were tried from Raina
   (`guardian`) and Kahgen only.

### About trusting scripts
We looked at what a script can reach inside the match host: `io`, `os`, `package`, `debug`, `ffi`, `loadfile`, `dofile` and `loadstring`
are not there; `require`, `load`, `setfenv` and `getfenv` are. So there is no direct way to files or programs in the match host.
**Not checked:** what `require` can load, the same list inside a player's game, and what an endless loop does to a host. Check those
three before scripts from strangers are allowed.

## 6. Held keys, if you take them

- **The problem:** the game tells the match that an ability key went down, never that it came up.
- **The simple way** (`heldkeys.go`): the launcher sees the key come up and presses it once more. The script takes every second
  press as "let go". The game loses presses that come less than about 60 ms apart; we keep 80 ms.
- **The reliable way** (`heldkeys_direct.go`), only when the match runs on the player's own PC: the launcher writes counted taps
  and holds into `keys.lua`, and the match host runs that file every 0.05 s through `test_lua`. It is a test option, so treat this as a stopgap.
- **What it reads:** only W, R, Q and Ctrl, only while the game is in front, only after the shaper's script asked for it, only until the match ends.
- **Cleaner in the end:** a message of your own from the launcher to the match host, "key 2 up", through the tunnel. That would replace both.

## 7. Tests

Most new tests need a real game copy and skip themselves without one. From `server`:

```
BERYL_COPY=<a set-up copy's Dawngate folder>  BERYL_MOD=<...>/beryl/mod.json  BRANSON_MOD=<...>/mod/branson \
go test ./internal/setup/skins ./internal/setup/modc ./internal/launcher
```

`BERYL_GAME` does the same for the server's test (`dgserver/newshaper_test.go`). `tools/showasset` prints any game record as JSON.
Test scripts that play Branson in the match host without a screen are in [`../../branson/hosttest`](../../branson/hosttest); their paths are
those of our PC, so read them as examples.

## 8. Things that cost us time

- **Rebuild all of it.** An old `mapsetup` or `modc` leaves out a mod whose `mod.json` it doesn't know, with one quiet line.
- **Restart after each change.** Records, effects and client scripts are built into the copy; the setup has to run again.
- **Test a second match without closing the game.** Some log lines come only in the first one.
- **Client and match number their objects differently.** Never send an object's number from one to the other.
- **The game draws a rope only while the object it plays on is on the screen** (hence the option `swap`).
- **Icon paths in scripts are written out in full,** with the base shaper's folder: `Heroes/Sculptor/<key>/icons/<name>.dds`.
- **`SelfCast` abilities need `faceTargetOnCreate = false`,** or the shaper turns when casting.
- **Scripts are plain ASCII.** The checker refuses anything else.

## 9. Done when

- [ ] `whitesmith` and `branson` play on This PC, and a game without them is unchanged
- [ ] a server hands `branson` to a second PC, and both players see him with his body, icons and effects
- [ ] a player without the mod can't get into a match with him, and is told why
- [ ] changing one script changes the mod's version
- [ ] a broken or doubled mod is left out with a clear line, and the server still starts
- [ ] `docs/development/mod-packages.md` and the players' text say truthfully that these mods hold scripts
