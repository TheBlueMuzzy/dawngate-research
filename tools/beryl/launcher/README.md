# What we changed in OpenDawngate so a mod can add a new shaper

**New here? Read [`FOR-OPENDAWNGATE.md`](FOR-OPENDAWNGATE.md) first:** what this is, how to build it in, what is still missing. This page is the reference.

`opendawngate-newshaper.patch` is the whole difference between
[OpenDawngateServer](https://github.com/Aisoga/OpenDawngateServer) and the launcher Beryl runs on.

- **Made from:** commit `4b13cf31c4ab08b3f231b03d02d342050b4a9425` (main, 2026-12-23, after v1.4).
- **Size:** 50 files, 6,136 lines added and 6 changed. Most of it is in new files.
- **Licence:** GNU AGPL v3, like OpenDawngate itself (`LICENSE` here). This folder only (the patch and `example/`): the rest of this repository
  has its own licence.
- **For OpenDawngate's authors:** take, change, rewrite or leave out any of these launcher changes as you like, with no
  need to ask or to credit us.
- **The mods that use it:** [`../mod/beryl`](../mod/beryl) and [`../../branson/mod/branson`](../../branson/mod/branson)
  (`mod.json` and `scripts/`).

## Try it

```
git clone https://github.com/Aisoga/OpenDawngateServer.git
cd OpenDawngateServer
git checkout 4b13cf31c4ab08b3f231b03d02d342050b4a9425
git apply path/to/opendawngate-newshaper.patch
cd server
go build ./cmd/start-client ./tools/modc ./tools/mapsetup
```

Then put `example/mods/whitesmith` (the smallest one), `mod/branson` or `mod/beryl` in the launcher's `mods` folder.

## The idea

A mod's `mod.json` may have one new block, `newShaper`. It makes a shaper with an entry of its own in shaper select,
starting from a copy of a shipped shaper's records. No shipped record is replaced.

The files are built into the game copy whether or not a game picks the mod: the shaper is an addition, not a rule change.

## Held keys

The game tells the match that an ability key went down, never that it came up. For an ability that lasts as long as its
key is held (Branson's W and R), `launcher/heldkeys.go` presses the key once more when it comes up, and the script takes
every second press as "let go". The game loses presses less than about 60 ms apart, so ours keeps 80 ms; and a hold counts
as over after 3.5 s (W) or 9 s (R) on both sides, so one lost press can't leave them the wrong way round. It starts only when the shaper's own script writes `[branson_keys_on]` into the game's
log, and stops when the match ends. Limits: the keys are W and R, so a player who moved those abilities to other keys
has to press again to let go; the word is Branson's own.

**Q aims** (Branson's Q: hold, release to throw). Only a real press brings the cursor along, so Q's release is always told by a press, in the direct way
too, and so is a hold that lasts 3 s. There the file also counts Q's downs and ups, so the script knows which press was the release.

**Who plays him** (`launcher/heldkeys_match.go`). The word in the game's own log comes only in the first match after the game was started. So while the
launcher does not know the shaper, `keys.lua` makes the match write `[branson_keys_here_<token>_<player>_<shaper>]` into its own log; which match and which
player this is, the game's log says every time.

**The direct way** (`launcher/heldkeys_direct.go`), for matches on the player's own PC. Presses sent like that still get
lost when a key is tapped fast. So if a file `keys.lua` lies beside the launcher, it writes the counted taps, holds and
releases there and presses nothing. The match host runs that file every 0.05 s through its `test_lua` option in
`Start-Server.ini` (one entry may hold 5000 runs, so a long match takes several:
`test_lua=2-250/0.05:<path>,250.05-498/0.05:<path>,...`). The game's own press only shows that the key was not meant for
the chat. A match on another PC keeps the first way: the launcher switches over only when it finds its own token, sent
back by the match, in the game's log.

## The `newShaper` block

| Member | What it does |
|---|---|
| `key` | Internal name: `beryl` gives `PC_beryl` and `beryl.Noun` |
| `name`, `about` | The name players see, and the Collection's description |
| `from` | The shipped shaper it starts from, by internal name (`sculptor` is Renzo) |
| `white` | The model in plain white, so it can be told apart |
| `stats` | ClassAttributes numbers that differ from `from` |
| `abilities` | PlayerClass members (`specialAbility1` = Q, `basicAbility`, `passiveAbility`) to script names |
| `recommendedItems` | The shop's *Recommended Items* row: `start`, `core`, `offensive`, `defensive`, 1 to 4 items each by internal name (`Legendary_Hope`, `Basic_Life`). Shipped shapers have 2 / 3 / 2 / 2. Grouped by what they are for, no order to buy in. Without it the shaper shows `from`'s (`newitems.go`) |
| `effects` | New effects by name: silent copies of a shipped one with `hue`, `alpha`, `scale`, `width` and `repeat` (a rope: how wide, how often its picture repeats), `ring` (keep only the ground ring), `end` (a rope or chain: the bone its other end hangs on, on the second object the script names), `swap` (the two ends change places: `bone` is then on the object it plays on; the game draws a rope only while that object is on the screen), `bone` (hangs it on that bone; `from` must be an effect that sits on an object) and `sound` (one sound to keep) |
| `silentEffects` | Copies without their sounds, nothing else changed |
| `models` | New things by Noun name: a copy of a shipped one (`from`, one mesh) with a mesh (.json) and three textures (.png) from the mod's `art` folder; `animations` (.json) gives it moves of its own, played by scripts as `<model>_<name>` |
| `moves` | Other shapers' animations on `from`'s skeleton (`newmoves.go`): `{ "slam_left": { "from": "guardian", "anim": "guardian_basic_attack1", "mirror": true, "loop": false, "blendIn": 0.1 } }`; scripts play them as `<key>_slam_left`. Also: `even` (the twist of the arms shared between shoulder and elbow, so the mesh does not pinch there; `newtwist.go`), `still` (only its first moment), `length` (seconds), `round` (whole turns around the shaper in that time), `point` (bones that point another way: `{ "arm_1_L_1": [-1, 0, 0] }`; x = its right, y = forward, z = up). `roll`: degrees a pointed bone turns around its own length, for the whole move or per key. `keys`: poses of its own over time, each with `at` (seconds), `turn` and `lean` of the trunk, `point`, `roll`, `swing`. `forward` (0 to 1): turns hips and chest to where it faces. `hips` (`[11, 5.5, 0.2]`): makes the hips of a run move more, in step with its feet: degrees they turn, degrees they tilt, how far they shift over the standing leg. |
| `riders` | Bones nothing else hangs on (Renzo's fingers) that go along with another bone (`newriders.go`): `{ "finger_1_R_1": { "on": "arm_2_R_1", "fold": ["selected"] } }`. `at` puts the bone at a point of the mesh, moving along with `on`: a place to hang an effect on (`"at": [1.55, -1.3, 6.6]`). A body piece on such a bone is out of sight in the moves named in `fold` (the base's or its own), or shows only in the shaper's own moves named in `only`. For what must not show where no script runs: shaper select, cards, the end of a match. `level: true` lays it flat the way the bone points (a chain). `turn: { at, axis, every, same }` makes it go round an axle in every move, about `every` seconds a turn (`same: 4`: it looks the same after a quarter) |
| `body` | Its own body: up to 8 weighted meshes (.mesh, format in `newbody.go`) with their textures, on `from`'s skeleton and animations. Needs `white`, which stays its look when the files are missing. `glow: true` draws a piece as light added to what is behind it (black is clear; diffuse only): an aura. A piece's `name` lets a script hide or show it: `nGameObject.SetMaterialOnOrOff( id, nUtil.SPID( name ), false )` |
| `quietMoves` | Names of `from`'s animations it plays without what they set off themselves (Renzo's Q holds a mace that way) |
| `pictures` | New effect pictures by name: a .png of the `art` folder |
| `effects` with `layers` | An effect drawn from scratch with those pictures: particles (flipbook sheets, rings, forces) or a picture on the ground. Fields: `EffectLayer` in `internal/content/newshaper.go` |
| `darkIcons` | Grey, dark copies of ability icons, for a script's `GetIcon` |
| `tintedIcons` | One-colour copies of ability icons (`from`, `hue`) |
| `icons` | Its own icons by name: PNGs of the art folder (64 x 64, a passive 128 x 128), at the same path as the generated ones |
| `faces` | `portrait` (256 x 256), `card` (64 x 128), `minimap` (64 x 64): PNGs of the art folder |
| `texts` | Lines of the shaper's own string table by id (`0x4d5a0001`), named in scripts with `nUtil.ToGUID` |

Scripts are Lua source files in the mod's `scripts` folder, named `ability_...` or `modifier_...`.
The generated icons are found at `Heroes/<Hero>/<key>/icons/<name>.dds`.

## Where it is

**New files** (under `server/internal`)

| File | Job |
|---|---|
| `launcher/heldkeys.go`, `heldkeys_windows.go`, `heldkeys_match.go`, `heldkeys_direct.go` | Tells a script that a held ability key came up |
| `content/newshaper.go` | The block, its checks, and adding the shaper to the server's list (`AddNewShapers`), owned by everyone |
| `setup/modc/newshaper.go` | Reading the block and scripts from the mods folder (`NewShapersIn`), and the mod checker's rule |
| `setup/newshapers.go` | The setup steps: string table, script package, effects |
| `setup/skins/newshaper.go` | The records, the white model, the icons, the string table and the script package |
| `setup/skins/neweffects.go` | The coloured, resized and ring-only effect copies |
| `setup/skins/newlayers.go` | The effects drawn from scratch: the particle, ground picture and material records |
| `setup/skins/newmodels.go` | The new models and pictures |
| `setup/skins/newbody.go` | The shaper's own body |
| `setup/skins/newquiet.go` | Its copies of the base's animations without their events |
| `setup/skins/newriders.go` | Body pieces that some moves hide, and turning or pointing a borrowed pose |
| `setup/skins/newmoves.go` | Another shaper's animations put on this one's skeleton, mirrored if asked |
| `setup/skins/newtwist.go` | Sharing the twist of the arms (`even`) |
| `setup/skins/newicons.go` | Its own icons, portrait, card and minimap face |
| `setup/skins/newanims.go` | Their animations: the .banim files and the list of names |

**Small changes in existing files**

| File | Change |
|---|---|
| `dgserver/dgserver.go` | Calls `AddNewShapers` when the server loads its content |
| `setup/botprofiles.go` | Adds the shaper's records to the catalog sources |
| `setup/customskins.go` | Adds the string table, and puts our effects in the custom skins' effect package (the game reads only one) |
| `setup/mods.go` | Adds the script package |
| `setup/modc/format.go`, `check.go` | The `newShaper` member and its check |
| `launcher/client.go`, `game_windows.go` | Start the held-key watcher beside the game |
| `setup/skins/fire.go`, `fxown.go` | The effect copier can also copy decals (the rings on the ground) and change transparency |

`tools/showasset` is a small extra that prints game records as JSON. Changes are marked `Beryl-Dev` in the code.

## Good to know

- **Tested:** two new shapers installed at once, in matches on one Windows PC. Not tested: several players online, or
  languages other than English.
- **Every player's copy needs the same mod**, because its records, texts and effects are built into the copy.
- **Restart:** changes to `mod.json` or to a script the client reads need the copy to be set up again.
- **Tests:** most of the new ones need a real game copy and skip without it: set `BERYL_COPY` to its Dawngate
  folder, `BERYL_GAME` for the server test, and `BERYL_MOD` to a `mod.json`.

## What a general system would still need

We built this for two shapers, not as a finished system. What we ran into:

- **No skeleton of its own:** a new shaper stands on a shipped shaper's skeleton. Its body is weighted to that one.
- **Other shapers' moves:** bones are matched by name. Only Raina's and Kahgen's moves on Renzo's skeleton have been tried.
- **Voice:** it keeps the voice of the shaper it starts from.
- **Only Renzo tried as `from`:** nothing in the block is meant to be Renzo's alone, but no other base has been tested.
- **Icon paths in scripts are written out in full**, with the base shaper's folder in them (`Heroes/Sculptor/<key>/icons/...`).
- **Beryl's body is not in this repository** (it holds a bought head and hair), so she shows up as a white Renzo.
  Branson is complete: use him to test `body`, `moves`, `icons` and `faces`.
