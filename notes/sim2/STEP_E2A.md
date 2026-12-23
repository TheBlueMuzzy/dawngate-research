# Sim 2.0 step (e2a): vision from wards + gank value v3 (2026-12-22)

Branch `dev/sim2-c`. WORK IN PROGRESS (helper sim2e2a-builder). Sections fill in as they land.

## In one look
- The flat "ward chance" (human 50% / passive 70% / aggressive 20%) is replaced by a **vision model**: the enemy laners' real wards, on cooldown, in smart spots.
- Ward numbers come from the game files (below). Every guess is in data/vision.json with its why, and in UNSURE.
- Run it: `python tools/vision.py` (the spots and P(seen) by minute; `--build` rebuilds results/vision_plan.json).

## Ward mechanics (game files)
- Files: `.scratch/dg_scripts/dis/ability_Item_Ward.txt` ([n] = the bytecode line of its main function).
- Every shaper has the ward (slot 1, F key): `ad_dump/PlayerClass/PlayerClass.json` wardAbility = ability_Item_Ward for every PC_*.
- **Cooldown 180 s** ([6]); modifier_Item_Ward_Cooldown duration 180 ([10]).
- **A ward lives 180 s** ([87] effectTimeOut 180). So one ward per player, and "on cooldown" = a ward always up.
- **Sight 29 m** ([91] visionRadius 29).
- **Thrown up to 15.8 m** ([19] range), on the ground.
- **Visible 3 s, then invisible** ([89] visibilityTimeOut 3; then SetStealthType FullyInvisible).
- **No cooldown reduction** ([63] hasteCoefficient 0, [73] static cooldown; Patch 29 fixed loadout CDR on wards, data/sparks.json).
- **Can't be cleared in practice**: it has a health bar and is targetable (NonPlayerClass wardskin_default), but it is invisible and no shop item reveals.
- Charges: none (one cast, one cooldown).
- The only vision item: **Flask of Foresight** (150 Vim, 240 s, an eye that turns yellow when an enemy shaper is within 36 m, red at 24 m, through fog and grass; modifier_Item_Consumable_ForesightPotion [10], [47], [49]).
- In the scripts but on no item: ability_Item_Vision (35 s, a 15 m reveal anywhere for 6 s), ability_Item_Foresight (75 s, 8 s eye at 48/32 m). Not modelled.
- Kits that see: Nissa's pet sits as a ward for 120 s (modifier_HighHuntress_Pet_Ward [11]) = the presets' pet_vision_chance, kept. Varion's E flare (30.89 m, 18-14 s cooldown, 10 m reveal for 5 s) is not counted.

## The game's own ward spots
- The bots' ward rule (condition_Bot_Ward, raw/3681D755-A3AD6CBB-000000000AB0416B.bin, disassembled in .scratch/dawngate-e2a/condition_Bot_Ward.txt) holds **18 spots** named by the designers (MortalTopShroom, MortalBotTower, SpiritTopMid, ...), and never places a ward within 29 m of another.
- The sim uses them as extra candidate spots and to compare. Not as behaviour (bots are dumb: Muzzy).

## UNSURE (so far)
- Tall grass hides him from a ward outside it: there is no grass map. Walls block sight; grass doesn't.
- Whether the ward is ready at 0:00: no file says. Presets set the first ward time.
- The laner's attention (notice_rate_per_s): a guess per preset.
