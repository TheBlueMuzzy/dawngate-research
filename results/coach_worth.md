# Coach table (a): item worth / price per shaper and goal (Sim 2.0 step g)

Made by `tools/coach_tables.py` from results/vim_values_g.json (worth on today's sim, his own curve).
- **Efficiency** = (the item's stats at the shop's vim rates + what its passive is measured to be worth for him) / price.
  Over the curve (a bargain for him) above 1.10, under (overpriced for him) below 0.90.
- One column per goal: each goal weighs the judges its own way (duel / gank / kill / clear Health / reach), so the same item can be a bargain in one goal and overpriced in another.
- **Passive by judge** = vim of the passive alone (item minus its stats), mean of 9:00 / 15:00 / 25:00. No clear-speed judge (Muzzy: clear speed only matters for the first back).
- `pool` = in his basic-build pool (data/item_pools.json).

## Basko

| Item | Price | Stats % | Basic build (basko_basic) | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.32 over | 1441 / 2196 / 4548 / 0 | yes |
| Destruction | 3000 | 60% | 1.25 over | 1090 / 3316 / 4030 / 0 | yes |
| Resonance | 3300 | 86% | 1.13 over | 505 / 1485 / 1349 / 0 | - |
| Divinity | 3300 | 86% | 1.09 on | 304 / 1398 / 66 / 0 | yes |
| Preservation | 2700 | 61% | 1.09 on | 1296 / 1607 / 1684 / 0 | yes |
| Dominance | 3600 | 83% | 1.07 on | 315 / 1629 / 1496 / 0 | yes |
| Judgement | 2700 | 85% | 1.03 on | 292 / 778 / 1700 / 0 | yes |
| Ambition | 2700 | 86% | 1.02 on | 671 / 275 / 384 / 0 | yes |
| Hostility | 3000 | 64% | 1.00 on | 966 / 1491 / 2281 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Justice | 3300 | 76% | 0.99 on | 811 / 951 / 1317 / 0 | yes |
| Fluidity | 2100 | 100% | 0.96 on | -165 / 0 / -234 / 0 | yes |
| Finesse | 3000 | 60% | 0.94 on | 1711 / 582 / 3579 / 0 | yes |
| Potency | 3000 | 80% | 0.94 on | 355 / 588 / 414 / 0 | yes |
| Wisdom | 3000 | 60% | 0.90 on | 582 / 1461 / 2547 / 0 | yes |
| Chaos | 2700 | 78% | 0.88 under | 182 / 452 / 1158 / 0 | - |
| Ruin | 3000 | 60% | 0.88 under | 1348 / 537 / 2097 / 0 | yes |
| Betrayal | 3300 | 56% | 0.87 under | 1491 / 811 / 1977 / 0 | yes |
| Decay | 2700 | 63% | 0.85 under | 1185 / 186 / 1479 / 0 | yes |
| Corruption | 2100 | 86% | 0.85 under | -24 / 0 / 79 / 0 | yes |
| Zeal | 2700 | 59% | 0.85 under | 1179 / 394 / 1472 / 0 | yes |
| Vibrance | 2700 | 87% | 0.85 under | -182 / 16 / -1127 / 0 | yes |
| Equilibrium | 2700 | 78% | 0.85 under | 416 / 0 / -1079 / 0 | yes |
| Creation | 2400 | 85% | 0.83 under | -191 / 105 / -1079 / 0 | yes |
| Passion | 3000 | 75% | 0.83 under | 447 / 100 / 0 / 0 | yes |
| Rebirth | 3300 | 70% | 0.81 under | 874 / 0 / -1114 / 0 | yes |
| Voracity | 3000 | 65% | 0.81 under | 979 / 81 / 1322 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Adamance | 3000 | 65% | 0.76 under | 572 / 148 / 272 / 0 | yes |
| Valor | 3000 | 43% | 0.75 under | 2050 / 72 / 1081 / 0 | yes |
| Vengeance | 3000 | 62% | 0.74 under | 530 / 327 / 1012 / 0 | yes |
| Glory | 2700 | 52% | 0.74 under | 766 / 572 / 1342 / 0 | yes |
| Rampancy | 2400 | 46% | 0.73 under | 1054 / 397 / 1586 / 0 | yes |
| Order | 2100 | 64% | 0.72 under | 267 / 110 / -943 / 0 | yes |
| Subjugation | 3000 | 64% | 0.71 under | 456 / 34 / -1127 / 0 | yes |
| Rage | 2400 | 50% | 0.70 under | 1102 / 0 / 2632 / 0 | yes |
| Influence | 2700 | 75% | 0.70 under | -286 / 0 / -1114 / 0 | yes |
| Momentum | 2700 | 65% | 0.65 under | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.64 under | 59 / 0 / -235 / 0 | yes |
| Defiance | 3000 | 60% | 0.63 under | 219 / 0 / 1482 / 0 | yes |
| Empathy | 3000 | 65% | 0.61 under | -282 / 0 / -795 / 0 | - |
| Oppression | 2700 | 56% | 0.61 under | 256 / 52 / 48 / 0 | - |
| Impulse | 2400 | 62% | 0.60 under | -143 / 0 / -897 / 0 | yes |
| Grace | 2400 | 60% | 0.60 under | -26 / 0 / -523 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 2 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.56 under | -328 / 0 / -1096 / 0 | yes |
| Pestilence | 3000 | 62% | 0.54 under | -493 / 0 / -1032 / 0 | - |
| Hope | 3000 | 43% | 0.54 under | 714 / 0 / -943 / 0 | yes |
| Faith | 2700 | 43% | 0.54 under | 318 / 366 / -943 / 0 | yes |
| Inevitability | 3000 | 63% | 0.53 under | -668 / 0 / -767 / 0 | yes |
| Furor | 3000 | 38% | 0.45 under | 360 / 99 / 430 / 0 | yes |
| Retribution | 2400 | 50% | 0.43 under | -387 / 0 / -1081 / 0 | yes |
| Insight | 3300 | 32% | 0.42 under | 637 / 87 / 700 / 0 | - |
| Harmony | 2700 | 46% | 0.41 under | -308 / 0 / -1096 / 0 | - |
| Duress | 2700 | 39% | 0.39 under | 19 / 0 / -498 / 0 | - |
| Prosperity | 3300 | 41% | 0.38 under | -202 / 0 / -943 / 0 | yes |
| Devotion | 2400 | 34% | 0.28 under | -338 / 0 / -943 / 0 | yes |

## Petrus

| Item | Price | Stats % | Armor Bruiser (petrus_armor) | Scaling (petrus_scaling) | Burst (petrus_burst) | Basic build (petrus_basic) | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.19 over | 1.19 over | 1.38 over | 1.19 over | 844 / 1990 / 2318 / 0 | yes |
| Judgement | 2700 | 85% | 1.11 over | 1.11 over | 1.21 over | 1.11 over | 1461 / 101 / 1514 / 0 | yes |
| Destruction | 3000 | 60% | 1.06 on | 1.06 on | 1.53 over | 1.06 on | 2198 / 943 / 4569 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 1.00 on | 1.00 on | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 1.00 on | 1.00 on | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 1.00 on | 1.00 on | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Divinity | 3300 | 86% | 0.97 on | 0.97 on | 1.24 over | 0.97 on | 673 / 121 / 2232 / 0 | yes |
| Ambition | 2700 | 86% | 0.97 on | 0.97 on | 0.89 under | 0.97 on | 622 / 26 / 8 / 0 | yes |
| Chaos | 2700 | 78% | 0.95 on | 0.95 on | 1.16 over | 0.95 on | 282 / 748 / 1618 / 0 | - |
| Equilibrium | 2700 | 78% | 0.94 on | 0.94 on | 0.82 under | 0.94 on | 1013 / 0 / 0 / 0 | yes |
| Creation | 2400 | 85% | 0.94 on | 0.94 on | 0.89 under | 0.94 on | 245 / 246 / 0 / 0 | yes |
| Potency | 3000 | 80% | 0.94 on | 0.94 on | 1.00 on | 0.94 on | 755 / 173 / 921 / 0 | yes |
| Passion | 3000 | 75% | 0.94 on | 0.94 on | 0.82 under | 0.94 on | 798 / 465 / 0 / 0 | yes |
| Vibrance | 2700 | 87% | 0.93 on | 0.93 on | 0.89 under | 0.93 on | 267 / 40 / 0 / 0 | yes |
| Rebirth | 3300 | 70% | 0.92 on | 0.92 on | 0.76 under | 0.92 on | 1680 / 0 / 0 / 0 | yes |
| Rampancy | 2400 | 46% | 0.92 on | 0.92 on | 1.14 over | 0.92 on | 950 / 1536 / 2244 / 0 | yes |
| Resonance | 3300 | 86% | 0.91 on | 0.91 on | 0.93 on | 0.91 on | 246 / 122 / 343 / 0 | - |
| Decay | 2700 | 63% | 0.91 on | 0.91 on | 0.98 on | 0.91 on | 1539 / 175 / 1414 / 0 | yes |
| Dominance | 3600 | 83% | 0.90 on | 0.90 on | 1.11 over | 0.90 on | 377 / 183 / 1839 / 0 | yes |
| Vengeance | 3000 | 62% | 0.90 on | 0.90 on | 1.06 on | 0.90 on | 733 / 1181 / 1909 / 0 | - |
| Ruin | 3000 | 60% | 0.90 under | 0.90 under | 0.99 on | 0.90 under | 1134 / 884 / 1618 / 0 | - |
| Hostility | 3000 | 64% | 0.89 under | 0.89 under | 1.19 over | 0.89 under | 1370 / 347 / 2779 / 0 | yes |
| Order | 2100 | 64% | 0.88 under | 0.88 under | 0.73 under | 0.88 under | 735 / 359 / 0 / 0 | yes |
| Preservation | 2700 | 61% | 0.87 under | 0.87 under | 1.18 over | 0.87 under | 789 / 800 / 2491 / 0 | yes |
| Justice | 3300 | 76% | 0.87 under | 0.87 under | 1.01 on | 0.87 under | 664 / 180 / 1410 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0.86 under | 0.86 under | 0.86 under | 0 / 0 / 0 / 0 | yes |
| Glory | 2700 | 52% | 0.85 under | 0.85 under | 1.26 over | 0.85 under | 926 / 1098 / 3200 / 0 | yes |
| Faith | 2700 | 43% | 0.85 under | 0.85 under | 0.60 under | 0.85 under | 1394 / 1167 / 0 / 0 | yes |
| Finesse | 3000 | 60% | 0.84 under | 0.84 under | 0.94 on | 0.84 under | 823 / 812 / 1460 / 0 | - |
| Betrayal | 3300 | 56% | 0.81 under | 0.81 under | 0.84 under | 0.81 under | 793 / 1056 / 1099 / 0 | yes |
| Valor | 3000 | 43% | 0.81 under | 0.81 under | 0.93 on | 0.81 under | 2042 / 490 / 2222 / 0 | yes |
| Subjugation | 3000 | 64% | 0.79 under | 0.79 under | 0.69 under | 0.79 under | 947 / 73 / 0 / 0 | yes |
| Rage | 2400 | 50% | 0.78 under | 0.78 under | 1.26 over | 0.78 under | 1531 / 0 / 3290 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0.78 under | 0.78 under | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Wisdom | 3000 | 60% | 0.78 under | 0.78 under | 1.05 on | 0.78 under | 1071 / 154 / 2337 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0.78 under | 0.78 under | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Zeal | 2700 | 59% | 0.77 under | 0.77 under | 1.01 on | 0.77 under | 729 / 369 / 1871 / 0 | - |
| Adamance | 3000 | 65% | 0.77 under | 0.77 under | 0.88 under | 0.77 under | 272 / 520 / 1077 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0.75 under | 0.75 under | 0.75 under | 0 / 0 / 0 / 0 | yes |
| Defiance | 3000 | 60% | 0.72 under | 0.72 under | 1.00 on | 0.72 under | 845 / 0 / 2179 / 0 | yes |
| Voracity | 3000 | 65% | 0.72 under | 0.72 under | 0.67 under | 0.72 under | 316 / 132 / 0 / 0 | - |
| Empathy | 3000 | 65% | 0.65 under | 0.65 under | 0.65 under | 0.65 under | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0.65 under | 0.65 under | 0.65 under | 0 / 0 / 0 / 0 | yes |
| Inevitability | 3000 | 63% | 0.63 under | 0.63 under | 0.63 under | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.63 under | 0.63 under | 0.63 under | 0.63 under | 0 / 0 / 0 / 0 | - |
| Impulse | 2400 | 62% | 0.62 under | 0.62 under | 0.62 under | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0.62 under | 0.62 under | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0.62 under | 0.62 under | 0.62 under | 0 / 0 / 0 / 0 | - |
| Oppression | 2700 | 56% | 0.61 under | 0.61 under | 0.57 under | 0.61 under | 232 / 88 / 0 / 0 | - |
| Grace | 2400 | 60% | 0.60 under | 0.60 under | 0.60 under | 0.60 under | 0 / 0 / 0 / 0 | yes |
| Hope | 3000 | 43% | 0.60 under | 0.60 under | 0.48 under | 0.60 under | 1142 / 0 / 0 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 0.58 under | 0.58 under | 0.58 under | 2 / 0 / 0 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0.50 under | 0.50 under | 0.50 under | 0 / 0 / 0 / 0 | yes |
| Harmony | 2700 | 46% | 0.46 under | 0.46 under | 0.46 under | 0.46 under | 0 / 0 / 0 / 0 | - |
| Furor | 3000 | 38% | 0.44 under | 0.44 under | 0.45 under | 0.44 under | 109 / 286 / 250 / 0 | - |
| Prosperity | 3300 | 41% | 0.42 under | 0.42 under | 0.41 under | 0.42 under | 66 / 0 / 0 / 0 | yes |
| Insight | 3300 | 32% | 0.40 under | 0.40 under | 0.45 under | 0.40 under | 276 / 331 / 634 / 0 | - |
| Duress | 2700 | 39% | 0.39 under | 0.39 under | 0.39 under | 0.39 under | 0 / 0 / 0 / 0 | - |
| Devotion | 2400 | 34% | 0.34 under | 0.34 under | 0.34 under | 0.34 under | 0 / 0 / 0 / 0 | yes |

## Salous

| Item | Price | Stats % | Basic build (salous_basic) | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.19 over | 1250 / 1613 / 2031 / 0 | yes |
| Preservation | 2700 | 61% | 1.03 on | 1064 / 1488 / 2192 / 0 | yes |
| Resonance | 3300 | 86% | 1.02 on | 551 / 647 / 848 / 0 | - |
| Destruction | 3000 | 60% | 1.02 on | 1738 / 1089 / 3709 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Ruin | 3000 | 60% | 0.99 on | 1532 / 1136 / 1707 / 0 | yes |
| Judgement | 2700 | 85% | 0.98 on | 507 / 290 / 894 / 0 | yes |
| Finesse | 3000 | 60% | 0.98 on | 1470 / 1115 / 1528 / 0 | yes |
| Ambition | 2700 | 86% | 0.98 on | 675 / 67 / 144 / 0 | yes |
| Equilibrium | 2700 | 78% | 0.96 on | 1103 / 0 / 0 / 0 | yes |
| Creation | 2400 | 85% | 0.96 on | 173 / 409 / 0 / 0 | yes |
| Justice | 3300 | 76% | 0.96 on | 724 / 755 / 1267 / 0 | yes |
| Potency | 3000 | 80% | 0.94 on | 849 / 105 / 881 / 0 | yes |
| Betrayal | 3300 | 56% | 0.94 on | 1350 / 1443 / 1613 / 0 | yes |
| Voracity | 3000 | 65% | 0.93 on | 1339 / 559 / 1453 / 0 | yes |
| Vibrance | 2700 | 87% | 0.93 on | 237 / 74 / 0 / 0 | yes |
| Hostility | 3000 | 64% | 0.91 on | 1018 / 788 / 1690 / 0 | yes |
| Dominance | 3600 | 83% | 0.91 on | 281 / 316 / 716 / 0 | yes |
| Rebirth | 3300 | 70% | 0.91 on | 1550 / 0 / 0 / 0 | yes |
| Divinity | 3300 | 86% | 0.90 under | 223 / 19 / 0 / 0 | yes |
| Chaos | 2700 | 78% | 0.88 under | 333 / 293 / 1278 / 0 | - |
| Vengeance | 3000 | 62% | 0.88 under | 981 / 783 / 2066 / 0 | yes |
| Rampancy | 2400 | 46% | 0.87 under | 1229 / 983 / 1914 / 0 | yes |
| Faith | 2700 | 43% | 0.86 under | 1256 / 1388 / 0 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0 / 0 / 0 / 0 | yes |
| Order | 2100 | 64% | 0.85 under | 600 / 387 / 0 / 0 | yes |
| Glory | 2700 | 52% | 0.84 under | 1137 / 804 / 1772 / 0 | yes |
| Adamance | 3000 | 65% | 0.84 under | 512 / 756 / 699 / 0 | yes |
| Decay | 2700 | 63% | 0.81 under | 960 / 158 / 1470 / 0 | yes |
| Zeal | 2700 | 59% | 0.81 under | 869 / 446 / 1716 / 0 | yes |
| Wisdom | 3000 | 60% | 0.81 under | 929 / 474 / 1350 / 0 | yes |
| Subjugation | 3000 | 64% | 0.80 under | 917 / 138 / 0 / 0 | yes |
| Passion | 3000 | 75% | 0.80 under | 197 / 128 / 0 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0 / 0 / 0 / 0 | yes |
| Valor | 3000 | 43% | 0.72 under | 1723 / 197 / 642 / 0 | yes |
| Rage | 2400 | 50% | 0.68 under | 961 / 0 / 2107 / 0 | yes |
| Empathy | 3000 | 65% | 0.65 under | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0 / 0 / 0 / 0 | yes |
| Inevitability | 3000 | 63% | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Impulse | 2400 | 62% | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0 / 0 / 0 / 0 | - |
| Oppression | 2700 | 56% | 0.61 under | 222 / 133 / 0 / 0 | - |
| Grace | 2400 | 60% | 0.60 under | 0 / 0 / 0 / 0 | yes |
| Defiance | 3000 | 60% | 0.60 under | 0 / 0 / 276 / 0 | yes |
| Hope | 3000 | 43% | 0.59 under | 1058 / 0 / 0 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 2 / 0 / 0 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0 / 0 / 0 / 0 | yes |
| Furor | 3000 | 38% | 0.48 under | 486 / 173 / 715 / 0 | yes |
| Harmony | 2700 | 46% | 0.46 under | 0 / 0 / 0 / 0 | - |
| Insight | 3300 | 32% | 0.45 under | 773 / 193 / 1256 / 0 | - |
| Prosperity | 3300 | 41% | 0.42 under | 72 / 0 / 0 / 0 | yes |
| Duress | 2700 | 39% | 0.39 under | 0 / 0 / 0 / 0 | - |
| Devotion | 2400 | 34% | 0.34 under | 0 / 0 / 0 / 0 | yes |

## Freia

| Item | Price | Stats % | On-hit sustain (example goal) (freia_onhit) | Basic build (freia_basic) | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.00 on | 1.03 on | 1111 / 751 / 1002 / 0 | yes |
| Ambition | 2700 | 86% | 1.01 on | 1.01 on | 786 / 145 / 230 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Judgement | 2700 | 85% | 0.99 on | 0.95 on | 568 / 46 / 2439 / 0 | yes |
| Potency | 3000 | 80% | 0.90 on | 0.95 on | 462 / 565 / 399 / 0 | - |
| Equilibrium | 2700 | 78% | 1.03 on | 0.93 on | 947 / 0 / 0 / 0 | yes |
| Chaos | 2700 | 78% | 0.81 under | 0.92 on | 731 / 147 / 2519 / 0 | yes |
| Creation | 2400 | 85% | 0.94 on | 0.92 on | 118 / 236 / 0 / 0 | yes |
| Resonance | 3300 | 86% | 0.88 under | 0.92 on | 302 / 78 / 476 / 0 | yes |
| Vibrance | 2700 | 87% | 0.91 on | 0.91 on | 146 / 46 / 0 / 0 | yes |
| Divinity | 3300 | 86% | 0.86 under | 0.86 under | 4 / 9 / 0 / 0 | - |
| Order | 2100 | 64% | 0.85 under | 0.86 under | 598 / 442 / 0 / 0 | yes |
| Dominance | 3600 | 83% | 0.87 under | 0.86 under | 179 / 29 / 807 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0.86 under | 0 / 0 / 0 / 0 | yes |
| Justice | 3300 | 76% | 0.83 under | 0.85 under | 463 / 233 / 1879 / 0 | yes |
| Hostility | 3000 | 64% | 0.81 under | 0.84 under | 910 / 427 / 1178 / 0 | yes |
| Preservation | 2700 | 61% | 0.79 under | 0.82 under | 813 / 474 / 1178 / 0 | yes |
| Impulse | 2400 | 62% | 0.62 under | 0.81 under | 0 / 1026 / 0 / 0 | yes |
| Rebirth | 3300 | 70% | 0.85 under | 0.81 under | 857 / 0 / 0 / 0 | yes |
| Passion | 3000 | 75% | 0.79 under | 0.81 under | 245 / 172 / 0 / 0 | - |
| Finesse | 3000 | 60% | 0.88 under | 0.80 under | 1219 / 155 / 1132 / 0 | yes |
| Ruin | 3000 | 60% | 0.87 under | 0.80 under | 1106 / 212 / 774 / 0 | yes |
| Valor | 3000 | 43% | 0.79 under | 0.79 under | 1951 / 472 / 1571 / 0 | yes |
| Destruction | 3000 | 60% | 0.80 under | 0.79 under | 975 / 285 / 3987 / 0 | yes |
| Faith | 2700 | 43% | 0.61 under | 0.79 under | 957 / 1226 / 0 / 0 | yes |
| Decay | 2700 | 63% | 0.12 under | 0.79 under | 631 / 310 / 1178 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Vengeance | 3000 | 62% | 0.50 under | 0.78 under | 486 / 630 / 968 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Betrayal | 3300 | 56% | 0.79 under | 0.76 under | 1126 / 340 / 1241 / 0 | yes |
| Voracity | 3000 | 65% | 0.76 under | 0.76 under | 626 / 96 / 0 / 0 | yes |
| Subjugation | 3000 | 64% | 0.82 under | 0.76 under | 677 / 91 / 0 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0.75 under | 0 / 0 / 0 / 0 | yes |
| Rampancy | 2400 | 46% | 0.97 on | 0.74 under | 937 / 614 / 1998 / 0 | yes |
| Glory | 2700 | 52% | 0.45 under | 0.73 under | 629 / 630 / 1030 / 0 | yes |
| Wisdom | 3000 | 60% | 0.72 under | 0.71 under | 576 / 162 / 2439 / 0 | yes |
| Adamance | 3000 | 65% | 0.69 under | 0.70 under | 172 / 157 / 0 / 0 | yes |
| Rage | 2400 | 50% | 0.77 under | 0.67 under | 937 / 0 / 3156 / 0 | yes |
| Empathy | 3000 | 65% | 0.65 under | 0.65 under | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0.65 under | 0 / 0 / 0 / 0 | yes |
| Zeal | 2700 | 59% | 0.66 under | 0.64 under | 262 / 0 / 750 / 0 | yes |
| Oppression | 2700 | 56% | 0.62 under | 0.63 under | 369 / 106 / 0 / 0 | - |
| Inevitability | 3000 | 63% | 0.63 under | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.48 under | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0.62 under | 0 / 0 / 0 / 0 | - |
| Grace | 2400 | 60% | 0.60 under | 0.60 under | 0 / 0 / 0 / 0 | yes |
| Hope | 3000 | 43% | 0.67 under | 0.60 under | 1151 / 0 / 0 / 0 | yes |
| Strife | 2400 | 58% | 0.07 under | 0.58 under | 2 / 0 / 0 / 0 | yes |
| Defiance | 3000 | 60% | 0.71 under | 0.58 under | -130 / 0 / -915 / 0 | yes |
| Furor | 3000 | 38% | 0.47 under | 0.50 under | 433 / 358 / 660 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0.50 under | 0 / 0 / 0 / 0 | yes |
| Insight | 3300 | 32% | 0.44 under | 0.48 under | 626 / 570 / 679 / 0 | - |
| Harmony | 2700 | 46% | 0.46 under | 0.46 under | 0 / 0 / 0 / 0 | - |
| Prosperity | 3300 | 41% | 0.52 under | 0.42 under | 58 / 0 / 0 / 0 | yes |
| Duress | 2700 | 39% | 0.39 under | 0.39 under | 0 / 0 / 0 / 0 | yes |
| Devotion | 2400 | 34% | 0.34 under | 0.34 under | 0 / 0 / 0 / 0 | yes |

## Desecrator

| Item | Price | Stats % | Basic build (desecrator_basic) | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|
| Destruction | 3000 | 60% | 1.36 over | 1365 / 3743 / 4742 / 0 | yes |
| Conquest | 2700 | 72% | 1.25 over | 915 / 2267 / 1951 / 0 | yes |
| Justice | 3300 | 76% | 1.05 on | 372 / 1778 / 572 / 0 | yes |
| Resonance | 3300 | 86% | 1.04 on | 417 / 859 / 1270 / 0 | - |
| Supremacy | 2700 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Chaos | 2700 | 78% | 0.99 on | 425 / 885 / 1003 / 0 | - |
| Divinity | 3300 | 86% | 0.96 on | 146 / 553 / 372 / 0 | yes |
| Judgement | 2700 | 85% | 0.94 on | 484 / 83 / 797 / 0 | yes |
| Faith | 2700 | 43% | 0.94 on | 1235 / 1880 / 0 / 0 | yes |
| Ambition | 2700 | 86% | 0.94 on | 414 / 58 / 510 / 0 | yes |
| Equilibrium | 2700 | 78% | 0.93 on | 896 / 0 / 0 / 0 | yes |
| Glory | 2700 | 52% | 0.92 on | 876 / 1541 / 2512 / 0 | yes |
| Vengeance | 3000 | 62% | 0.91 on | 982 / 986 / 2821 / 0 | yes |
| Vibrance | 2700 | 87% | 0.91 on | 178 / 25 / 0 / 0 | yes |
| Creation | 2400 | 85% | 0.90 under | 185 / 75 / 0 / 0 | yes |
| Dominance | 3600 | 83% | 0.89 under | 155 / 270 / 1568 / 0 | yes |
| Finesse | 3000 | 60% | 0.88 under | 1067 / 819 / 2039 / 0 | yes |
| Zeal | 2700 | 59% | 0.87 under | 976 / 682 / 1674 / 0 | yes |
| Betrayal | 3300 | 56% | 0.86 under | 1178 / 1023 / 2867 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0 / 0 / 0 / 0 | yes |
| Rebirth | 3300 | 70% | 0.85 under | 1104 / 0 / 0 / 0 | yes |
| Order | 2100 | 64% | 0.84 under | 528 / 388 / 0 / 0 | yes |
| Preservation | 2700 | 61% | 0.82 under | 752 / 542 / 1553 / 0 | yes |
| Ruin | 3000 | 60% | 0.82 under | 1154 / 326 / 1826 / 0 | yes |
| Hostility | 3000 | 64% | 0.82 under | 739 / 456 / 1405 / 0 | yes |
| Potency | 3000 | 80% | 0.80 under | 0 / 0 / 0 / 0 | yes |
| Valor | 3000 | 43% | 0.80 under | 2232 / 238 / 1718 / 0 | yes |
| Oppression | 2700 | 56% | 0.79 under | 937 / 502 / 1739 / 0 | yes |
| Rampancy | 2400 | 46% | 0.79 under | 1084 / 712 / 2772 / 0 | yes |
| Passion | 3000 | 75% | 0.79 under | 250 / 16 / 0 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Adamance | 3000 | 65% | 0.77 under | 663 / 157 / 192 / 0 | yes |
| Voracity | 3000 | 65% | 0.77 under | 436 / 370 / 459 / 0 | yes |
| Decay | 2700 | 63% | 0.77 under | 494 / 342 / 1065 / 0 | yes |
| Subjugation | 3000 | 64% | 0.76 under | 730 / 63 / 0 / 0 | yes |
| Defiance | 3000 | 60% | 0.76 under | 1045 / 0 / 2484 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0 / 0 / 0 / 0 | yes |
| Wisdom | 3000 | 60% | 0.69 under | 446 / 134 / 946 / 0 | yes |
| Rage | 2400 | 50% | 0.66 under | 854 / 0 / 1508 / 0 | yes |
| Empathy | 3000 | 65% | 0.65 under | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0 / 0 / 0 / 0 | yes |
| Inevitability | 3000 | 63% | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Impulse | 2400 | 62% | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0 / 0 / 0 / 0 | - |
| Hope | 3000 | 43% | 0.61 under | 1179 / 0 / 0 / 0 | yes |
| Grace | 2400 | 60% | 0.60 under | 0 / 0 / 0 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 2 / 0 / 0 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0 / 0 / 0 / 0 | yes |
| Furor | 3000 | 38% | 0.47 under | 449 / 149 / 344 / 0 | yes |
| Harmony | 2700 | 46% | 0.46 under | 0 / 0 / 0 / 0 | - |
| Insight | 3300 | 32% | 0.44 under | 466 / 464 / 464 / 0 | - |
| Prosperity | 3300 | 41% | 0.42 under | 59 / 0 / 0 / 0 | yes |
| Duress | 2700 | 39% | 0.39 under | 0 / 0 / 0 / 0 | - |
| Devotion | 2400 | 34% | 0.34 under | 0 / 0 / 0 / 0 | yes |

## Viridian

| Item | Price | Stats % | Basic build (viridian_basic) | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.37 over | 1317 / 2606 / 2294 / 0 | yes |
| Destruction | 3000 | 60% | 1.35 over | 1944 / 3109 / 3676 / 0 | yes |
| Potency | 3000 | 80% | 1.08 on | 550 / 1337 / 1436 / 0 | yes |
| Judgement | 2700 | 85% | 1.08 on | 1096 / 267 / 1416 / 0 | yes |
| Ambition | 2700 | 86% | 1.07 on | 1123 / 161 / 1560 / 0 | yes |
| Equilibrium | 2700 | 78% | 1.04 on | 1606 / 0 / 0 / 0 | yes |
| Decay | 2700 | 63% | 1.03 on | 968 / 1448 / 42 / 0 | yes |
| Hostility | 3000 | 64% | 1.00 on | 908 / 1548 / 1323 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 0 / 0 / 0 / 0 | yes |
| Creation | 2400 | 85% | 0.99 on | 645 / 95 / 0 / 0 | yes |
| Rebirth | 3300 | 70% | 0.97 on | 2018 / 0 / 0 / 0 | yes |
| Wisdom | 3000 | 60% | 0.97 on | 812 / 1681 / 830 / 0 | yes |
| Resonance | 3300 | 86% | 0.97 on | 480 / 293 / 993 / 0 | - |
| Justice | 3300 | 76% | 0.93 on | 103 / 1185 / 670 / 0 | yes |
| Vibrance | 2700 | 87% | 0.92 on | 279 / -11 / 0 / 0 | yes |
| Finesse | 3000 | 60% | 0.92 on | 1814 / 314 / 2653 / 0 | yes |
| Ruin | 3000 | 60% | 0.91 on | 1814 / 301 / 3532 / 0 | yes |
| Order | 2100 | 64% | 0.91 on | 1030 / 242 / 0 / 0 | yes |
| Divinity | 3300 | 86% | 0.91 on | 298 / 55 / 0 / 0 | yes |
| Dominance | 3600 | 83% | 0.91 on | 545 / 64 / 994 / 0 | yes |
| Vengeance | 3000 | 62% | 0.91 on | 1479 / 466 / 3517 / 0 | yes |
| Passion | 3000 | 75% | 0.86 under | 750 / 20 / 0 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0 / 0 / 0 / 0 | yes |
| Chaos | 2700 | 78% | 0.85 under | 310 / 130 / 1118 / 0 | - |
| Glory | 2700 | 52% | 0.84 under | 1093 / 886 / 3221 / 0 | yes |
| Subjugation | 3000 | 64% | 0.84 under | 1315 / 31 / 0 / 0 | yes |
| Adamance | 3000 | 65% | 0.81 under | 896 / 208 / 657 / 0 | yes |
| Voracity | 3000 | 65% | 0.81 under | 1060 / 37 / 42 / 0 | yes |
| Faith | 2700 | 43% | 0.81 under | 1744 / 562 / 0 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Betrayal | 3300 | 56% | 0.78 under | 1187 / 428 / 3419 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0 / 0 / 0 / 0 | yes |
| Zeal | 2700 | 59% | 0.75 under | 949 / 0 / 1366 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0 / 0 / 0 / 0 | yes |
| Defiance | 3000 | 60% | 0.74 under | 916 / 0 / 821 / 0 | yes |
| Rampancy | 2400 | 46% | 0.74 under | 931 / 570 / 2433 / 0 | yes |
| Valor | 3000 | 43% | 0.74 under | 1956 / 84 / 1284 / 0 | yes |
| Preservation | 2700 | 61% | 0.71 under | 490 / 142 / 1001 / 0 | yes |
| Rage | 2400 | 50% | 0.68 under | 964 / 0 / 1789 / 0 | yes |
| Empathy | 3000 | 65% | 0.65 under | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0 / 0 / 0 / 0 | yes |
| Hope | 3000 | 43% | 0.64 under | 1404 / 0 / 0 / 0 | yes |
| Inevitability | 3000 | 63% | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.63 under | 0 / 0 / 0 / 0 | yes |
| Impulse | 2400 | 62% | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0 / 0 / 0 / 0 | - |
| Oppression | 2700 | 56% | 0.60 under | 243 / 53 / 0 / 0 | - |
| Grace | 2400 | 60% | 0.60 under | 0 / 0 / 0 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 2 / 0 / 0 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0 / 0 / 0 / 0 | yes |
| Furor | 3000 | 38% | 0.49 under | 556 / 176 / 581 / 0 | yes |
| Insight | 3300 | 32% | 0.48 under | 603 / 617 / 581 / 0 | - |
| Harmony | 2700 | 46% | 0.46 under | 0 / 0 / 0 / 0 | - |
| Prosperity | 3300 | 41% | 0.42 under | 76 / 0 / 0 / 0 | yes |
| Duress | 2700 | 39% | 0.39 under | 0 / 0 / 0 / 0 | - |
| Devotion | 2400 | 34% | 0.34 under | 0 / 0 / 0 / 0 | yes |

