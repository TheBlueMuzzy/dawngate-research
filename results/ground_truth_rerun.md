# Petrus tabs re-scored on the ground-truth sim (2026-12-21, branch dev/ground-truth)
Sim fixes from the game files: XP 260 +90, passive vim from 1:00, spin hits at cast, Strife geometric (cap 400),
Potency 320 cap vs creatures, Defiance 50% CDR + re-arm, Conquest timer from the cast, Binding 952.
Judges unchanged (petrus_round3.Ctx: core = first 3 at level-11 duel, full = 6 at level 16; Burst = kill time).
Scripts: .scratch/dg_scripts/score_live*.py; fresh search log .scratch/dg_scripts/run_tabs.txt.

Armor Bruiser LIVE Decay>Justice>Ambition>Adamance>Defiance>Subjugation  +1.649 = fresh search's pick (tie). No change.
Scaling LIVE  Strife>Subj>Decay>Justice>Ramp>Faith   +1.256 (core +0.969, full +1.542)
Scaling A     Strife>Subj>Justice>Decay>Ramp>Faith   +1.557 (core +1.572, full +1.542)  <- same items, Justice before Decay
Scaling D     Strife>Justice>Subj>Prosp>Rebirth>Decay +1.575 (searched w/o Glory; full +1.578)
Scaling fresh search (has Glory, Muzzy rejected)      +1.587
Burst LIVE  Pot>Destr>Conq>Divin>Judg>Rage   kill11 3.88 s  kill16 2.83 s  duel16 -0.004
Burst H     Pot>Destr>Judg>Conq>Divin>Rage   kill11 2.85 s  kill16 2.83 s  duel16 -0.004  <- Conquest out of the first 3
Burst fresh search (has Decay, Muzzy rejected) Destr>Decay>Judg>Pot>Justice>Rage kill11 2.35 s kill16 2.83 s duel16 +0.209

## Re-score 2026-12-22 (after the item, Freia, engine and Petrus game-file fixes: 7ea71c9, b1de2e5, 0ea3d8c, 2c50fa9)
Same conclusions as 2026-12-21.
Armor Bruiser LIVE  +1.647 (no change, still the pick)
Scaling LIVE  Strife>Subj>Decay>Justice>Ramp>Faith    +1.306 (core +0.964, full +1.648)
Scaling A     Strife>Subj>Justice>Decay>Ramp>Faith    +1.506 (core +1.364, full +1.648)  <- Justice before Decay
Scaling D     Strife>Justice>Subj>Prosp>Rebirth>Decay +1.482
Burst LIVE  Pot>Destr>Conq>Divin>Judg>Rage  kill11 3.88 s  kill16 2.83 s  duel16 -0.103
Burst H     Pot>Destr>Judg>Conq>Divin>Rage  kill11 2.85 s  kill16 2.83 s  duel16 -0.103  <- Conquest 4th
Raw: .scratch/dg_scripts/rescore_1222.txt
