# Sim 2.0 step (e1b): enemy pools, behaviour presets, varied team comps (2026-12-22)

Branch `dev/sim2-c`. Commits: b69b795 (pools) · 8370c8e (11 kits) · 001124f (presets + real lane partner) · be2e935 (sampler, table v2, e2 hook, tests).

## In one look
- Enemies now come from two pools: **bots** (his 2026 bot matches) and **human2014** (2014 human games). Knob `enemy_pool` = "both" by default.
- Every shaper who can stand in a lane has a kit: 5 from step e1 + 11 new.
- Enemies behave by a preset: **human** (default), **passive** or **aggressive**. Knob `enemy_preset`.
- A gank now meets a real lane: the target **and its lane partner, with its own kit**.
- The jungler picks the better of the two laners to hit.
- Gank table v2 scores **every** possible team (90 bot teams, 486 human teams): no sampling noise.
- Run it: `python tools/enemy_pools.py --table` (about 70 s on 32 cores; cached in results/_cache).

## Corrections to the brief
- Dawngate has **2 lanes, no mid** (data/map_and_objectives.json "lanes": 2). A team is 2 top + jungler + 2 bottom.
- So "who is mid" doesn't apply: a gank meets one lane = target + one partner.
- **Enemy Freia is the bots' jungler**, never a laner: all 4 logged drafts, all 3 of his matches (Survivor_Hunter, accounts.db role 3).
- Step e1's Freia rows were ganks on a shaper who is never in a lane in his games. Freia is out of the lane pools.

## 1. The pools (data/enemy_pools.json)
### bots
- Rule (every logged draft): each lane = **one carry + one tactician**; jungler = Freia.
- Carries: Vex, Mikella, Nissa.
- Tacticians: Amarynth, Desecrator, Raina, Cerulean, Zeri, Renzo.
- Evidence: B:\Dawngate\logs\hosts\1-4\dgsim.log BOTDRAFT / BOTLANESPLIT lines (32 laner draws), BOTPROFILE catalog, BotPlan defaults.
- Times drawn: Vex 6, Mikella 6, Nissa 4, Desecrator 4, Amarynth 4, Raina 3, Cerulean 3, Zeri 1, Renzo 1.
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
- Ability order: QEWQQ / QEW unless noted (Varion QWEQQ, Faris WEQWW).

| Kit | What it does in a gank | Not modelled |
|---|---|---|
| Nissa | Q targeted, E slow zone + damage, W sprint (escape), R boomerang out and back | W slow resistance; Focus; pet vision (counted as lane vision in presets) |
| Mikella | Q 2 hits + slows, E dash + coins, R 1 s channel, W empowered basics | Q drop on others; R blocked by others |
| Varion | Q skillshot, W blink (escape), R damage over time, E bonus basics | E flare (vision only); splash |
| Raina | Q + short knock-back, E slow, R stun 1.5 s, basic heal | W active (needs facing); Discipline |
| Renzo | Q, E stun, W shield self or ally, R mud slow + knock-up | Inspiration stacks; R knock-back edge |
| Cerulean | Q sweet spot + slow, E flip stun then root, R leap + heal | E throw distance; W fading extra |
| Faris | W cone damage, E dash (escape), R 3 shots, on-hit % damage | melee mode; E arrival hit; R split |
| Fenmore | Q, W sprint + cleanse, E wolf 2 hits + heal, R aura | Q soul shield |
| Dibs | Q delayed bubble (bad dreams), E slow, W ally shield, R fly (escape) | E push-back; W ally speed; R ally Power |
| Viyana | Q skillshot (Health cost), E damage over time, R suppress 2 s + heal, W orbs | orb healing cut; E shield on lowest ally |
| Mina | Q + empowered hit, E, W hop into an ally (untargetable), R area | E damage cut; R +10% damage taken; W recast fear |

## 3. Behaviour presets (data/enemy_behaviour.json)
- Every value has a one-line why in the file. Enemy behaviour is **never** taken from bot matches (bots are dumb).
- "e1" (or no preset) = step e1's rule exactly.

