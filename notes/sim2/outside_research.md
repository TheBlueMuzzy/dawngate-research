# Outside research for Sim 2 (web sources)

Written 2026-12-22 by a research helper. Every claim has a URL. Where sources disagree, both are given.

Access notes (so the next session doesn't retry dead ends):
- The Dawngate Fandom wiki (dawngate.fandom.com, the old gamepedia) returns HTTP 402 to automated fetch; only search-result snippets of it were usable here.
- The Wayback Machine (web.archive.org) can't be fetched by this tool; a curl attempt was blocked by auto mode. Wayback copies of dawngate.com news/patch notes are the biggest untapped source; open them by hand in a browser.
- guidescroll.com's 2014 jungle guide was down (HTTP 522); only its search snippet was used.

---

## 1. Dawngate: how it was meant to be played

### Roles and the vim economy
- Four roles, picked separately from the shaper: Gladiator, Tactician, Hunter, Predator. https://en.wikipedia.org/wiki/Dawngate
- The role decides *how you earn*, not what you can do: Gladiator = bonus from last-hitting lane minions; Tactician = bonus for harassing shapers and nearby minion deaths; Predator = bonus for shaper kills and killing spirit-well workers; Hunter = bonus vim and damage on jungle creeps, plus healing after kills. https://lanepushinggames.com/article/dawngate-part-2
- "A Gladiator should almost always be on-lane, while a Hunter should almost always be off-lane." https://lanepushinggames.com/article/dawngate-part-2
- "Most teams will only have one hunter." https://dewwell.wordpress.com/2014/03/21/welcome-to-dawngate-part-1/
- Common team shape was 2-1-2 (two per lane + one jungler); tri-lane and double-jungle "quite frequently". https://dorfersgamesreview.wordpress.com/2014/03/05/moba-review-dawngate-eas-newest-moba-game/
- A beta reviewer: not having a Predator "has been fatal", but you can get away without Hunters. https://etgeekera.com/2014/06/05/dawngate-beta-impressions/ (via search snippet)

### Hunter role numbers (they changed over time)
- Closed beta patch 1 (June 2013) added "a 25% chance to gain 20 bonus vim when killing a jungle creature", on top of existing bonuses, to fix the role's late-game value. https://dawngate.wordpress.com/2013/06/07/closed-beta-patch-1-notes/
- The Fandom wiki's (later) Hunter values, per search snippet: +10% damage to jungle creatures, heal 2.5% of the creature's max health on kill, 25% chance for 30 bonus vim. https://dawngate.fandom.com/wiki/Dawngate (search snippet; page not fetchable)
- Another snippet gives heal = 5% of max health. https://giantbomb.com/wiki/Games/Dawngate (search snippet)
- One player blog says "double vim" from jungle creeps (likely loose). https://doctorbilal.wordpress.com/2014/09/21/dawngate-what-i-do-when-i-want-to-forget/ (search snippet)
- **Takeaway: trust the game files over any of these; they are from different patches.**

### Map, jungle, camps, buffs
- Two lanes, three "bindings" (towers) per side per lane, neutral jungle around them. https://en.wikipedia.org/wiki/Dawngate
- Gank paths are "much shorter/harder to see so there are way more skirmishes than most mobas." https://forums.mmorpg.com/discussion/419919/preview-dawngate-itll-make-a-believer-out-of-you
- Each side has 3 buffs (Armor, Haste, Power), several small camps and one "money pig" camp that gives "a huge amount of vim". https://dorfersgamesreview.wordpress.com/2014/03/05/moba-review-dawngate-eas-newest-moba-game/
- Wiki camp names (snippet): Sahuagin Warriors, Blue Shroomlings, Ugger Tribesmen, Money Pigs; buff bosses Scarscale the Great, Shroomling Queen, Ugger Chieftain. https://dawngate.gamepedia.com/Jungle (snippet)
- Most camps first spawn at 1:30; minor camps respawn 3:00 after clear, major (buff) camps 5:00. https://dawngate.gamepedia.com/Jungle (snippet)
- Buff duration conflicts: wiki says 2:30; a reviewer says 210 s (3:30). https://dawngate.gamepedia.com/Jungle (snippet) · https://lanepushinggames.com/article/dawngate-part-1
- Patch 1 (2013): all jungle minions "begin growing stronger at 6 minutes"; mushroom-section XP cut 18%; buff camps given "significantly more experience" to make counter-jungling worth it. https://dawngate.wordpress.com/2013/06/07/closed-beta-patch-1-notes/
- 2014 jungle guide: the green buff is time-dependent — "between 12:30 and 20 mins he grants an OK power buff and a small HP regen, plus more vim and xp." Example route: green → enemy orange (if free) → gank → blue → gank → own orange → money pigs. https://guidescroll.com/2014/05/dawngate-jungling-general-guide/ (snippet)

### Parasite (centre boss)
- Spawns at 5:00, evolves at 15:00 and 25:00. https://dawngate.fandom.com/wiki/Parasite (snippet) · https://lanepushinggames.com/article/dawngate-part-1
- 5-min form: flat gold (vim) + XP to the team; 15-min form adds a regen + damage (Power) buff; 25-min form spawns waves of Striders down the lanes. https://lanepushinggames.com/article/dawngate-part-1
- In the open centre, not a pit, so easier to steal. https://lanepushinggames.com/article/dawngate-part-1
- Patch 1 (2013) cut its basic-attack damage "greatly", reduced damage at all evolutions, made health scale more smoothly. https://dawngate.wordpress.com/2013/06/07/closed-beta-patch-1-notes/

### Spirit wells
- Four wells, one per map corner, workers passively gather vim. https://en.wikipedia.org/wiki/Dawngate · https://lanepushinggames.com/article/dawngate-part-1
- Each team starts with two; all locked until 15:00. Capturing kills the workers and locks the well 4 min; new owner's workers appear after 90 s. https://lanepushinggames.com/article/dawngate-part-1
- Killing workers = small vim, medium XP. https://dawngate.fandom.com/wiki/Spirit_Wells?oldid=5590 (snippet)

### Stats, items, loadouts, spells
- Two shared stats replace AD/AP and CDR/AS: **Power** and **Haste**, each with per-shaper ratios. Reviewer's shorthand: "10 Power = +10% damage", "20 Haste = 20% cooldown reduction, +8 movement speed"; e.g. Ronan gets 1.0% attack damage per Power, Amarynth 0.2%. https://lanepushinggames.com/article/dawngate-part-1
- Haste also raises attack speed. https://forums.mmorpg.com/discussion/419919/preview-dawngate-itll-make-a-believer-out-of-you
- Design intent quoted by players: "Every item is useful on every character through the game's unified stat system"; "Items are built in pieces so there aren't many huge power-spikes." https://forums.mmorpg.com/discussion/419919/preview-dawngate-itll-make-a-believer-out-of-you
- Item tree: 6 basic → advanced (2–5 each) → legendary (2–4 each), 60+ legendaries; all items passive, many on cooldown. https://lanepushinggames.com/article/dawngate-part-2
- Six starters, one stat each: health, power, haste, lifedrain, magic resist, armor. https://dorfersgamesreview.wordpress.com/2014/03/05/moba-review-dawngate-eas-newest-moba-game/
- Loadout = 4x4 grid of Spiritstones (jigsaw shapes) socketed with Sparks (offence / defence / utility / prismatic). Bigger shapes give unique passives; sparks give flat early or % late bonuses. https://lanepushinggames.com/article/dawngate-part-2 · https://www.kickstarter.com/projects/studiowayfinder/dawngate-the-revival-project (snippet)
- A stone only works once fully filled with sparks. https://dorfersgamesreview.wordpress.com/2014/03/05/moba-review-dawngate-eas-newest-moba-game/
- Sparks are a "flat early vs % late" decision — a timing trade-off by design. https://lanepushinggames.com/index.php/article/equipments-the-story-of-items-talents-spells-and-trinkets
- Spells: 3 slots unlocked at levels 1, 10, 20; can be swapped for a vim cost at base. https://lanepushinggames.com/article/dawngate-part-2 · https://www.latinpost.com/articles/10516/20140413/dawngate-beta-shapers-loadout-roles-assigned-collect-vim-harvesting.htm
- Overall intent: "break the meta" — decouple shapers from fixed roles via roles, spells, items and loadouts. https://lanepushinggames.com/article/dawngate-part-2
- Surrender possible at a 15,000-vim lead (scale check for total vim). https://dawngate.wordpress.com/2013/06/14/closed-beta-patch-2-notes/

### The six junglers (only thin web info; game files are the real source)
- Petrus: "excels in the jungle; sustained AoE and excellent single-target nuke"; skill order makes him "a bursty ganker or powerful counterjungler"; can take Predator if confident ganking. https://dawngate.fandom.com/wiki/Petrus (snippet) · https://dawngate.fandom.com/wiki/Shapers (snippet)
- Viridian: melee physical single-target burst assassin, fits Gladiator and Hunter. https://dawngate.fandom.com/wiki/Shapers (snippet)
- Freia: melee bruiser using Rage; can recast core abilities for extra effects; passive resets non-ultimate cooldowns on kill/assist. https://dawngate.fandom.com/wiki/File:FreiaSS.jpg (snippet) · https://www.tvtropes.org/pmwiki/pmwiki.php/Characters/Dawngate (snippet)
- Basko, Desecrator, Salous: no usable web guides found.

---

## 2. Other MOBAs

### Gold efficiency (League of Legends)
- Gold value of an item = sum of (stat amount × gold per stat point); efficiency = value / price. https://wiki.leagueoflegends.com/en-us/Gold_efficiency
- Gold per stat point comes from the cheapest *basic* item giving only that stat, e.g. Long Sword 350 / 10 AD = 35 per AD; Ruby Crystal 400 / 150 HP ≈ 2.67 per HP. https://wiki.leagueoflegends.com/en-us/Gold_efficiency
- Stats with no pure basic item are solved from items that mix them with known stats (subtract the known part). https://wiki.leagueoflegends.com/en-us/Gold_efficiency
- Passives are only priced when they grant a priced stat; the rest shows up as a "gold deficit" the passive is meant to pay back. https://wiki.leagueoflegends.com/en-us/Gold_efficiency
- The wiki warns: gold values "are not measures of the effectiveness of those stats", and efficiency has "no direct gameplay implications" — it is a pricing yardstick. https://wiki.leagueoflegends.com/en-us/Gold_efficiency
- Same yardstick is used to price non-item rewards (dragon buffs, runes). https://wiki.leagueoflegends.com/en-us/Gold_efficiency

### Effective health and stat interaction
- Physical EHP = HP × (1 + Armor/100); each armor point adds 1% of max HP, no diminishing returns in EHP. https://wiki.leagueoflegends.com/en-us/Health
- Consequence (derived from the above + reference prices): best EHP per gold when HP ≈ (100 + Armor) × (gold per armor ÷ gold per HP) — health and armor multiply, so mixing beats stacking one. https://wiki.leagueoflegends.com/en-us/Health · https://wiki.leagueoflegends.com/en-us/Gold_efficiency
- Ability haste: CDR = H/(100+H); casts per minute rise linearly, "does not have diminishing returns in regards to casting speed"; old % CDR had *increasing* returns and needed a cap. https://wiki.leagueoflegends.com/en-us/Ability_haste

### Jungle theory
- First clear always reaches level 2 after one camp; route to hit level breakpoints efficiently; tiny camps may be skipped for low bounty. https://wiki.leagueoflegends.com/en-us/Jungling
- Leash = allies chip the first camp so it dies faster; matters less after changes but still situational. https://wiki.leagueoflegends.com/en-us/Jungling
- Full clear (~3:15–3:30, level 4) suits fast-clearing, item-scaling junglers with weak early ganks; 3-camp (level 3) gives early pressure but delays camps and reveals the path. https://www.dodge.gg/en-US/lol/news/jungle-guide-2026 · https://boostroom.com/blog/ungle-pathing-explained-clear-routes-timings-and-first-ganks
- Standard decision point: after the first buff, choose quick gank / full clear / continue 3-camp. https://boostroom.com/blog/ungle-pathing-explained-clear-routes-timings-and-first-ganks
- Riot (2023) deliberately moved skill away from "clear optimization" toward counter-jungling and pathing decisions. https://www.leagueoflegends.com/en-us/news/dev/preseason-2023-state-of-the-jungle/
- Smite: clear the camps teammates depend on first. https://dignitas.gg/articles/blogs/Smite/9851/getting-better-at-jungle-rotations-and-timings
- Dota: jungle camps are poorer gold-per-time than lane waves; passive "AFK farming" is punished; stacking rewards AoE heroes. https://bo3.gg/articles/effective-jungling-in-dota-2-maximizing-your-farm · https://www.redbull.com/us-en/dota-101-a-guide-to-creep-stacking
- HotS: a camp's worth "comes down to its timing"; soaking a lane is often better than a camp; best used to force a choice during an objective. https://dignitas.gg/articles/heroes-of-the-storm-how-to-fully-utilize-mercenary-camps · https://heroesofthestorm.fandom.com/wiki/Mercenary_camp

### Power spikes and tempo
- Spikes: levels 2, 3, 6, 9 and every completed item; auto-attack champs spike on items, ability champs on levels. https://dignitas.gg/articles/how-it-works-what-is-a-power-spike
- Knowing the enemy's spikes matters as much as your own; fight when you spike first. https://dignitas.gg/articles/how-it-works-what-is-a-power-spike
- Spike types: level, item, stacking, kit, game phase. https://mobalytics.gg/blog/5-types-league-of-legends-power-spikes-examples/

### How build sims work
- SimulationCraft: runs a fight thousands of times (default 10,000 iterations) and reports an error estimate. https://github.com/simulationcraft/simc/wiki/StartersGuide
- Rotation = an "action priority list": go down a ranked list, cast the first usable thing, restart. https://maxroll.gg/wow/resources/simulationcraft-and-raidbots-guide
- Scale factors: nudge each stat by a small delta and measure the DPS change → value per stat point for *this* character; recompute when gear changes. https://github.com/simulationcraft/simc/wiki/StartersGuide
- AskMrRobot: Monte Carlo is accurate but too slow to score 150,000+ combinations; they prune the search space, then score likely winners with a near-deterministic pass. https://www.askmrrobot.com/articles/a-new-kind-of-simulator

### What makes a guide good beyond the math
- Core items = win condition; situational items = answers to the enemy; build should fit lane phase (don't buy late items early). https://mobalytics.gg/blog/league-of-legends-items-guide-situational/
- Guides must name their patch and the playstyle they assume. https://www.mobafire.com/article/why-finding-the-right-mobafire-guide-can-feel-harder-than-the-game-itself
- Design view: more slots raise variety but "trivialise decision-making"; meaningful choices need real trade-offs. https://lanepushinggames.com/index.php/article/equipments-the-story-of-items-talents-spells-and-trinkets
- "Any strategy game will develop a meta; the question is whether it's a good meta." https://lanepushinggames.com/article/dawngate-part-2

---

## 3. What strong sims consider that naive ones miss
- Results are a spread, not one number ("plus-or-minus 17k" DPS in one sim). https://www.engadget.com/2013-03-11-blood-pact-on-the-usefulness-of-simulationcraft.html
- Perfect-play settings ("reacts immediately and makes no mistakes") give a ceiling, not a guide; run a lower-skill profile for a floor. https://www.engadget.com/2013-03-11-blood-pact-on-the-usefulness-of-simulationcraft.html
- Optimizers exploit model gaps — e.g. stacking a stat to "a level of haste insanity that the developers neither intended nor expect". https://www.engadget.com/2013-03-11-blood-pact-on-the-usefulness-of-simulationcraft.html
- "Garbage in, garbage out" — a poor ability model makes every result wrong. https://www.engadget.com/2013-03-11-blood-pact-on-the-usefulness-of-simulationcraft.html
- Ask "which is most sufficient?", not "which is most correct?". https://www.engadget.com/2013-03-11-blood-pact-on-the-usefulness-of-simulationcraft.html
- Stat values are character- and gear-dependent; recompute, don't hardcode. https://github.com/simulationcraft/simc/wiki/StartersGuide
- Gold price ≠ effect; synergies, penetration, named passives are invisible to gold efficiency. https://wiki.leagueoflegends.com/en-us/Gold_efficiency
- Timing beats raw value: the same camp/objective is worth more or less depending on when it's taken and what it costs elsewhere. https://dignitas.gg/articles/heroes-of-the-storm-how-to-fully-utilize-mercenary-camps
- Opponent spikes and windows matter as much as yours. https://dignitas.gg/articles/how-it-works-what-is-a-power-spike
- A Monte Carlo study can only answer questions posed precisely; an option whose result distribution sits far from the rest becomes dominant or unusable. https://www.mobafire.com/article/how-gamers-have-been-calculating-rtp-without-realizing-it (search snippet) · https://engines.egr.uh.edu/episode/3374 (search snippet)

---

## Lessons for our sim (ranked)
1. **Score builds by gold-on-time, not gold-efficiency.** Dawngate items are "built in pieces" and vim arrives over time, so a build's value is its power curve vs the clock (area under it, and when it crosses key thresholds), not its finished-item ratio. https://forums.mmorpg.com/discussion/419919/preview-dawngate-itll-make-a-believer-out-of-you
2. **Use vim:stat ratios as a price yardstick, then measure real worth per shaper.** Do SimC-style scale factors: add a small delta of each stat (Power, Haste, HP, armor…) to *this* shaper at *this* time and measure clear-time / EHP change. Power and Haste ratios differ per shaper, so one global value is wrong. https://wiki.leagueoflegends.com/en-us/Gold_efficiency · https://github.com/simulationcraft/simc/wiki/StartersGuide · https://lanepushinggames.com/article/dawngate-part-1
3. **Model a clear as a decision tree with branch points, not one fixed route.** At each camp: next camp / gank / counter-jungle / recall. Score each by tempo (time to next spike, lanes threatened), not just vim/min. https://boostroom.com/blog/ungle-pathing-explained-clear-routes-timings-and-first-ganks
4. **Report spreads and floors, not just averages.** Run Monte Carlo over leash yes/no, crit/proc rolls, Hunter bonus-vim rolls, small execution delays; show best / median / bad-case. Prefer robust builds for guides. https://www.engadget.com/2013-03-11-blood-pact-on-the-usefulness-of-simulationcraft.html
5. **Prune, then simulate.** Enumerate permutations cheaply with a closed-form estimate, keep the top slice, and only Monte-Carlo the survivors. https://www.askmrrobot.com/articles/a-new-kind-of-simulator
6. **Model time-dependent world state.** Jungle creeps scale after 6:00 (2013), buff contents change by time window (green buff 12:30–20:00), Parasite at 5/15/25, wells locked until 15:00 — values must be looked up per minute, not as constants. https://dawngate.wordpress.com/2013/06/07/closed-beta-patch-1-notes/ · https://guidescroll.com/2014/05/dawngate-jungling-general-guide/ · https://lanepushinggames.com/article/dawngate-part-1
7. **Price health and sustain properly.** EHP is HP × armour multiplier (they multiply), and a jungler's limiting factor is HP left after the clear; include Hunter heal-on-kill and lifedrain. A build that clears 5 s faster but ends at 30% HP may lose the gank. https://wiki.leagueoflegends.com/en-us/Health · https://lanepushinggames.com/article/dawngate-part-2
8. **Guard against exploits.** Flag any winner that stacks one stat to extremes or relies on a modelling shortcut; sanity-check against how the role was played. https://www.engadget.com/2013-03-11-blood-pact-on-the-usefulness-of-simulationcraft.html
9. **Treat loadout sparks as a timing choice.** Flat (early) vs % (late) sparks only compare correctly on a timeline; the crossover minute is a guide output. https://lanepushinggames.com/index.php/article/equipments-the-story-of-items-talents-spells-and-trinkets
10. **Guides need a playstyle label and situational branches.** Output per build: win condition, spike timings, "if enemy X, swap Y", and the assumed style (ganker vs farmer vs counter-jungler — Petrus is explicitly both). https://mobalytics.gg/blog/league-of-legends-items-guide-situational/ · https://dawngate.fandom.com/wiki/Petrus (snippet)
11. **Haste: check the curve in the files.** If Dawngate Haste works like LoL ability haste (CDR = H/(100+H)) it's linear in casts; if it's flat % CDR it has increasing returns and must be capped. The reviewer's "20 Haste = 20% CDR" suggests flat %. https://wiki.leagueoflegends.com/en-us/Ability_haste · https://lanepushinggames.com/article/dawngate-part-1

## Facts that may contradict a sim built only from game files
- Hunter numbers changed across patches (20 vim → 30 vim bonus; heal 5% vs 2.5%) — confirm which build the files are. https://dawngate.wordpress.com/2013/06/07/closed-beta-patch-1-notes/
- Buff duration: 150 s (wiki) vs 210 s (reviewer). https://lanepushinggames.com/article/dawngate-part-1
- Some camp rewards change by game time (green buff window), so a single per-camp value in the files may hide a timer. https://guidescroll.com/2014/05/dawngate-jungling-general-guide/
- Parasite's 25-min reward is Striders (lane pressure), not stats — hard to value in vim. https://lanepushinggames.com/article/dawngate-part-1
- Spirit wells locked until 15:00 — no early well income/fights. https://lanepushinggames.com/article/dawngate-part-1
- Spells unlock at 1/10/20 and can be swapped at base for vim — a level-10 spell swap is part of a build. https://lanepushinggames.com/article/dawngate-part-2
- Fan servers (opendawngate) may run a different patch than any 2014 source; nothing about them was found online.
