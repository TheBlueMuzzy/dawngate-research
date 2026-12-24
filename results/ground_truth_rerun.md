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

## Re-score 2026-12-24 on the ENGINE Haste formula (the sections above are on the old Haste)
Script: results/engine_rerun/gt_rescore.py (the three score_live scripts in one, + today's live tabs). Same judges (petrus_round3.Ctx; Burst = kill time). Old-Haste check today (DG_HASTE=old) gives the 12-22 numbers back within 0.02 (Scaling A +1.507 vs +1.506), so the big moves below (Scaling A's lead) are the Haste formula.
```
Armor LIVE(12-21)                                          +1.643 core +1.671 full +1.614 duel16 +0.102
Armor NEW                                                  +1.643 core +1.671 full +1.614 duel16 +0.102
Armor NEW2                                                 +1.317 core +1.020 full +1.614 duel16 +0.102
Armor LIVE TODAY                                           +1.576 core +1.612 full +1.541 duel16 +0.051
Scaling LIVE(12-21) Strife>Subj>Decay>Justice>Ramp>Faith   +1.302 core +0.962 full +1.642 duel16 +0.149
Scaling A Strife>Subj>Justice>Decay>Ramp>Faith             +1.352 core +1.062 full +1.642 duel16 +0.149
Scaling D Strife>Justice>Subj>Prosp>Rebirth>Decay          +1.331 core +1.062 full +1.599 duel16 +0.118
Scaling LIVE TODAY                                         +1.312 core +1.026 full +1.598 duel16 +0.124
Burst LIVE(12-21) Pot>Destr>Conq>Divin>Judg>Rage           kill11 3.88s kill16 2.83s duel16 -0.087
Burst H Pot>Destr>Judg>Conq>Divin>Rage                     kill11 2.85s kill16 2.83s duel16 -0.087
Burst NEW(has Decay) Destr>Decay>Judg>Pot>Justice>Rage     kill11 2.85s kill16 2.83s duel16 +0.143
Burst LIVE TODAY                                           kill11 3.35s kill16 2.83s duel16 -0.087
Burst Divinity 3rd                                         kill11 2.35s kill16 2.83s duel16 -0.087
```
- Scaling A (Justice before Decay) still beats the 12-21 order: +1.352 vs +1.302 (gap 0.050, was 0.200). Still past the 0.04 tie, now only just.
- Burst H (Conquest out of the first 3) still kills at level 11 in 2.85 s vs 3.88 s. Unchanged.
- Today's live Burst tab kills at level 11 in 3.35 s; with Divinity 3rd 2.35 s (same items). See results/ENGINE_RERUN.md.