| Value | human | passive | aggressive |
|---|---|---|---|
| Ward chance (lane sees him coming) | 50% | 70% | 20% |
| Nissa's pet sees him (extra) | 50% | 50% | 50% |
| Head start when seen | 1.5 s | 2.0 s | 1.0 s |
| Fights back | only when it pays (or cornered) | only when cornered | always |
| Pays = it kills him first with margin | ×1.25 | ×1.5 | ×0.8 |
| Escape (dash) | holds it for his gap-closer | early (inside 700) | late (only when low) |
| Dash when Health below | 35% | 50% | 25% |
| Skillshot accuracy | 70% | 60% | 75% |
| Damage spells while running | no | no | yes |
| Partner helps / peels / leaves | 55 / 30 / 15% | 30 / 30 / 40% | 80 / 15 / 5% |
| Partner starts | 450 away | 550 | 400 |

- Seen = starts farther back by head start × its speed, and reacts at once.
- Help = partner walks in, casts CC + damage + basics on him. Peel = shield/heal its ally when low, CC + basics. Leave = nothing.
- After the chase, the named partner chases him out with basics only.
- The table weights each ward / partner branch by its chance (not drawn); only skillshots are random.

## 4. Comps: coverage and noise
- Sampler: `sample_comps(pool, n, seed)`; deterministic; fills damage-mix quotas, then the least-covered shapers and lane pairs.
- At n = 40 (default): every lane shaper ≥ 3 times (bots ≥ 12, human ≥ 9), **every lane pair at least once** (bots 18/18, human 36/36, both 48/48).
- Mix at n = 40: human 14 / 16 / 10 (= .35 / .40 / .25); bots 36 / 4 / 0 (only 4 mixed bot teams exist).
- Coverage report: `python tools/enemy_pools.py --coverage`.
- Noise between two samples (seed 1 vs 2) at n = 40: gank value ≤ 0.024, kill rate ≤ 3.9 points (worst of 12 jungler × level × pool cases; `--noise`).
- Sample vs all teams at n = 40: ≤ 0.007.
- **Sample size**: 40 (gank_value default). The table uses **all teams** instead: a team's value is the mean of its lanes, so scoring every team costs nothing extra.
- Skillshot seeds: 4 per branch (vs an 8-seed reference: within 0.015 value and ~2 points of kill rate; 1 seed was off by up to 0.06).

## 5. Gank table v2 (headline)
- Cell = kill rate / his death rate / his Health left / gank value (net), over every team, he hits the better laner.
- **Kills are rare before level 6**, except Freia vs human teams (10-25% under the presets).
- **He almost never dies** any more: 0-3% under the presets.
- **Level 6 is where junglers split**: Viridian is the best ganker at 6 under every preset (net +0.06 to +0.25).
- Most gank values are slightly negative: the damage done is worth less than the Health he spends (gank_hp_weight).
- Petrus is below 0 everywhere; Desecrator and Salous nearly everywhere.

| bots pool, L6 | human | passive | aggressive | e1 rule |
|---|---|---|---|---|
| basko | 0% / 0% / 66% / −0.10 | 0 / 0 / 83 / −0.04 | 7 / 1 / 40 / −0.05 | 0 / 0 / 32 / −0.22 |
| freia | 15 / 1 / 52 / −0.09 | 13 / 0 / 77 / +0.01 | 21 / 3 / 34 / −0.09 | 22 / 6 / 20 / −0.22 |
| viridian | 0 / 0 / 57 / +0.06 | 0 / 0 / 76 / +0.22 | 0 / 0 / 30 / +0.07 | 0 / 0 / 26 / −0.14 |

| human2014 pool, L6 | human | passive | aggressive | e1 rule |
|---|---|---|---|---|
| basko | 8 / 0 / 69 / −0.02 | 5 / 0 / 85 / +0.01 | 25 / 0 / 44 / +0.14 | 17 / 0 / 36 / −0.06 |
| freia | 15 / 0 / 60 / −0.03 | 12 / 0 / 78 / +0.01 | 23 / 0 / 37 / +0.11 | 31 / 0 / 31 / +0.05 |
| viridian | 8 / 0 / 66 / +0.15 | 5 / 0 / 80 / +0.25 | 19 / 0 / 33 / +0.19 | 17 / 0 / 40 / +0.04 |

