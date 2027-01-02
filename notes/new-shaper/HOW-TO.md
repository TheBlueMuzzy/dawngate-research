# How to make a Dawngate shaper: what works, and why

Read this first for any new shaper (Weaver is next in line). Sorted by topic. BERYL.md and BRANSON.md are the diaries behind it: every
note of Muzzy's, every decision with its date. Add to this file in the same session something new is learned.
Paths: repo = `dev/research/dawngate`; launcher source = `C:/Games/Beryl-Dev/source` (our changes as a patch: `tools/beryl/launcher`).

## The order that worked
1. Kit from Muzzy, word for word into a `<NAME>.md`. Work out numbers and edge cases; mark [M] his words, [C] Claude's calls.
2. Copy `tools/branson` as the start: `make.js` writes `mod.json` (stats, texts, effects, moves, icons), scripts in `mod/<name>/scripts`.
3. Whole kit playable with a white body and stand-ins first. Art, moves and effects after that: he judges feel by playing.
4. Match tests, then pictures from the real client, then he plays. He finds in five minutes what tests don't.

## Character set-up
- **Start from a shipped shaper's skeleton** (Beryl and Branson: Renzo, `sculptor`). Why: moves, sounds and effects all hang on known bones.
- Any other shaper's move can be borrowed (`moves`: from, anim, mirror). Mirror = the same move with the other hand forward.
- Body = up to 8 pieces, each with its own textures and a name; scripts hide and show them by that name (`SetMaterialOnOrOff`). A part that changes colour = the same piece once per colour, one shown (Beryl's arm crystals, `tools/beryl/art/gauntlet_colours.py`); the colours a hair smaller than the default piece, so it covers them where no script runs (shaper select).
- **Riders:** things in his hands hang on spare bones (Renzo's fingers) that follow a forearm. `fold` hides them in a move, `only` shows them in one. Why: the
  scripts don't run in shaper select, on cards or at the end of a match, so what shows there must be right without a script.
- Art comes in through `fit.py` (scale, place, weights) and `tomod.js` (writes the .mesh). Body moves in metres, 1 m = 34 game units. A shaper is ~6 m tall.
- Private: bought meshes, game animations, concept pictures. Never commit them (`moves.json`, `own.json`).

## Animation
- Two ways: borrow a move, or write poses over it with `keys` (time, trunk turn and lean, which way each arm bone points, `roll` = turn a bone around itself).
- `still: true` holds the borrowed move's first moment, so the feet stay planted and only the upper body works. Right for a heavy swing.
- **Look at the chest first.** Raina's stance stands sideways: "in front of the chest" is another direction standing than running. Each needs its own numbers.
- Something on a forearm that faces the wrong way: try 7 roll angles side by side (`variants.sh`) instead of guessing.
- **Weight = waiting.** Drop, stay, lean in, pull, and the heavy thing follows late on a long chain. Same total time without the wait looks light.
- **Arms do big moves badly, whole bodies do them well.** Muzzy threw out a heave from the arm and a swing overhead ("ugly af"); turning the whole shaper with the arm straight
  out (`still` + `round`, as in the ult) he likes. Let what hangs at the end trail a little behind the arm: it looks heavy.
- A move and its script share times (Q.windup = HEAVE in make.js). Change both.
- Preview: `rig/poses.sh`, then `node tools/branson/art/serve.js ...` and `hero.html?moves=/branson/own.json`. Seconds instead of the 5 minutes the game takes.
- Walking: `forward` turns hips and chest to where he goes.

## Effects
- Two kinds: borrowed (`from: '<shipped effect>'`, may be scaled, recoloured, given a sound) and drawn (`layers`: rings, sparks, dust, own pictures).
- Borrow from the shaper who does the same thing (Kahgen's chain, Petrus's spin, Salous's dash). Why: it already fits the game's look and players read it at once.
- Colour = meaning: orange physical, purple magic, everywhere the same.
- Particles that matter must be seen at the game's camera distance: first versions were always too small and too faint.
- Quick effects (0.3 s) can't be caught in a picture: slow them down in the test match.
- **Chain:** the game stretches one picture over a rope's length. So there are 47 ropes of fixed lengths and the script swaps them: links keep their size.
- Only the player himself should see it: draw it in the Screen modifier (`ClientEvent`), not in the match.

## Sound
- No own sounds so far: effects carry a shipped event (`sound: 'Play_Sculptor_E_hit'`). Names stand in the shipped effects (`tools/beryl/fx_read.js`).
- `quietMoves` mutes the sounds a borrowed skeleton's moves bring along (Renzo's voice and steps in the wrong place).

## Abilities (scripts)
- The passive holds the state and runs everything 20 times a second; ability scripts only start things. Why: an ability's own script ends when he is stunned.
- **Anything that flies:** an unseen projectile that every player's game moves itself, with the real thing attached to it. Setting positions by hand stutters.
  Straight: SpawnProjectile. In a bow: SpawnLobbedProjectile. After someone: SpawnHomingProjectile.
- **Pulling enemies:** attach them to the same carrier as the hook, so they move with it and not after it.
- **Walls:** ask with an unseen scout that slides ahead (`M.Free`, learned from Weaver's Q). The two obvious functions count bodies as walls.
- Blue aiming circle on hover: `castType = Burst` with a `radius`; `Self` shows none.
- **Hold to aim, release to throw** (Branson's Q): a SelfCast, as an aimed one is refused when the cursor is on a wall or too far (match tests don't
  see that!); `ClientOnAbilityRequest` on his own screen puts the cursor into `p.targetPosition`; the launcher presses once more on release. A growing circle = a drawn ring whose size curve is the growth, made on his own screen only.
- **Circles on the ground: match the game's own**, never a style of ours [M]. Its aim circle is heroes/shared/textures/circle_reticle.dds; `art/reach.py` redraws it.
- **A SelfCast needs `faceTargetOnCreate = false`**, else the game turns the shaper round as he casts.
- **Test a SECOND match without closing the game.** A word a script writes into the game's log came only in the first one (seen 2026-12-29: Q and W broke in match two).
- **Holding a key:** the game only tells the match a key went down. The launcher counts taps and holds and writes them into `keys.lua`, which the match runs every
  0.05 s (`heldkeys_direct.go`, `M.Told`). Why not key presses: the game loses fast ones.
- Client and match have different numbers for the same shaper: never send an object's number from one to the other.
- Slows below speed 220 count half: 50% on a normal shaper ends at 205, not 190.
- Texts: every number is a token the script answers, so a text can't be wrong. Short: what it does, what grows, then the one choice it asks for.

## Balance
- Numbers as A/B/C/D/E (+x% of Power). Base stats from a shipped shaper of the same role (Branson: Basko).
- Compare with four of the same role over 5 s and 30 s, at levels 6 and 18 (`branson_charge.js`): a bit under them at the low end, a bit over at the high end.
- Free stats in a kit have a price: value them in vim.
- Charge or any bar he builds must make everything stronger, or it feels like it does nothing.

## Testing
- `hosttest/run.sh <seconds> <test>`: the real match engine without a screen. `fill.sh` first, after `make.js`. One at a time, no Dawngate open.
- Real client: `rig/round.sh` (needs `C:/Games/Branson-Test`), `ask.sh` runs Lua in the running match, `d.sh` sends keys and takes a picture.
- A new field in `mod.json` needs three programs rebuilt: start-client, mapsetup, and the go tests' own.
- Test with real keys too: a script asking for an ability skips the whole key route, which is where W broke.

## Where the reasons are
- Per shaper: BERYL.md, BRANSON.md (his words, then what was built and why). Launcher: `tools/beryl/launcher/README.md`. Unreleased shaper: WEAVER.md.
- **A ground picture with a direction** (a slot, a track): make one effect per direction (Branson: 16 over half a turn, `turn: i / 32`) and pick the nearest in Lua.
- **A thing let go at the end of its flight** can hang up to 2 m too high on the player's screen (his game is a moment behind). Set its position again 0.05 and 0.15 s later (seen in the real client 2026-12-30).
- nGameObject.SetScale works on our own models (Noun), on the player's screen too (seen).
- **Match tests read their file anew at every step**: a local is gone in the next step, keep things in T. And give every "nobody was taken" check a counter-check that must be taken (2026-12-30: two checks passed for nothing).
- **Pinched elbows, wrists (candy wrapper)** [M]: a bone twisted against its neighbour thins the mesh there. No spare twist bones in the game's skeletons, so put `even: true` on every borrowed or posed move, and run `node tools/branson/art/twist.js` (over 60 degrees at a joint = look at it). Still thin with little twist? Then the model itself is thin there: compare with the source (BRANSON: fit.py FULL).
- **After a launcher change rebuild all three**: start-client.exe, mapsetup.exe (match tests), modc. An old mapsetup leaves the mod out and every match test fails with "nil value" (2026-12-30; fill.sh now stops there).

## Ability texts (looked up in the game's own 35 shapers, 2027-01-01)
- More or less damage to some targets: "Creatures take 200% damage." (the game: "... take 60% damage", "deals 200% damage"), never "2 times the damage" [M 2027-01-01]. Name the kinds the game's way: minions, workers (Spirit Well), creatures (camps); all of them = "non-Shapers".
- Length: about 50 words an ability (Q 53, W 55, E 50, R 50), passive 33; long ones 60 to 95.
- Starts with the shaper's name and a verb. Parts get a yellow label with a colon, never bold: First Cast: / Recast: / Passive: / Active: (Passive comes first). Blank line between parts.
- Yellow (#FFFF99) = a number that grows with rank; green (#55FF55) = (+Power). Always say physical or magical.
- No edge cases, no explaining of how it looks. Limits as Marah and Sakari say them: "can't have more than 2 active at a time", "may store up to 2".
- Rank-up lines: ~rankUpText<label>.<token>~ with the game's own labels where one fits: 0x0f7cd85d Damage, 0x0f7e4e34 Secondary Damage, 0x0f7e9201 Healing, 0x0f7cd85e Shield, 0x0f7cd85f Movement Speed Bonus, 0x0f7e4f78 Movement Speed Reduction, 0x10078a85 Attack Speed Increase, 0x0f7e5279 Armor and Magic Resist Bonus, 0x0f7e8b41 Percent Damage Reduction.
- Use one word for one thing in the whole kit, and check that the game does not already use it for something else.
- Show Muzzy the texts first; they go in the mod after his OK.
