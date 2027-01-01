# Branson, Dual Shield Master (started 2026-12-28 ~04:40)

Second new shaper, made the way Beryl was (notes/new-shaper/BERYL.md). Branch dev/branson, from dev/beryl.
[M] = Muzzy's words or design · [C] = Claude's, his to veto.

## The order [M, 2026-12-28, going to bed]
"everything we just did for Beryl, I want to do for the next shaper. His name is Branson. Here's his kit. YOU need to develop his numbers and think of the edge cases. I'll provide his art as well."
"We can start with another duplicate shaper path again, and just remove the texture, but would be great if I wake up in the morning and the shaper is done, so here's the art I liked" = three pictures, kept private: C:/Games/Branson-Art/reference (28, 29, 30.png). NOT in this public repo unless he says so.

## Kit [M], word for word
Passive: Vanguard's Resolve (0-100 charge)
- All bonus armor and MR go to the held shield. Blocking its damage type builds charge.
- Charge never fades. Dying halves it.
- More charge means more Haste, and stronger Q and E.

Q: Chain Slam
- Slam your offhand shield out in a line, dealing damage of your held shield's type. It stays planted, chained to you.
- Recast or timer: it returns, hooking enemies next to it on your side of the shield and along its return path.

E: Chain Shield
- Only usable while a shield is planted.
- Pull yourself to it and smash where you land, dealing damage of your held shield's type. The shield stays planted.

W: Sentinel & Sanctum (no cooldown)
- Tap: swap shields. Locked while one is planted.
- Hold: Bulwark. Taunt nearby enemies and take greatly reduced damage of your held shield's type, healing for part of what you block. You're slowed and can't attack or use Q or E.
- Auto-releases at max time. Enemies can't be taunted again for 6 seconds after the taunt ends.

R: Ironclad Retribution (no cooldown, needs 50 charge)
- Hold: spin with both shields extended on their chains, moving faster and dealing both damage types. Each shield shreds its matching resistance: Sentinel armor, Sanctum MR.
- While spinning: charge drains and you can't gain any. Your bonus armor and MR are averaged (200 and 100 become 150 each). You can't be stunned or knocked up.
- Release: both shields return in a double hook, then all remaining charge blasts outward as both damage types. Per charge, the blast is slightly stronger than the spin.
- Run dry: the shields still hook back in, but there's no blast.

Shields: SENTINEL = physical, orange (stone and bronze, lava core). SANCTUM = magical, purple (round, bronze, crystals, runes).

