# Coach table (b): item value vs the enemy's threat (Sim 2.0 step g)

Made by `tools/coach_tables.py`. Honest scope: **modelled** = a 1v1 duel at 15:00 (level 11) against each enemy kit (its real abilities, damage types and crowd control on him), and the average enemy at the physical-heavy / magic-heavy mix.
**Not modelled**: team fights / several enemies at once; enemy items beyond plain stats; skill-shot misses in a duel (every ability lands); the enemy jungler's own build.
The kit duels face an enemy 5700 vim stronger than even (g review: at even, our jungler won every duel and the margins hit their ceiling); items are read in vim on a plain-stat ladder of [0, 750, 1500, 2250, 3000, 4500, 6000, 9000, 12000].
Cells NOT measured inside the ladder: 20 of 4800 item-vs-kit cells (above_ladder 2, below_ladder 18).

## The enemy kits, measured against our six junglers (mean)

| Enemy | magic share | first 3 s share | hard CC s | slow s | groups |
|---|---|---|---|---|---|
| Amarynth | 74% | 65% | 0.8 | 3.8 | magic, burst |
| Cerulean | 0% | 43% | 0.3 | 8.3 | physical, sustained |
| Desecrator | 63% | 39% | 3.5 | 7.2 | sustained, cc_heavy |
| Dibs | 62% | 50% | 0.0 | 2.5 | - |
| Faris | 70% | 61% | 0.0 | 0.0 | magic, burst |
| Fenmore | 76% | 45% | 0.0 | 0.0 | magic |
| Freia | 0% | 24% | 2.5 | 3.5 | physical, sustained, cc_heavy |
| Mikella | 0% | 51% | 0.0 | 5.9 | physical, burst |
| Mina | 64% | 64% | 0.0 | 2.9 | burst |
| Nissa | 0% | 55% | 0.0 | 4.0 | physical, burst |
| Raina | 0% | 40% | 2.1 | 4.0 | physical, sustained, cc_heavy |
| Renzo | 0% | 38% | 3.2 | 0.7 | physical, sustained, cc_heavy |
| Varion | 0% | 44% | 0.0 | 0.0 | physical, sustained |
| Vex | 29% | 44% | 0.0 | 4.0 | physical, sustained |
| Viyana | 67% | 56% | 2.0 | 0.0 | burst, cc_heavy |
| Zeri | 60% | 46% | 1.7 | 5.5 | cc_heavy |

- **physical**: 70% or more of what it dealt him was physical
- **magic**: 70% or more was magic
- **burst**: the third of the kits that land the biggest share of their damage in the first 3 s (a relative cut: in a duel every kit opens with its abilities, so an absolute line puts nearly all of them in 'burst')
- **sustained**: the third that land the smallest share in the first 3 s (they win by keeping up the damage)
- **cc_heavy**: 1.5 s or more of hard crowd control on him per fight

## Basko

