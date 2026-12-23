# Sim 2.0 step (e1b): enemy pools, behaviour presets, varied team comps (2026-12-22)

Branch `dev/sim2-c`. Commits: b69b795 (pools) · 8370c8e (11 kits) · 001124f (presets + real lane partner) · be2e935 (sampler, table v2, e2 hook, tests).
Review fixes: e01168e (seen gank called off) · f2e8e4d (partner speed) · 7f5b092 (kit escape) · 271236c (small bugs) · b48bcf5 (kit numbers) · cf65537 + 73810d7 (tests). Review: `.scratch/dawngate-e1b-review/REPORT.md`.

## In one look
- Enemies now come from two pools: **bots** (his 2026 bot matches) and **human2014** (2014 human games). Knob `enemy_pool` = "both" by default.
- Every shaper who can stand in a lane has a kit: 5 from step e1 + 11 new.
- Enemies behave by a preset: **human** (default), **passive** or **aggressive**. Knob `enemy_preset`.
- A gank now meets a real lane: the target **and its lane partner, with its own kit**.
- The jungler picks the better of the two laners to hit.
- A lane that **sees him coming** (ward) backs off: he **calls the gank off** (worth 0, as the old sim).
- Gank table v2 scores **every** possible team (90 bot teams, 486 human teams): no sampling noise.
- Run it: `python tools/enemy_pools.py --table` (about 45 s on 32 cores; cached in results/_cache).

## Corrections to the brief
- Dawngate has **2 lanes, no mid** (data/map_and_objectives.json "lanes": 2). A team is 2 top + jungler + 2 bottom.
- So "who is mid" doesn't apply: a gank meets one lane = target + one partner.
- **Freia is the ENEMY bots' jungler**, never a laner: team 2's hunter in all 4 logged drafts (PC_Survivor_Hunter). Team 1's hunter slot is him.
- Step e1's Freia rows were ganks on a shaper who is never in a lane in his games. Freia is out of the lane pools.

## 1. The pools (data/enemy_pools.json)
### bots
- Rule (every logged draft): each lane = **one carry + one tactician**; jungler = Freia.
- Carries: Vex, Mikella, Nissa.
- Tacticians: Amarynth, Desecrator, Raina, Cerulean, Zeri, Renzo.
- Evidence: B:\Dawngate\logs\hosts\1-4\dgsim.log BOTDRAFT / BOTLANESPLIT lines (32 laner draws), BOTPROFILE catalog, BotPlan defaults.
- Times drawn: Vex 6, Mikella 6, Nissa 4, Desecrator 4, Amarynth 4, Raina 3, Cerulean 3, Zeri 1, Renzo 1.
  - 16 of the 32 draws are his own team's bots, not enemies. They still show the bots' draft pool.
- No log line lists a fixed "bot shaper pool"; the pool = every shaper seen in the drafts.
- 90 possible teams.
### human2014
- Rule (r/dawngate Feb 2014): one lane carry + tank or ranged support, the other mage + the other one; plus a jungler.
- Carry: Nissa, Mikella, Varion · Mage: Amarynth, Faris, Fenmore · Tank: Desecrator, Raina, Renzo · Ranged support: Dibs, Viyana, Mina · Jungle: Voluc, Salous, Kahgen.
- Evidence: Dawnscout 2014 scoreboard picks + Race to the Gate recap + MOBA-Champion tier lists (per shaper in the file).
- 486 possible teams.
### Damage mix
- A team's physical share = the mean of its 5 shapers' (per-shaper shares in the file).
- Types: physical-heavy ≥ 65%, mixed ≥ 50%, magic-heavy below (data/damage_mix.json bands, weights .35 / .40 / .25).
- **A bot team is never magic-heavy** (lowest 64%): 86 physical-heavy, 4 mixed.
- Human teams: 216 physical-heavy, 216 mixed, 54 magic-heavy.
- Pick counts are kept as evidence only: every team counts the same.
- The enemy jungler only counts toward the damage mix; ganks use the two lanes.

## 2. The kits (tools/enemy_kits_more.py)
- Numbers from data/shapers_A-K.json / shapers_L-Z.json and the game scripts (.scratch/dg_scripts/data.json); the source sits next to each number.
- Where the two disagree the **script wins**, and the comment says so (Nissa W passive = attack speed, not Haste; one Power ratio).
- Script distances in metres × 34 = game units.
- Ability order: QEWQQ / QEW unless noted (Varion QWEQQ, Faris WEQWW). None of these is traced to a source (UNSURE).