## Art notes
- 28.png and 30.png are the same man; 28 has an open spool of chain on his back, 30 a closed stone drum with bronze bands. [C] picked 30 (sent last, far fewer triangles). 29.png = the two shields, four views each. Look: big man, short dark hair, stubble, bare arms, leather bracers, gold runed collar over brown and purple cloth, stone mask belt and stone tabard with glowing eyes, long runed coat skirts, stone greaves. Sentinel on his RIGHT arm (left in the picture), Sanctum on his LEFT.
- Lessons from Beryl (don't repeat): a head = a game or downloaded male head kept WHOLE with its own paint, only recoloured, sized, placed. No picture projected on a face, no moving points by eye, no Meshy. Run cull.py against his movements, not only standing.

## [M] 2026-12-28 ~05:00, last words before bed
- "sorry. it should be closed" = the closed stone drum (30.png), not the open spool. His turnaround (4 views, no shields): turnaround-closed-drum.png; shields: shields-sheet.png, same private folder.
- "these art pieces. who cares for now. I' mhaving claude model them like we did the head for Beryl" = another Claude makes the models. Do NOT build his body tonight: white body + stand-in shields.
- "okay. i'm goign to bed. make it work fully by morning. no stopping. just go. modify the same launcher/client as the Beryl one"

## Plan (Claude, autonomous night 2026-12-28)
1. Entry: own mod tools/branson/mod/branson (key branson, text ids 0x4d5b....), white copy of a shipped shaper. The launcher (BuildNewShapers) takes a LIST of new shapers, so he stands beside Beryl. Decide the base by its moves (Renzo = known path; Raina `guardian` has a shield).
2. Scripts: Q, E, W, R, passive, basic; numbers at the top of each file. Tests in tools/branson/hosttest (runner copied from tools/beryl/hosttest: ONE host at a time, only when his game is closed).
3. Stand-in shields (planted, spinning) + a chain look, effects, icons, texts, bio. His real art comes later, from the other Claude.
4. restart.ps1 must install BOTH mods. BLOCKED rule: 3 tries, then note it and go on.

## Rules worked out [C], for the edge cases (numbers follow in the scripts)
- Bonus = everything above his own base + level numbers (items, runes, buffs). Base and level stay on both sides. Pool = bonus Armor + bonus MR; all of it on the held shield, half on each during R (200 and 100 = 150 each).
- Charge comes from the damage BEFORE resistances, of the held type only; true damage none; minions and monsters count for less than shapers.
- Q's shield comes back when: he presses again, the timer ends, he goes further than the chain is long (all three hook), he dies or starts R (both without a hook). The hook does no damage: the kit names none.
- Things that can't be moved (structures, big bosses) aren't hooked.
- E can cross walls (he pulls himself along his own chain). A stun or root before the jump stops it.
- W tapped while planted = nothing. W HELD while planted = Bulwark is allowed, he still holds a shield; the planted one's timer still brings it back.
- Bulwark's taunt hits once at the start; each enemy has its own 6 s clock that begins when the taunt ends.
- R: below 50 charge = dark icon. Charge spent spinning is gone; a stun can't stop it, death does (no hook, no blast). Death halves what is left.
- HOLDING A KEY (plan; WORKS now, see BUILT below): no shipped shaper has a hold ability and scripts never see a key come up. But the game takes keys as window messages (WM_KEYDOWN / WM_KEYUP, window procedure 0x765B90; re/scripts/launch_monitor.ps1 posts them already), and Start-Client.exe runs on the player's PC beside the game. PLAN: the launcher watches the W and R keys while the game's window is in front; when one that was held comes up, it posts one more press of that key. The match script reads: first press = begin, second press = let go; released within Q-tap time (about 0.2 s) = a tap. Without the launcher part: press again = release, so nothing breaks.
  - To check: does the game send repeated requests while a key is held (Windows key repeat)? Only for Branson's player; key rebinds.
- Script functions found for the rest (names from Dawngate.exe + shipped scripts): nGameObject.TauntObject (no shipped shaper uses it, UNPROVEN) · nCharge.ChargeToPosition / WaitForChargeComplete (dash; ability_Druid_Q_Hookshot, ability_Golem_E_RecallDash) · nLocomotion.SlideToPoint / JumpToPoint / KnockUp · nAbility.SetReactivationState + nAbilityFns.OnReactivate (recast; Golem E, ShadowAssassin R, Survivor W) · AbsorbDamage, ModifyDamageIncoming, ModifyDamageFinal, OnTookDamage (block) · nAttributeType.ImmuneToStunned / ImmuneToKnockback / AutoAttackDisabled / Silence · chain picture: druid_Q_vine_beam_effect (CreateEffect with a second object as its end).
- Shipped scripts, readable (make again with lua_dump.js + lua_read.js if gone): the session scratchpad C:/Users/joebr/AppData/Local/Temp/claude/s/579200399300/scratchpad/txt.
- A real client without his hands: OpenDawngate's re/scripts/play.ps1 -Check logs in, clicks to PRACTICE and keeps the window off the desktop (posts window messages only).

## BUILT (Claude, night 2026-12-28): the whole kit, white body, stand-in shields
All numbers are [C]; they sit at the top of each file in tools/branson/mod/branson/scripts and go in live (node tools/beryl/live.js pushes both shapers).

- Q Chain Slam: 18 m line, 60/95/130/165/200 + 40% Power, up to +30% at full charge, planted 4 s, cooldown 12/11/10/9/8 s from the moment the shield is back. Hook = everyone within 4 m of the shield on his side + along the way, dropped 2.5 m in front of him. Comes back by itself when he is more than 24 m away.
- E Chain Shield: 50/85/120/155/190 + 40% Power within 5.5 m of where he lands, cooldown 12 to 8 s.
- W: a tap is under 0.2 s. Bulwark up to 2.5 s, blocks 50-70% of the held type, heals 20-30% of what it blocks, taunt 1 to 1.8 s within 8 m, he is 40% slower.
- R: drains 25 charge a second (100 charge = 4 s, since 2026-12-30; was 12.5 and 8 s). Every 100 charge = 100/160/220 + 60% Power of EACH type; the blast 20% more per charge. Shred 3.1% a hit, 25% with the 8th, for 3 s. 25% faster.
- Passive: 1.5% of his max Health blocked = 1 charge (minions and monsters count 40%), 100 charge = 30 Haste. Death halves it.
- Damage on paper, level 18, 40 Power, half charge: 5 s about 485, 10 s about 970 (four tanks 633 / 1202). A bit lower on purpose: taunt, hook, block and heal. R comes on top. Paper only, not played.

How it works, for the next Claude:
- HOLDING A KEY WORKS: launcher/heldkeys.go presses W or R once more when it comes up; the script counts first press = down, second = up. On only after the game's log says [branson_keys_on] (modifier_Branson_Screen), off when the match ends. Tried in a real client: tap swaps, hold = Bulwark until let go, R spins until let go, nothing typed or cast with chat open. LIMIT: W and R only; a player who moved those abilities to other keys presses again to let go.
- Q's second press: the game's built-in recast (reactivation fields) never took the press after three tries (kept in git stash). Instead the Q slot holds ability_Branson_Q_Back while the shield is planted (alternateAbility1 + nPlayer.EnableAlternateAbility, Dancer's way). No controlsType SmartCastOnly on it: with that the key did nothing in the test window, the icon click did.
- Tests: tools/branson/hosttest (fill.sh, then run.sh 60 <passive|q|w|r|far|taunt|minion>). One host at a time.
- C:/Games/Branson-Test = Claude's own copy of the game (about 3 GB) for looking at him in a real client without touching the mouse: start.sh, enter.sh, ask.sh '<lua>', d.sh <picture> <steps>. The game aims with the REAL mouse pointer, so the ground click of an aimed cast can't be tried there. Running heavy launcher tests beside it cut its connection once.
- Launcher tests: 350 of 351 pass; TestUserIdle fails on this laptop's Windows value ForegroundLockTimeout.

Not seen by anyone yet: Q thrown by a real click (thrown by script it works), how it all FEELS, a full match, other players online.

ASK MUZZY: 1. the feel of W tap against hold (0.2 s) · 2. are the hook and taunt too strong or too weak · 3. is charge filling too fast or too slow.

- Last check 05:58, real client, 5 enemy bots put around him at level 20: taunt pulls them in and they hit him, charge 0 to 16.6 in one Bulwark, R spin + blast, no script error in the match log, live push taken ("branson live adfbf443: in"). Installed in C:/Games/Beryl-Dev/game, identical to the tested copy.
- Restart Beryl stops when any other Start-Client is open: close Claude's test copy first (it ends by itself after its time limit).

## His real art (2026-12-28 midday)
- [M] "in my downloads, I have Champion_GamePack.zip and ChainShields_GamePack.zip. In it you'll find the model for Branson as well as the shields. The orange one is Sentinel, and the purple one is Sanctum." Then ThrowChain_GamePack.zip ("super low poly chain, texture, and even a single chain link").
- Unpacked in C:/Games/Branson-Art (Champion, ChainShields, ThrowChain); working files in its work/art, pictures in its show folder. NOT in the public repo until Muzzy says yes (.gitignore: mod/branson/art/branson_*). On a machine without them run `node tools/branson/make.js`: it writes mod.json with the white body and the stand-ins.
- Way in: `mayapy tools/branson/art/fit.py C:/Games/Branson-Art C:/Games/Beryl-Dev/art/work C:/Games/Branson-Art/work/art`, then `chain.py` (same folders + rope1.png = Kahgen's vfx_rope_twist as a .png), `node tomod.js C:/Games/Branson-Art/work/art`, `node ../make.js`. Look: `node serve.js <Beryl's work folder> <work/art>`, http://127.0.0.1:5398/hero.html.
- fit.py: LOD1 (16,606 triangles), scale 3.9, each limb laid along Renzo's in his standing pose, weights moved to Renzo's bones, fists closed as modelled (finger bones unused). Renzo has no cloth bones: skirt, tabard, seat and hips share one motion by place, or the layers slide over each other. The pack's paint is black wherever something lay over it; `uncover` fills those spots from round about.
- Triangles: body 16,606 + shields 4,754 = 21,360 (Beryl about 19,900, biggest shipped shaper about 15,500). Not measured on a weak PC.
- Shields on his arms = pieces of his body, each there twice: lit (held) and dark (the other). `worn` in the passive shows one or none with nGameObject.SetMaterialOnOrOff (Moya's boomerang does that; the material's name is the bmdl field `technique`). Thrown or spinning = not on his arm.
- Chain: the throw is Kahgen's rope (an effect part of type 48, a beam; the launcher can copy those now) with a picture of Muzzy's links; the spin has the 3D link, 10 x its size.
- The pack's own four animations (idle and swap, Sentinel and Sanctum) are NOT used: he moves like Renzo.
- Seen in the real client: match, throw, spin, shields leaving and coming back, 0 script errors. Not seen: the 3D preview in shaper select, a full match, portrait and icons (still white Renzo / Renzo's).
- Claude's test game is muted now: `quiet.sh` after `start.sh` (Muzzy heard it: "i can't see it, but I can hear it").

## His first play, his notes (2026-12-28 ~12:25) [M]
"should be a straight chain. the speed is really slow. it shouldn't be a straight line. it's meant to be a ground slam effect at the point of clicking. so it needs a radius cast, not a line cast. it also needs to go farther for it to feel good and be useful. the w is putting me into slow, shield mode too easily. the auto return time on Q is way too quick. the hook action of Q is pretty unreliable. create a cone that starts at it, and points towards me, and is only about the area of a shaper. you can make that cone a rectangle if you need to. then it should be using hook code from kahgen i think. kahgen might have been a better shaper to base this guy off of maybe? idk. do some research."
"actually, raina might have been better. her overhead slam of her hammer is just like how I want him to attack with his shield (auto attack), and her sideways facing with one shield forward is how he should stand with a shield. also, he should switch sides entirely (flip the pose) when he switches shields, he even attacks with his other hand."
- Q now: circle aim, 5 m slam where it lands, nothing hit on the way; range 18 -> 25 (shipped slams 21 to 26); out 55 -> 100 m/s, back 45 -> 75 (Kahgen's); comes back by itself after 10 s, was 4; chain 34, was 24. E 45 -> 65 m/s. W: a tap is anything under 0.35 s, was 0.2.
- Hook: a box from the shield towards him, 3 m long, 3 m wide (+ bodies), that rides home with the shield (his kit: also along the return path). The pull is Kahgen's modifier_Raider_R_Pull: JumpToTargetObject, so they fly to HIM and not to a spot, starting in Activate. BUG found by hosttest/hook.lua: a second Q within 0.3 s of the landing was thrown away; now it waits and fires.
- Chain: Kahgen's rope has its waves in the PICTURE; his return effect (raider_default_R_chainLink_return_effect) draws the plain one, straight and tiled.
- RESEARCH, which base: Renzo and Raina share 42 bones, by the same names (every body bone; skinc poses). So no new base: he stays on Renzo's skeleton, Raina's moves get copied onto it (idle / run with the shield forward = guardian_w_*, slam = guardian_basic_attack1/2) and mirrored for Sanctum. A modifier's statusIdleAnimation / statusMoveAnimation swaps idle and run (Kahgen's pull does it with "flail").

## Raina's stance, both sides, the big shield, Kahgen's heave (2026-12-28 ~13:00)
- [M] "when he switches stances, his current shield gets much bigger (1.5x probably?)" and "Kahgan has a chain on him ... he also has the 'hook' action you can steal from ... his throw is a wide line attack, but the distance is really good. then his hook back is key for you".
- `moves` in mod.json (launcher: setup/skins/newmoves.go) puts another shaper's animation on his skeleton and can mirror it. The player's own game files are read for it: no animation of the game is in this repo. Limbs point where the other's do; trunk and head turn as far from HIS rest as the other's from theirs (Renzo's spine is more bent: copied as they are, his head and drum tipped back). Left / right = x in the model.
- Per held shield (Sanctum = as Raina does it, left arm forward; Sentinel = mirrored): stand = guardian_w_idle1, run = guardian_w_forward_run, stop = guardian_w_walkstop, slam = guardian_basic_attack1, pull = raider_r_yank_outtro. `stance` in the passive sets idle / run / stop with nGameObject.SetOverrideAnimationState when the held shield changes; the pull plays as an overlay, his legs keep going.
- [C] He attacks (and throws Q) with the arm that does NOT hold the big shield, as Raina does with her hammer; while that shield is planted he slams with the held one. Basic: the hit lands at 0.2 s (was 0.05), when the shield comes down.
- Held shield 1.5 x: its lit body piece is a bigger mesh (tomod.js BIG), grown out from its back.
- Q range 26.5 = Kahgen's; chain 36. Chain effect: `width: 3, repeat: 8` (new launcher fields for ropes): the shipped plain rope is a thin line with its picture once from end to end, which smeared his links.
- Seen in the real client: both stances, the flip on a swap, the big shield, running, the straight chain (then still thin).

## His answers (2026-12-28 ~13:20)
- [M] Branson's art in the public repo: "1. c" = ALL of it (body, shields, chain). In git since then. Beryl's two meshes stay private (bought head and hair).
- [M] Portrait and ability icons next: "2. a. also do this for Beryl please!" = both shapers.
- PLAN: launcher gets `portrait` and `icons` in mod.json (PNGs of the art folder); pictures are rendered from the real models in the viewer; tools in tools/branson/art (icons), one dark copy where a script shows an unusable ability.

## Portraits and icons (2026-12-28 ~13:35)
- BUILT for Beryl and Branson: portrait 256 x 256, Collection card 64 x 128, minimap face (circle, 64 x 64), all ability icons, dark copies for E and R, status icons (Hooked, Taunted, pillars ready). Look: the game's own (one bold subject, glowing burst, light edge).
- Made by `tools/shaper-icons` (node serve.js C:/Games/Beryl-Dev/art/work C:/Games/Branson-Art/work/art, open http://127.0.0.1:5397/, Save all): their real models, posed and lit; one entry in ICONS = one picture. Then `node tools/branson/make.js`.
- Launcher: `icons` (name -> PNG, found at Heroes/Sculptor/<key>/icons/<name>.dds) and `faces` (portrait, card, minimap) in mod.json; setup/skins/newicons.go. The minimap icon is a real .tga.
- His verdict on the pictures: OPEN.

## His second play, his notes (2026-12-28 ~14:00)
- [M] "his shields are way too big here. they only get that big when they are the selected stance/shield with W. looks like it's right in game though. just in the preview window at shaper select."
- [M] "the shield is being held way too high. i want to be able to see his face at least a little."
- [M] "sometimes it feels like the pull back of the shield happens and then after that the caught shapers/minions get pulled instead of them moving with the shield."
- [M] "I'm still having trouble with W. it should change every time it's tapped, but if held, it enters taunt mode until released or until the taunt runs out."
- [M] "his ult: he should be spinning with his arms outstretched, and there is a chain attached to each arm, with a shield at the end of that. the area needs to be 75% of the distance of the Q"

### BUILT for these notes (2026-12-28 ~14:30)
- PREVIEW: the big shields ride on a finger bone (his hands are fists, the fingers carry nothing) that every move without a script behind it folds away: shaper select, cards, end of a match (`riders` in make.js, launcher newriders.go). In a match the scripts choose as before.
- SHIELD LOWER: the front arm hangs lower than Raina's in stand, run and stop (make.js LOW), and the big shield grows down from its top edge, not from its middle (tomod.js LOWER .75).
- HOOK: the hooked hang on the same unseen carrier as the shield (AttachObject), Kahgen's jump is gone: that one started a tick later and flew its own arc. Measured each step: never more than 0.8 m from the shield (Q.ahead). AttachObject with an easing time makes them trail: keep 0. R's double hook: one carrier per enemy, all home in R.hookTime.
- W: every tap swaps; while a shield is away the swap waits and comes the moment it is back [C, his kit locks it]. A tap = let go within 0.35 s; Bulwark lasts until let go or 2.5 s.
  - WHY IT WENT WRONG [C, likely, not caught in the act]: the match only hears presses, first = down, second = up. One lost press turned that round for good: taps became Bulwark. Now the match answers each press (M.Answer -> his screen -> the game's log) and the launcher presses again when one is missing (heldkeys.go; tested with every press lost in turn).
- ULT: both arms out, he turns once in 0.9 s (M.round = ROUND in make.js), chain and shield on each hand are parts of his body (branson_chain_<kind>.mesh, tomod.js SPIN) that only this move shows. Reach 6.5 -> 19.9 m (75% of 26.5), blast too. Damage unchanged: with three times the reach it may be too strong, to feel in play.

## His notes while the five were being built (2026-12-28 ~14:25)
- [M] "i'd like to see what you propose for his ability scaling values. I would also base his base values off of someone like Basko. His pacing feels off. Also I realized an E start means no ability, and a W start is a non-active start, other than taunt. His W doesnt' seem to have any scaling. the kit I gave you was basic, no numbers. and you were meant to do the scaling and values so that it feels like it fits with the other shapers. including his haste passive... to which I think we should add regen - he regens more the lower hp he has, and the more energy stored. you also have to figure out the right amount of speed for his charge to build from damage. looks like you've got the most basi functionality in there, but not the balanced yet."
- [M] "Also, look at Petrus for the spinning vfx. Look at Kahgan for the hook vfx. look at salous for the dash to vfx, or basko ult vfx."
- [M] "let's not scale his shields.. instead. i'm creating some aura geometry/textures for them that turn on when the shield is active. the auras should be on also during the ult spin. < these are just the concepts. I'll deliver the files shortly."
- Concepts (private folder C:/Games/Branson-Art/reference: aura-side.png, aura-front.png): Sentinel = a bowed orange honeycomb barrier with cut corners, floating in front of the shield, about twice its size, sparks; Sanctum = a bowed round purple ward, a ring of runes, four points and four small rune circles, about twice its size.

### Charge and the ult (Muzzy, 2026-12-28 ~14:28)
- [M] "remember, though. having charge does increase stats from my passive, which is good. maybe it's okay to fill the charge decently quickly. the key is not too quickly so that his ult is up all the time. we may need to let it charge quickly still, but the ult uses 100, not 50"
- So: charge fills quickly (it feeds the passive), R needs and spends all 100. Numbers: branson_calc.js.

### Balance proposal (Claude, 2026-12-28) - PROPOSED, waits for Muzzy's OK. Only R = 100 charge is in (his word)
Sources: data/shapers_*.json, the game's scripts, `node notes/new-shaper/branson_calc.js [dgsim.log matchrec.txt]` (paper: one target, all hits land, before resistances).
- **Why he feels slow:** Q stays planted up to 10 s and its 12-8 s cooldown starts only then; E needs Q. Damage over 30 s at level 6: Branson 360, tanks 1074, Basko 1294.
- **Base = Basko's block** (Petrus and Salous have the same one): Health 515 +77, regen 7.5 +0.65 per 5 s, Armor 19 +3.4, Magic Resistance 33 +1, basic attack 59 +2.4 and all of his Power (tanks 80%), attack speed +3.1% per level (tanks 2.4%), Movement Speed 390 (tanks 385).
- **Q:** 60/95/130/165/200 +50% Power. Cooldown 10/9/8/7/6 s, counted from the throw. Still up to +30% at full charge.
- **W tap:** the swap makes his next basic attack within 3 s hit for 15/30/45/60/75 +30% Power more, once every 5 s. (Swapping itself has no cooldown.)
- **W hold:** block 50/55/60/65/70%, heal 20/25/30/35/40% of what was blocked. Letting go bursts around him: 50/80/110/140/170 +40% Power +25% of what was blocked. Taunt as now. The burst and the taunt: every 6 s.
- **E:** 50/85/120/155/190 +50% Power, cooldown 13/12/11/10/9 s. Shield planted: to the shield (as now). No shield planted: a short dash, 10 m, towards the mouse, same smash.
- **R:** costs all 100. Per 100 charge 100/160/220 +60% Power of EACH type, blast x1.2 if let go at once.
- **Passive, charge:** 1 charge per 1.5% of max Health in blocked-type damage (as now), minions and monsters 40%. Replayed on his match of 2026-12-28 13:46 (Sentinel always held): R at 100 three times in 17 minutes (8', 11', 17'); 26% of the time full.
- **Passive, Haste:** at 100 charge 15 at level 1, up to 40 at level 20 (now 30 always). Peers: Salous W 20-60 for 4 s, Freia 5.3 +0.3 per level per stack.
- **Passive, regen (new):** per 5 s up to 6% of max Health x missing Health x charge. Full charge and half Health = 3% per 5 s (about 60 at 2,060 Health; his base regen is 14 there).
- **Damage on paper, 5 / 10 / 30 s:** level 6: new 245 / 440 / 1010, tanks 277 / 416 / 1074. Level 18, 40 Power: new 668 / 1161 / 3077, tanks 641 / 1114 / 2753, Basko 790 / 1072 / 2934.
- **Watch in play:** 30 s at level 18 is 12% over tanks; first knob: the W burst.

### State, 2026-12-28 ~14:45 (dev/branson)
- Built after his newest notes: shields never grow (tomod.js BIG = 1); R needs all 100; E shows Salous's dash, the Q pull Kahgen's hook trail and hit, R Petrus's sweep (scale 3) and hits (make.js effects).
- W keys: the game thins repeated log lines (counts 1-10, 20, 40 ... 100, 200), so the match can NOT answer the launcher through the log. Measured in the real client: presses are handled one by one, ~130 ms each, and some closer than ~60 ms are lost (that turned taps into holds). Now: one press on key-up, 80 ms apart from the last; a hold ends after 3.5 s (W) / 9 s (R) on both sides, so a lost press heals (M.Key, heldkeys.go).
- Seen in the real client: the shaper select preview (normal shields), Petrus's sweep in R. Not seen yet: stance, hook, dash, W by real key after the fix.
- Real client check: `C:/Games/Branson-Test/match.sh` (background, ~3 min), then wtest.sh, ask.sh, d.sh. It closes itself after ~7 min.
- Waiting for his aura files (Sentinel, Sanctum): on for the held shield, both on during R. Proposal above waits for his OK.
- ▶ 14:53: his AURAS ARRIVED: Downloads/ShieldBarriers_GamePack.zip, unpacked in C:/Games/Branson-Art/barriers (README there; Sentinel_Barrier.fbx 216 tris, Sanctum_Barrier.fbx 712 tris in 4 layers Dome, Ring, FrontRing, Orbits; pivot = the shield's; colour + mask textures, meant to glow, additive). His rule [M]: aura on for the held shield, both on during the ult spin; shields never change size.
  Plan: 8 body pieces = outfit, head, 2 shields, 2 chains, 2 barriers (the lit / dim doubles go). A barrier mesh holds two copies: on the arm (folded away in R) and at the chain's end (only in R).
- ▶ 15:13 SEEN in the real client (C:/Games/Branson-Art/show/auras.png): held shield's aura, both auras on the chains in R, hook, Salous's glow in E, preview without auras. W by real key: 6/6 calm taps, 6/6 while walking and clicking, 6/8 very fast ones (the game drops some; down and up stay right), holds and the tap after them right. Match tests q w r passive minion together hook: all done, nothing wrong.
- Auras, not made yet: rings turning, plates locking in, his particle sheet. OPEN: his OK on the balance proposal (questions 1-4 of the card of 15:14: whole proposal; E without a shield; W tap; aura motion).

### Balance proposal 2 (Claude, 2026-12-28 15:50) - REPLACES the first one, PROPOSED, waits for Muzzy's OK
[M] "gaining 40 haste at lvl 20 is equivalent to buying 40 haste. that vim value matters"; numbers always as A/B/C/D/E (+scaling).
Tools: `free_stats.js` (vim of free stats, his match 2026-12-28 13:46 replayed: charge 45% on average alive, 68% in fights), `branson_variants.js` (ability damage with charge counted; the first proposal was 41% over tanks at level 18).
- Base: Basko's block, as in the first one.
- Q 60/95/130/165/200 (+50% of Power), cooldown 10/9/8/7/6 from the throw.
- W tap: next basic within 3 s +10/20/30/40/50 (+20% of Power), once every 5 s. W hold: blocks 50/55/60/65/70%, heals 20/22.5/25/27.5/30% of it (both as now); letting go bursts 40/60/80/100/120 (+30% of Power) +25% of what was blocked, once every 10 s. Taunt every 6 s as now.
- E 50/85/120/155/190 (+40% of Power), cooldown 14/13/12/11/10; without a planted shield a 10 m dash with the same smash.
- R as built: per 100 charge 100/160/220 (+60% of Power) of EACH type, blast x1.2.
- Passive at 100 charge: Haste 10 at level 1 to 30 at level 20 (300 to 900 vim); Q and E +15% (was 30%); regen per 5 s 3% of max Health x missing Health x charge (at half Health 9 to 31 = 160 to 555 vim). In fights on average 257 to 797 vim.
- Peers, vim: Nissa W 450-1050 always, Raina W 225-625 always, Zeri W 240-720 always, Salous W 600-1800 while on (218-1029 averaged), Voluc E 600-1800 (240-900).
- Ability damage 30 s: level 6 918 (tanks 1074), 11 1922 (1879), 18 with 40 Power 2764 (2753), with 150 Power 3504 (3519).

### [M] 2026-12-28 ~15:50, his answers
- "E: when no shield is planted. smash where you stand" -> BUILT (hosttest/e.lua).
- "W tap JUST swaps the shield. the W Hold is the ability. since there is no cooldown, and I don't want there to be. a W swap is spammable and I don't want an effect from it." -> no tap bonus, ever.
- Aura motion: "combine what you proppose with my particles I think.do both" -> BUILT: Sanctum's rings turn (riders with `turn`), streaks off Sentinel's corners, stars around Sanctum's rim (effects on a `bone`).
- "don't worry about his resistance balancing for vim value. just the passive gains." -> only Haste and regen are priced.

**Proposal 3 = proposal 2 with these changes, waits for his OK:** no W tap bonus; letting go of W bursts 40/65/90/115/140 (+40% of Power) +25% of what was blocked; the same enemy can be taunted or burst again after 6 s (no cooldown on W); E without a shield smashes in place (no dash). Ability damage 30 s: level 6 938 (tanks 1074), 11 1945 (1879), 18 with 40 Power 2800 (2753), with 150 Power 3529 (3519). Row F in branson_variants.js.
- ▶ 16:14 SEEN in the real client (C:/Games/Branson-Art/show/auras.png): particles on both rims (small, stars clearer than streaks), rings turn, both follow the chains in R (they trail behind, shields turn fast). Match tests e r q w passive minion together hook: nothing wrong. W by key: 6/6 calm, 6/6 while walking; very fast (8 presses) 5 swaps and ONE false Bulwark in one of three runs: heals by itself (2.5 s), still open.

### [M] 2026-12-28 ~16:40: "put the proposed numbers in. slow down the projectile speed of the Q on the way out, and on the way back. it's oppressive i think. i haven't played him yet"
- BUILT: proposal 3 whole (hosttest/numbers.lua checks it), W's texts, burst effect branson_burst_<kind>. R unchanged: charge drains 12.5 a second while spinning, the rest blasts [M: "there's a nice balance of spin for how long, or dont' spin and do a bigger blast"].
- Q flies 80 m/s out and 60 back = 80% of the first speeds (100, 75). [M, after playing 45 and 40]: "half the speed feels really slow. maybe 75% of the speed or 85% of the speed would have been better." 0.33 s out, 0.4 s back at full range. Knobs: Q.speed, Q.returnSpeed.
- Not a bug: Q refused after W in a test = Desecrator's passive (his basic attack silences 0.75 s). While he is SILENCED the match hears no W either: a key let go then isn't heard, Bulwark runs to its end (2.5 s) and down/up are right again after 3.5 s (M.holds).
- Real client 16:50: auras, W calm 6/6, walking 6/6, holds right; 8 very fast taps: 4 swaps and a false Bulwark (seen in 2 of 4 runs that afternoon), OPEN.
- Not answered yet: particles bigger and brighter, or subtle.

### [M] 2026-12-28 ~18:35, W's hold, after reading Galio's numbers
- "it's not a charge up taunt like galeo ... but the duration of the taunt is how long the W should be able to be held for"; self-slow 15%; "if he is stunned, he stops the ability as per usual"; Claude makes the first version of the ring picture.
- BUILT: the hold lasts as long as the taunt (1/1.2/1.4/1.6/1.8 s, W.taunt); letting go, a stun or death ends the taunt at once (nModifier.SetRemainingDuration; MarkForDelete does nothing from outside); 6 s of immunity from that moment. Waves: art/wave.js, branson_bulwark_<kind>. Test: hosttest/hold.lua.
- Galio (LoL wiki, 26.23), for later: radius 175-350 units over 1.25 s (5-10 m here at 34 units a metre), taunt 0.5-1.5 s on RELEASE, self-slow 15%. Our radius stays 8 m until he says otherwise.
- Q flies at 80% (80 out, 60 back) [M]. He hasn't played this version yet.

### [M] 2026-12-29 ~01:10-01:25, first match with him
- "the ult spin is AWESOME". Asked: hook geometry off Q's return; W tap/hold weirdness; Ctrl+QWER casts when levelling; walk: hips and chest "much more" forward, legs/head right; ult radius "a little too big" (19.9 m now; proposed 17, WAITING for his number); level-up lines like other shapers.
- CAUSE of the W weirdness and the casts on level-up = one bug, the launcher's key helper: Ctrl+W/R only levels, but it sent its "key up" press, so W/R began by itself 0.16 s later and every later press was flipped (taps heard as 0.7-0.9 s holds). FIX: heldkeys_windows.go ignores a press made with Ctrl. Q and E never cast by themselves in the log.
- Bulwark now begins 0.3 s after the press (W.tap .25, was .4 s).
- Walk: launcher move option `forward` (make.js FORWARD .7), only `run`; the free arm follows the chest halfway.
- Level-up lines: ~rankUpText<label>.<token>~ in the text (labels in make.js). Beryl's texts have none either: offered.
- To watch his match: tools' live.lua is read every 2 s; C:/Games/Branson-Test/watch/ (probe.py logs each W/R press; `node tools/beryl/live.js` puts the normal file back).
- [M] ~01:27: "the taunt feels like it's too short ... Try using rammus duration of taunt scaling" -> 1.2/1.4/1.6/1.8/2 s (Frenzying Taunt, LoL wiki; was 1/1.2/1.4/1.6/1.8); the hold lasts as long. "let's do 17m for ult radius" -> 17 (R script, make.js, tomod.js SPIN). Beryl's level-up lines: yes -> in her mod.json, own labels 0x4d5a0100-0104.
- [M] expects: physical damage with the physical shield up charges, magic doesn't. It does work so (hosttest/passive.lua): only the held type, shapers and towers fully, minions and monsters 40%, none while spinning, true damage none.
- NOT YET RUN after these changes (his match was open): match tests hold, w, r, numbers, passive; real client: walk, no hook, Ctrl+W/R, and whether our own labels (0x4d5b0100, 0x4d5a01xx) show in the level-up text.

### [M] 2026-12-29 ~02:00, the big Q note (NOT built yet: questions asked first)
- Q FANTASY, his words: "the back hand/shield drops on the ground behind him (the chain slightly lengthens to allow this), he stops to do this animation btw, a cast time. then with his back arm, he swings it up and over his head to smash down. this creates a tell tale ... then does it pretty fast and powerfully. similar timing to Beryl's Q ranged circle smash, but with that stop and anticipation moment. this allows the slam to be strong. it also allows the pull back to be nearly immediately activated after landing ... if it's still too fast and dangerous for this game, then we add a brief pause before we can recast".
- KEEP: Q cooldown, distance, pull back speed. TWEAK: timing up front, recast restriction. Why: "A hook in this game is really dangerous ... (kahgan hook is his ULTIMATE)".
- "I cannot cast this over walls! i should not be able to pull people over a wall, or jump over a wall with this. Branson is a straight-ahead kind of guy."
- CHAIN: "right now the chain is just stretching. instead, it should be anchored to the shield, and more links should appear from the other side, the longer it gets ... unreeling from his back chain holder" (the barrel on his back).
- E smash: "currently around him, but should be around a point just in front of him, where his shield smashes down".
- W: Rammus's numbers and the 8 m radius stay; no cooldown, the 6 s per enemy is the limit ("means we don't need to put a CD on the ability").
- Asked: is E + Q clearing the ranged minions at 21 min, level 14, 8 Power too good? Measured in his match: ranged minion 400 Health; Q 154 + E 176 landed at Q rank 4-5 without charge.

- [M] ~01:50 answers: E smash 2 m in front ("i'm okay with the AOE being partially on him"), the way he already faces "for now". Q past a wall lands just before it. Wall between him and the shield: "the hook will pull them to the wall, and no further, the hook will continue back to me (the shield), but will have dropped those it is carrying". Circle for enemies: "Maybe not right now. let's test it" (Q.warn = false). Stun breaks the wind-up, ready after 1 s ("solid"; "technically, it should be ready after he is no longer stunned").
- BUILT (02:00), match tests NOT run yet: Q.windup .5 (he stands still) + Q.flight .2 (any distance); own move `heave` (make.js HEAVE; launcher: NewMove.keys, poses by time); M.Walls (GetClosestPosition every half metre; > .6 m off = wall); 30 chain effects by length (runChain); E.ahead 2, with a wall between him and the shield E smashes on the spot.
- Shapers with a shipped warning effect (names): dancer Q, R; doll W; golem ult; hutank Q; skycaptain E; loremaster, planeswalker, merchantprincess, shadowassassin ult lines or marks. Who sees them: not checked.
- [M] ~02:10, Q's wind-up: "it's sort of like dropping a super heavy object, then whipping it overhead for a big slam. it's a good feeling and theming." So the shield really comes off his arm. BUILT: tomod.js LEASH (shield on 2.4 m of chain, inside the chain meshes, bones eye_1_*), launcher NewMoveKey.swing, arm shields on lid_1_*, thud `branson_drop` at Q.drop .2 s. Seen in the offline viewer only. To look at in the game: the thrown shield starts at 1.3 m height, the swung one ends about 9 m up: does it jump?
- Match tests for the new Q: q.lua and hook.lua have the new times, walls.lua is new; none has run yet.
- [M] 02:20: "E should be able to leap me to my shield (after a Q) at any distance. when I press E, if Q shield is out, then it sends me flying to my shield and then slam." Log of that match (C:/Games/Branson-Test/ereport.js): E never looked at the cursor; it smashed on the spot when pressed while the shield still flew, or after it went home by itself (> 36 m, or 10 s). FIXED in the scripts: E waits for a flying shield, Q.chain 9999, chain pictures up to 141 m. With a wall between: still smashes on the spot ("nor jump over a wall"). Not run yet.
- [M] 02:25: "while the shield is out. even if it's still 'priming' or in animation. the E only does the dash smash, and not the local smash. it queues the dash up to go to the thrown shield when it lands." BUILT (not run yet): wind-up = the game's own queue; flying out = E waits; flying home = E waits, smashes at home; wall between = dash up to the wall and smash there (was: smash on the spot).
- HOW DAWNGATE QUEUES ABILITIES (read from Dawngate.exe: QueueCommand 0x923E60, TickPlayer 0x923450, the decision 0x922C20): one waiting place per player. An ability pressed while another that requiresAgent holds him WAITS and starts when he is free; its CanUse, cooldown and range are only looked at then. A newer ability press replaces the waiting one; a move click throws it away (unless the ability allowsMovement); no time limit seen. selfInterruptible, castOnTopFlags and requiresAgent=false are the ways past the wait. Scripts that call nAbility.RequestAbility (hosttest cast) do NOT go through it: test it with real keys.
- [M] 02:28: "chain shield should be my high damaging ability, while chain slam is right behind it." Swapped, together the same: E 60/95/130/165/200 (+50% of Power), Q 50/85/120/155/190 (+40% of Power). They also asked whether any other shaper scales off something else than Power (question, nothing decided).

## 2026-12-29 (night): "he felt really weak" → what was decided and built
Muzzy after a 56-minute match: with 100 Power he "doesn't feel like he can do what petrus, salous, or basko can do in a fight, meaning actually get kills"; taunt "feels useless, when i want it to be impactful"; "i mostly just stayed in armor the whole time".
- **Who he is [M]: a bruiser who gets kills when he survives the first few seconds.**
- Found in that match: 88% of the raw shaper damage at him was physical, so there was little to swap for (perfect swaps save ~10%). Q and E dealt ~95 a hit late. 17 spins, begun at ~40% Health in the median. 24 holds, the burst hit shapers 4 times.
- **Built [M: "LOVE this"]:** while W is held, damage of the held type builds 3 times the charge (W.charges). The taunt runs only WHILE he holds (checked: letting go, a stun or the time ends it).
- **Built [M: "LOVE"]:** E's smash with Sentinel slows 40% for 1.5 s, with Sanctum silences 0.75 s (my numbers; Desecrator's silence is as long).
- **Built:** a silence no longer swallows the key coming up (nDescriptors.IgnoreSilence on W and R). Before: silenced while holding W, letting go did nothing. A silence still stops him from STARTING W's hold or R.
- **Walls, rebuilt:** the first check took bodies for walls (Q landed 2.4 m out, hooks failed; never played). Now the game's own way (Weaver's Q): an unseen scout, nLocomotion.SlideInDirection, says at once where a wall stops it. M.Free.
- W heals 20/22.5/25/27.5/30% of what it blocks: it exists, but Muzzy never noticed it and says it "doesn't seem fun or right".

**Proposed, waits for Muzzy:**
1. E and Q also grow with toughness from items: E +6% of bonus Health +40% of bonus Armor and Magic Resistance; Q +4% and +30%. On four bruisers' suggested six items (notes/new-shaper/branson_tough.js): E +184 to 235, a pure tank +224. Health only at 10%: 115 to 220, tank 233, so tank items would win. The swap changes nothing (the sum stays).
2. R heals while it drains: 100 charge = 20/30/40% of his MISSING Health, only with an enemy in the spin. Then W's heal and the passive's regen go.
3. W also taunts enemies who walk in during the hold (now: only who is within 8 m when it starts).
Parked: Weaver as a next shaper → WEAVER.md.

**Muzzy's answers (2026-12-29, 03:40):**
- 1: not the toughness scaling ("a pure tank should hit less hard technically"). Instead: "I like the idea of Branson really being stronger base don how much energy he's stored in teh charge meter. toy around with that. tell me what you're thinking, DON'T IMPLEMENT YET."
- 2.b: R heals while it drains (20/30/40% of missing Health per 100 charge, with an enemy in the spin), W's heal goes, the passive's regen STAYS and scales with charge. "this is a recurring theme on this character. the charge should make everything stronger"
- 3.a: W also taunts who walks in during the hold; the 6 s before the next taunt keeps it fair.
- My proposal for 1 (not agreed): one rule, up to +60% at 100 charge on Q, E and W's burst (now Q and E +15%), no Health/Armor/MR scaling. Raw E+Q, rank 5, six items, empty / full: pure tank 390/624, Basko's items 422/675, Freia's 494/790, Petrus's 485/776, Salous's 539/862. A pure tank also needs 6,455 raw damage for 100 charge, Petrus's items 3,905 (charge counts % of max Health). Risk: charge never fades, so he could walk around full.

**2026-12-29, 03:47, Muzzy's answers → BUILT and match-tested:**
- "why did you say W has a burst hit? tap W = change shields and silence or slow in a shield wide short rectangle in front of you. hold W = taunt circle." → The burst was MY addition (numbers proposal of 2026-12-28), never in the kit: removed, no W damage at all. Slow / silence moved from E's smash (where I had proposed and built it) to W's tap: 5 m long, 3 m wide, no damage. This replaces the older "W tap JUST swaps". Mine: the same enemy only once every 6 s, whichever shield (W has no cooldown; otherwise tapping would keep someone silenced for good).
- Damage: "you do the math ... low end should be slightly lower ... high end slightly higher ... maybe at 30 charge" → E 90/140/195/245/300 (+90% of Power), Q 70/115/165/210/255 (+70%), both up to +40% at 100 charge. Against the average of Petrus, Basko, Salous, Cerulean, their R's left out (branson_charge.js): in 30 s at level 18 with 80 Power 73 / 103 / 128% at 0 / 30 / 100 charge, first 5 s 78 / 88 / 110%.
- Charge never fades: "since it determines when you can ult, this needs to be b."
- "charge has to impact all abilities in some way" → Q, E damage; W tap slow 30 to 50%, silence 0.5 to 1 s; W hold blocks up to 10 points more; R runs on it; regen (doubled: 6%) and Haste.
- R heals 20/30/40% of missing Health per 100 charge spent spinning, only with an enemy in it. W's heal is gone. W taunts who walks in, for what is left of the hold.
- Watch in play: Q and E clear minions faster still (his own worry at 21 min, before this).

**2026-12-29, ~04:00, Muzzy's new idea for W's tap (THOUGHTS FIRST, NOT BUILT; "let's try this. give me your thoughts first"):**
- The front strip (built) can be spammed, and a lockout per enemy "feels hard to track and could be confusing if the vfx happen but the effect doesn't".
- Instead: a swap loads ONE shot. The next enemy shaper to hit him with the held shield's damage type gets a dot fired from the aura: Sentinel (physical) slows, Sanctum (magic) silences. Strength by charge after that hit. An unused shot is lost on swapping.
- My thoughts: the type rule mostly limits the silence by itself (a silenced mage can't cast the next spell), but not the slow (a basic attack comes about every second, two taps reload it at once, the slow lasts 1.5 s). My pick: his idea + a 4 s reload on BRANSON, not on enemies (aura shines when loaded, dull when not); swapping stays free. Only shapers fire it, no ticking damage.
- Muzzy: hit data from his match says nothing about this decision. Judge it by design, then by play.

**2026-12-29, ~04:10, Muzzy: test it without the reload ("maybe that's skill expression?") → BUILT and match-tested:**
- Every swap loads one shot (W.loads = 0). Any distance: "the aura fires a magical retort to the hit". Only enemy shapers set it off; burns and items don't. The strip in front is gone.
- The held shield's particles show only while a shot is loaded [C].
- **His backup if spam feels bad:** "when you swap to a shield, it takes X seconds to charge up the affect ... it starts dimmer and then turns on full brightness when charged." = W.loads (try 2 to 4); the particles already wait for it, the aura's own dimming is not made yet.
- Very fast W taps (5 to 6 a second) still lose some presses, and then a hold can start by itself. Why: every tap is two presses (down, up) and the game takes one press of the same ability about every 130 ms. Pressing at other times can't fix that. Idea: send "key came up" as a second, hidden ability, so a lost press can never swap down and up.

**2026-12-29, ~05:10, W taps FIXED (Muzzy: "you really need to fix the W before I can actually play it"; else a 1 s cooldown on the swap):**
- Launcher counts taps and holds from the keyboard -> C:/Games/Beryl-Dev/game/keys.lua -> the match runs it 20 times a second (M.Told, settle). Replaces the idea of a second hidden ability: no spare key reaches the match.
- Real client, real key messages: 75 of 75 taps swapped, at 2, 5.5, 8 and 11 a second; no Bulwark by itself; holds right.
- Only for matches on his own PC. A player who joins from another PC still has the old way (fast taps get lost): needs the server to pass the keys on.
- Tests: hosttest `keys`, launcher TestKeyFile; real client: C:/Games/Branson-Test spam.sh (W), rkey.sh (R).

## His notes after playing (2026-12-29, after the W fix); pictures in C:/Games/Branson-Art/reference (q-slam-sheet, arm-back-wrong, arm-punch-wrong, ready-stance)
- [M] Q: good steps, wrong timing. The dropped shield stays there a moment, THEN he does the first part of the swing, THEN it flies. Feet never swap places; the upper body twists. The shield lags far behind: anticipation before a mega slam. Sheet: 1 ready, 2 drop, 3 wind-up (leans forward, shield still on the ground behind him), 4 pull (arm up and back, shield lifts), 5 overhead sweep (shield still behind), 6 apex (shield behind and above, chain in a bow), 7 downward whip (arm down in front, shield high in front), 8 impact (chain straight).
- [M] W: free swapping "feels great", no reload needed. Taunt "okay too": all levels +0.2 s.
- [M] E: needs the blue aiming circle on hover like other abilities, to see where the smash lands. The recast must land him ON the shield, he stops short now.
- [M] Stance: the shield not in use covers chest / shoulder, not his back; not pulled back like a punch: arm relaxed in front of the chest, bent elbow, hand near the belly button, shield up.
- [M] R: the heal is not enough, "needs to feel like a Rebirth passive moment". While spinning every charge spent heals X. Released early = no more spending, no more heal; the charge left bursts in the area. Spin damage small (it is there to heal, move, shred); the blast is big and grows with the charge left. Reword it: short and clear.

### BUILT for these notes [C], 2026-12-29 afternoon
- **Q:** 0.85 s on the spot (was 0.5): shield down at 0.15 s, lies there while he leans in, pull at 0.5, over his head at 0.85, then 0.3 s in a bow from behind and above him to the target. Feet stay planted. Chain in his hand 4.6 m, so the shield really lies on the ground. Why longer: the wait is what makes it heavy. Times stand in make.js (DROP, PULL, HEAVE) AND ability_Branson_Q_Slam.lua (drop, windup).
- **W:** taunt 1.4 / 1.6 / 1.8 / 2.0 / 2.2 s.
- **E:** lands on the shield (`stopsShort` 0) and smashes around it; standing still 2 m ahead as before. Blue circle: castType Burst. While a shield is planted a blue circle lies around it, on his own screen only.
- **R:** every charge burned heals 5 / 9 / 13 (+5% of Power), enemy near or not = 500 / 900 / 1300 (+500%) for the full 100 over 8 s. Spin, all of it, both types together: 80 / 120 / 160 (+40%). Blast with 100 left: 300 / 450 / 600 (+150%). Dry = no blast. The heal by missing Health is gone.
- **Stance:** the unheld shield across the chest, elbow bent, hand at the belly. New in the launcher: `roll` (turns a bone around itself), because pointing a bone can't turn the shield's face.
- **Seen in the real client:** Q order, stance, E circles, landing, R heal and text; 20 of 20 W taps. All match tests pass. OPEN: with a shield planted, hovering E still shows the circle around him as well (switching castType on his own screen does not take it away).

### [M] 2026-12-29 ~14:40: a longest distance to the planted shield
- [M] "if I q, then e, and just keep walking, at some point the chain disappears, but my Q is still ready to recall... there needs to be a max distance I can get from my shield after a Q that it automatically returns, and then my Q goes on cooldown."
- [C] Q.chain = 36 m (was 9999; longest throw 26.5). Past it: comes home hooking as always, full cooldown from that moment. The 10 s timer and his own press still count from the throw. E: from anywhere within 36 m.

### [M] 2026-12-29 ~14:50: Q = HOLD, spin, release (replaces the drop-and-heave swing)
- [M] "hold Q, spin the chain shield around him. the longer I hold it, the farther an indicator circle radius grows up to the maximum distance of the Q throw. ... I hold the q to spin the offhand shield, dealing that type of damage (like petrus spin basically, but just the shield, not the character, match petrus damage over time timing. the ticks ...), then the circle grows, showing I can put my cursor anywhere in that circle and it'll throw on release that far hitting my cursor. if my cursor is outside the growing circle, it throws as far as it can within that circle towards my cursor. it's like Pyke's charge for his Q ..., except i'm adding a small dot aoe around me before hand. this furthers his 'hold to do a thing' motif. then ... a very short cooldown after it lands to simulate it's getting stuck in the ground and it's hard to pull, THEN i can recast. then it finally pulls back fast."
- Why: the heave didn't sell the weight ("his upper body and hips aren't moving dynamically enough").
- Petrus = Artificer; his spin = E: hits at once, then every 0.5 s, 3 s, 7.9 m, 40-100 +30%.
- [C] PLAN: holds 3 s at most (then thrown at the cursor); reach 0 -> 26.5 m in 1.5 s [M: "from 0 to maximum distance should take 1.5 seconds"]; hits within 6 m at once and every 0.5 s, 8/13/18/23/28 (+8% of Power), the SPINNING shield's type; slam numbers and type (held shield's) stay; stuck 0.8 s; back at 90 m/s (was 60); full speed while spinning, no attacks, no W / E; stunned = broken off, 1 s. Cooldown from the throw. Tap = lands 2.5 m out.
- [C] HOW: the launcher presses Q once more when it comes up (heldkeys.go), that press brings the cursor; keys.lua also counts Q downs / ups (M.Told), so a held recall can't start a spin. Circle = only on his own screen (modifier_Branson_Screen).
- OPEN for Muzzy: should the slam deal the thrown shield's type too? (kit says held shield's)
### [M] 2026-12-29 ~14:55: "the healing needs to be increased by double from the ult"
- DONE: 10 / 18 / 26 (+10% of Power) per charge = 1000 / 1800 / 2600 (+1000%) for the full 100.
- [M] ~15:00, on the preview with the arm swinging overhead: "his arm is not doing good things ... we just spin HIM, like petrus, and the shield swings outward from him. because that is currently ugly af". DONE: he turns as in R, one arm straight out, chain a little behind it, 0.5 s a turn = one hit. Overhead swinging is OUT.
- BUILT 15:50, seen in the real client: spin, growing circle, throw, auto throw at 3 s, stuck. Q is a SelfCast (an aimed one was refused by the client), the cursor comes from modifier_Branson_Screen's ClientOnAbilityRequest. NOT seen: landing on a moving real cursor.
- Hooked enemies are now set down at the exact spot (modifier_Branson_Hook, pull.stop): at 90 m/s they slid 2 m past walls.
- OPEN to Muzzy: 1 slam's damage type (held or thrown shield) 2 E without a planted shield: smash around him or 2 m ahead (circle is around him).

## Muzzy played, 2026-12-29 ~23:15
- [M] "Q: the pattern should be. Hold > spin + range grow. Release > cast/throw shield at cursor within the range, or max current range at cursor if cursor is outside the range. Tap > reel the shield back in, which is the hook portion. ... namely the cast doesn't happen on release of the hold."
- [M] "W: it was good, but now ... when I just TAP w, it starts the taunt ... it was working perfectly before."
- [M] "R: Healing is too strong now. let's reduce the healing by 25%" -> 7.5/13.5/19.5 +7.5% Power per charge, pushed into the running match 23:20.
- CAUSE of Q and W: it was the second match since the game was started. The game writes the script's word [branson_keys_file_...] into its log only in the first one, so the launcher never watched the keys. FIX (launcher heldkeys_match.go + M.Here): the match itself says into its own log which player is Branson. Launcher tests pass, the live match answered right; SEEN 2026-12-30 00:10 in the real game with the game's own word taken out (as in a second match): Q thrown on release, W 8 of 8 fast taps, holds taunt. Installed. Not seen: two real matches in a row; landing on a real cursor.

## Muzzy's notes, 2026-12-30 ~00:20 (answers 1-2 too)
- [M] R heal: "make the 1 point of charge to heal ratio, rather than a specific amount. So spend 1 point, heal X. Then scale the healing off of max HP instead of power ... if 1950 is the 'right number', then you should be able to work backwards". [C] X = 5/9/13 (+0.3% of max Health) per charge. 100 charge: rank 1 at 1,000 Health 800, rank 2 at 1,500 1,350, rank 3 at 2,200 1,960; his full build (3,228 in the match of 12-29) 2,268. Before it was 1950 + 750% Power = 2,790 there. Tooltip says it per charge.
- [M] "Lower Q recast for .5 instead of .8 i think (for now)" -> Q.stuck 0.5.
- [M] DECIDED: "the 'damaging' shield is always the one that isn't being held as mitigation ... Sentinel held = Sanctum magic dmg. Vice versa". Q spin, Q slam and E smash all so (hosttest/types.lua). Overrules the kit's "held shield's type".
- [M] E without a shield out: keep the size, "I want the positioning of the center of that radius 2m in front of me"; it LOOKS centred on him; asks for a snapshot before he plays. [C] the smash itself is 2 m ahead (E.ahead), the game's blue aim circle is around him: that one misleads. Pictures: C:/Games/Branson-Test/esnap.sh (2 / 3.5 / 5 m).
- [M] Q hold: "the scaling range of the hold Q UI is really thick. I'd like for that white circle to be less thick. actually, look at other shapers UI indicators and make it look like those really. this white feels wrong". (branson_reach_grow / branson_reach in make.js)
- [M] on the circles: "mimic the games' style. don't use 'your own style', use the game's style as a reference and try to match it." -> aim_ring.png (art/reach.py) redraws the game's circle_reticle.dds; used by branson_reach_grow, branson_reach, branson_landing.
- [M] hook: "the hook area that registers a catch feels... difficult in a way that makes me not confident if I should have or shouldn't have landed the hook (the pull portion). I wonder if the hook area is right." [C] measured, NOT changed, to propose: the slam hits 5 m around, the drawn circle is 5.5, but the hook only takes who stands within 2.25 m to either side of the chain, up to 3.75 m on his side and 1.25 m behind the shield; on the way home 2 m to either side. Nothing shows that lane.
- CAUSE of "E looks centred on me": the game turned him to face his own spot as he cast (SelfCast without faceTargetOnCreate = false), so the 2 m went behind him. Fixed, hosttest/types.lua.

## R, Muzzy 2026-12-30 ~00:35
- [M] DECIDED: "let's do 66% (2/3rds) ... I like the % only approach". 100 charge = 40/53/67% of max Health ([C] ranks 1-2 in proportion), per charge 0.4/0.533/0.667%. "I want players to think about using their R to heal just about when they hit 1/3rd hp, and if no one touches them they CAN get back to about full HP, but if they are getting hit, they don't get to walk away super full hp."
- [M] "make sure he can't gain charge WHILE spinning. Only after bursting. Bursting should be damage based on remaining charge, all spent at once, with a (pwr scaler)." [C] both were so already: no charge in R; blast 1.5/2.25/3 (+0.75% Power) of each type per charge left.
- [M] "I was able to finish an ult and basically have an ult again really quickly ... I don't want him to seem unkillable." [C] MEASURED in the match of 12-29 23:00 (work/ults.py on the recording): 26 ults; full again within 11 s 10 times, within 4 s 6 times, within 40 s 16 of 25; median 16 s. Why: 100 charge = raw damage of 150% of max Health, and W held counts triple. FIX NOT CHOSEN YET, options go to him.
- [M] ~01:00: "I'm okay if his ult is back faster than others because he has to earn it by taking a lot of damage ... it is not a normal ult at all". "30s + would be nice ... you COULD have it twice in a long fight, but not likely." Then DECIDED: "i don't want his ult to have a cooldown. it should be metered by the damage he takes ... goes INTO the fight with his ult basically ready, and then by the time he comes out he's probably at 75% ish charge".
- [C] healthPerCharge 0.015 -> 0.027 (100 charge = raw damage of 270% of max Health, was 150%). From work/refill.py on that match (bots, 19 ults followed by 5 s+ of fighting): median charge on leaving 136 uncapped -> 75; 6 of 19 would still fill again, five of them fights of 23 to 49 s. Side effect: Q and E get their charge bonus slower too. W held still counts x3.
- [C] SEEN in the real client ~00:58: E's ring at 0 / 2 / 4 m (C:/Games/Branson-Art/show/e_smash.png), Q's circle beside the game's own hover circle (same look; fill then made much fainter, not seen since), R and Q texts.
- OPEN to Muzzy: 1 hook lane (wider / shown / as is) 2 E 2 m or 4 m in front.

## Hook and E, Muzzy 2026-12-30 ~01:05
- [M] DECIDED: "the 'catch' area should only be on the side of the shield that is between you and the shield. 6m wide centered on the chain feels like the right area, but maybe it needs to be 6x2 rectangle? ... it hooks all enemy shapers that it runs into as it is pulled back and that catch area intersects with the shaper's bounding box. i don't think it should catch minions at all. there isn't really time to show that, so don't. can you draw a temporary visual to show me what that catch area looks like after the shield is landed and primed to be pulled back?" E: "4m".
- [C] Built: box 6 x 2 m from the shield towards him (hookWide 3 each side, hookLong 2, nothing behind; a body's 0.75 m counts), sweeps home with the shield; shapers only. Was: 1.5 m each side, 3 m deep, 0.5 behind, 1.5 on the way home, minions too. R's pull unchanged (still takes minions). E.ahead 4.
- [C] TEMPORARY: yellow marks around the box while it can be pulled: Q.showHook (ability_Branson_Q_Slam.lua), effect branson_mark (make.js), markHook (passive). Everybody sees them. Take all three out when he has judged the size.

## The planted shield, Muzzy 2026-12-30 ~01:28
- [M] "the hook catch area makes sense to me" = box 6 x 2 m APPROVED. Scooping others on the way home: yes, wanted (tested: hosttest/scoop.lua).
- [M] DECIDED: shield upright, "front is facing the direction it was traveling"; "should get larger as it hits the ground ... right when the shield makes it back to you, it should scale back down"; "i love that it's buried half in teh ground"; "a 'destroyed ground' effect like what we have for Beryl's crystal pillars, but rectangular". (Overrules "shields never change size" for the planted one only.)
- [C] Q.big 2, bigLift .7, growing .1, shrinking .15; turned() in the passive (the model's front is on the right of the game's "ahead"); art/broken.py paints broken_ground.png, effects branson_broken_1..16 (stands) and branson_mend_1..16 (fades 3 s).
- The yellow marks (Q.showHook) are still in: ask whether they can go.

## Muzzy 2026-12-30 ~02:05, after the pictures of the big shield: "this looks great. move forrward with this"
- [M] "the hole is a little dark, it could skew a little more brown, and just be filled with more rocks." -> art/broken.py: slot full of loose rocks, brown earth. First try was too orange and bright (a sandbox), toned to the stones around it.
- [M] "remove the yellow dots now." Gone: Q.showHook, markHook, branson_mark.
- [M] E: "he can land directly behind it, and I think it's okay that he can walk through it i guess. everyone can walk through ti really ... so you can't solve this." -> E.stopsShort 2 (his side of the shield); the smash stays centred on the shield, so its reach is the same. Walking through the shield is FINE, never "fix" it.
- [M] R: "Rs blast doesn't pull them in. releasing R pulls them in, and then the blast goes off. It should not pull minions and monsters in, no. shapers only." -> only shapers are pulled; the blast still hurts everybody in reach.
- [M] The arm: "his arm would always be holding the chain ... that chain would go up his arm and into his backpack thing. and his arm would basically always be pointing towards this ... don't make changes. just tell me what you think." -> NO BUILD without his yes. [C] opinion: an arm that truly follows every angle: not with what we have (the game plays ready-made moves). A good approximation: probably, about 8 poses of the free arm (one per 45 degrees between where he looks and where the shield stands), laid over his legs' own run as the pull already is (SetOverlayAnimationState); shield behind him = arm trailing back on its own side, never through the body; the chain leaving from his hand. Unknown: how smoothly one pose goes over into the next. First step if he says yes: a rough test, standing and running.
- [M] on how to work: "i just want this to be good the first time. to be thoughtful the first time. to be critically thought about the first time where possible."
- [C] SEEN in the real client ~02:26 in slow motion (rig/motion.sh): grows in the last part of the flight, ploughs home half buried with its front still outwards, shrinks at him; a real E lands him 2.0 m behind the shield. Picture C:/Games/Branson-Art/show/big_shield2.png.
- [C] The arm, facts checked: the launcher can point single bones another way in a borrowed move, blends into a move over a set time, and takes 32 own moves (Branson uses about half). So 8 arm poses for each shield fit.

## Chains out of the backpack, Muzzy 2026-12-30 ~02:35 (an idea and a question, NOT a go yet; replaces the 8 arm poses)
- [M] "the chains go into his backpack, which is where the roll of chain is stored ... that backpack thing is what pulls the chain back in, sure his hands on the chain probably guid it, but if we were to have it connect to the side of teh backpack, he could walk around without having to touch it. then, when we recast Q ... his arm can 'catch' the shield on his arm as it flies back ... in his ult spinning, the two chains extend from his backpack on each side, and his arms can be outstretched, 'holding' the chain where his hands can reach. for his Qhold spin ... one shield tucked in front of him as it already is, and the other extending from his backpack, what's weird is that the one thrown forward is the rear chain connection point in his stance. this is where i thin kthe chain droops down, out of teh backpack, and and he's holding onto part of the chain so that he can pull it back, or pull himself to it at any time. can you amke this all work? do you have any concerns?"
- [C] Facts read: the long chain's end on him is one name in the shipped event (raider_default_R_chainLink_return_effect: arm_3_R_1; I first read that as his right hand, WRONG: it is the shield's end, his own end was the middle of his body). The backpack hangs on spine_3_C_1 only (about 1.9 m behind his middle), so it is steady. The launcher can't change that end yet (only `bone`, the other end): new field. Droop pack -> hand = a piece of 3D chain weighted between spine_3 and the hand (the .mesh has 4 weights a corner), baked with its sag; the long chain itself is a straight strip and can't sag. Limits: 13 of 32 moves, 10 of 12 riders, 8 of 8 body pieces (the droop goes into the branson_chain_* pieces), 105 effects (47 chain lengths; twice for left and right side of the pack).
- [C] My plan if he says yes: 1 chain from the pack, left or right side by where the shield stands (Q planted, walking, E) 2 ult + Q hold: pack -> hand -> shield 3 the catch. Pictures after each. Open: hands free while walking (my pick) or always holding with a droop.
- [M] ~02:45 DECIDED: "1. a 2. a" = GO, in three steps with pictures after each (walking > ult and hold Q > the catch); hands FREE while a shield is planted, he only takes the chain to throw, pull or E.
- [C] STEP 1 BUILT, SEEN in the real client ~02:47 (packsnap.sh in the rig; C:/Games/Branson-Art/show/chain_pack.png): the long chain leaves the drum's end nearer to the shield. CORRECTION: its end on him was the middle of his body, not his right hand (that name is the other end). Launcher: effects `end` (a bone of the second object), riders `at` (a spare bone set at a point of the mesh). PACK = earring_1_R_1 / earring_1_L_1 at (+-1.55, -1.3, 6.6) on spine_3_C_1; effects branson_chain_r_1..47 and _l_; runChain picks the end (M.drumTurn 96 standing, 25 running, changes only when clear). Known: with the shield square beside him on the side away from the pack the chain crosses his coat.
- [C] STEP 2 plan (ult, Q hold; then throw, pull, E): droop = 3D links between the pack bone and the hand's rider (finger_1_X_2 / eye_1_X_1), weights blended, corners placed so that they are right in the arms-out pose; the pack bones folded except in those moves (a folded bone keeps its place, so the long chain still hangs on it).
- [M] "the chains look REALLY thick/big. i might cut that size by 50% honestly." DONE: THICK 1.5 (make.js, was 3), K 5 (tomod.js, was 10).
- [C] STEP 2 ult + Q hold BUILT, SEEN in the real client ~02:57 (spinsnap.sh): drum > sag of 10 links behind his arm > hand > shield. The sag is solid and hangs on the hand's bone (tomod.js slack, DRUM): in both spins the drum doesn't move against the hand (0.00 m). The two-bone plan above wasn't needed. If a spin's pose changes, measure DRUM again.
- [M] elbow "pinched geometry ... bones twisting": two causes. (1) twist: free arm's elbow 80 to 180 degrees standing, running, stopping; now `even: true` in all his moves (launcher newtwist.go: shoulder and elbow share it, wrist 45 at most, forearm and shield stay); standing 35 to 48, running under 25, ult 8. The pull still peaks at 111 for a moment. (2) his model's own elbow is .19 thick against .33 above and below: filled out in art/fit.py (FULL .3, 122 points). Check with art/twist.js. Seen in the viewer, not yet in the real client.
- OPEN: step 2b his hand on the chain in throw, pull and E; step 3 the catch (on Q recast his arm reaches out and catches the shield; drop it if it looks bad when he faces away).
- [C] ~03:10 elbows and both spins SEEN in the real client (C:/Games/Branson-Art/show/chain_spins.png). The four match tests of ~03:00 checked nothing: mapsetup.exe was older than the launcher and left Branson out. Rebuilt; hosttest/fill.sh now stops when a mod is left out.
- [C] PLAN step 2b + 3 in one (hand on the chain in pull / E, and the catch): the chain comes down from the drum to the shield, so an arm stretched towards the shield already lies along it: no second set of chains. Two overlay moves instead of today's one pull (M.pulls, played in M.Recall, .83 s): REACH (free arm pointed at the shield, held while it flies: 90 m/s, .4 s at most) and TUCK (from x.home, .15 s: the arm takes it and folds back to its rest). REACH needs the shield's direction against his facing: a few versions (front, side, back of the free arm's side; across the chest for the other side), picked in Lua like the drum's end. At most 32 moves, 13 used. Same REACH while E pulls him in.
- [C] STEP 3 BUILT, SEEN in the real client ~03:24 in slow motion (rig: SLOW=slowcatch, catchsnap.sh): Q pressed again = one of five reaches (make.js REACHES, M.reachAt; M.Reach picks by the shield's direction against his facing), then `tuck` when the shield is on his arm. Replaces Kahgen's heave (its elbow twisted 111). Rolls in REACHES cancel the twist: a new direction needs its own (art/twist.js). Q.toHand 3.6: the shield flies level and rises to his hand only while it shrinks (.15 s). NOT with AttachObject's ease during the flight: that holds back the whole place, the shield trailed 9 m behind the hooked (caught by the match test together). E while a shield is planted: always reach 1 (the pull turns him to the shield), tuck on landing. All match tests pass, seen in slow motion ~03:44 (show/catch.png). Not seen: full speed; the rise itself.
- [M] 2026-12-30 03:53 "go back to the previous shield in teh ground hole art, it was much better than what you have now." -> broken.py and broken_ground.png are the first version again (commit 0258369: clean dark slot, rim of stones). The rock-filled slot (75430f6) is OUT: from the game camera it read as a flat pile, no hole. Do not fill the slot again. The yellow dots stay removed.

## Q: ONE amount of damage, shared by spin and slam (2026-12-30 ~04:00)
- [M] "The Q does a maximum of X damage. The longer you Qhold ... the less damage it should do when you Qrelease or reach the end of the Qhold timer. Ex: Q does 100 dmg. You hold Q for a few seconds. it can do up to 80 dmg during the spin, and thus will do 20 dmg on the smash. or you can press q and immediately let go an dthe smash will do 100 ... THis is JUST like his ult in a way ... there is a minimum for the second half, which means there's a maximum for the first half." (numbers = example)
- [C] X = the slam as it was: 70/115/165/210/255 (+70% of Power), so Q stays right behind E (90/140/195/245/300 +90%). Before: a full hold dealt 7 hits + the slam = 451 (+126%) at rank 5, above E. Q.spinShare 0.8.
- [C] A hit every 0.5 s, the FIRST after half a second (was at once), so a tap spends nothing; six in 3 s, each 13.3% of X = 34 (+9.3%) at rank 5 (was 28 +8%). The slam deals the rest: 73% after 1 s, 60% after 1.5 s (full range), 20% at the end.
- [C] Spent by TIME, enemy near or not, as R burns charge. So a far throw slams weaker: full range = 60% = 153 (+42%). ASKED Muzzy whether that is wanted.
- Test: hosttest/budget.lua.
- [M] ~04:05 "he shouldnt' be able to auto attack while swinging Q". CAUSE: AutoAttackDisabled only stops attacks he starts by himself; a click asks the basic's CanUse, which knew W and R but not Q. B.Busy: W held, R, Q circling, and the 0.3 s the shield flies out; a swing begun just before Q does not land. Test: hosttest/basic.lua.

## Report: E one-shots the spirit well minions at ~11 min (2026-12-30 ~04:25, nothing changed)
- [M] "at 11 minuts, without discipline, and these levels of my abilities, should I be able to E an entire 1/3 of the spirit well minions in one shot? compare that against the rest of teh shapers with a single item ... check bruiser specifically." + "i am running a hoplite rune page too".
- Measured in that match's log (work/well.py; well minion = Titan_Node_Follower, 80 + 10 per level Health, Armor 10 = x .909): E rank 5, level 10, 67% charge, 36 Power = 384 on 190 Health, 5 and then 4 at once. Without charge 302; rank 3 without charge 207, still a kill.
- Raw needed 209. Same Power, rank 5, one press, area: Voluc E 215, Marah E 216, Cerulean Q 218 (blade 294), Moya Q 209; Basko E 153 a hit (both hits kill), Petrus E ~100 a hit (third hit, 1 s), Salous no. Desecrator (tank) Q 290.
- So the kill is normal; the margin is not: 1.6 times what is needed without charge, 2 times with it, and from rank 3 (bruisers: rank 5). Real difference = RANGED LANE MINIONS (328 Health then): his E at that charge kills them (406), no other bruiser's single press does.

## Balance RULE (2026-12-30 ~04:27), replaces "equal at 30 charge"
- [M] "it sounds like E should be weaker, not stronger. I think all of his abilities should be slightly weaker at 0 charge, and slightly stronger than the rest of teh bruisers at 100 charge. I don't want it stronger against minions. I want it balanced to the other shapers, but also balanced to his kit. he's rewarded for taking damage. his charge amount directly impacts his abilities in strength or duration or other ways. his E should scale really well with charge so his E is his strong ability. he has to be right on them to use it, yes it's aoe, so it's usually weaker than single target hits like petrus Q."
- [C] BUILT: E 70/105/140/175/210 (+65%), up to +60% at 100 charge, cooldown 11/10/9/8/7 (was 90..300 +90%, +40%, 14..10). Q pool 75/115/155/195/235 (+60%), up to +20% (was 70..255 +70%, +40%), cooldown the same. No special rule for minions.
- Why the shorter E cooldown: per hit he was far above the other areas (Cerulean Q 220 +55%, Marah E 220 +50%, Voluc E 215 +60%, Moya Q 215 +40%), but in a whole fight he was already below the bruisers at 0 charge: two damage abilities on long cooldowns. A plain cut would have sunk him.
- branson_rule.js, Q + E against the average of Petrus, Basko, Salous, Cerulean: 65-69% at 0, 82-86% at 50, 100-104% at 100 charge; without Petrus (his whole spin landing is an outlier) 80-90 / 100-112 / 122-135%. Before: 73-78 / 106-118%, without Petrus 89-102 / 129-154%.
- Minions at 11 min (36 Power): rank 5 E at 0 charge 212 on 190 Health, still kills the well minions, as Cerulean, Marah, Voluc, Moya do; rank 3 without charge no more (149). Ranged lane minion (328): 314 at 67% charge = no kill; from about 77% charge yes.
- W and R already follow charge (slow 30 to 50%, silence 0.5 to 1 s, block +10%; R spends it). W's taunt length does NOT: by rank only, Rammus's numbers, his choice. Not changed.
- [M] ~04:32 "good work. His Q needs a longer cooldown." BUILT: 14/13/12/11/10 (was 10/9/8/7/6), the same as Kahgen's E, the hook whose reach Q has. With Haste: divided by 1 + half his Haste; at level 20 with full charge 8.7 s (was 5.2). Q + E against the bruisers now 58-62% at 0, 89-97% at 100 charge; without Petrus 76-78 / 117-121%.
- [M] ~04:32 DECIDED, Q's damage is spent by TIME held (1a): "it's a 'duration' thing. if Q is held for 50% of the full release duration, then 50% of the damage is reduced... or something like that. remember there should be a minimum in some capacity for the slam, and a maximum for the spin." As built: half the hold = 40% spent, whole hold = 80%, the slam never under 20%. Even steps, so the last half second still does something; a straight 50% at half with a stop at 80% would leave the last spin hit with nothing.
- [M] ~04:38 "keep in mind with Q that the cooldown doesn't start until he picks the shield back up. either recasting Q, or letting it time out and it returns. that should help too." It did NOT work so (it started at the throw, again when he walked too far). BUILT: one place, wipeShield: whenever the shield is his again, also by walking too far, R or death. 14 to 10 s kept; so at rank 5 at least about 11 s from throw to throw, up to about 20 if he leaves it planted. If Q feels too rare: 12/11/10/9/8.
- ~04:46 All 11 match tests of the new Q / E / basic pass (budget basic spin q numbers e types charge hook together r). The old hole SEEN in the real client (show/hole_back.png). FOUND there: about 1 throw in 13 the planted shield floats above its slot (the three corrections of the first .35 s all missed). BUILT: it is put into its place every half second as long as it stands (runShield). Rig: float.sh.

### [M] 2026-12-30 ~13:20: notes after playing ("everything else is feeling really good")
- Walk: "his hips don't move (rotate and tilt) ... hip movement is usually slight, and doesn't affect the upper body too much"; later: "he's mostly walking a little sideways or turned because he's holding his shield up. so a normal walk cycle won't match perfectly". Measured: hips turned 3 degrees in the run borrowed from Raina, 24 in her other one. New launcher move option `hips` [turn, tilt, shift] (newmoves.go), in step with the feet, on top of his turned stance; make.js HIPS = 11, 5.5, .2 -> 19 degrees of turn, 9 of tilt; the chest is exactly as before. Read: animost.com walk cycle tips, tom-jones "Anatomy of a walk cycle", SIGGRAPH HyperGraph walking, cgg.mff.cuni.cz walking. No page gives degrees; they disagree on which hip is higher in the passing pose: the standing side taken.
- W's particles on the arm: OUT ("i'd remove it anyway"). They meant "a shot is loaded"; Sentinel's trailed behind him. The far ones in R stay.
- Damage type: Q and E deal the type of the shield he is NOT holding; R both; basics always physical, as every shaper of the game (mages too; magic on a basic is only ever extra damage: Faris, Golem's Q).
- Q's icon is grey from the pull on (coolQ with the flight home added).
- The chain was gone once the shield left the screen: the game draws a rope only while the object it plays on is on the screen. Now it plays on him (`swap` in effects, launcher). Seen: gone at 31 m before, there at 31 and 34 m now.
- Q held: a thin line grows (art/line.py, "whatever thinness the one in Beryl's kit was": the ring round the pillars, 0.12 m, her blue) and the game's circle (5 m = the slam) goes with the cursor, no farther than the line (modifier_Branson_Screen.lua, as Sakari's W marker does it). Following seen with a stand-in cursor only; the parked test window has no real one.
- R's drain, DECIDED [M]: "let's do 4 sec max of spinning. it increases healing, shred happens faster too, and you don't get to spin for too long." BUILT: R.drain 25 (was 12.5), R.shred 10% a hit (was 5%; all 25% on after the third hit, ~1 s, instead of 2 s). The beat of a hit every half second stays, so each hit and heal is twice as big; all of 100 charge still heals 40/53/67%; measured (hosttest/shred.lua): 4.09 s, 9 hits, the first at once, so the spin does ~6% more damage in all than before (9 half-second hits for 8 paid). Then DECIDED [M]: "do you commit to more shred, or more damage with the burst. max spin time gets you max shred, with small burst. vs letting go immediatley and doing big burst, with basically no shred". BUILT: R.shred = 25% / 8 hits (3.1% each): 3% when let go at once, all 25% with the 8th hit at 3.5 s and ~12 charge left; at 4 s he is dry, no blast. This replaces the 10% a hit above.
- R's speed boost OUT [M]: "originally i aske dfor the speed boost, but i dont' ant it anymore. i'm nerfing it a little." BUILT: R.speed 0 (was 25%), gone from the text, hosttest/r checks it.
- R rework, ASKED (his idea, "he has everything so it needs some weaknesses"): burst only close to him after the pull (he said 10 m, my pick 8 = Petrus's spin); the release hooks like Q's recast, two from opposite sides, catch 2x as wide as Q's = 12 x 2 m (now it pulls everybody within 17 m); spin and shred stay 17 m. Power as a FIXED % [M: "it should be a static % value modifier, and the amount of dmg per charge is the big scaling moment"]: burst 2.2/3.3/4.4 per charge left +60% of Power (now 3/4.5/6 +1.5% per charge); spin hit 10/15/20 +5% stays; dry = hooks, no burst (his kit). OPEN: 1. hooks toward the cursor and straight behind (my pick) or where the shields are when let go; 2. go with these numbers? Ability numbers to him: as the game writes them, short.
- R rework DECIDED [M]: "he's spinning with his 2 shields out ... when he Rrelease, those two shields return in a straight line to him, just like his Q does, hooking enemy shapers that get caught in the catch area of the two returning shields. it has nothing to do with where you put your cursor." "15% slower is good." "build with these numbers." (He wrote "17m diameter"; it is 17 m to each side of him, 34 m across, as built since "17m for ult radius".)
- [C] BUILT: endSpin / runHooks use Q's own fly, inHook and take with R.hookWide 6 (12 x 2 m, shapers only, 90 m/s, walls as Q); one shared `hooked`, so nobody hangs on both. Hooked people land up to 4.4 m from him (a bit to the side). R.blastRadius 8 (make.js BURST). R.blast 1.1/1.65/2.2 per charge of EACH type, R.blastCoefficient .3 fixed; R.damage now per HIT 5/7.5/10 each, .025. R.slow .15. Dry = hooks, no blast.
- Tests: hosttest/release.lua (24 enemies on a 15 m circle: 7 caught, 17 got away, each as it stood; 50 charge and 100 Power = 280 raw = 140 + 140, took 220 against 20 Armor / 33 MR). A shield turns ~20 degrees between the key and the release (one look of the match, 0.05 s, at 400 degrees a second).
- R's size STAYS [M]: "the size has been good. no change needed. i just misunderstood how you referenced." Write sizes as "17 m to each side of him".

### 2026-12-30 ~20:00: his match watched: the TAUNT is broken; builds; is he too strong?
- [M] "I don't know if the taunt is actually working. I thought that while the taunt aura was up, they would continue to attack me as long as they had stepped inside my aura for a split second." = what was built too (until he lets go).
- SEEN in the recording (matchrec, 5 looks a second): 3 holds sure (9:17, 12:20, 17:56), 3 more likely (18:15, 19:13, 20:52). Every time the enemy swings once and then walks or dashes off (10-16 m/s) while W is still up. CAUSE [C, from code + recording]: modifier_Branson_Taunt lets the target go for the swing, and an enemy in reach never gets a stop order. Ranged ones (16.2 m reach) are in reach from the start, so they are never pulled in either.
- FIX WRITTEN, NOT TESTED, NOT LIVE: in reach = Immobilized (as a root) for the rest of the taunt, off when he must walk to Branson. Test in the match engine when his game is closed (taunt + an enemy told to walk away), then live.js / Restart Beryl.
- [M] on builds: not a fan of Creation; wants 3 "wildly distinct" styles each, fun items, not always the same ones; likes Demolition and Conductor on Beryl; Branson: an unkillable one (Bait), a bruiser who "will chase you down and never let a kill get away" (as Petrus, Desecrator, Basko); ran Inevitability + Rampancy + Vengeance, "felt good"; attack speed from the charge's Haste.
- PROPOSED [C], waits for his OK: **Unkillable** Defiance > Hope > Subjugation > Vibrance > Rebirth > Faith (Warden) · **No Escape** Inevitability > Vengeance > Fluidity > Subjugation > Conquest > Rampancy (Ravager) · **Avalanche** Adamance > Subjugation > Glory > Preservation > Hope > Oppression (Hoplite).
- Sim (paper kit model): hook and taunt used up, 27 chases of 6 s, share of the time in reach: no chase item 12%, + Inevitability 13, Pursuit 18, Duress 23, Conquest 32, Fluidity 49, whole No Escape build 71. Inevitability slows 45% on melee basics, only 15% on area hits.
- TOO STRONG? Real match (bots, him level 16 to their 10-13, 92% physical): 38% of the raw damage got through to him, others 49-74%; healed 12,090, more than twice anyone; 6 kills, 6 deaths. Same six tank items, 2 enemies, sim: lives 60+ s with 70% of the hits on the held shield (others 14-24), 16 s at 50%. Damage is NOT high (2199 in 10 s; others 2996-5331). Knobs tried: heal x0.75 -> 29 s, x0.5 -> 20 s; charge a third harder -> 26 s and 8 s at 50% (hurts the bad case too). PICK [C]: R.heals x0.75 (30/40/50%). Waits for his OK and a match against mixed damage.

### [M] 2026-12-30 ~20:35: W changed again
- [M] "Let's remove the bonus from swapping on my W (no silence or slow when hit)" · "there is no cooldown on tapping W to swap stances" · "if you taunt, the entire ability goes on cooldown for 8/7/6/5/4 seconds" · "remove the 'you can only be taunted every 6 seconds effect'" · "the taunt should extend in duration based on the amount of charge I have built up when taunting" · "when taunted, you stop walking and just autoattack until the taunt is over".
- BUILT, NOT TESTED IN A MATCH, NOT LIVE (his game was open): W.cooldown, W.tauntCharged; the loaded shot, its two modifiers, effects and texts are gone; restart.ps1 and fill.sh clear old scripts first.
- [C] my picks, waiting for his word: + up to 0.8 s at 100 charge (1.4-2.2 -> 2.2-3.0 s), by the charge at the start, none spent. More than ~0.9 s needs a launcher change (a held key counts as up after 3.5 s). The cooldown starts when the hold ENDS, comes also if nobody was caught, blocks the swap too, and Haste counts half (as Q and E).
- Tests: hosttest/stay.lua (new: two enemies told to walk away all the time; first without the root, then with; length by charge; cooldown), w, hold, smash rewritten. Run fill.sh, then stay w hold smash taunt q r passive with his game closed.
- [M] ~21:10, answers: taunt +0.8 s at full charge "probably - testable"; the cooldown also when nobody was caught "yes"; the ult's heal x0.75 "nah, the heal felt good right now" = R.heals STAYS 40/53/67%; the six builds: "show me the styles and builds one more" (no verdict yet).
- FOUND by the match test: nAbility.PayCooldownAndMana( false, true ) starts the cooldown at every press once W.cooldown is not 0, so neither tap nor hold worked. W no longer calls it; endBulwark sets the cooldown (as Q does its own).
- CORRECTION to "is he too strong": Armor and Magic Resist do NOT fill the ult faster. Charge = damage of the held type BEFORE resistances / (2.7% of max Health), x0.4 from minions and monsters, x3 while W is held.
- TESTED ~21:12 in the match engine, all 8 pass (stay w hold smash taunt q r passive). stay: two enemies told to walk away all the time, 2.2 s: without the root 25.5 and 29.9 m away, with it 3.0 and 7.0 m (they stood there) and 2 hits each; at 100 charge 3.0 s. NOT yet played by [M]. In tests keep Desecrator (E) away before a Q: his basic silences.

### [M] 2026-12-30 ~21:40: two of Branson's builds DECIDED ("yes it should" / "yes")
- **Unkillable** = his friend's build in the better order: Hope > Subjugation > Faith > Order > Inevitability > Betrayal. Replaces my Defiance > Hope > Subjugation > Vibrance > Rebirth > Faith (that one is still safer when he swaps shields badly).
- **New players:** Life + potion, then Hope > Inevitability > Subjugation > Rebirth > Vengeance > Ambition. His own list was core Hope, Inevitability, Ambition; offensive Impulse, Vengeance; defensive Subjugation, Rebirth.
- [M] why the friend's works (checked against item texts and scripts, right): Order's 20% off basics helps in Sanctum, Faith's magic shield in Sentinel, Betrayal's stolen Magic Resist becomes Armor in Sentinel.
- Sim with the new W, Warden, 2 enemies, average of 16 fights (40-70% of hits on the held shield, 30-90% physical), seconds alive at 1-6 items: Unkillable 10/13/21/30/41/43, new players 10/13/16/24/24/31. Damage in 10 s, full: 894 / 995. In reach when hook and taunt are used: 18% / 32%.
- WATCH: the friend's build gets the most ults (13 in one 90 s sim fight, my old one 5), and he said "I don't want him to seem unkillable". Judge "too strong?" with this build.
- More damage, if wanted: Glory for Faith = 42 s and 1554, but no magic cover in Sentinel.
- STILL OPEN: his word on No Escape and Avalanche, and on Beryl's Demolition, Conductor, Quake. The builds are in no coach list or site yet.
- Sim files: tools/branson/sim (kits.py = both shapers on the repo's sim; t12.py = buy order and swaps, t11.py = the averages; needs PYLIBS). In t11 the Order check leaves its setting on in the workers: what runs after it is wrong, use t12.

### [M] 2026-12-30 ~22:00: the shop's recommended row; how to write a build
- [M] "it's not about order of purchase, it's about intention behind the purpose (starting items, core, offensive (3), and defensive (2)). You should also be considering this." = EVERY build is written in these four groups, not as a chain. All 35 shipped builds (content.json itemBuilds): start 2 (a basic + potion), core 3, offensive 2, defensive 2. (He wrote 3 for offensive; his own list and the client have 2.)
- [M] "we can keep them" (No Escape, Avalanche; Beryl's Demolition, Conductor, Quake) "but i want you to use the new player build as the one in the client" and "I want her Conductor build as her one in the client".
- BUILT: launcher block newShaper.recommendedItems (setup/skins/newitems.go, source 8ef7b94); before, both showed Renzo's. Branson (make.js): Life + potion · core Hope, Inevitability, Ambition · offensive Impulse, Vengeance · defensive Subjugation, Rebirth. Beryl (mod.json): Life + potion · core Harmony, Furor, Influence · offensive Hostility, Pestilence · defensive Subjugation, Hope. Pestilence is [C]'s seventh item for Conductor (his six had only six).
- TESTED: records, server list, both load in the match engine. NOT SEEN in the shop.
- DPS (sim, average of 16 fights, 2 enemies who can't die, whole fight): full build Unkillable 116, new players 129 (58 / 65 on each); one such enemy deals 734 raw a second at level 18. tools/branson/sim/t13.py.
- The other five in the same groups ([C]'s grouping, waits for his look; start = Life + potion; * = a seventh item I added, the rest as he kept them):
  - Unkillable: core Hope, Subjugation, Inevitability · offensive Betrayal, Glory* · defensive Faith, Order
  - No Escape: core Inevitability, Vengeance, Fluidity · offensive Conquest, Decay* · defensive Subjugation, Rampancy
  - Avalanche: core Adamance, Subjugation, Preservation · offensive Glory, Oppression · defensive Hope, Order*
  - Beryl Demolition: core Decay, Glory, Adamance · offensive Judgement, Preservation · defensive Subjugation, Hope*
  - Beryl Quake: core Vengeance, Fate, Finesse · offensive Betrayal, Glory* · defensive Subjugation, Rampancy
- THE RACE [M asked: their DPS on him, each and together, against his]: tools/branson/sim/race.py, enemies who can die, average of 16 fights. All "lives" numbers before this used enemies boosted up to x1.7 (a stress test); at normal strength, full build, level 18: each enemy 431 raw a second, two 863; gets through to Unkillable 181 (91 each), to new players 245 (122 each); he deals 108 / 130 to both together. He beats TWO even enemies in 11 / 12 of 16, loses always at 40% of hits on the held shield; one enemy: 16 of 16. With 3 items against two: 4 / 0 of 16. With 1 item: 0. Winning 1 against 2 at full build = a sign he is too strong late. No dodging or kiting in it.

### [M] 2026-12-30 late: full-build Branson should "not really" beat two equal enemies; STAT BLOCK, tested, NOT CHANGED yet
- [M] "maybe his armor/mr stat block needs to be weakened dramatically, as well as his HP from rank 1-20 ... I don't think he can have his abilities tweaked much if at all to address this." Pestilence stays on Conductor. 3 / 2 / 2 confirmed. All seven builds: BUILDS.md.
- CORRECTION [C]: "he beats two = too strong" (THE RACE, above) was a bad yardstick. Same race, same items: Basko, Petrus, Salous, Desecrator and Beryl also beat two at full build (12 to 16 of 16; Branson 11 to 12). The sim enemy is an average shaper who stands still.
- What IS out of line: toughness. Seconds alive against two who never die, full build, his Unkillable items on everyone: Branson 77 (21 at 40% of hits on the held shield, 120+ at 70%), Beryl 60, Basko 34, Petrus 26, Desecrator 26, Salous 24. His damage is half theirs (104 a second against 210 to 420). With 1 item he is average (24 against 21 to 31).
- Blocks tried (blocks.py; wins against two / seconds alive, Unkillable then new players): now 11/77, 12/78 · A Health 515+60 Armor 19+1.5 MR 33+0: 6/42, 8/48 · B 560+52, 22+1.2: 5/38, 6/41 · C 600+45, 25+.8: 4/35, 4/36 · D 540+45, 20+.5: 4/40, 4/30 · E Health same, Armor 19+.5, MR 33+0: 6/49, 8/52 · F 600+40, 25+0: 4/42, 4/28.
- Cost, 1 item against one enemy: 8 of 16 now, E 4, all the others 0. [C]'s pick = E. Levels under 9 not in the sim. Files: stats_race.py, compare.py, tough.py, blocks.py.
- PLACE AMONG THE OTHERS [M asked: "what fits him in the best position for his contemporaries?"] (place.py, wins.py; same items for all, four item sets, 100 = the middle of Beryl, Basko, Petrus, Salous, Desecrator). [C]'s pick E above is WITHDRAWN: it looked at toughness alone.
  - Full build against two, seconds alive / damage done before dying: Branson now 268 / 109, Beryl 240 / 141, Desecrator 100 / 133, Basko 128 / 100, Petrus 96 / 77, Salous 90 / 77. So in total he is already in the middle: much tougher, half the damage.
  - Blocks: Armor 19+2.6 MR 33+.5 (Health same) 237 / 95 = [C]'s NEW PICK (as tough as Beryl, total in the middle; Armor 84 -> 68, MR 52 -> 42 at level 20) · E ("A" in chat) 166 / 66 · 515+60 19+1.5 33+0 ("B") 152 / 61 · 540+45 20+.5 33+0 ("C") 115 / 46: all three put him LAST.
  - Early he is already last: damage before dying with 1 item 63 (others 97 to 108), 3 items against two 67 (88 to 145). New pick 60 / 61.
  - The swing is the swapping, not the block: new pick at full build against two 25 / 57 / 128 / 173 at 40 / 50 / 60 / 70% of hits on the held shield. Beats two 10 to 12 of 16 (now 11 to 13); the five others 12 to 16.
  - Not counted: what his taunt is worth to allies. NOT CHANGED in the mod yet.
- STILL TOO LONG [M: "237 is still reaallly long i feel like"] (237 = % of the others' middle, = 63 s; trade.py, full build against two, average of four item sets, seconds alive / total damage %):
  - What keeps him alive: now 71 s; without the ult 19 s; without holding W 24 s (W is what fills the ult); without charge regen 63 s. So the ult's heal, fed by W, not the stat block.
  - Middle cut Armor 19+1.5, MR 33+0, Health same: 51 s / 77 (level with Petrus and Salous 77), beats two 8 to 10 of 16 = [C]'s PICK now, no ability touched. Level 20: Armor 47.5, MR 33. 1 item: 56 (others 97 to 108).
  - W's charge x2 instead of x3 [M's number], stats same: 53 s / 85; with the middle cut 37 s / 58 (last). x1.5: 39 s / 61. Next lever if the middle cut is not enough in a match.
  - More basic attack damage as a trade (4 or 5.5 a level): no use, +2 to 5 on the total.
  - By swapping (40/50/60/70%): now 19/47/99/118 s, middle cut 15/28/59/102, x2 15/25/55/117. NOT CHANGED in the mod yet.

### THE TARGET [M] 2026-12-30: where Branson should stand
- [M] "let's keep him alive (including ult) for longer than his contemporaries, but hit slightly less hard, so that the damage before death is about the same as his contemporaries ... I kind of want [him] to be a mix or middleground of desucrator and petrus with regards to damage dealt : damage taken Per fight." On Desecrator: "crazy character with so much CC and % dmg ... no mobility - so he has to be able to live a bit longer".
- Measured (target.py, shape.py, final.py; four item sets; damage dealt before he falls: 1 item against one / 3 against one / 3 against two / full against one / full against two): Desecrator 2482 / 5501 / 4957 / 14473 / 13426 · Petrus 2600 / 5502 / 3520 / 13862 / 7759 · HALFWAY 2541 / 5502 / 4239 / 14168 / 10593 · Branson now 1603 / 4658 / 2340 / 11777 / 10929 (71 s alive at full against two; Desecrator 26, Petrus 25).
- [C]'s PICK: middle cut (Armor 19+1.5, MR 33+0, Health same) + Q 110/185/260/335/410 (was 75/115/155/195/235) + E 100/170/240/310/380 (was 70/105/140/175/210), Power shares same, E cooldown 8/7.25/6.5/5.75/5 (was 11/10/9/8/7) = 2262 / 4471 / 2549 / 12216 / 9869, 52 s, 189 a second (Petrus 306, Desecrator 511). Wins of 64 at full against two 42 (now 48, the others 60 to 64). Ult, shields, W untouched.
- Dealt per 1 Health lost can NOT reach halfway: Desecrator 3.1, Petrus 1.9, Branson 0.8 now, 0.9 with the pick: what the ult heals back gets lost again and counts as taken. So the aim is damage dealt per life.
- Weak spots: 3 items against two still 60% of halfway. E does the work: Q stays rank 1 to level 13 in the sim. Q + E at level 9 = 27% of an even enemy's Health (now 16%); under level 9 not tested. E's cooldown shows only with 1 item: the sim holds W whenever it can. NOT CHANGED in the mod yet.

### THE 50 CHARGE RULE [M] 2026-12-30
- [M] "he has to deal slightly less damage than single target abilities since he does aoe dmg with his abilties. but 100 charge = more than average, 0 = less than average. 50 is about average damage."
- The average: 16 area abilities of shipped bruisers and tanks (list in charge50.py's commit: Cerulean Q, Desecrator Q E, Kahgen E, Kel Q W E, Flin Q W, Petrus W, Moya Q, Marah E, Voluc E, Raina Q E, Basko E) = 67 to 225 by rank, +56% of Power. Six single-target ones (Cerulean E, Flin E, Renzo Q E, Marah Q, Salous E) = 65 to 222: the same.
- Now he breaks the rule: at 50 charge Q 83 to 259 (+66%), E 91 to 273 (+85%); at 0 already about average. The pick of THE TARGET above (Q to 410, E to 380) is WITHDRAWN: 1.7x the average.
- In the sim he has 37 to 55 charge on average when Q or E lands.
- [C]'s PICK: Q 55/90/120/155/185 (+45% Power), +45% at 100 charge (at 50: 67/110/147/190/227, at 100: 80/131/174/225/268), cooldown same 14 to 10 (it pulls) · E 50/85/115/145/175 (+45%), +60% at 100 (at 50: 65/111/150/189/228, at 100: 80/136/184/232/280), cooldown 7/6.25/5.5/4.75/4 (was 11 to 7) · small cut Armor 19+2.6, MR 33+.5, Health same.
- Result (charge50b.py, W pressed at once and 2 s later averaged; alive, damage a second, dealt; full against two): pick 54 s 157 8440 · now 61 s 161 9729 · same numbers without the small cut 62 s 159 9843 · with the middle cut 43 s 155 6728 (under Petrus 7759). % of halfway, pick, 1 item / 3 / 3 against two / full / full against two: 67 / 83 / 53 / 79 / 80; now 63 / 84 / 54 / 85 / 92. Beats two at full build 82 of 128 (now 93). NOT CHANGED in the mod yet.

### ▶ RULES FOR EVERY NUMBER [M, all said 2026-12-30]: check a pick against ALL of these before showing it
1. Q and E: 50 charge = an average area ability (67 to 225 by rank, +56% of Power), 0 = less, 100 = more. Test: hosttest/rule.lua.
2. He lives longer than the other bruisers and tanks, not absurdly long ("237 is still reaallly long" = 63 s against two in the sim).
3. Damage done before he dies: about the others', between Petrus and Desecrator.
4. The ult's heal stays as it feels ("the heal felt good").
5. Reward charge and swapping well. Compare with the others BEFORE calling anything too strong or too weak.
6. Power stays what Q and E scale with, on purpose: "if we scaled off of hp. players would buy hp items. if we scaled off of resistances, players would be resistances to empower their abilities more. power is the right scaler here since we're TRYING to get them to buy power alongside his resistances themeing." A build without Power falls short of the average: judge numbers with the Power his builds really have (7 items: new-player 85, Unkillable 60, No Escape 125, Avalanche 95).
7. Health comes by itself: "resistances are generally weaker without HP to back them up, so players will prio hp as well". Haste "is a lesser focus, which is why i included it in the passive".
8. Healing (passive regen, big ult heal) is his pay for taking hits, "but it's a tradeoff": R burst when he needs no heal, R hold to heal OR because the team hits them through their lowered defenses. Both must stay worth pressing.
9. "he's all about duality of choice, damage type, resistance type, mobility vs cc, etc."
- [M] "now that we have the math right. it'll come down to balancing by feel. Also, balancing by what item builds feels right." = from here his matches lead, the sim only explains.

### BUILT 2026-12-30 night [M: "yes ... push him to the client and to git. I'll test him tonight"]
- The pick of THE 50 CHARGE RULE is in: Q 55/90/120/155/185 (+45%), +45% at 100 charge · E 50/85/115/145/175 (+45%), +60%, cooldown 7/6.25/5.5/4.75/4 · Armor +2.6 and Magic Resist +0.5 a level (make.js stats). Before: Q 75 to 235 (+60%), +20% · E 70 to 210 (+65%), 11 to 7 s · +3.4, +1.
- Match engine (rule.lua, rank 5, no Power): Q and E both 227 at 50 charge; 184 / 174 at 0; 267 / 280 at 100.
- WAITS FOR: his "feel balance" notes from tonight's matches. Look first at: E every 4 s (too often?), damage with little Power, R burst against R hold.

## His match on the PC, 2027-01-01 ~16:00 (bots, live log read; nothing changed in the mod yet)
- [M] "I have pretty decent stats, yet can't kill or even stick to Nissa ... I couldnt' close out several kills, but it feels like he should have been able to. I think I need to buff him in some capacity. What bruiser stat block updates could I give him that would make him more of a threat?"
- Log (botdefend lines; her Health, teammates' damage included): Nissa got away at 14% (15:52), 7% (34:54, he died), 2% (38:36, he died 10 s later). His build: Hope, Ambition, Inevitability, Subjugation, then Pride and Growth; about 90 Power; a level 20 basic is about 200 before Armor.
- [C] finding: Power and the basics' 100% ratio match Petrus, Basko, Salous. The gap is STICKING: 390 speed against her 370 + her W (+60%, slows 35% weaker), no slow in his kit, E only dashes to a planted shield, no basics during W, Q spin, R.
- Ideas shown: basics 2.4 -> 4 a level; speed 400; E slows; letting go of W powers the next basic. [C] suggested he try Impulse.
- [M] then: "E slow is interesting, but how did you get to 30%? what about my autos deal more damage based on how much charge I have?" = interested, NOT a go.
- [C] answer: 30% for 1.5 s was a guess; checked after: it about cancels her sprint averaged over its 3 s (estimate), others' slows are mostly 25 to 50% at max rank for 2 to 3 s on longer cooldowns. Refined: 20/22.5/25/27.5/30% by rank, 1.5 s. Charge basics INSTEAD of 2.4 -> 4 a level: up to +30% at 100 charge, nothing taken away at 0 (level 20: 200 / 230 / 259 at 0 / 50 / 100). Risk: charge never fades, so he may sit on 100 and not ult. NOT SIMULATED, waits for his pick.
- Log warning to look into: Q_Slam.Tick, LineOfSight.cpp:533 "pObject->mOwnerID != kObjIDNone" (at least 3 times; effect in play unknown).

### BUILT 2027-01-01 ~17:20 (PC): basics and E's slow grow with charge. Needs Restart Beryl (a new script and new texts)
- [M] "implement the dmg per charge upgrade. and the slow on E is interesting, but let's tie it to his charge as well. we can either tie the intensity (% slow) or the duration. and this would be applied per rank." and "I'm wondering if we need to just take a look at his abilities and passive and try to make it clear what and how much he gains per charge ... It's possible that the per charge value also increases with rank."
- Basics: B.fullCharge 0.3 = +30% of the whole hit (base, level, Power) at 100 charge, nothing less at 0. Counts on everything he hits, towers and minions too.
- E slow: [C] chose intensity, not duration (E is back in 4 s or less, a longer slow would hardly ever end; strength is what beats a sprint). 10/12.5/15/17.5/20% at 0 charge, twice that at 100 (rank 5: 20/30/40% at 0/50/100), always 1.5 s. New script modifier_Branson_Slow, built like Raina's E slow. Texts of E and the passive say it.
- Match engine: new tests chargehit and slowwalk pass (basics x1.15 and about x1.3, also with 100 Power; rank 5 at 100 charge walks at 0.60; over after 1.5 s; two E's don't add up); basic e smash charge rule types hook together pass. NOT simulated against the others, NOT seen in the real client.
- The picture of all his scaling: notes/new-shaper/branson-scaling.html (change it when a number changes).
- FOUND: charge already gives more per point with rank in Q, E, R (and now E's slow), with level in basics and Haste. Only W is flat: +10 points of block and +0.8 s of taunt at every rank, so charge matters most to W at rank 1. ASKED HIM: make W grow by rank too (+6/7/8/9/10 points, +0.4/0.5/0.6/0.7/0.8 s; rank 5 stays as it is)? [C]'s pick: leave W until he has played this.
- WATCH: sitting on 100 charge and never pressing R. First knob: B.fullCharge.

### PROPOSED 2027-01-01 (waits for his OK, not in the mod): shorter texts in the shipped kits' layout
- [M] "look at the other shaper's ability descritions layouts, rank-ups, etc. and show me what you plan to display for all of bransons abilities and passive to explain his kit without going into more detail than the other kits."
- Shipped pattern (35 shapers, Locale.package): about 50 words an ability (passive 33), long ones 60 to 95. Starts with the shaper's name and a verb; yellow label with a colon, no bold (First Cast: / Recast: / Passive:), blank line between parts; yellow rank number, green (+Power), damage type; the game's own rank-up labels (0x0f7cd85d Damage, 0x0f7e4e34 Secondary Damage, 0x0f7e9201 Healing, 0x0f7e4f78 Movement Speed Reduction, 0x0f7e8b41 Percent Damage Reduction). No edge cases.
- P: All of Branson's bonus Armor and Magic Resistance go to the shield he holds: Armor with Sentinel, Magic Resistance with Sanctum. Taking damage of that shield's type builds Charge, up to 100. || Charge grants up to 10 Haste, up to 30% basic attack damage, and Health Regen based on his missing Health. Branson loses half his Charge when he dies.
- Q: Hold: Branson spins his spare shield around him, damaging nearby enemies and increasing his throw range. || Release: Branson slams the shield down at target location. The spin and slam deal a total of 55 (+Power) damage, increased by up to 45% with Charge. || Recast: Branson pulls the shield back, hooking enemy Shapers in its path. || Deals magical damage with Sentinel, physical with Sanctum.
- W: Tap: Branson swaps shields. Sentinel blocks physical damage, Sanctum blocks magical damage. || Hold: Branson taunts nearby enemies for up to 1.4 seconds, taking 50% less damage of his shield's type and building triple Charge from it. He is slowed and cannot attack or use other abilities. Charge adds up to 0.8 seconds and 10% damage reduction.
- E: Branson smashes the ground, dealing 50 (+Power) damage to nearby enemies and slowing them by 10% for 1.5 seconds. Charge increases the damage by up to 60% and the slow to up to 20%. If his shield is planted, Branson pulls himself to it first. || Deals magical damage with Sentinel, physical with Sanctum.
- R: Requires 100 Charge. || Hold: Branson spins both shields for up to 4 seconds, spending Charge to heal up to 40% of his maximum Health. Enemies hit take 10 (+Power) damage every half second and lose up to 25% Armor and Magic Resistance. He is slowed but cannot be stunned. || Release: Branson pulls his shields in, hooking enemy Shapers, then deals up to 220 (+Power) damage to nearby enemies based on his remaining Charge. || Deals half physical, half magical damage.