- Full table (6 junglers × L3/4/6 × 2 pools × 4 presets, with rankings and best/worst targets): run the command.

### Where the preset changes the answer
- **Who ganks best at L6, human teams**: the e1 rule says Freia; every preset says Viridian.
- **Aggressive enemies punish Desecrator**: at L6 he drops from 4th to 5th (bots), value −0.22 / −0.21 — they fight into him.
- **Aggressive enemies reward Basko and Freia** vs human teams (+0.14 / +0.11): they stand and trade, so his damage lands and kills come (25%).
- **Passive enemies make every gank cheaper** (Health left 76-86%) but kills rarer.
- **Best target barely moves**: Zeri (bots) and Viyana / Fenmore (human) are best under every preset; Mikella is the worst in most (she fights back hard).
- **Warded lanes**: a seen gank almost never lands damage. The ward chance is the biggest single lever (UNSURE: no data).

## 6. What changed vs step e1's table, and why
- **Target choice**: e1 ganked one named enemy; v2 hits the better of the lane's two. Bad targets (Mikella, Raina, Amarynth) are mostly skipped.
- **A real partner instead of the roster average**: e1's average partner dealt steady damage at any range for the whole chase. A kit partner has to walk in, and its CC (Desecrator knock-up, Raina stun) holds him while the target walks away. The fight ends sooner.
  - Example: Desecrator L3 vs Vex — e1 average partner: he dies (loses 86% in the chase); Desecrator as partner: target gets away, he loses 30%, and Vex deals 70 instead of 423.
  - Even with no target choice and the e1 rule, deaths over every lane pair at L6 are 0-3% for Basko and Desecrator (Freia vs bots 14%).
- **Freia is gone as a target**; 11 new targets came in.
- **Presets**: the e1 rule is the harshest on his Health (it always fights back inside 200 and dashes at 250).

## UNSURE
- Ward chance, head start, accuracy, partner mode chances: reasoned guesses, no data (whys in the file).
- Raina Q knock-back 0.25 s (the modifier isn't in the dump).
- Raina W and Cerulean W numbers read as Armor/MR.
- Return timings: Nissa R 1.0 s, Mikella Q 0.8 s, Fenmore E 1.0 s.
- Fenmore passive level-1 base (26.4) and his E heal share.
- Viyana: orbs held at gank start (2 of 5); E shield on herself left out.
- Renzo picked over Kel as the third tank; Mina as the third ranged support (0 recorded picks each).
- Damage over time still ticking when the chase ends is lost (as e1).
- The named partner in the escape uses the roster's partner speed and only its basics.
- The partner's distance is one number (walks straight in); no terrain.

## For step (e2)
- Map-level behaviour is OUT here: lane rotations, enemy jungler counter-ganks, tower dives, warding over time. Stub: the presets' ward chance is the only map-level number.

### The hook
```
enemy_pools.gank_value(setup, level, comp=None, lane=None, preset=None,
                       start_health=None, pool=None, n=None, seed=1,
                       seeds=4, cache=None)
```
- `lane=(a, b)`: that lane · `comp=`: one team · neither: the mean over `pool`'s teams (n = 40 sample, or n="all").
- `preset` None = knob enemy_preset ("human"); `pool` None = knob enemy_pool ("both").
- Returns: net (gank value), kill, died, hp_end, pct (damage share), escaped, sd (spread over teams), n, p_seen, ev (spotted-on-the-walk-in branch as sim.best_gank), by_comp detail.
- One gank with detail: `enemy_kits.gank_result(setup, enemy, level, preset=, partner=, seed=, seen=, partner_mode=)`.

## Proof old results are unchanged
- Two dumps re-run after every part, byte-compared with the pre-e1b code: the e1 review's old-path dump (119,126 bytes) and every e1 kit gank / duel (699,923 bytes). Both identical.
- Golden tests: tools/tests/test_enemy_pools.py `test_e1_kit_ganks_unchanged_without_preset_or_partner`.
- Tests: 261 pass (246 before + 15 new).
