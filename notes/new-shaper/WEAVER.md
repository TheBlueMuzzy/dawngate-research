# Weaver: an unreleased shaper, found in the game's own files (2026-12-29)

Status: **parked idea.** Muzzy: "that might have to be the next shaper we do". They played Weaver at the Waystone office visit, before the game was shut down. Wish: make Weaver playable as a mod shaper.

## What is in the files (looked up, not played)
- **Kit scripts, all of them** (ServerData.package): Basic, Q, W, E, R, passive, slow, pin and movespeed modifiers.
- **Character entry:** Weaver.Noun, PC_Weaver class, attributes, shop entry, banter entry, effect names (weaver_default_*: basic, Q in/out/smoke/dash/area, W impact, R pin).
- **NOT there: the model, its textures and animations.** The entry points at Heroes/Weaver/default/model....bmdl, but no art file holds anything under heroes/weaver. Checked against Sculptor, Raider and Doll: their files do list their own models and textures. Every released shaper has its own .snap; there is no Weaver.snap.
- Not checked: whether the effects draw, sounds, whether the tooltips' text exists (the Locale package has a few "Weaver" names), whether the scripts still run.

## The kit, as read from the scripts
- **Q (internal name Shingeki):** throws something 25 m in a line (3 m wide); press again within 3 s to go after it, 7.36 m area hit. If it hits a wall, a different branch runs. 40/70/100/130/160 (+50% of Power), cooldown 12/11/10/9/8.
- **W (KnifeTactics):** a strike at 5 m, magic, 40/55/70/85/100 (+30%) rising to 120/165/210/255/300 (+90%), the most at 25% (of Health, to be checked). Cooldown 8. Move speed +14/18/22/26/30% for 2.5 s.
- **E (KnifeShotgun):** six knives in a 75 degree cone, 18 m, 50/75/100/125/150 (+60%), further knives 30%. Slow 35% for 2 s. Cooldown 16/14/12/10/8.
- **R (Pin):** one target within 18.39 m, 125/200/275 (+60%), chains them to a spot for 3 s (8 m). Cooldown 120/110/100.
- Reads like a knife assassin: go in along a line, finish low targets.

## Plan when we come back
1. Read all nine scripts fully and write the exact kit down, passive included.
2. Muzzy: what do they remember of the look and the feel? Any photos or pictures from the visit?
3. Put the shaper in through our launcher on a borrowed body (as Beryl and Branson), with the game's own scripts; host tests first.
4. See which of the original effects still draw.
5. New model and moves by Muzzy (as Branson's shields), or ask the launcher partner whether an older build of the game has the art.

## Already learned from Weaver
Q's wall check (an unseen scout slides ahead and the game says where a wall stops it) is what Branson's "not over walls" now uses.
