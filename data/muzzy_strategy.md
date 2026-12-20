# Muzzy's strategy frame (his words, 2026-12-19)

How pages are judged from now on. These are Muzzy's game-sense assumptions: the sim tests them where it can, and the reports say which ones hold.

## When a shaper is strong (power curve)
- **A: early.** Must get ahead early to matter late.
- **B: mid.** Does what it can early, then dominates mid game and wants to win before late scaling.
- **C: late.** Waits to scale.
- Jungle (Hunter) is A or B; it's C only when a tank jungles.
- **Target:** bruiser pages aim for **B**; assassin pages (later) aim for **A**.
- **Team fights matter a lot**, so passives that pay off in group fights (Brawler) count.

## What each passive is for (his assumptions, to test)
| Passive | His view | How the sim can test it |
|---|---|---|
| Brawler | strong in team fights (Armor/MR per nearby enemy shaper) | team-fight check with 2-3 enemy shapers (not built yet) |
| Hoplite | build tanky and still gain Power, good for bruisers | Power gained from total Armor at levels 6-16 (done for Basko) |
| Outrider | ganking, reaching fights and objectives; better on mobile shapers | gank arrival time; travel time between camps |
| Ravager | sustain/tanky shapers use it fully; works on camps, helps clear | clear time, Health left (done for Basko) |
| Reaper | AoE or crowd-control shapers that also deal damage; 30 Power is wasted otherwise | team fight with several kills; Petrus E, Salous R |
| Scavenger | mobile assassins; burst that pops low-Health enemies | gank kill chance |
| Adventurer | like Outrider but works in combat; gank, chase, escape, map moves, split push | chase/escape; depends on the tall-grass share (knob) |
| Berserker | 5% less damage feels weak; good for ranged pokers and hit-and-run assassins | damage trades (not built yet) |
| Rogue | burst for assassins, or for ganking bruisers with mobility | gank burst |
| Warden | tanks, supports, some bruisers; 10 s wait is long, but you leave base with a shield | first contact of a fight / gank (done) |
| Duelist | auto-attackers (ADC); maybe tanks that keep auto-attacking | long duels |

## What this means for the scoring
- Bruisers: weight **mid game (about levels 6-11)** most, then early, then late.
- Needs a **team-fight check** (several shapers on each side); the sim has only 1-v-1 duels and a lane gank today.
