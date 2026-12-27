# What we changed in OpenDawngate so a mod can add a new shaper

`opendawngate-newshaper.patch` is the whole difference between
[OpenDawngateServer](https://github.com/Aisoga/OpenDawngateServer) and the launcher Muzilius runs on.

- **Made from:** commit `4b13cf31c4ab08b3f231b03d02d342050b4a9425` (main, 2026-12-23, after v1.4).
- **Size:** 21 files, about 1,700 lines added and 5 changed. Most of it is in new files.
- **Licence:** GNU AGPL v3, like OpenDawngate itself (`LICENSE` here). This folder only: the rest of this repository
  has its own licence.
- **For OpenDawngate's authors:** take, change, rewrite or leave out any of these launcher changes as you like, with no
  need to ask or to credit us.
- **The mod that uses it:** [`../mod/muzilius`](../mod/muzilius) (`mod.json` and `scripts/`).

## Try it

```
git clone https://github.com/Aisoga/OpenDawngateServer.git
cd OpenDawngateServer
git checkout 4b13cf31c4ab08b3f231b03d02d342050b4a9425
git apply path/to/opendawngate-newshaper.patch
cd server
go build ./cmd/start-client ./tools/modc ./tools/mapsetup
```

Then put `mod/muzilius` in the launcher's `mods` folder.

## The idea

A mod's `mod.json` may have one new block, `newShaper`. It makes a shaper with an entry of its own in shaper select,
starting from a copy of a shipped shaper's records. No shipped record is replaced.

The files are built into the game copy whether or not a game picks the mod: the shaper is an addition, not a rule change.

## The `newShaper` block

| Member | What it does |
|---|---|
| `key` | Internal name: `muzilius` gives `PC_muzilius` and `muzilius.Noun` |
| `name`, `about` | The name players see, and the Collection's description |
| `from` | The shipped shaper it starts from, by internal name (`sculptor` is Renzo) |
| `white` | The model in plain white, so it can be told apart |
| `stats` | ClassAttributes numbers that differ from `from` |
| `abilities` | PlayerClass members (`specialAbility1` = Q, `basicAbility`, `passiveAbility`) to script names |
| `effects` | New effects by name: silent copies of a shipped one with `hue`, `alpha`, `scale`, `ring` (keep only the ground ring) and `sound` (one sound to keep) |
| `silentEffects` | Copies without their sounds, nothing else changed |
| `darkIcons` | Grey, dark copies of ability icons, for a script's `GetIcon` |
| `tintedIcons` | One-colour copies of ability icons (`from`, `hue`) |
| `texts` | Lines of the shaper's own string table by id (`0x4d5a0001`), named in scripts with `nUtil.ToGUID` |

Scripts are Lua source files in the mod's `scripts` folder, named `ability_...` or `modifier_...`.
The generated icons are found at `Heroes/<Hero>/<key>/icons/<name>.dds`.

## Where it is

**New files** (under `server/internal`)

| File | Job |
|---|---|
| `content/newshaper.go` | The block, its checks, and adding the shaper to the server's list (`AddNewShapers`), owned by everyone |
| `setup/modc/newshaper.go` | Reading the block and scripts from the mods folder (`NewShapersIn`), and the mod checker's rule |
| `setup/newshapers.go` | The setup steps: string table, script package, effects |
| `setup/skins/newshaper.go` | The records, the white model, the icons, the string table and the script package |
| `setup/skins/neweffects.go` | The coloured, resized and ring-only effect copies |

**Small changes in existing files**

| File | Change |
|---|---|
| `dgserver/dgserver.go` | Calls `AddNewShapers` when the server loads its content |
| `setup/botprofiles.go` | Adds the shaper's records to the catalog sources |
| `setup/customskins.go` | Adds the string table, and puts our effects in the custom skins' effect package (the game reads only one) |
| `setup/mods.go` | Adds the script package |
| `setup/modc/format.go`, `check.go` | The `newShaper` member and its check |
| `setup/skins/fire.go`, `fxown.go` | The effect copier can also copy decals (the rings on the ground) and change transparency |

`tools/showasset` is a small extra that prints game records as JSON. Changes are marked `Muzilius-Dev` in the code.

## Good to know

- **Tested:** one new shaper, in matches on one Windows PC. Not tested: several players online, two new shapers at
  once, or languages other than English.
- **Every player's copy needs the same mod**, because its records, texts and effects are built into the copy.
- **Restart:** changes to `mod.json` or to a script the client reads need the copy to be set up again.
- **Tests:** most of the new ones need a real game copy and skip without it: set `MUZILIUS_COPY` to its Dawngate
  folder, `MUZILIUS_GAME` for the server test, and `MUZILIUS_MOD` to a `mod.json`.
