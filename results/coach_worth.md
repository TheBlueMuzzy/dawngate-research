# Coach table (a): item worth / price per shaper and goal (Sim 2.0 step g)

Made by `tools/coach_tables.py` from results/vim_values_g.json (worth on today's sim, his own curve).
- **Efficiency** = (the item's stats at the shop's vim rates + what its passive is measured to be worth for him) / price.
  Over the curve (a bargain for him) above 1.10, under (overpriced for him) below 0.90.
- One column per goal: each goal weighs the judges its own way (duel / gank / kill / clear Health / reach), so the same item can be a bargain in one goal and overpriced in another.
- **Passive by judge** = vim of the passive alone (item minus its stats), mean of 9:00 / 15:00 / 25:00. No clear-speed judge (Muzzy: clear speed only matters for the first back).
- `pool` = in his basic-build pool (data/item_pools.json).
- **Worth at 25:00: bought then / bought at 9:00** (g review): the goal columns read each moment's item as bought at that moment, so an item that grows after you buy it (kill stacks: Strife, Decay, Prosperity) looks poor there. This column reads it at the last moment (25:00 on his curve) twice: bought at 25:00, and bought at the first moment (9:00). A bigger second number = it grows.

## Basko

| Item | Price | Stats % | Basic build (basko_basic) | Basic build: worth at 25:00, bought then / bought at 9:00 | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.22 over | 0.94 / 0.94 | 1216 / 1806 / 3318 / 0 | yes |
| Destruction | 3000 | 60% | 1.21 over | 1.50 / 1.50 | 1380 / 2732 / 3171 / 0 | yes |
| Divinity | 3300 | 86% | 1.12 over | 1.47 / 1.47 | 358 / 1542 / 243 / 0 | yes |
| Preservation | 2700 | 61% | 1.08 on | 0.77 / 0.77 | 1009 / 1853 / 2041 / 0 | yes |
| Judgement | 2700 | 85% | 1.08 on | 1.11 / 1.11 | 641 / 746 / 711 / 0 | yes |
| Dominance | 3600 | 83% | 1.03 on | 1.33 / 1.33 | 329 / 1294 / 1318 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 0.99 on | 0.96 / 0.96 | -59 / 0 / -925 / 0 | yes |
| Justice | 3300 | 76% | 0.98 on | 1.07 / 1.07 | 793 / 850 / 1714 / 0 | yes |
| Hostility | 3000 | 64% | 0.94 on | 0.85 / 0.85 | 1001 / 1024 / 1500 / 0 | yes |
| Resonance | 3300 | 86% | 0.94 on | 0.89 / 0.89 | 418 / 132 / 389 / 0 | - |
| Ambition | 2700 | 86% | 0.94 on | 0.88 / 0.88 | 449 / 15 / 402 / 0 | yes |
| Finesse | 3000 | 60% | 0.90 under | 0.94 / 0.94 | 1620 / 382 / 2485 / 0 | yes |
| Potency | 3000 | 80% | 0.89 under | 0.80 / 0.80 | 428 / 176 / 203 / 0 | yes |
| Wisdom | 3000 | 60% | 0.88 under | 0.88 / 0.88 | 827 / 1051 / 1762 / 0 | yes |
| Equilibrium | 2700 | 78% | 0.86 under | 0.92 / 0.92 | 525 / 0 / -388 / 0 | yes |
| Vengeance | 3000 | 62% | 0.86 under | 0.70 / 0.70 | 686 / 963 / 1591 / 0 | yes |
| Vibrance | 2700 | 87% | 0.85 under | 0.80 / 0.80 | -140 / 16 / -373 / 0 | yes |
| Creation | 2400 | 85% | 0.84 under | 0.82 / 0.82 | -150 / 116 / -388 / 0 | yes |
| Passion | 3000 | 75% | 0.84 under | 0.84 / 0.84 | 493 / 100 / 0 / 0 | yes |
| Adamance | 3000 | 65% | 0.83 under | 0.75 / 0.75 | 510 / 726 / 887 / 0 | yes |
| Glory | 2700 | 52% | 0.83 under | 0.57 / 0.57 | 850 / 1043 / 1440 / 0 | yes |
| Ruin | 3000 | 60% | 0.83 under | 0.78 / 0.78 | 1183 / 367 / 1567 / 0 | yes |
| Rebirth | 3300 | 70% | 0.82 under | 0.85 / 0.85 | 936 / 0 / -375 / 0 | yes |
| Chaos | 2700 | 78% | 0.82 under | 0.73 / 0.73 | -51 / 310 / 825 / 0 | - |
| Corruption | 2100 | 86% | 0.80 under | 0.74 / 0.74 | -259 / 0 / -795 / 0 | yes |
| Betrayal | 3300 | 56% | 0.80 under | 0.70 / 0.70 | 1254 / 524 / 2378 / 0 | yes |
| Decay | 2700 | 63% | 0.79 under | 0.69 / 0.89 | 788 / 174 / 1239 / 0 | yes |
| Voracity | 3000 | 65% | 0.79 under | 0.80 / 0.80 | 834 / 77 / 890 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Rampancy | 2400 | 46% | 0.75 under | 0.64 / 0.64 | 1028 / 533 / 1351 / 0 | yes |
| Valor | 3000 | 43% | 0.74 under | 0.70 / 0.70 | 2020 / 78 / 1770 / 0 | yes |
| Defiance | 3000 | 60% | 0.73 under | 0.68 / 0.68 | 906 / 0 / 2424 / 0 | yes |
| Order | 2100 | 64% | 0.72 under | 0.70 / 0.70 | 260 / 120 / -440 / 0 | yes |
| Zeal | 2700 | 59% | 0.72 under | 0.91 / 0.91 | 852 / -78 / 2766 / 0 | yes |
| Influence | 2700 | 75% | 0.72 under | 0.70 / 0.70 | -184 / 0 / -375 / 0 | yes |
| Subjugation | 3000 | 64% | 0.69 under | 0.69 / 0.69 | 322 / 35 / -205 / 0 | yes |
| Rage | 2400 | 50% | 0.69 under | 0.84 / 0.84 | 1000 / 0 / 1703 / 0 | yes |
| Momentum | 2700 | 65% | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.64 under | 0.65 / 0.65 | 61 / 0 / -206 / 0 | yes |
| Empathy | 3000 | 65% | 0.62 under | 0.59 / 0.59 | -174 / 0 / -524 / 0 | - |
| Oppression | 2700 | 56% | 0.62 under | 0.63 / 0.63 | 346 / 64 / 0 / 0 | - |
| Impulse | 2400 | 62% | 0.61 under | 0.59 / 0.59 | -78 / 0 / -833 / 0 | yes |
| Grace | 2400 | 60% | 0.61 under | 0.60 / 0.60 | 9 / 0 / -209 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 0.58 / 0.85 | 1 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.57 under | 0.51 / 0.51 | -317 / 0 / -293 / 0 | yes |
| Faith | 2700 | 43% | 0.55 under | 0.44 / 0.44 | 355 / 394 / -337 / 0 | yes |
| Inevitability | 3000 | 63% | 0.54 under | 0.44 / 0.44 | -638 / 0 / -901 / 0 | yes |
| Pestilence | 3000 | 62% | 0.51 under | 0.44 / 0.44 | -696 / 0 / -962 / 0 | - |
| Hope | 3000 | 43% | 0.50 under | 0.55 / 0.55 | 472 / 0 / -337 / 0 | yes |
| Retribution | 2400 | 50% | 0.46 under | 0.44 / 0.44 | -192 / 0 / -663 / 0 | yes |
| Furor | 3000 | 38% | 0.44 under | 0.41 / 0.41 | 215 / 197 / 203 / 0 | yes |
| Insight | 3300 | 32% | 0.42 under | 0.39 / 0.39 | 508 / 217 / 919 / 0 | - |
| Harmony | 2700 | 46% | 0.41 under | 0.36 / 0.36 | -341 / 0 / -293 / 0 | - |
| Duress | 2700 | 39% | 0.39 under | 0.39 / 0.39 | 23 / 0 / -391 / 0 | - |
| Prosperity | 3300 | 41% | 0.38 under | 0.35 / 0.50 | -220 / 0 / -337 / 0 | yes |
| Devotion | 2400 | 34% | 0.29 under | 0.25 / 0.25 | -261 / 0 / -440 / 0 | yes |

## Petrus

| Item | Price | Stats % | Armor Bruiser (petrus_armor) | Scaling (petrus_scaling) | Burst (petrus_burst) | Basic build (petrus_basic) | Basic build: worth at 25:00, bought then / bought at 9:00 | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.16 over | 1.16 over | 1.35 over | 1.16 over | 1.17 / 1.17 | 606 / 2059 / 2198 / 0 | yes |
| Judgement | 2700 | 85% | 1.04 on | 1.04 on | 1.25 over | 1.04 on | 1.02 / 1.02 | 1035 / 119 / 1857 / 0 | yes |
| Destruction | 3000 | 60% | 1.02 on | 1.02 on | 1.57 over | 1.02 on | 0.79 / 0.79 | 1779 / 1077 / 4857 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 1.00 on | 1.00 on | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 1.00 on | 1.00 on | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 1.00 on | 1.00 on | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Divinity | 3300 | 86% | 0.97 on | 0.97 on | 1.17 over | 0.97 on | 0.93 / 0.93 | 698 / 121 / 1797 / 0 | yes |
| Ambition | 2700 | 86% | 0.97 on | 0.97 on | 1.17 over | 0.97 on | 1.05 / 1.05 | 660 / 28 / 1462 / 0 | yes |
| Rebirth | 3300 | 70% | 0.93 on | 0.93 on | 0.76 under | 0.93 on | 0.96 / 0.96 | 1702 / 0 / 0 / 0 | yes |
| Creation | 2400 | 85% | 0.92 on | 0.92 on | 0.88 under | 0.92 on | 0.95 / 0.95 | 164 / 227 / 0 / 0 | yes |
| Equilibrium | 2700 | 78% | 0.92 on | 0.92 on | 0.82 under | 0.92 on | 1.00 / 1.00 | 869 / 0 / 0 / 0 | yes |
| Vibrance | 2700 | 87% | 0.92 on | 0.92 on | 0.89 under | 0.92 on | 0.91 / 0.91 | 219 / 38 / 0 / 0 | yes |
| Dominance | 3600 | 83% | 0.90 under | 0.90 under | 1.05 on | 0.90 under | 0.89 / 0.89 | 340 / 173 / 1381 / 0 | yes |
| Passion | 3000 | 75% | 0.89 under | 0.89 under | 0.80 under | 0.89 under | 0.89 / 0.89 | 812 / 142 / 0 / 0 | yes |
| Potency | 3000 | 80% | 0.89 under | 0.89 under | 1.18 over | 0.89 under | 0.74 / 0.74 | 435 / 173 / 2055 / 0 | yes |
| Chaos | 2700 | 78% | 0.89 under | 0.89 under | 1.24 over | 0.89 under | 0.90 / 0.90 | -205 / 858 / 2140 / 0 | - |
| Rampancy | 2400 | 46% | 0.88 under | 0.88 under | 1.03 on | 0.88 under | 0.91 / 0.91 | 776 / 1505 / 1824 / 0 | yes |
| Vengeance | 3000 | 62% | 0.87 under | 0.87 under | 1.02 on | 0.87 under | 0.80 / 0.80 | 437 / 1243 / 1682 / 0 | - |
| Decay | 2700 | 63% | 0.87 under | 0.87 under | 1.23 over | 0.87 under | 0.78 / 0.90 | 1185 / 250 / 2841 / 0 | yes |
| Hostility | 3000 | 64% | 0.86 under | 0.86 under | 1.26 over | 0.86 under | 0.76 / 0.76 | 1043 / 424 / 3247 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0.86 under | 0.86 under | 0.86 under | 0.86 / 0.86 | 0 / 0 / 0 / 0 | yes |
| Resonance | 3300 | 86% | 0.86 under | 0.86 under | 0.89 under | 0.86 under | 0.80 / 0.80 | -141 / 91 / 170 / 0 | - |
| Preservation | 2700 | 61% | 0.85 under | 0.85 under | 1.39 over | 0.85 under | 0.93 / 0.93 | 646 / 824 / 3652 / 0 | yes |
| Glory | 2700 | 52% | 0.84 under | 0.84 under | 1.18 over | 0.84 under | 0.65 / 0.65 | 902 / 1079 / 2802 / 0 | yes |
| Order | 2100 | 64% | 0.84 under | 0.84 under | 0.72 under | 0.84 under | 0.90 / 0.90 | 611 / 341 / 0 / 0 | yes |
| Faith | 2700 | 43% | 0.83 under | 0.83 under | 0.59 under | 0.83 under | 0.86 / 0.86 | 1382 / 1083 / 0 / 0 | yes |
| Finesse | 3000 | 60% | 0.82 under | 0.82 under | 0.91 on | 0.82 under | 0.89 / 0.89 | 429 / 1046 / 1216 / 0 | - |
| Justice | 3300 | 76% | 0.81 under | 0.81 under | 0.85 under | 0.81 under | 0.79 / 0.79 | 236 / 175 / 446 / 0 | yes |
| Ruin | 3000 | 60% | 0.80 under | 0.80 under | 0.92 on | 0.80 under | 0.83 / 0.83 | 301 / 1076 / 1329 / 0 | - |
| Betrayal | 3300 | 56% | 0.80 under | 0.80 under | 0.79 under | 0.80 under | 0.80 / 0.80 | 663 / 1086 / 830 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0.78 under | 0.78 under | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Subjugation | 3000 | 64% | 0.78 under | 0.78 under | 0.68 under | 0.78 under | 0.82 / 0.82 | 866 / 67 / 0 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0.78 under | 0.78 under | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Adamance | 3000 | 65% | 0.76 under | 0.76 under | 0.84 under | 0.76 under | 0.91 / 0.91 | 188 / 533 / 810 / 0 | yes |
| Wisdom | 3000 | 60% | 0.75 under | 0.75 under | 1.16 over | 0.75 under | 0.72 / 0.72 | 802 / 228 / 3060 / 0 | yes |
| Defiance | 3000 | 60% | 0.75 under | 0.75 under | 1.10 on | 0.75 under | 0.77 / 0.77 | 1029 / 0 / 2716 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0.75 under | 0.75 under | 0.75 under | 0.75 / 0.75 | 0 / 0 / 0 / 0 | yes |
| Valor | 3000 | 43% | 0.75 under | 0.75 under | 0.83 under | 0.75 under | 0.60 / 0.60 | 1564 / 545 / 1724 / 0 | yes |
| Rage | 2400 | 50% | 0.73 under | 0.73 under | 1.29 over | 0.73 under | 0.91 / 0.91 | 1260 / 0 / 3483 / 0 | yes |
| Zeal | 2700 | 59% | 0.72 under | 0.72 under | 1.03 on | 0.72 under | 0.55 / 0.55 | 408 / 365 / 2085 / 0 | - |
| Voracity | 3000 | 65% | 0.71 under | 0.71 under | 0.67 under | 0.71 under | 0.67 / 0.67 | 270 / 109 / 0 / 0 | - |
| Empathy | 3000 | 65% | 0.65 under | 0.65 under | 0.65 under | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0.65 under | 0.65 under | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | yes |
| Inevitability | 3000 | 63% | 0.63 under | 0.63 under | 0.63 under | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.63 under | 0.63 under | 0.63 under | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | - |
| Impulse | 2400 | 62% | 0.62 under | 0.62 under | 0.62 under | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0.62 under | 0.62 under | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0.62 under | 0.62 under | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | - |
| Grace | 2400 | 60% | 0.60 under | 0.60 under | 0.60 under | 0.60 under | 0.60 / 0.60 | 0 / 0 / 0 / 0 | yes |
| Oppression | 2700 | 56% | 0.60 under | 0.60 under | 0.57 under | 0.60 under | 0.62 / 0.62 | 182 / 85 / 0 / 0 | - |
| Hope | 3000 | 43% | 0.59 under | 0.59 under | 0.48 under | 0.59 under | 0.68 / 0.68 | 1038 / 0 / 0 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 0.58 under | 0.58 under | 0.58 under | 0.58 / 1.06 | 1 / 0 / 0 / 0 | yes |
| Furor | 3000 | 38% | 0.51 under | 0.51 under | 0.43 under | 0.51 under | 0.58 / 0.58 | 597 / 282 / 0 / 0 | - |
| Retribution | 2400 | 50% | 0.50 under | 0.50 under | 0.50 under | 0.50 under | 0.50 / 0.50 | 0 / 0 / 0 / 0 | yes |
| Harmony | 2700 | 46% | 0.46 under | 0.46 under | 0.46 under | 0.46 under | 0.46 / 0.46 | 0 / 0 / 0 / 0 | - |
| Insight | 3300 | 32% | 0.45 under | 0.45 under | 0.39 under | 0.45 under | 0.47 / 0.47 | 616 / 331 / 148 / 0 | - |
| Prosperity | 3300 | 41% | 0.42 under | 0.42 under | 0.41 under | 0.42 under | 0.42 / 0.64 | 54 / 0 / 0 / 0 | yes |
| Duress | 2700 | 39% | 0.39 under | 0.39 under | 0.39 under | 0.39 under | 0.39 / 0.39 | 0 / 0 / 0 / 0 | - |
| Devotion | 2400 | 34% | 0.34 under | 0.34 under | 0.34 under | 0.34 under | 0.34 / 0.34 | 0 / 0 / 0 / 0 | yes |

## Salous

| Item | Price | Stats % | Basic build (salous_basic) | Basic build: worth at 25:00, bought then / bought at 9:00 | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.14 over | 1.17 / 1.17 | 1007 / 1530 / 1828 / 0 | yes |
| Judgement | 2700 | 85% | 1.06 on | 1.02 / 1.02 | 693 / 596 / 535 / 0 | yes |
| Preservation | 2700 | 61% | 1.04 on | 1.07 / 1.07 | 878 / 1749 / 1895 / 0 | yes |
| Resonance | 3300 | 86% | 1.02 on | 1.00 / 1.00 | 523 / 678 / 1026 / 0 | - |
| Supremacy | 2700 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Finesse | 3000 | 60% | 1.00 on | 1.00 / 1.00 | 1249 / 1437 / 1706 / 0 | yes |
| Ambition | 2700 | 86% | 0.98 on | 0.96 / 0.96 | 693 / 54 / 456 / 0 | yes |
| Destruction | 3000 | 60% | 0.98 on | 0.89 / 0.89 | 1361 / 1201 / 2296 / 0 | yes |
| Ruin | 3000 | 60% | 0.98 on | 0.92 / 0.92 | 1182 / 1372 / 1983 / 0 | yes |
| Justice | 3300 | 76% | 0.94 on | 0.97 / 0.97 | 703 / 682 / 1603 / 0 | yes |
| Chaos | 2700 | 78% | 0.93 on | 0.93 / 0.93 | 461 / 458 / 1126 / 0 | - |
| Hostility | 3000 | 64% | 0.93 on | 0.79 / 0.79 | 875 / 1059 / 1935 / 0 | yes |
| Creation | 2400 | 85% | 0.93 on | 0.96 / 0.96 | 166 / 239 / 0 / 0 | yes |
| Vengeance | 3000 | 62% | 0.92 on | 0.95 / 0.95 | 1153 / 922 / 1652 / 0 | yes |
| Dominance | 3600 | 83% | 0.92 on | 0.95 / 0.95 | 470 / 253 / 1179 / 0 | yes |
| Equilibrium | 2700 | 78% | 0.92 on | 0.97 / 0.97 | 878 / 0 / 0 / 0 | yes |
| Vibrance | 2700 | 87% | 0.92 on | 0.91 / 0.91 | 207 / 77 / 0 / 0 | yes |
| Rampancy | 2400 | 46% | 0.91 on | 1.05 / 1.05 | 1299 / 1145 / 1952 / 0 | yes |
| Betrayal | 3300 | 56% | 0.91 on | 0.88 / 0.88 | 1176 / 1397 / 1187 / 0 | yes |
| Divinity | 3300 | 86% | 0.90 on | 0.87 / 0.87 | 193 / 83 / 474 / 0 | yes |
| Glory | 2700 | 52% | 0.89 under | 0.83 / 0.83 | 1257 / 1000 / 2004 / 0 | yes |
| Potency | 3000 | 80% | 0.89 under | 0.93 / 0.93 | 434 / 144 / 810 / 0 | yes |
| Rebirth | 3300 | 70% | 0.89 under | 0.91 / 0.91 | 1398 / 0 / 0 / 0 | yes |
| Adamance | 3000 | 65% | 0.87 under | 1.00 / 1.00 | 644 / 822 / 544 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0.86 / 0.86 | 0 / 0 / 0 / 0 | yes |
| Order | 2100 | 64% | 0.84 under | 0.95 / 0.95 | 531 / 406 / 0 / 0 | yes |
| Wisdom | 3000 | 60% | 0.81 under | 0.76 / 0.76 | 628 / 824 / 1067 / 0 | yes |
| Voracity | 3000 | 65% | 0.80 under | 0.78 / 0.78 | 958 / 82 / 857 / 0 | yes |
| Passion | 3000 | 75% | 0.80 under | 0.79 / 0.79 | 230 / 109 / 0 / 0 | yes |
| Zeal | 2700 | 59% | 0.80 under | 0.83 / 0.83 | 1095 / 160 / 1574 / 0 | yes |
| Faith | 2700 | 43% | 0.80 under | 0.83 / 0.83 | 1234 / 1020 / 0 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Decay | 2700 | 63% | 0.78 under | 0.78 / 0.87 | 539 / 368 / 566 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Subjugation | 3000 | 64% | 0.76 under | 0.78 / 0.78 | 716 / 73 / 0 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0.75 / 0.75 | 0 / 0 / 0 / 0 | yes |
| Valor | 3000 | 43% | 0.74 under | 0.76 / 0.76 | 1898 / 199 / 620 / 0 | yes |
| Defiance | 3000 | 60% | 0.68 under | 0.68 / 0.68 | 518 / 0 / 428 / 0 | yes |
| Empathy | 3000 | 65% | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | yes |
| Inevitability | 3000 | 63% | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Impulse | 2400 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Rage | 2400 | 50% | 0.62 under | 0.77 / 0.77 | 662 / 0 / 926 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | - |
| Grace | 2400 | 60% | 0.60 under | 0.60 / 0.60 | 0 / 0 / 0 / 0 | yes |
| Oppression | 2700 | 56% | 0.60 under | 0.62 / 0.62 | 158 / 101 / 0 / 0 | - |
| Strife | 2400 | 58% | 0.58 under | 0.58 / 1.26 | 1 / 0 / 0 / 0 | yes |
| Hope | 3000 | 43% | 0.56 under | 0.63 / 0.63 | 856 / 0 / 0 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0.50 / 0.50 | 0 / 0 / 0 / 0 | yes |
| Furor | 3000 | 38% | 0.47 under | 0.51 / 0.51 | 423 / 156 / 906 / 0 | yes |
| Harmony | 2700 | 46% | 0.46 under | 0.46 / 0.46 | 0 / 0 / 0 / 0 | - |
| Prosperity | 3300 | 41% | 0.41 under | 0.41 / 0.59 | 47 / 0 / 0 / 0 | yes |
| Insight | 3300 | 32% | 0.41 under | 0.44 / 0.44 | 556 / 136 / 872 / 0 | - |
| Duress | 2700 | 39% | 0.39 under | 0.39 / 0.39 | 0 / 0 / 0 / 0 | - |
| Devotion | 2400 | 34% | 0.34 under | 0.34 / 0.34 | 0 / 0 / 0 / 0 | yes |

## Freia

| Item | Price | Stats % | On-hit sustain (example goal) (freia_onhit) | Basic build (freia_basic) | Basic build: worth at 25:00, bought then / bought at 9:00 | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|---|---|
| Ambition | 2700 | 86% | 1.04 on | 1.03 on | 0.98 / 0.98 | 887 / 148 / 285 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Conquest | 2700 | 72% | 0.96 on | 1.00 on | 0.98 / 0.98 | 928 / 762 / 1010 / 0 | yes |
| Potency | 3000 | 80% | 0.91 on | 0.99 on | 0.91 / 0.91 | 565 / 689 / 393 / 0 | - |
| Judgement | 2700 | 85% | 1.05 on | 0.98 on | 1.17 / 1.17 | 726 / 47 / 2024 / 0 | yes |
| Equilibrium | 2700 | 78% | 1.06 on | 0.95 on | 1.06 / 1.06 | 1044 / 0 / 0 / 0 | yes |
| Creation | 2400 | 85% | 0.96 on | 0.92 on | 0.96 / 0.96 | 140 / 260 / 0 / 0 | yes |
| Resonance | 3300 | 86% | 0.90 under | 0.92 on | 0.96 / 0.96 | 336 / 48 / 490 / 0 | yes |
| Dominance | 3600 | 83% | 0.94 on | 0.91 on | 0.88 / 0.88 | 550 / 27 / 863 / 0 | yes |
| Vibrance | 2700 | 87% | 0.91 on | 0.90 on | 0.91 / 0.91 | 134 / 49 / 0 / 0 | yes |
| Justice | 3300 | 76% | 0.88 under | 0.88 under | 0.87 / 0.87 | 662 / 207 / 2001 / 0 | yes |
| Order | 2100 | 64% | 0.88 under | 0.87 under | 0.97 / 0.97 | 639 / 414 / 0 / 0 | yes |
| Divinity | 3300 | 86% | 0.87 under | 0.86 under | 0.87 / 0.87 | 5 / 9 / 0 / 0 | - |
| Corruption | 2100 | 86% | 0.86 under | 0.86 under | 0.86 / 0.86 | 0 / 0 / 0 / 0 | yes |
| Destruction | 3000 | 60% | 0.90 under | 0.85 under | 0.92 / 0.92 | 1326 / 370 / 3853 / 0 | yes |
| Rebirth | 3300 | 70% | 0.89 under | 0.84 under | 0.88 / 0.88 | 1072 / 0 / 0 / 0 | yes |
| Chaos | 2700 | 78% | 0.61 under | 0.84 under | 0.88 / 0.88 | 299 / 81 / 1498 / 0 | yes |
| Finesse | 3000 | 60% | 0.89 under | 0.83 under | 0.81 / 0.81 | 1296 / 281 / 1023 / 0 | yes |
| Passion | 3000 | 75% | 0.83 under | 0.83 under | 0.81 / 0.81 | 412 / 154 / 0 / 0 | - |
| Faith | 2700 | 43% | 0.66 under | 0.82 under | 0.82 / 0.82 | 1084 / 1298 / 0 / 0 | yes |
| Vengeance | 3000 | 62% | 0.66 under | 0.81 under | 0.83 / 0.83 | 824 / 514 / 937 / 0 | yes |
| Ruin | 3000 | 60% | 0.90 under | 0.81 under | 0.85 / 0.85 | 1212 / 233 / 1120 / 0 | yes |
| Impulse | 2400 | 62% | 0.62 under | 0.81 under | 0.92 / 0.92 | 0 / 1013 / 0 / 0 | yes |
| Hostility | 3000 | 64% | 0.80 under | 0.79 under | 0.76 / 0.76 | 678 / 321 / 1245 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Subjugation | 3000 | 64% | 0.88 under | 0.78 under | 0.81 / 0.81 | 839 / 111 / 0 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Preservation | 2700 | 61% | 0.75 under | 0.77 under | 0.69 / 0.69 | 549 / 443 / 1245 / 0 | yes |
| Valor | 3000 | 43% | 0.79 under | 0.77 under | 0.71 / 0.71 | 1843 / 435 / 1559 / 0 | yes |
| Betrayal | 3300 | 56% | 0.80 under | 0.77 under | 0.69 / 0.69 | 1093 / 453 / 1373 / 0 | yes |
| Rampancy | 2400 | 46% | 1.07 on | 0.76 under | 0.83 / 0.83 | 1025 / 614 / 1969 / 0 | yes |
| Voracity | 3000 | 65% | 0.77 under | 0.76 under | 0.74 / 0.74 | 612 / 111 / 0 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0.75 under | 0.75 / 0.75 | 0 / 0 / 0 / 0 | yes |
| Glory | 2700 | 52% | 0.45 under | 0.73 under | 0.71 / 0.71 | 655 / 621 / 1032 / 0 | yes |
| Decay | 2700 | 63% | 0.17 under | 0.72 under | 0.69 / 0.82 | 349 / 202 / 1245 / 0 | yes |
| Adamance | 3000 | 65% | 0.69 under | 0.72 under | 0.71 / 0.71 | 259 / 189 / 0 / 0 | yes |
| Wisdom | 3000 | 60% | 0.76 under | 0.71 under | 0.85 / 0.85 | 576 / 155 / 2024 / 0 | yes |
| Rage | 2400 | 50% | 0.77 under | 0.67 under | 0.86 / 0.86 | 936 / 0 / 2769 / 0 | yes |
| Empathy | 3000 | 65% | 0.65 under | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | yes |
| Oppression | 2700 | 56% | 0.68 under | 0.63 under | 0.64 / 0.64 | 365 / 112 / 0 / 0 | - |
| Inevitability | 3000 | 63% | 0.63 under | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.40 under | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | - |
| Zeal | 2700 | 59% | 0.72 under | 0.62 under | 0.65 / 0.65 | 140 / 0 / -168 / 0 | yes |
| Grace | 2400 | 60% | 0.60 under | 0.60 under | 0.60 / 0.60 | 0 / 0 / 0 / 0 | yes |
| Hope | 3000 | 43% | 0.66 under | 0.59 under | 0.69 / 0.69 | 1038 / 0 / 0 / 0 | yes |
| Strife | 2400 | 58% | 0.14 under | 0.58 under | 0.58 / 0.94 | 1 / 0 / 0 / 0 | yes |
| Defiance | 3000 | 60% | 0.67 under | 0.53 under | 0.47 / 0.47 | -473 / 0 / -1381 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0.50 under | 0.50 / 0.50 | 0 / 0 / 0 / 0 | yes |
| Furor | 3000 | 38% | 0.53 under | 0.47 under | 0.48 / 0.48 | 400 / 176 / 682 / 0 | yes |
| Harmony | 2700 | 46% | 0.46 under | 0.46 under | 0.46 / 0.46 | 0 / 0 / 0 / 0 | - |
| Insight | 3300 | 32% | 0.45 under | 0.44 under | 0.41 / 0.41 | 464 / 434 / 686 / 0 | - |
| Prosperity | 3300 | 41% | 0.59 under | 0.42 under | 0.42 / 0.67 | 50 / 0 / 0 / 0 | yes |
| Duress | 2700 | 39% | 0.39 under | 0.39 under | 0.39 / 0.39 | 0 / 0 / 0 / 0 | yes |
| Devotion | 2400 | 34% | 0.34 under | 0.34 under | 0.34 / 0.34 | 0 / 0 / 0 / 0 | yes |

## Desecrator

| Item | Price | Stats % | Basic build (desecrator_basic) | Basic build: worth at 25:00, bought then / bought at 9:00 | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|---|
| Destruction | 3000 | 60% | 1.25 over | 1.54 / 1.54 | 1529 / 2865 / 5316 / 0 | yes |
| Conquest | 2700 | 72% | 1.07 on | 1.22 / 1.22 | 795 / 1291 / 1777 / 0 | yes |
| Creation | 2400 | 85% | 1.00 on | 1.24 / 1.24 | 201 / 637 / 0 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Finesse | 3000 | 60% | 0.98 on | 1.23 / 1.23 | 1256 / 1308 / 2998 / 0 | yes |
| Chaos | 2700 | 78% | 0.98 on | 1.04 / 1.04 | 841 / 386 / 1545 / 0 | - |
| Glory | 2700 | 52% | 0.97 on | 0.85 / 0.85 | 821 / 1947 / 2069 / 0 | yes |
| Resonance | 3300 | 86% | 0.97 on | 0.99 / 0.99 | 348 / 422 / 1180 / 0 | - |
| Dominance | 3600 | 83% | 0.97 on | 0.91 / 0.91 | 180 / 896 / 939 / 0 | yes |
| Vengeance | 3000 | 62% | 0.96 on | 0.88 / 0.88 | 736 / 1607 / 1669 / 0 | yes |
| Ruin | 3000 | 60% | 0.94 on | 1.18 / 1.18 | 1168 / 1142 / 2030 / 0 | yes |
| Valor | 3000 | 43% | 0.94 on | 0.90 / 0.90 | 2246 / 1180 / 1347 / 0 | yes |
| Ambition | 2700 | 86% | 0.92 on | 0.91 / 0.91 | 304 / 33 / 49 / 0 | yes |
| Divinity | 3300 | 86% | 0.92 on | 0.90 / 0.90 | 51 / 337 / 50 / 0 | yes |
| Oppression | 2700 | 56% | 0.91 on | 0.92 / 0.92 | 768 / 1392 / 1230 / 0 | yes |
| Equilibrium | 2700 | 78% | 0.91 on | 0.87 / 0.87 | 793 / 0 / 0 / 0 | yes |
| Vibrance | 2700 | 87% | 0.91 on | 0.89 / 0.89 | 159 / 29 / 0 / 0 | yes |
| Preservation | 2700 | 61% | 0.90 on | 0.76 / 0.76 | 863 / 902 / 1648 / 0 | yes |
| Faith | 2700 | 43% | 0.90 under | 1.23 / 1.23 | 1062 / 1814 / 0 / 0 | yes |
| Justice | 3300 | 76% | 0.89 under | 1.03 / 1.03 | 165 / 808 / 1206 / 0 | yes |
| Judgement | 2700 | 85% | 0.89 under | 0.88 / 0.88 | 146 / 60 / 437 / 0 | yes |
| Zeal | 2700 | 59% | 0.88 under | 0.83 / 0.83 | 1091 / 659 / 2665 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0.86 / 0.86 | 0 / 0 / 0 / 0 | yes |
| Order | 2100 | 64% | 0.85 under | 0.92 / 0.92 | 611 / 390 / 0 / 0 | yes |
| Hostility | 3000 | 64% | 0.84 under | 0.82 / 0.82 | 1011 / 352 / 2739 / 0 | yes |
| Rebirth | 3300 | 70% | 0.84 under | 0.82 / 0.82 | 1070 / 0 / 0 / 0 | yes |
| Decay | 2700 | 63% | 0.83 under | 0.83 / 0.91 | 981 / 267 / 2538 / 0 | yes |
| Betrayal | 3300 | 56% | 0.82 under | 0.78 / 0.78 | 1040 / 891 / 2747 / 0 | yes |
| Voracity | 3000 | 65% | 0.82 under | 0.84 / 0.84 | 943 / 198 / 1084 / 0 | yes |
| Adamance | 3000 | 65% | 0.81 under | 0.75 / 0.75 | 490 / 603 / 50 / 0 | yes |
| Potency | 3000 | 80% | 0.80 under | 0.80 / 0.80 | 0 / 0 / 0 / 0 | yes |
| Rampancy | 2400 | 46% | 0.79 under | 0.83 / 0.83 | 772 / 1010 / 2092 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Passion | 3000 | 75% | 0.78 under | 0.78 / 0.78 | 201 / 16 / 0 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Wisdom | 3000 | 60% | 0.76 under | 0.87 / 0.87 | 957 / 107 / 2453 / 0 | yes |
| Subjugation | 3000 | 64% | 0.75 under | 0.77 / 0.77 | 663 / 97 / 0 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0.75 / 0.75 | 0 / 0 / 0 / 0 | yes |
| Defiance | 3000 | 60% | 0.74 under | 0.76 / 0.76 | 916 / 0 / 2407 / 0 | yes |
| Rage | 2400 | 50% | 0.69 under | 0.88 / 0.88 | 1053 / 0 / 2670 / 0 | yes |
| Empathy | 3000 | 65% | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | yes |
| Inevitability | 3000 | 63% | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Impulse | 2400 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | - |
| Hope | 3000 | 43% | 0.61 under | 0.73 / 0.73 | 1214 / 0 / 0 / 0 | yes |
| Grace | 2400 | 60% | 0.60 under | 0.60 / 0.60 | 0 / 0 / 0 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 0.58 / 1.24 | 2 / 0 / 0 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0.50 / 0.50 | 0 / 0 / 0 / 0 | yes |
| Insight | 3300 | 32% | 0.47 under | 0.39 / 0.39 | 424 / 671 / 1016 / 0 | - |
| Furor | 3000 | 38% | 0.47 under | 0.51 / 0.51 | 426 / 126 / 443 / 0 | yes |
| Harmony | 2700 | 46% | 0.46 under | 0.46 / 0.46 | 0 / 0 / 0 / 0 | - |
| Prosperity | 3300 | 41% | 0.41 under | 0.41 / 0.67 | 46 / 0 / 0 / 0 | yes |
| Duress | 2700 | 39% | 0.39 under | 0.39 / 0.39 | 0 / 0 / 0 / 0 | - |
| Devotion | 2400 | 34% | 0.34 under | 0.34 / 0.34 | 0 / 0 / 0 / 0 | yes |

## Viridian

| Item | Price | Stats % | Basic build (viridian_basic) | Basic build: worth at 25:00, bought then / bought at 9:00 | Passive: duel / gank / kill / reach | pool |
|---|---|---|---|---|---|---|
| Conquest | 2700 | 72% | 1.37 over | 1.06 / 1.06 | 1353 / 2563 / 2172 / 0 | yes |
| Destruction | 3000 | 60% | 1.18 over | 0.86 / 0.86 | 1564 / 2358 / 4353 / 0 | yes |
| Potency | 3000 | 80% | 1.05 on | 1.34 / 1.34 | 393 / 1289 / 1352 / 0 | yes |
| Equilibrium | 2700 | 78% | 1.05 on | 1.08 / 1.08 | 1631 / 0 / 0 / 0 | yes |
| Judgement | 2700 | 85% | 1.03 on | 0.95 / 0.95 | 760 / 355 / 1253 / 0 | yes |
| Creation | 2400 | 85% | 1.02 on | 1.00 / 1.00 | 819 / 79 / 0 / 0 | yes |
| Ambition | 2700 | 86% | 1.01 on | 1.05 / 1.05 | 882 / 46 / 168 / 0 | yes |
| Supremacy | 2700 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Pain | 2400 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Fluidity | 2100 | 100% | 1.00 on | 1.00 / 1.00 | 0 / 0 / 0 / 0 | yes |
| Glory | 2700 | 52% | 1.00 on | 0.87 / 0.87 | 1557 / 1345 / 2965 / 0 | yes |
| Vengeance | 3000 | 62% | 0.99 on | 0.78 / 0.78 | 1647 / 857 / 2299 / 0 | yes |
| Rebirth | 3300 | 70% | 0.96 on | 0.97 / 0.97 | 1983 / 0 / 0 / 0 | yes |
| Justice | 3300 | 76% | 0.96 on | 1.27 / 1.27 | 287 / 1210 / 1642 / 0 | yes |
| Dominance | 3600 | 83% | 0.96 on | 1.12 / 1.12 | 379 / 623 / 1458 / 0 | yes |
| Vibrance | 2700 | 87% | 0.93 on | 0.91 / 0.91 | 317 / 18 / 0 / 0 | yes |
| Divinity | 3300 | 86% | 0.91 on | 0.91 / 0.91 | 281 / 46 / 265 / 0 | yes |
| Resonance | 3300 | 86% | 0.90 on | 0.89 / 0.89 | 172 / 112 / 567 / 0 | - |
| Order | 2100 | 64% | 0.90 on | 0.86 / 0.86 | 1000 / 219 / 0 / 0 | yes |
| Finesse | 3000 | 60% | 0.90 on | 0.76 / 0.76 | 1210 / 822 / 1708 / 0 | yes |
| Betrayal | 3300 | 56% | 0.89 under | 0.76 / 0.76 | 1544 / 930 / 1944 / 0 | yes |
| Adamance | 3000 | 65% | 0.89 under | 0.80 / 0.80 | 963 / 646 / 0 / 0 | yes |
| Preservation | 2700 | 61% | 0.89 under | 0.73 / 0.73 | 745 / 922 / 508 / 0 | yes |
| Chaos | 2700 | 78% | 0.88 under | 0.84 / 0.84 | 456 / 155 / 1233 / 0 | - |
| Passion | 3000 | 75% | 0.87 under | 0.89 / 0.89 | 797 / 17 / 0 / 0 | yes |
| Ruin | 3000 | 60% | 0.87 under | 0.83 / 0.83 | 1542 / 277 / 2601 / 0 | yes |
| Corruption | 2100 | 86% | 0.86 under | 0.86 / 0.86 | 0 / 0 / 0 / 0 | yes |
| Voracity | 3000 | 65% | 0.84 under | 0.79 / 0.79 | 1263 / 28 / 194 / 0 | yes |
| Subjugation | 3000 | 64% | 0.83 under | 0.83 / 0.83 | 1214 / 43 / 0 / 0 | yes |
| Hostility | 3000 | 64% | 0.81 under | 0.62 / 0.62 | 990 / 134 / 1119 / 0 | yes |
| Faith | 2700 | 43% | 0.80 under | 0.66 / 0.66 | 1783 / 514 / 0 / 0 | yes |
| Assimilation | 3000 | 78% | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Pursuit | 2700 | 78% | 0.78 under | 0.78 / 0.78 | 0 / 0 / 0 / 0 | yes |
| Defiance | 3000 | 60% | 0.77 under | 0.78 / 0.78 | 1144 / 0 / 2440 / 0 | yes |
| Valor | 3000 | 43% | 0.77 under | 0.70 / 0.70 | 2163 / 93 / 638 / 0 | yes |
| Rampancy | 2400 | 46% | 0.76 under | 0.84 / 0.84 | 963 / 685 / 1532 / 0 | yes |
| Decay | 2700 | 63% | 0.75 under | 0.58 / 0.66 | 754 / -1 / 795 / 0 | yes |
| Influence | 2700 | 75% | 0.75 under | 0.75 / 0.75 | 0 / 0 / 0 / 0 | yes |
| Wisdom | 3000 | 60% | 0.73 under | 0.58 / 0.58 | 600 / 314 / 627 / 0 | yes |
| Zeal | 2700 | 59% | 0.72 under | 0.74 / 0.74 | 805 / 0 / 486 / 0 | yes |
| Empathy | 3000 | 65% | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | - |
| Momentum | 2700 | 65% | 0.65 under | 0.65 / 0.65 | 0 / 0 / 0 / 0 | yes |
| Inevitability | 3000 | 63% | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Fate | 3000 | 63% | 0.63 under | 0.63 / 0.63 | 0 / 0 / 0 / 0 | yes |
| Hope | 3000 | 43% | 0.63 under | 0.66 / 0.66 | 1318 / 0 / 0 / 0 | yes |
| Impulse | 2400 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Stability | 2400 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | yes |
| Pestilence | 3000 | 62% | 0.62 under | 0.62 / 0.62 | 0 / 0 / 0 / 0 | - |
| Grace | 2400 | 60% | 0.60 under | 0.60 / 0.60 | 0 / 0 / 0 / 0 | yes |
| Oppression | 2700 | 56% | 0.60 under | 0.60 / 0.60 | 211 / 48 / 0 / 0 | - |
| Rage | 2400 | 50% | 0.59 under | 0.61 / 0.61 | 484 / 0 / 1356 / 0 | yes |
| Strife | 2400 | 58% | 0.58 under | 0.58 / 0.92 | 2 / 0 / 0 / 0 | yes |
| Retribution | 2400 | 50% | 0.50 under | 0.50 / 0.50 | 0 / 0 / 0 / 0 | yes |
| Insight | 3300 | 32% | 0.48 under | 0.37 / 0.37 | 282 / 897 / 391 / 0 | - |
| Harmony | 2700 | 46% | 0.46 under | 0.46 / 0.46 | 0 / 0 / 0 / 0 | - |
| Furor | 3000 | 38% | 0.46 under | 0.46 / 0.46 | 365 / 160 / 220 / 0 | yes |
| Prosperity | 3300 | 41% | 0.42 under | 0.42 / 0.63 | 101 / 0 / 0 / 0 | yes |
| Duress | 2700 | 39% | 0.39 under | 0.39 / 0.39 | 0 / 0 / 0 / 0 | - |
| Devotion | 2400 | 34% | 0.34 under | 0.34 / 0.34 | 0 / 0 / 0 / 0 | yes |