Vim vs all 16 kits (mean), then how much more (+) or less (-) the item is worth against each threat group than against the average kit; then efficiency vs a physical-heavy / magic-heavy team (the average enemy). **(e)** = at least one kit cell in it is NOT measured inside the ladder (read past its ends, or at the duel's ceiling): its size is a guess (coach_threat.json `extrapolated`).

| Item | vs kits (vim) | physical | magic | burst | sustained | cc heavy | eff. phys-heavy / magic-heavy |
|---|---|---|---|---|---|---|---|
| Passion | 4271 | +141 | +139 | +52 | +100 | -120 | 0.84 / 0.83 |
| Voracity | 3791 | -581 | +118 | +137 | -400 | +192 | 0.79 / 0.78 |
| Equilibrium | 3499 | +1262 | -1254 | -419 | +893 | +80 | 0.95 / 0.82 |
| Ambition | 3497 | +38 | -114 | -168 | +150 | -10 | 0.94 / 0.95 |
| Subjugation | 3244 | +205 | -131 | -101 | +126 | +62 | 0.70 / 0.69 |
| Judgement | 3089 | +64 | -667 | +75 | +115 | +249 | 1.08 / 1.08 |
| Vengeance | 2994 | +134 | -92 | +266 | -114 | -2 | 0.86 / 0.85 |
| Dominance | 2989 | +219 | -1058 | +9 | +247 | +111 | 1.03 / 1.03 |
| Adamance | 2955 | +666 | -1052 | -232 | +597 | -24 | 0.86 / 0.81 |
| Hostility | 2941 | +43 | -702 | +39 | +144 | +292 | 0.95 / 0.94 |
| Destruction | 2941 | +210 | -1045 | +22 | +222 | +99 | 1.19 / 1.22 |
| Faith | 2924 | -2006 | +2042 | +615 | -1685 | -263 | 0.51 / 0.60 |
| Finesse | 2899 | +253 | -1072 | -7 | +284 | +183 | 0.92 / 0.89 |
| Divinity | 2852 | +222 | -1084 | -49 | +310 | +156 | 1.10 / 1.11 |
| Supremacy | 2836 | +158 | -918 | +87 | +189 | +75 | 1.00 / 1.00 |
| Betrayal | 2826 | -662 | +299 | +134 | -337 | +75 | 0.81 / 0.80 |
| Justice | 2783 | +45 | -663 | +34 | +100 | +301 | 1.00 / 0.99 |
| Wisdom | 2773 | +167 | -928 | +74 | +201 | +74 | 0.88 / 0.88 |
| Assimilation | 2765 | -388 | +26 | +381 | -427 | -83 | 0.78 / 0.78 |
| Glory | 2701 | +385 | -248 | +115 | +123 | -78 | 0.84 / 0.84 |
| Preservation | 2646 | +301 | -774 | +60 | +215 | +276 | 1.09 / 1.06 |
| Zeal | 2558 | -137 | -543 | +255 | -125 | +310 | 0.74 / 0.71 |
| Order | 2490 | +1226 | -2141 | -510 | +937 | +272 | 0.77 / 0.68 |
| Ruin | 2425 | -54 | -842 | +78 | +51 | +285 | 0.84 / 0.83 |
| Rage | 2316 | -93 | -680 | +142 | -1 | +238 | 0.67 / 0.68 |
| Conquest | 2272 | -87 | -739 | +63 | +78 | +294 | 1.26 / 1.21 |
| Rampancy | 2208 | -415 | +660 | +319 | -414 | -71 | 0.74 / 0.76 |
| Pain | 2174 | -108 | -771 | +97 | +36 | +236 | 1.00 / 1.00 |
| Hope | 2112 | +371 | -1283 | -253 | +362 | +248 | 0.51 / 0.50 |
| Potency | 2064 | -88 | -720 | +206 | -65 | +220 | 0.89 / 0.89 |
| Rebirth | 2038 | -32 | -194 | -104 | +148 | +252 | 0.82 / 0.83 |
| Decay | 2031 | -67 | -167 | +272 | -87 | +242 | 0.80 / 0.79 |
| Defiance | 1953 | -130 | -622 | +0 | -146 | +371 | 0.76 / 0.72 |
| Valor | 1942 | -497 | +708 | +91 | -212 | +32 | 0.70 / 0.75 |
| Creation | 1906 | -302 | +96 | +47 | -262 | +164 | 0.84 / 0.85 |
| Vibrance | 1882 | -193 | -260 | +27 | -147 | +284 | 0.85 / 0.85 |
| Inevitability | 1858 | -431 | +592 | +231 | -416 | -66 | 0.53 / 0.56 |
| Prosperity | 1613 | -94 | -1059 | +12 | -77 | +377 | 0.38 / 0.38 |
| Pursuit | 1549 | -133 | -309 | +165 | -50 | +63 | 0.78 / 0.78 |
| Strife | 1527 | -132 | +44 | +49 | -63 | -18 | 0.58 / 0.58 |
| Fate | 1451 | -73 | -131 | +109 | -5 | +239 | 0.65 / 0.64 |
| Momentum | 1436 | -442 | +366 | +117 | -287 | -7 | 0.65 / 0.65 |
| Influence | 1358 | -178 | +10 | +75 | -132 | +159 | 0.72 / 0.72 |
| Stability | 1332 | -465 | -136 | -48 | -284 | +279 | 0.57 / 0.56 |
| Retribution | 1263 | -558 | -72 | +0 | -405 | +212 | 0.46 / 0.46 |
| Corruption | 1171 | -157 | -266 | -62 | +7 | +226 | 0.81 / 0.81 |
| Grace | 1157 | -48 | -216 | +9 | +49 | +224 | 0.61 / 0.60 |
| Furor | 1155 | -130 | -207 | -208 | +49 | +127 | 0.45 / 0.44 |
| Fluidity | 998 | -84 | -153 | -175 | +80 | +49 | 1.00 / 0.98 |
| Devotion | 935 (e) | +97 | -922 (e) | -94 | +87 | +216 | 0.30 / 0.29 |
| Impulse | 802 | -132 | -112 | -175 | +42 | +102 | 0.61 / 0.60 |

## Petrus

Vim vs all 16 kits (mean), then how much more (+) or less (-) the item is worth against each threat group than against the average kit; then efficiency vs a physical-heavy / magic-heavy team (the average enemy). **(e)** = at least one kit cell in it is NOT measured inside the ladder (read past its ends, or at the duel's ceiling): its size is a guess (coach_threat.json `extrapolated`).

| Item | vs kits (vim) | physical | magic | burst | sustained | cc heavy | eff. phys-heavy / magic-heavy |
|---|---|---|---|---|---|---|---|
| Passion | 4691 | -354 | -451 | +696 | -671 | -435 | 0.90 / 0.88 |
| Faith | 4565 | -3530 | +4468 | +1709 | -3184 | -1146 | 0.72 / 0.92 |
| Glory | 3370 | +413 | -442 | -97 | +223 | +1 | 0.85 / 0.84 |
| Ambition | 3235 | -74 | -348 | +82 | -46 | -8 | 0.97 / 0.98 |
| Equilibrium | 3123 | +1127 | -708 | -807 | +988 | +155 | 1.02 / 0.87 |
| Subjugation | 3114 | -4 | +952 | -630 | +140 | -39 | 0.77 / 0.79 |
| Judgement | 3004 | +219 | -655 | -390 | +306 | +707 | 1.03 / 1.05 |
| Rampancy | 2815 | -323 | +576 | +356 | -512 | -497 | 0.86 / 0.90 |
| Assimilation | 2766 | -232 | -440 | -60 | -10 | +457 | 0.78 / 0.78 |
| Hostility | 2730 | +196 | -624 | -399 | +307 | +793 | 0.85 / 0.87 |
| Adamance | 2643 | +909 | -952 | -398 | +767 | +299 | 0.77 / 0.75 |
| Justice | 2507 | +288 | -359 | -281 | +493 | +538 | 0.81 / 0.81 |
| Defiance | 2412 | -258 | +1296 | -394 | -397 | -372 | 0.76 / 0.75 |
| Decay | 2374 | +327 | -355 | -270 | +441 | +610 | 0.86 / 0.88 |
| Preservation | 2371 | +678 | -844 | -302 | +606 | +446 | 0.85 / 0.86 |
| Inevitability | 2350 | -345 | +530 | +246 | -433 | -350 | 0.63 / 0.63 |
| Betrayal | 2333 | -521 | +709 | +135 | -336 | +34 | 0.79 / 0.80 |
| Vibrance | 2283 | -24 | +788 | -513 | +88 | +76 | 0.91 / 0.92 |
| Valor | 2245 | -474 | +750 | +62 | -272 | +120 | 0.72 / 0.77 |
| Rebirth | 2225 | -24 | +362 | -401 | +190 | +236 | 0.93 / 0.93 |
| Dominance | 2145 | +351 | -700 | -627 | +546 | +930 | 0.90 / 0.90 |
| Destruction | 2128 | +366 | -715 | -613 | +559 | +938 | 1.00 / 1.05 |
| Divinity | 2124 | +361 | -717 | -618 | +564 | +949 | 0.98 / 0.97 |
| Order | 2084 | +882 | -750 | -633 | +586 | -25 | 0.92 / 0.80 |
| Potency | 2081 | +565 | -683 | -304 | +680 | +538 | 0.88 / 0.90 |
| Creation | 2018 | -0 | +652 | -447 | +84 | +72 | 0.92 / 0.92 |
| Rage | 1999 | +354 | -879 | -585 | +536 | +918 | 0.73 / 0.73 |
| Supremacy | 1981 | +367 | -867 | -582 | +550 | +899 | 1.00 / 1.00 |
| Hope | 1961 | +18 | +514 | -495 | +31 | -134 | 0.58 / 0.59 |
| Prosperity | 1960 | -266 | +1047 | -325 | -374 | -396 | 0.42 / 0.42 |
| Stability | 1888 | -390 | +1051 | -221 | -191 | +174 | 0.62 / 0.62 |
| Wisdom | 1794 | +438 | -684 | -399 | +604 | +592 | 0.74 / 0.77 |
| Conquest | 1751 | +329 | -520 | -359 | +570 | +408 | 1.17 / 1.15 |
| Retribution | 1639 | -703 | +1399 | -46 | -636 | -482 | 0.50 / 0.50 |
| Pain | 1591 | +276 | -499 | -234 | +397 | +428 | 1.00 / 1.00 |
| Influence | 1578 | +119 | +374 | -277 | +198 | +151 | 0.75 / 0.75 |
| Strife | 1538 | +7 | +216 | +27 | -36 | -211 | 0.58 / 0.58 |
| Momentum | 1340 | -134 | +463 | -80 | +60 | -21 | 0.65 / 0.65 |
| Pursuit | 1301 | +149 | -313 | -176 | +256 | +329 | 0.78 / 0.78 |
| Grace | 1148 | +112 | +262 | -206 | +194 | +231 | 0.60 / 0.60 |
| Devotion | 1143 | +31 | +390 | -231 | -72 | -151 | 0.34 / 0.34 |
| Corruption | 1087 | +220 | -238 | -97 | +287 | +40 | 0.86 / 0.86 |
| Fluidity | 902 (e) | -44 (e) | -135 | +39 | -107 (e) | +53 (e) | 1.00 / 1.00 |
| Impulse | 542 (e) | +87 (e) | -64 (e) | +220 | +36 (e) | -215 (e) | 0.62 / 0.62 |

## Salous

Vim vs all 16 kits (mean), then how much more (+) or less (-) the item is worth against each threat group than against the average kit; then efficiency vs a physical-heavy / magic-heavy team (the average enemy). **(e)** = at least one kit cell in it is NOT measured inside the ladder (read past its ends, or at the duel's ceiling): its size is a guess (coach_threat.json `extrapolated`).

| Item | vs kits (vim) | physical | magic | burst | sustained | cc heavy | eff. phys-heavy / magic-heavy |
|---|---|---|---|---|---|---|---|
| Faith | 3941 | -2535 | +3280 | +1266 | -2254 | -705 | 0.71 / 0.84 |
| Voracity | 3605 | -154 | -217 | +155 | -118 | -183 | 0.80 / 0.80 |
| Vengeance | 3594 | +427 | -339 | -40 | +194 | -195 | 0.91 / 0.94 |
| Passion | 3532 | +23 | -416 | -67 | -102 | -170 | 0.80 / 0.80 |
| Equilibrium | 3246 | +905 | -863 | -430 | +699 | -262 | 1.01 / 0.88 |
| Glory | 3207 | +344 | -268 | -93 | +196 | -43 | 0.91 / 0.88 |
| Subjugation | 3152 | -218 | +697 | -183 | -118 | -442 | 0.75 / 0.77 |
| Judgement | 3089 | +234 | -320 | -60 | +253 | -187 | 1.06 / 1.05 |
| Ambition | 3064 | +34 | +78 | +232 | -107 | -85 | 1.00 / 0.98 |
| Adamance | 3020 | +754 | -948 | -318 | +620 | -107 | 0.89 / 0.86 |
| Dominance | 2933 | +253 | -882 | -338 | +378 | +306 | 0.94 / 0.92 |
| Hostility | 2815 | +242 | -357 | -176 | +307 | -162 | 0.93 / 0.92 |
| Rampancy | 2799 | -226 | +381 | +73 | -232 | -154 | 0.90 / 0.91 |
| Preservation | 2797 | +632 | -910 | -218 | +528 | -157 | 1.03 / 1.06 |
| Justice | 2768 | +243 | -511 | -222 | +336 | -71 | 0.95 / 0.94 |
| Assimilation | 2762 | -226 | -168 | +133 | -140 | -62 | 0.78 / 0.78 |
| Betrayal | 2751 | -477 | +584 | +21 | -140 | -62 | 0.89 / 0.91 |
| Destruction | 2730 | +151 | -930 | -382 | +344 | +344 | 0.98 / 0.98 |
| Divinity | 2588 | +256 | -865 | -284 | +446 | +219 | 0.90 / 0.90 |
| Supremacy | 2483 | +241 | -818 | -263 | +351 | +93 | 1.00 / 1.00 |
| Defiance | 2458 | +95 | +701 | +214 | -238 | -484 | 0.68 / 0.67 |
| Finesse | 2397 | +303 | -703 | -224 | +514 | +43 | 1.00 / 1.00 |
| Decay | 2345 | +106 | -289 | -110 | +166 | -14 | 0.77 / 0.78 |
| Zeal | 2331 | +105 | -231 | -46 | +140 | -72 | 0.79 / 0.81 |
| Valor | 2326 | -331 | +503 | -47 | -120 | -294 | 0.70 / 0.77 |
| Inevitability | 2324 | -21 | +100 | -11 | -123 | -117 | 0.63 / 0.63 |
| Order | 2315 | +1135 | -1068 | -192 | +643 | -337 | 0.91 / 0.79 |
| Vibrance | 2301 | -210 | +577 | -123 | -205 | -369 | 0.92 / 0.92 |
| Conquest | 2202 | +293 | -516 | -187 | +408 | +39 | 1.14 / 1.14 |
| Wisdom | 2173 | +241 | -476 | -131 | +337 | -25 | 0.79 / 0.82 |
| Potency | 2158 | +410 | -689 | -131 | +410 | -108 | 0.88 / 0.89 |
| Rebirth | 2132 | -58 | +111 | -255 | +78 | -88 | 0.88 / 0.89 |
| Prosperity | 2092 | +103 | +469 | +147 | -154 | -403 | 0.41 / 0.42 |
| Rage | 2076 | +252 | -537 | -142 | +346 | -31 | 0.62 / 0.63 |
| Ruin | 2039 | +229 | -496 | -160 | +354 | +124 | 0.97 / 0.98 |
| Hope | 2037 | +294 | -29 | -54 | +149 | -287 | 0.56 / 0.56 |
| Pain | 1978 | +203 | -470 | -62 | +281 | -69 | 1.00 / 1.00 |
| Creation | 1922 | -240 | +269 | -74 | -259 | -276 | 0.92 / 0.93 |
| Retribution | 1681 | -507 | +892 | +170 | -344 | -162 | 0.50 / 0.50 |
| Stability | 1621 | -379 | +921 | +270 | -391 | -186 | 0.62 / 0.62 |
| Pursuit | 1593 | +85 | -312 | +82 | +40 | -37 | 0.78 / 0.78 |
| Strife | 1525 | +0 | -3 | -26 | -51 | -26 | 0.58 / 0.58 |
| Influence | 1515 | -89 | +198 | -39 | -114 | -194 | 0.75 / 0.75 |
| Momentum | 1337 | -282 | +436 | +96 | -166 | +14 | 0.65 / 0.65 |
| Devotion | 1300 | +212 | -28 | +64 | +10 | -194 | 0.34 / 0.34 |
| Fate | 1282 | -72 | +267 | +7 | -100 | -99 | 0.63 / 0.63 |
| Furor | 1154 | -21 | +231 | +28 | -86 | -160 | 0.48 / 0.47 |
| Corruption | 1145 | +69 | -212 | +38 | +78 | +51 | 0.86 / 0.86 |
| Grace | 1112 | -60 | +156 | -37 | -52 | -82 | 0.60 / 0.60 |
| Fluidity | 953 | +35 | -35 | +41 | -20 | -18 | 1.00 / 1.00 |
| Impulse | 738 | -16 | +101 | -10 | -34 | -105 | 0.62 / 0.62 |

## Freia

Vim vs all 16 kits (mean), then how much more (+) or less (-) the item is worth against each threat group than against the average kit; then efficiency vs a physical-heavy / magic-heavy team (the average enemy). **(e)** = at least one kit cell in it is NOT measured inside the ladder (read past its ends, or at the duel's ceiling): its size is a guess (coach_threat.json `extrapolated`).

| Item | vs kits (vim) | physical | magic | burst | sustained | cc heavy | eff. phys-heavy / magic-heavy |
|---|---|---|---|---|---|---|---|
| Faith | 5620 (e) | -4049 | +2704 | +2514 (e) | -3224 | -26 (e) | 0.71 / 0.92 |
| Ambition | 5188 | -277 | -821 | -49 | -241 | +665 | 1.01 / 1.03 |
| Voracity | 4609 | -801 | -712 | -182 | -818 | +249 | 0.76 / 0.76 |
| Subjugation | 3805 | +75 | +31 | +305 | +132 | -47 | 0.78 / 0.78 |
| Equilibrium | 3659 | +1362 | -1571 | -406 | +1070 | +139 | 1.04 / 0.90 |
| Assimilation | 3572 | -565 | -207 | +13 | -562 | -71 | 0.78 / 0.78 |
| Defiance | 3353 | -224 | +385 | +472 | -302 | -31 | 0.53 / 0.53 |
| Vengeance | 3102 | +442 | -180 | -104 | +263 | +18 | 0.81 / 0.81 |
| Order | 2868 | +1286 | -1621 | -381 | +890 | +36 | 0.92 / 0.81 |
| Rampancy | 2856 | -11 | -52 | +404 | -191 | -50 | 0.76 / 0.76 |
| Glory | 2832 | +526 | -632 | -138 | +382 | +211 | 0.74 / 0.73 |
| Prosperity | 2829 | -167 | +193 | +355 | -218 | -17 | 0.42 / 0.42 |
| Vibrance | 2780 | -79 | -93 | +242 | -62 | +32 | 0.90 / 0.90 |
| Creation | 2530 | -152 | -150 | +337 | -166 | +93 | 0.92 / 0.92 |
| Rebirth | 2472 | -85 | -70 | +327 | -131 | +24 | 0.84 / 0.84 |
| Judgement | 2394 | -91 | +319 | -194 | -111 | -139 | 0.98 / 0.97 |
| Hope | 2329 | -14 | -15 | +135 | -51 | -34 | 0.58 / 0.60 |
| Adamance | 2212 | +1014 | -1238 | -350 | +747 | +85 | 0.72 / 0.72 |
| Inevitability | 2211 | -94 | +0 | +360 | -276 | +85 | 0.63 / 0.63 |
| Stability | 2163 | -557 | +578 | +380 | -416 | -143 | 0.62 / 0.62 |
| Justice | 2073 | -110 | +401 | -32 | -192 | -110 | 0.87 / 0.88 |
| Preservation | 2015 | +596 | -720 | -306 | +339 | -261 | 0.77 / 0.79 |
| Hostility | 1945 | -15 | +336 | +130 | -246 | -421 | 0.79 / 0.79 |
| Influence | 1918 | -60 | +65 | +336 | -169 | -122 | 0.75 / 0.75 |
| Betrayal | 1888 | -776 | +1224 | +225 | -578 | -120 | 0.77 / 0.77 |
| Retribution | 1782 | -740 | +1000 | +505 | -649 | -35 | 0.50 / 0.50 |
| Dominance | 1749 | +42 | +230 | -249 | -42 | -543 | 0.91 / 0.90 |
| Destruction | 1749 | +52 | +242 | -246 | -32 | -570 | 0.86 / 0.84 |
| Devotion | 1628 | +42 | +11 | +278 | -188 | -168 | 0.34 / 0.34 |
| Finesse | 1627 | +95 | +197 | -369 | +86 | -431 | 0.84 / 0.82 |
| Decay | 1588 | -154 | +258 | +99 | -318 | -221 | 0.72 / 0.72 |
| Fate | 1581 | -25 | +9 | +241 | -170 | -136 | 0.63 / 0.63 |
| Zeal | 1579 | +40 | -24 | +289 | -145 | -108 | 0.62 / 0.61 |
| Valor | 1578 | -864 | +1333 | +364 | -694 | -106 | 0.75 / 0.80 |
| Grace | 1424 | -88 | +8 | +312 | -183 | -110 | 0.60 / 0.60 |
| Resonance | 1382 | -104 | +335 | -318 | -106 | -378 | 0.92 / 0.91 |
| Supremacy | 1328 | -155 | +336 | -264 | -164 | -143 | 1.00 / 1.00 |
| Wisdom | 1323 | -154 | +339 | -264 | -162 | -145 | 0.72 / 0.70 |
| Rage | 1322 | -156 | +340 | -263 | -165 | -146 | 0.69 / 0.66 |
| Strife | 1298 | -147 | +54 | +229 | -245 | +5 | 0.58 / 0.58 |
| Furor | 1279 | -105 | +210 | +100 | -130 | -49 | 0.47 / 0.47 |
| Ruin | 1277 | -76 | +330 | -208 | -86 | -162 | 0.81 / 0.81 |
| Momentum | 1235 | -514 | +524 | +117 | -365 | -87 | 0.65 / 0.65 |
| Conquest | 1197 | -78 | +206 | -156 | -133 | -161 | 1.00 / 0.99 |
| Pursuit | 1095 | -121 | +315 | -42 | -206 | -278 | 0.78 / 0.78 |
| Chaos | 1016 | -160 | +299 | -101 | -210 | -227 | 0.82 / 0.85 |
| Pain | 1014 | -13 | +37 | -32 | -184 | -337 | 1.00 / 1.00 |
| Corruption | 926 | -102 | +451 | +17 | -157 | -171 | 0.86 / 0.86 |
| Fluidity | 805 | -91 | +264 | -16 | -85 | -89 | 1.00 / 1.00 |
| Impulse | 686 (e) | +40 | -293 (e) | +103 | +49 | +59 | 0.82 / 0.81 |
| Duress | 624 (e) | -28 | -197 (e) | +180 | -50 | -54 | 0.39 / 0.39 |

## Desecrator

Vim vs all 16 kits (mean), then how much more (+) or less (-) the item is worth against each threat group than against the average kit; then efficiency vs a physical-heavy / magic-heavy team (the average enemy). **(e)** = at least one kit cell in it is NOT measured inside the ladder (read past its ends, or at the duel's ceiling): its size is a guess (coach_threat.json `extrapolated`).

| Item | vs kits (vim) | physical | magic | burst | sustained | cc heavy | eff. phys-heavy / magic-heavy |
|---|---|---|---|---|---|---|---|
| Faith | 4982 | -3298 | +4730 | +1400 | -2633 | -798 | 0.68 / 0.94 |
| Subjugation | 4061 | -112 | +453 | +281 | -167 | -299 | 0.74 / 0.77 |
| Equilibrium | 3982 | +1235 | -1092 | -241 | +832 | -154 | 0.99 / 0.90 |
| Vengeance | 3454 | +388 | -224 | -112 | +212 | -74 | 0.94 / 0.96 |
| Defiance | 3383 | +76 | +1119 | +324 | -307 | -748 | 0.78 / 0.76 |
| Passion | 3308 | +749 | -409 | -152 | +572 | -7 | 0.78 / 0.78 |
| Glory | 3224 | +610 | -406 | -117 | +352 | -85 | 0.96 / 0.97 |
| Ambition | 3098 | +112 | -445 | -41 | +64 | +118 | 0.91 / 0.92 |
| Order | 2975 | +1413 | -1329 | -238 | +834 | -318 | 0.92 / 0.84 |
| Vibrance | 2947 | -143 | +484 | +238 | -228 | -354 | 0.90 / 0.91 |
| Adamance | 2940 | +987 | -1108 | -252 | +814 | +162 | 0.82 / 0.81 |
| Prosperity | 2827 | +25 | +881 | +278 | -222 | -685 | 0.41 / 0.42 |
| Voracity | 2666 | -244 | -285 | +154 | -308 | -285 | 0.82 / 0.82 |
| Judgement | 2604 | +65 | -175 | +318 | -36 | -406 | 0.88 / 0.91 |
| Rampancy | 2527 | +50 | +625 | +85 | -7 | -346 | 0.74 / 0.80 |
| Oppression | 2518 | -832 | +1517 | +394 | -540 | -383 | 0.85 / 0.95 |
| Hope | 2516 | +88 | +468 | +39 | +92 | -474 | 0.61 / 0.62 |
| Destruction | 2469 | +114 | -636 | +38 | +250 | -298 | 1.28 / 1.24 |
| Creation | 2437 | -226 | +354 | +139 | -221 | -247 | 0.90 / 0.91 |
| Betrayal | 2421 | -638 | +732 | +206 | -368 | -338 | 0.81 / 0.87 |
| Dominance | 2292 | +268 | -1260 | -14 | +441 | -180 | 0.96 / 0.97 |
| Preservation | 2286 | +671 | -1162 | -109 | +449 | -160 | 0.89 / 0.91 |
| Rebirth | 2280 | -226 | +438 | +117 | -237 | -340 | 0.83 / 0.86 |
| Hostility | 2278 | +188 | -512 | +106 | +88 | -259 | 0.86 / 0.84 |
| Assimilation | 2248 | -163 | -378 | +120 | -196 | -259 | 0.78 / 0.78 |
| Inevitability | 2163 | +13 | +464 | +22 | -11 | -312 | 0.63 / 0.63 |
| Divinity | 2114 | +286 | -1189 | +35 | +335 | -212 | 0.91 / 0.91 |
| Justice | 2089 | +104 | -386 | +5 | +94 | -145 | 0.95 / 0.82 |
| Decay | 2056 | +134 | -432 | +55 | +56 | -201 | 0.85 / 0.84 |
| Stability | 2006 | -530 | +1192 | +277 | -476 | -445 | 0.62 / 0.62 |
| Retribution | 1952 | -602 | +1464 | +308 | -465 | -455 | 0.50 / 0.50 |
| Valor | 1862 | -563 | +1054 | +196 | -346 | -208 | 0.88 / 1.01 |
| Finesse | 1793 | +209 | -906 | -23 | +242 | -181 | 0.86 / 0.91 |
| Influence | 1739 | -109 | +207 | +96 | -165 | -213 | 0.75 / 0.75 |
| Devotion | 1680 | +191 | +152 | +0 | +10 | -423 | 0.34 / 0.34 |
| Supremacy | 1648 | +10 | -796 | +197 | +37 | -175 | 1.00 / 1.00 |
| Zeal | 1646 | -275 | +233 | +176 | -211 | +30 | 0.88 / 0.87 |
| Wisdom | 1579 | +38 | -804 | +132 | +62 | -155 | 0.78 / 0.76 |
| Fate | 1564 | -228 | +119 | +328 | -317 | -204 | 0.63 / 0.63 |
| Conquest | 1527 | +184 | -786 | -65 | +192 | -74 | 1.02 / 1.06 |
| Ruin | 1455 | +98 | -743 | -140 | +212 | -5 | 0.92 / 0.86 |
| Rage | 1443 | +162 | -805 | -34 | +136 | -86 | 0.70 / 0.69 |
| Momentum | 1371 | -332 | +172 | +36 | -167 | +92 | 0.65 / 0.65 |
| Pain | 1363 | +105 | -723 | -80 | +140 | -35 | 1.00 / 1.00 |
| Strife | 1319 | +56 | +88 | -52 | +12 | -136 | 0.58 / 0.58 |
| Grace | 1290 | -70 | -12 | +31 | -118 | -114 | 0.60 / 0.60 |
| Furor | 1262 | +12 | -310 | -49 | +16 | +16 | 0.47 / 0.46 |
| Corruption | 1107 (e) | +62 (e) | -497 | -110 | +83 (e) | +151 | 0.86 / 0.86 |
| Potency | 1082 (e) | +157 | -796 (e) | -191 | +222 | +266 | 0.80 / 0.80 |
| Pursuit | 1007 (e) | +72 | -704 (e) | -100 | +108 | +296 | 0.78 / 0.78 |
| Fluidity | 802 (e) | +26 (e) | -461 | -183 | +150 (e) | +175 | 1.00 / 1.00 |
| Impulse | 676 (e) | +13 (e) | -449 (e) | -61 (e) | +97 | +90 | 0.62 / 0.62 |

## Viridian

Vim vs all 16 kits (mean), then how much more (+) or less (-) the item is worth against each threat group than against the average kit; then efficiency vs a physical-heavy / magic-heavy team (the average enemy). **(e)** = at least one kit cell in it is NOT measured inside the ladder (read past its ends, or at the duel's ceiling): its size is a guess (coach_threat.json `extrapolated`).

| Item | vs kits (vim) | physical | magic | burst | sustained | cc heavy | eff. phys-heavy / magic-heavy |
|---|---|---|---|---|---|---|---|
| Passion | 5119 | +838 | -2236 | -230 | +621 | +645 | 0.87 / 0.88 |
| Equilibrium | 5035 | +1848 | -2225 | -591 | +1191 | -95 | 1.14 / 0.96 |
| Subjugation | 4598 | +466 | -1175 | -155 | +258 | -18 | 0.82 / 0.83 |
| Faith | 3834 | -2309 | +1870 | +1136 | -1915 | +168 | 0.75 / 0.82 |
| Voracity | 3800 | -815 | +484 | +633 | -780 | -160 | 0.84 / 0.84 |
| Ambition | 3542 | +76 | -1016 | -226 | +81 | +447 | 1.01 / 1.01 |
| Adamance | 3405 | +1204 | -1234 | -488 | +1039 | -149 | 0.95 / 0.82 |
| Order | 3315 | +1639 | -1544 | -388 | +1219 | -27 | 1.00 / 0.82 |
| Vengeance | 3199 | +358 | +45 | +135 | +184 | -341 | 0.99 / 0.98 |
| Glory | 3141 | +428 | -141 | +18 | +293 | -211 | 0.99 / 0.99 |
| Hope | 2852 | +324 | -76 | -140 | +502 | -102 | 0.62 / 0.63 |
| Vibrance | 2827 | +26 | -148 | +59 | -223 | -14 | 0.93 / 0.93 |
| Judgement | 2721 | -147 | +483 | +288 | -180 | -364 | 1.02 / 1.04 |
| Creation | 2721 | +29 | +69 | +518 | -294 | -407 | 1.02 / 1.01 |
| Preservation | 2704 | +292 | -16 | +24 | +227 | -290 | 0.95 / 0.87 |
| Rebirth | 2681 | +362 | -260 | -258 | +542 | +107 | 0.96 / 0.96 |
| Betrayal | 2680 | -792 | +1164 | +492 | -563 | -261 | 0.88 / 0.91 |
| Finesse | 2675 | -152 | +380 | +246 | -98 | -100 | 0.91 / 0.90 |
| Assimilation | 2654 | -362 | +381 | +472 | -347 | -354 | 0.78 / 0.78 |
| Valor | 2608 | +75 | -55 | -53 | +280 | -140 | 0.73 / 0.80 |
| Justice | 2575 | -135 | +335 | +96 | -73 | -242 | 0.96 / 0.96 |
| Conquest | 2544 | -235 | +421 | +170 | -76 | +36 | 1.37 / 1.37 |
| Destruction | 2520 | -236 | +564 | +248 | -197 | -340 | 1.19 / 1.17 |
| Dominance | 2473 | -279 | +617 | +202 | -162 | -275 | 0.97 / 0.95 |
| Defiance | 2465 | +85 | +90 | +43 | +199 | -24 | 0.78 / 0.77 |
| Ruin | 2453 | -324 | +467 | +238 | -166 | -47 | 0.87 / 0.87 |
| Rampancy | 2432 | +168 | -48 | -3 | +165 | -23 | 0.77 / 0.76 |
| Hostility | 2381 | -251 | +560 | +171 | -204 | -266 | 0.81 / 0.81 |
| Divinity | 2338 | -345 | +727 | +275 | -270 | -346 | 0.91 / 0.91 |
| Decay | 2258 | -265 | +659 | +196 | -237 | -321 | 0.75 / 0.76 |
| Prosperity | 2228 | +156 | +293 | +181 | +9 | -218 | 0.42 / 0.42 |
| Potency | 2149 | -260 | +649 | +14 | -56 | -208 | 1.05 / 1.04 |
| Inevitability | 2130 | +135 | +127 | -35 | +134 | -52 | 0.63 / 0.63 |
| Supremacy | 2068 | -284 | +705 | +190 | -180 | -166 | 1.00 / 1.00 |
| Wisdom | 2041 | -305 | +757 | +213 | -205 | -162 | 0.73 / 0.74 |
| Rage | 2020 | -318 | +736 | +129 | -225 | -225 | 0.59 / 0.59 |
| Stability | 2018 | -264 | +491 | +275 | -387 | -226 | 0.62 / 0.62 |
| Influence | 1766 | +157 | +186 | +146 | -16 | -246 | 0.75 / 0.75 |
| Pain | 1723 (e) | -329 (e) | +927 | +258 | -261 (e) | -218 | 1.00 / 1.00 |
| Pursuit | 1704 | -243 | +832 | +244 | -244 | -267 | 0.78 / 0.78 |
| Zeal | 1673 | -192 | +583 | +151 | -169 | -170 | 0.73 / 0.72 |
| Retribution | 1582 | -477 | +871 | +306 | -415 | -211 | 0.50 / 0.50 |
| Devotion | 1484 | +289 | +12 | +118 | +158 | -49 | 0.34 / 0.34 |
| Strife | 1417 | +67 | +6 | -11 | -9 | -97 | 0.58 / 0.58 |
| Grace | 1411 | +144 | +85 | +182 | -50 | -255 | 0.60 / 0.60 |
| Momentum | 1404 | -590 | +524 | +86 | -358 | +56 | 0.65 / 0.65 |
| Fate | 1219 (e) | -72 (e) | +921 | +624 | -389 (e) | -305 (e) | 0.63 / 0.63 |
| Furor | 1212 | +38 | +191 | +136 | -82 | -128 | 0.46 / 0.47 |
| Fluidity | 1079 | +34 | +56 | +175 | -88 | -148 | 1.00 / 1.00 |
| Corruption | 1032 | -35 | +231 | +272 | -161 | -230 | 0.86 / 0.86 |
| Impulse | 820 (e) | -101 (e) | +179 | +253 | -229 (e) | -189 (e) | 0.62 / 0.62 |