| Kit | What it does in a gank | Not modelled |
|---|---|---|
| Nissa | Q targeted, E slow zone + damage, W sprint (escape), R boomerang out and back | W slow resistance; Focus; pet vision (counted as lane vision in presets) |
| Mikella | Q 2 hits + slows, E dash + coins, R 2 s channel, W empowered basics | Q drop on others; R blocked by others |
| Varion | Q skillshot, W blink (escape), R damage over time, E bonus basics | E flare (vision only); splash |
| Raina | Q + short knock-back, E slow, R stun 1.5 s, basic heal | W active (needs facing); Discipline |
| Renzo | Q, E stun, W shield self or ally, R mud slow + knock-up | Inspiration stacks; R knock-back edge |
| Cerulean | Q sweet spot + slow, E flip stun then root, R leap + heal | E throw distance; W fading extra |
| Faris | W cone damage, E dash after a 0.25 s wind-up (escape), R 3 shots, on-hit % damage | melee mode; E arrival hit; R split |
| Fenmore | Q, W sprint + cleanse, E wolf 2 hits + heal, R wolves within 604 | Q soul shield |
| Dibs | Q delayed bubble (Bad Dreams: the ally's next hit, basic or ability), E slow, W ally shield, R fly after 0.5 s (escape) | E push-back; W ally speed; R ally Power |
| Viyana | Q skillshot (Health cost; its heal bolts need a hit on him), W orbs every 0.5 s (repeat orb 60%), E drain + a shield each tick, R suppress 2 s + heal (Pulse: up to +25% when low) | orb healing cut; orb heals on allies; bonus-Health parts |
| Mina | Q + empowered next basic, E, W hop into an ally (untargetable; ally within 600 of her), R area | E damage cut; R +10% damage taken; W recast fear |

## 3. Behaviour presets (data/enemy_behaviour.json)
- Every value has a one-line why in the file. Enemy behaviour is **never** taken from bot matches (bots are dumb).
- "e1" (or no preset) = step e1's rule exactly.

| Value | human | passive | aggressive |
|---|---|---|---|
| Ward chance (lane sees him coming) | 50% | 70% | 20% |
| Nissa's pet sees him (extra) | 50% | 50% | 50% |
| Head start when seen (not used: a seen gank is called off) | 1.5 s | 2.0 s | 1.0 s |
| Fights back | only when it pays (or cornered) | only when cornered | always |
| Pays = it kills him first with margin | ×1.25 | ×1.5 | ×0.8 |
| Escape (dash) | holds it for his gap-closer | early (inside 700) | late (only when low) |
| Dash when Health below | 35% | 50% | 25% |
| Skillshot accuracy | 70% | 60% | 75% |
| Damage spells while running | no | no | yes |
| Partner helps / peels / leaves | 55 / 30 / 15% | 30 / 30 / 40% | 80 / 15 / 5% |
| Partner starts | 450 away | 550 | 400 |

- **Seen = called off.** He turns back before the fight: value knob gank_seen_value (0), no damage either way. The result says `called_off` and `walk_s` (the walk in, for step e2).
  - With Nissa in the lane the seen chance is higher (her pet): human 58% of bot ganks, 54% of human-team ganks.
- Help = partner walks in, casts CC + damage + basics on him. Peel = shield/heal its ally when low, CC + basics. Leave = nothing.
- The partner walks at **its own speed** from beside the target. It stops while it casts or swings; he can outrun it.
- After the chase the partner **chases him out with its whole kit** (same cast rules, ranges, cooldowns) at its own speed. Hits already on their way still land.
- The table weights each ward / partner branch by its chance (not drawn); only skillshots are random.
- A held dash answers his gap-closer in the same moment (no reaction delay after the first 0.5 s). A tuning choice: "a decent player".

## 4. Comps: coverage and noise
- Sampler: `sample_comps(pool, n, seed)`; deterministic; fills damage-mix quotas, then the least-covered shapers and lane pairs.
- At n = 40 (default): every lane shaper ≥ 3 times (bots ≥ 12, human ≥ 9), **every lane pair at least once** (bots 18/18, human 36/36, both 48/48).
- Mix at n = 40: human 14 / 16 / 10 (= .35 / .40 / .25); bots 36 / 4 / 0 (only 4 mixed bot teams exist).
- Coverage report: `python tools/enemy_pools.py --coverage`.
- Noise between two samples (seed 1 vs 2) at n = 40: gank value ≤ 0.017, kill rate ≤ 1.7 points (worst of 12 jungler × level × pool cases; `--noise`).
- Sample vs all teams at n = 40: ≤ 0.008.
- **Sample size**: 40 (gank_value default). The table uses **all teams** instead: a team's value is the mean of its lanes, so scoring every team costs nothing extra.
- Skillshot seeds: 4 per branch. Against 8 seeds (4 junglers × L3/L6 × 2 pools, all teams):
  - human: value within 0.012, kill rate within 0.6 points;
  - aggressive: value within 0.029 (Freia L6 vs human teams), kill rate within 2.9 points;
  - 1 seed was off by up to 0.08.
- The skillshot seeds are the same for every jungler on a lane pair (same draws). Fine for ranking junglers; the 4-seed spread is one draw shared by all.

## 5. Gank table v2 (headline)
- Cell = kill rate / his death rate / his Health left / gank value (net), over every team, he hits the better laner.
- All rates count **every** gank, called-off ones too (no kill, no death, full Health, value 0).
- **Under the presets most ganks are worth something** (value above 0):
  - Basko and Freia: all 18 of their cells;
  - Desecrator 16, Viridian 14, Salous 14 of 18;
  - Petrus 10 of 18 (−0.11 to +0.04).
- Under the e1 rule (no wards, every gank goes in) most values are still negative: 8 of 36 cells positive.
- **Freia is the best ganker at level 6** under every preset, both pools (+0.11 to +0.27; Basko ties her at +0.27, aggressive human teams). Basko is 2nd, Viridian 3rd.
- Before 6: Basko is best vs bot teams (human, aggressive, e1); Freia vs human teams (every preset) and vs bots under passive.
- **Kills are rare before level 6**, except Freia vs human teams (6-24% under the presets). Vs bots she gets 1-4%; everyone else 0%.
- **He almost never dies**: 0-3% under the presets (worst: Freia L6 vs aggressive bots, 3%).
- Petrus is the worst ganker at L6 everywhere.

| bots pool, L6 | human | passive | aggressive | e1 rule |
|---|---|---|---|---|
| basko | 0% / 0% / 82% / +0.09 | 0 / 0 / 94 / +0.09 | 7 / 1 / 59 / +0.11 | 0 / 0 / 35 / −0.11 |
| freia | 15 / 2 / 73 / +0.11 | 12 / 0 / 90 / +0.14 | 31 / 3 / 51 / +0.20 | 33 / 6 / 19 / −0.04 |
| viridian | 0 / 0 / 86 / +0.07 | 0 / 0 / 94 / +0.08 | 0 / 0 / 55 / +0.09 | 0 / 0 / 36 / −0.12 |

| human2014 pool, L6 | human | passive | aggressive | e1 rule |
|---|---|---|---|---|
| basko | 0 / 0 / 81 / +0.11 | 1 / 0 / 94 / +0.10 | 21 / 0 / 56 / +0.27 | 0 / 0 / 31 / −0.05 |
| freia | 15 / 0 / 76 / +0.14 | 10 / 0 / 90 / +0.12 | 28 / 0 / 50 / +0.27 | 28 / 0 / 31 / +0.02 |
| viridian | 0 / 0 / 85 / +0.09 | 0 / 0 / 94 / +0.09 | 11 / 0 / 54 / +0.17 | 0 / 0 / 40 / −0.07 |

- Full table (6 junglers × L3/4/6 × 2 pools × 4 presets, with rankings and best/worst targets): run the command.

### Where the preset changes the answer
- **Who ganks best**: Freia at L6 under every preset and the e1 rule. Before 6 vs bots it is Basko, except passive (Freia).
- **Aggressive enemies punish Desecrator**: at L6 his only negative preset cells, −0.05 (bots) / −0.07 (human teams), 5th of 6. They fight into him.
- **Aggressive enemies reward Basko and Freia** vs human teams (+0.27 each at L6): they stand and trade, his damage lands and kills come (21% / 28%).
- **Passive enemies make ganks cheap** (Health left 90-96%; 70-75% of ganks are called off) but kills rarer.
- **Which preset is harshest on his Health** depends on how it is counted:
  - over every gank (called-off ones at full Health): the e1 rule, in all 36 jungler × level × pool cells;
  - over the ganks he goes into: aggressive in 26 of 36, e1 in 10. E.g. Health left at L6: Viridian vs human teams aggressive 37% / e1 40%; Basko vs bots aggressive 39% / e1 35%.
- **Best target** (the target he chose with the highest mean value, L6, 24 jungler × preset rows per pool):
  - bots: Zeri in 23 of 24 (Vex 1);
  - human teams: Dibs 8, Mina 7, Viyana 7, Fenmore 2.
- **Worst target**: bots Amarynth 9, Renzo 5, Mikella 4, Cerulean 4; human teams Renzo 8, Faris 4, Amarynth 3, Dibs 3.

## 6. What changed vs step e1's table, and why
- **Target choice**: e1 ganked one named enemy; v2 hits the better of the lane's two. Bad targets (Renzo, Amarynth, Mikella) are mostly skipped.
- **Half the ganks are seen and called off** (human: 54-58%). They score 0: no kill, no death. That alone waters every rate down.
- **A real partner instead of the roster average**:
  - In the chase it hits about as hard as the old average partner (review: 26-41% of his Health at L3/L6 vs the old partner's 28-46%).
  - Its CC holds him while the target walks away, so the chase is shorter and the target deals less.
  - Example: Desecrator (jungler) L3 vs Vex, e1 rule:
    - roster-average partner: he dies (loses 86% in the chase, more on the way out); Vex deals 423;
    - Desecrator as the partner: Vex gets away, he loses 27% in the chase (23% in all: some comes back walking out), Vex deals 80, the partner 188.
  - It walks at its own speed: a melee partner often ends the chase out of reach.
  - It chases him out with its whole kit, at its own speed. Most of its spells are on cooldown by then and a melee partner rarely catches him, so the walk out costs less than the old average partner's (which hit at any range, with a steady magic stream).
- **Deaths, e1 rule, every ordered lane pair, no target choice, L6**: Basko 6% (bots) / 0% (human teams), Desecrator 0 / 0, Freia 11 / 6, Petrus 0 / 0, Salous 6 / 8, Viridian 3 / 0. All in the chase.
- **Freia is gone as a target**; 11 new targets came in.

### What moved in the review fixes, and why (table, mean change per preset)
| Fix | human | passive | aggressive | e1 rule | Why |
|---|---|---|---|---|---|
| 1 seen gank called off | net +0.12, Health +13 pts | +0.09, +10 | +0.07, +12 | 0 | before, he walked into a warded lane and the partner hit him for 17-35% |
| 3 partner at its own speed | ±0.00 | ±0.00 | ±0.00 (deaths +0.06 pts) | −0.01 | it falls behind a little; small |
| 2 escape with its kit | +0.03, Health +3 | +0.01 | +0.05, deaths −0.17 pts | +0.06, Health +5 | its own speed: a melee partner rarely catches him walking out (the old one chased at the roster's speed, with a magic stream) |
| 4 small bugs | ±0.00 | ±0.00 | ±0.00 | ±0.00 | Mina hop, Bad Dreams, Viyana peel / drain, Mina empower |
| 5 kit numbers | kills −0.9 pts | −0.5 | −0.8 | −1.8 | mostly Viyana: her E now shields her each tick; Basko and Viridian no longer kill her within 8 s (their human-team kills at L6: 8% → 0%, e1 17% → 0%) |

- Headline before → after: best L6 ganker Viridian → **Freia**; "most values slightly negative" → **positive under every preset for Basko and Freia**; deaths 0-3% → 0-3% (unchanged); best human-team target Viyana → Dibs / Mina / Viyana.
- Positive cells: human 4 → 32 of 36, passive 7 → 36, aggressive 10 → 22, e1 5 → 8.
- Step e1's own results (no preset, no partner, and every old path) are byte-identical: the review's dump, 781,163 bytes, old = new.

### What the gank value does and doesn't count
- `gank_value` is a narrow score: damage dealt to the target, +0.5 for a kill, minus his Health lost, minus a cost if he dies.
- No credit yet for: the target's dash or summoner spell burnt, the target pushed out of lane (lost farm and XP), our own laners joining in, or his Health coming back on the walk out. Step e2 adds those.
- So a slightly negative value means "the trade of Health for damage was even or a little worse", not "ganks don't pay".

### Viyana's E shield on herself: SETTLED from the code (2026-12-22, main chat)
- Script `modifier_BloodMage_E_DoT` tick (.scratch/dg_scripts/dis/modifier_BloodMage_E_DoT.txt ~lines 284-310): `GetObjectsInRadius(enemy's position, shieldingRadius 16.16 m, sort none, AllyPlayers, Viyana's team, kObjIDNone, self = the ENEMY carrying the DoT, ...)`, sorted by `compareHealth`, first one only.
- The fan server's query layout (ods repo gms/engine/game.h:866-876, dgsim_bots_api.lua:107) names that argument `self` = the asking object, used for the Self bit and "allied". Here `self` is the enemy, so Viyana counts as an allied player and can be picked.
- So: each tick shields the lowest-Health allied shaper within 16.16 m of the drained enemy, Viyana included. If she is farther than 16.16 m from the enemy (her E reaches 16.92 m), she can't shield herself.
- The sim's reading (b48bcf5) stands; check the 16.16 m condition is in the code in step e2's review.

## UNSURE
- Ward chance, accuracy, partner mode chances: reasoned guesses, no data (whys in the file). The ward chance is now the biggest single lever: it sets how many ganks are called off.
- A seen gank is always called off (the lead's rule). A jungler who goes in anyway (Viridian's R reaches a backing-off laner) is not modelled.
- Raina Q knock-back 0.25 s (the modifier isn't in the dump).
- Raina W and Cerulean W numbers read as Armor/MR.
- Return timings: Nissa R 1.0 s, Mikella Q 0.8 s, Fenmore E 1.0 s.
- Fenmore passive level-1 base (26.4) and his E heal share.
- Fenmore R timing: 5 rounds 1 s apart (shaper file). The script's shotGenRate 0.5 / totalRounds 5 might mean 2.5 s; its code isn't in the dump.
- Viyana:
  - orbs held at the gank start (2 of 5);
  - her E shield on **herself** (the text doesn't exclude her). This one choice removes Basko's and Viridian's L6 kills on her vs human teams (8% → 0%);
  - as the partner, her E shield goes on the gank target.
- Untraced ability orders: QEWQQ / QEW for Nissa, Mikella, Raina, Renzo, Cerulean, Fenmore, Dibs, Viyana, Mina; Varion QWEQQ; Faris WEQWW.
- Slot picks in the human2014 pool:
  - Renzo over Kel as the third tank; Mina as the third ranged support (0 recorded picks each);
  - **Varion over Vex** as the third carry: Vex has more recorded picks (1 + 1 named vs 0 + 1); Varion wins only on tier lists;
  - **Fenmore over Zalgus / Kindra** as the third mage: Zalgus has the same count (1 + 2) and a top tier; Kindra 2 picks, top tier.
- Damage over time still ticking when the chase ends: lands in the escape with a kit partner; lost with no partner (as e1).
- The partner's place is one line (it walks straight at him); in the escape he runs straight away from it. No terrain.
- His area abilities only hit the target, never the partner (so nothing of his slows or roots it).

## For step (e2)
- Map-level behaviour is OUT here: lane rotations, enemy jungler counter-ganks, tower dives, warding over time. Stub: the presets' ward chance is the only map-level number.
- A called-off gank still costs him the walk in (`walk_s`) and back: e2 counts that time.

### The hook
```
enemy_pools.gank_value(setup, level, comp=None, lane=None, preset=None,
                       start_health=None, pool=None, n=None, seed=1,
                       seeds=4, cache=None)
```
- `lane=(a, b)`: that lane · `comp=`: one team · neither: the mean over `pool`'s teams (n = 40 sample, or n="all").
- `preset` None = knob enemy_preset ("human"); `pool` None = knob enemy_pool ("both").
- Returns: net (gank value), kill, died, hp_end, pct (damage share), escaped, called_off (share seen and called off), sd (spread over teams), n, p_seen, ev, walk_s, by_comp detail.
- `ev`: under a preset ev = net (the ward is in net already; vision is charged once) and p_seen = called_off. Under "e1": ev = (1 − p_seen) × net + p_seen × gank_seen_value, p_seen from the walk in (as sim.best_gank).
- One gank with detail: `enemy_kits.gank_result(setup, enemy, level, preset=, partner=, seed=, seen=, partner_mode=)` (keys called_off, walk_s, partner_gap_end).

## Proof old results are unchanged
- The e1b review's dump (old-path clears, second loop to 15:00, best_gank / run_gank, both duels, every e1 kit gank and duel; 781,163 bytes, 804 rows), re-run after the review fixes: byte-identical with the pre-e1b code.
- Golden tests: tools/tests/test_enemy_pools.py `test_e1_kit_ganks_unchanged_without_preset_or_partner`.
- Tests: 279 pass (261 after e1b, +18 net for the review fixes). Every fix's test fails on the pre-fix code (e027a79), checked in a separate worktree.
