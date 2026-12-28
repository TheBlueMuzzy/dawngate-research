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
- HOLDING A KEY (settled on paper 2026-12-28 ~05:15, not tried yet): no shipped shaper has a hold ability and scripts never see a key come up. But the game takes keys as window messages (WM_KEYDOWN / WM_KEYUP, window procedure 0x765B90; re/scripts/launch_monitor.ps1 posts them already), and Start-Client.exe runs on the player's PC beside the game. PLAN: the launcher watches the W and R keys while the game's window is in front; when one that was held comes up, it posts one more press of that key. The match script reads: first press = begin, second press = let go; released within Q-tap time (about 0.2 s) = a tap. Without the launcher part: press again = release, so nothing breaks.
  - To check: does the game send repeated requests while a key is held (Windows key repeat)? Only for Branson's player; key rebinds.
- Script functions found for the rest (names from Dawngate.exe + shipped scripts): nGameObject.TauntObject (no shipped shaper uses it, UNPROVEN) · nCharge.ChargeToPosition / WaitForChargeComplete (dash; ability_Druid_Q_Hookshot, ability_Golem_E_RecallDash) · nLocomotion.SlideToPoint / JumpToPoint / KnockUp · nAbility.SetReactivationState + nAbilityFns.OnReactivate (recast; Golem E, ShadowAssassin R, Survivor W) · AbsorbDamage, ModifyDamageIncoming, ModifyDamageFinal, OnTookDamage (block) · nAttributeType.ImmuneToStunned / ImmuneToKnockback / AutoAttackDisabled / Silence · chain picture: druid_Q_vine_beam_effect (CreateEffect with a second object as its end).
- Shipped scripts, readable (make again with lua_dump.js + lua_read.js if gone): the session scratchpad C:/Users/joebr/AppData/Local/Temp/claude/s/579200399300/scratchpad/txt.
- A real client without his hands: OpenDawngate's re/scripts/play.ps1 -Check logs in, clicks to PRACTICE and keeps the window off the desktop (posts window messages only).
