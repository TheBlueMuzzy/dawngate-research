# Vim values per shaper (Sim 2.0 step b)

Made by `tools/sim2_picks.py --values` (method: `tools/search2.py` vim_values). Raw: `results/vim_values.json`.

- **What a number means:** the item (or passive) does in the fight what this much vim of plain stats does.
  Plain stats = the average legendary's stat mix at shop prices (Power 30, Haste 30, Mastery 60, Pen 40, Health 2, Armor 15, MR 10, Lifedrain 45 per 1%).
- **Fight value** = duel, gank and reach (how much sooner it reaches a fight) weighted 1 / 1 / 0.25 (the Armor and Scaling goals' weights). Moments: 9:00 (level 8, 0 vim of other items), 15:00 (level 11, 5700 vim of other items), 25:00 (level 16, 14250 vim of other items).
- **Passive** = item minus its own stats alone. **Worth / price** = passive vim / what the designers charge for the passive (item price - its stats at shop prices). Above 1 = a bargain for this shaper.
- Bought-early column: the passive at 25:00 if bought at the first moment (stacking items: Strife, Prosperity).
- **Vim curve** = (the item's stats at the vim rates + its passive's measured worth, mean over the moments) / its price: over above 1.10, under below 0.90. Each goal's own curve (its judge weights) is in results/sim2_picks.md.

## Basko

Stats, vim of fight value per 1000 vim spent on the stat (1000 = worth its price):

| Stat | 9:00 | 15:00 | 25:00 |
|---|---|---|---|
| Power | 1180 | 729 | 644 |
| Haste | 708 | 992 | 438 |
| Mastery | 455 | 555 | 615 |
| Penetration | 898 | 718 | 75 |
| Health | 1016 | 587 | 839 |
| Armor | 657 | 453 | 726 |
| MagicResist | 560 | 514 | 864 |
| Lifedrain_pct | 484 | 459 | 714 |
| MoveSpeed_pct | 1408 | 1965 | 5248 |

Items, highest passive worth / price first (passives priced under 100 vim at the end):

| Item | Price | Passive price | Passive vim 9:00 / 15:00 / 25:00 | Bought early, at 25:00 | Worth / price | Item vim at 25:00 | Vim curve |
|---|---|---|---|---|---|---|---|
| Conquest | 2700 | 750 | 2085 / 1506 / 1097 | 1097 | 2.08 | 4502 | 1.30 over |
| Resonance | 3300 | 450 | 389 / 28 / 2187 | 2187 | 1.93 | 3884 | 1.13 over |
| Divinity | 3300 | 450 | 43 / 368 / 1799 | 1799 | 1.64 | 3786 | 1.09 on |
| Destruction | 3000 | 1200 | 1680 / 1666 / 2421 | 2421 | 1.60 | 3790 | 1.24 over |
| Dominance | 3600 | 600 | 5 / 613 / 1886 | 1886 | 1.39 | 3922 | 1.06 on |
| Ambition | 2700 | 375 | 157 / 694 / 383 | 383 | 1.10 | 4042 | 1.01 on |
| Justice | 3300 | 800 | 767 / 897 / 938 | 938 | 1.08 | 4398 | 1.02 on |
| Preservation | 2700 | 1050 | 1022 / 898 / 1142 | 1142 | 0.97 | 2231 | 0.99 on |
| Finesse | 3000 | 1200 | 969 / 1122 / 868 | 868 | 0.82 | 1736 | 0.93 on |
| Hostility | 3000 | 1080 | 820 / 912 / 861 | 861 | 0.80 | 2244 | 0.93 on |
| Betrayal | 3300 | 1450 | 1049 / 1149 / 794 | 794 | 0.69 | 3848 | 0.86 under |
| Ruin | 3000 | 1200 | 748 / 1048 / 649 | 649 | 0.68 | 1659 | 0.87 under |
| Potency | 3000 | 600 | 359 / 107 / 733 | 733 | 0.67 | 1804 | 0.93 on |
| Zeal | 2700 | 1100 | 896 / -43 / 1274 | 1274 | 0.64 | 2206 | 0.85 under |
| Judgement | 2700 | 400 | 320 / 224 / 218 | 218 | 0.64 | 2326 | 0.95 on |
| Decay | 2700 | 1000 | 433 / 450 / 732 | 1408 | 0.54 | 1703 | 0.83 under |
| Valor | 3000 | 1700 | 789 / 914 / 1008 | 1008 | 0.53 | 2078 | 0.73 under |
| Chaos | 2700 | 600 | 479 / 476 / -79 | -79 | 0.49 | 974 | 0.89 under |
| Rampancy | 2400 | 1300 | 843 / 619 / 435 | 435 | 0.49 | 1311 | 0.72 under |
| Wisdom | 3000 | 1200 | 432 / 519 / 774 | 774 | 0.48 | 2143 | 0.79 under |
| Voracity | 3000 | 1050 | 462 / 490 / 534 | 534 | 0.47 | 2080 | 0.81 under |
| Glory | 2700 | 1300 | 1131 / 602 / 70 | 70 | 0.46 | 1063 | 0.74 under |
| Rage | 2400 | 1200 | 18 / 397 / 1011 | 1011 | 0.40 | 2050 | 0.70 under |
| Rebirth | 3300 | 1000 | 285 / 266 / 553 | 553 | 0.37 | 1654 | 0.81 under |
| Vengeance | 3000 | 1150 | 808 / 364 / 82 | 82 | 0.36 | 1529 | 0.76 under |
| Equilibrium | 2700 | 600 | 190 / 172 / 223 | 223 | 0.33 | 1288 | 0.85 under |
| Adamance | 3000 | 1050 | 385 / 163 / 456 | 456 | 0.32 | 1705 | 0.76 under |
| Passion | 3000 | 750 | 238 / 259 / 202 | 202 | 0.31 | 1957 | 0.83 under |
| Order | 2100 | 750 | 317 / 68 / 164 | 164 | 0.24 | 988 | 0.73 under |
| Subjugation | 3000 | 1075 | 240 / 129 / 330 | 330 | 0.22 | 3431 | 0.72 under |
| Faith | 2700 | 1550 | 722 / 178 / 83 | 83 | 0.21 | 1079 | 0.55 under |
| Hope | 3000 | 1700 | 170 / 152 / 672 | 672 | 0.19 | 1653 | 0.54 under |
| Insight | 3300 | 2250 | 117 / 424 / 331 | 331 | 0.13 | 826 | 0.41 under |
| Furor | 3000 | 1850 | 155 / 156 / 276 | 276 | 0.11 | 750 | 0.45 under |
| Oppression | 2700 | 1200 | 117 / 73 / 113 | 113 | 0.08 | 1444 | 0.59 under |
| Defiance | 3000 | 1200 | 403 / 80 / -208 | -208 | 0.08 | 950 | 0.63 under |
| Corruption | 2100 | 300 | 66 / -2 / -26 | -26 | 0.04 | 1056 | 0.86 under |
| Fate | 3000 | 1100 | 48 / -20 / 45 | 45 | 0.02 | 1470 | 0.64 under |
| Duress | 2700 | 1650 | 32 / -14 / 10 | 10 | 0.01 | 505 | 0.39 under |
| Strife | 2400 | 1000 | 1 / 1 / 0 | 983 | 0.00 | 1058 | 0.58 under |
| Pursuit | 2700 | 600 | 0 / 0 / 0 | 0 | 0.00 | 3070 | 0.78 under |
| Momentum | 2700 | 950 | 0 / 0 / 0 | 0 | 0.00 | 3082 | 0.65 under |
| Assimilation | 3000 | 650 | 0 / 0 / 0 | 0 | 0.00 | 2128 | 0.78 under |
| Grace | 2400 | 950 | 45 / -10 / -70 | -70 | -0.01 | 724 | 0.60 under |
| Prosperity | 3300 | 1950 | 10 / -150 / -127 | 681 | -0.05 | 746 | 0.38 under |
| Impulse | 2400 | 900 | -0 / 21 / -200 | -200 | -0.07 | 3026 | 0.60 under |
| Harmony | 2700 | 1450 | -0 / -201 / -210 | -210 | -0.09 | 2442 | 0.41 under |
| Devotion | 2400 | 1575 | -0 / -209 / -241 | -241 | -0.10 | 506 | 0.28 under |
| Creation | 2400 | 360 | 77 / -92 / -91 | -91 | -0.10 | 755 | 0.83 under |
| Empathy | 3000 | 1050 | 24 / -161 / -233 | -233 | -0.12 | 1215 | 0.61 under |
| Retribution | 2400 | 1200 | -1 / -22 / -440 | -440 | -0.13 | 616 | 0.44 under |
| Stability | 2400 | 900 | -0 / -189 / -248 | -248 | -0.16 | 2594 | 0.56 under |
| Pestilence | 3000 | 1150 | -30 / -101 / -489 | -489 | -0.18 | 843 | 0.55 under |
| Vibrance | 2700 | 340 | 94 / -111 / -171 | -171 | -0.18 | 2767 | 0.85 under |
| Influence | 2700 | 680 | -0 / -159 / -222 | -222 | -0.19 | 3466 | 0.70 under |
| Inevitability | 3000 | 1100 | 8 / -180 / -639 | -639 | -0.25 | 775 | 0.54 under |
| Supremacy | 2700 | 0 | 0 / 0 / 0 | 0 | - | 2069 | 1.00 on |
| Pain | 2400 | 0 | 0 / 0 / 0 | 0 | - | 1881 | 1.00 on |
| Fluidity | 2100 | 0 | 4 / -36 / -208 | -208 | - | 4334 | 0.96 on |

## Petrus

Stats, vim of fight value per 1000 vim spent on the stat (1000 = worth its price):

| Stat | 9:00 | 15:00 | 25:00 |
|---|---|---|---|
| Power | 758 | 1629 | 63 |
| Haste | 974 | 663 | 1628 |
| Mastery | 373 | 914 | 647 |
| Penetration | 824 | 1496 | 1727 |
| Health | 1346 | 835 | 1408 |
| Armor | 809 | 539 | 1283 |
| MagicResist | 763 | 658 | 1838 |
| Lifedrain_pct | 735 | 951 | 1887 |
| MoveSpeed_pct | 1670 | 1798 | 3951 |

Items, highest passive worth / price first (passives priced under 100 vim at the end):

| Item | Price | Passive price | Passive vim 9:00 / 15:00 / 25:00 | Bought early, at 25:00 | Worth / price | Item vim at 25:00 | Vim curve |
|---|---|---|---|---|---|---|---|
| Judgement | 2700 | 400 | 349 / 791 / 943 | 943 | 1.74 | 3299 | 1.11 over |
| Conquest | 2700 | 750 | 845 / 1491 / 1444 | 1444 | 1.68 | 3745 | 1.19 over |
| Destruction | 3000 | 1200 | 1534 / 1286 / 1367 | 1367 | 1.16 | 2952 | 1.06 on |
| Rampancy | 2400 | 1300 | 511 / 1778 / 1025 | 1025 | 0.85 | 2532 | 0.92 on |
| Divinity | 3300 | 450 | 379 / 423 / 257 | 257 | 0.78 | 2844 | 0.97 on |
| Ambition | 2700 | 375 | 155 / 345 / 365 | 365 | 0.77 | 2661 | 0.97 on |
| Chaos | 2700 | 600 | 247 / 687 / 439 | 439 | 0.76 | 2543 | 0.95 on |
| Decay | 2700 | 1000 | 810 / 673 / 802 | 1439 | 0.76 | 2727 | 0.91 on |
| Equilibrium | 2700 | 600 | 261 / 519 / 570 | 570 | 0.75 | 3038 | 0.94 on |
| Passion | 3000 | 750 | 352 / 907 / 425 | 425 | 0.75 | 2280 | 0.94 on |
| Ruin | 3000 | 1200 | 673 / 827 / 1190 | 1190 | 0.75 | 2608 | 0.90 under |
| Rebirth | 3300 | 1000 | 593 / 713 / 934 | 934 | 0.75 | 3559 | 0.92 on |
| Vengeance | 3000 | 1150 | 984 / 655 / 912 | 912 | 0.74 | 2560 | 0.90 on |
| Faith | 2700 | 1550 | 1099 / 1105 / 1211 | 1211 | 0.73 | 3098 | 0.85 under |
| Hostility | 3000 | 1080 | 995 / 508 / 787 | 787 | 0.71 | 2786 | 0.89 under |
| Glory | 2700 | 1300 | 1161 / 1295 / 242 | 242 | 0.69 | 2033 | 0.85 under |
| Potency | 3000 | 600 | 498 / 244 / 495 | 495 | 0.69 | 3011 | 0.94 on |
| Preservation | 2700 | 1050 | 1040 / -195 / 1275 | 1275 | 0.67 | 2303 | 0.87 under |
| Valor | 3000 | 1700 | 1158 / 1160 / 1059 | 1059 | 0.66 | 2137 | 0.81 under |
| Order | 2100 | 750 | 328 / 452 / 679 | 679 | 0.65 | 2212 | 0.88 under |
| Creation | 2400 | 360 | 115 / 192 / 347 | 347 | 0.61 | 2731 | 0.94 on |
| Finesse | 3000 | 1200 | 645 / 710 / 825 | 825 | 0.61 | 2520 | 0.84 under |
| Rage | 2400 | 1200 | 317 / 221 / 1503 | 1503 | 0.57 | 1997 | 0.78 under |
| Betrayal | 3300 | 1450 | 836 / 791 / 839 | 839 | 0.57 | 2575 | 0.81 under |
| Justice | 3300 | 800 | 253 / 236 / 637 | 637 | 0.47 | 3005 | 0.87 under |
| Wisdom | 3000 | 1200 | 460 / 348 / 825 | 825 | 0.45 | 2410 | 0.78 under |
| Zeal | 2700 | 1100 | 291 / 1409 / -237 | -237 | 0.44 | 1966 | 0.77 under |
| Subjugation | 3000 | 1075 | 346 / 479 / 535 | 535 | 0.42 | 3139 | 0.79 under |
| Dominance | 3600 | 600 | 138 / 373 / 236 | 236 | 0.41 | 2955 | 0.90 on |
| Vibrance | 2700 | 340 | 143 / 135 / 131 | 131 | 0.40 | 2560 | 0.93 on |
| Resonance | 3300 | 450 | 226 / 8 / 257 | 257 | 0.36 | 3219 | 0.91 on |
| Adamance | 3000 | 1050 | 361 / -381 / 1078 | 1078 | 0.34 | 2351 | 0.77 under |
| Defiance | 3000 | 1200 | 436 / 434 / 257 | 257 | 0.31 | 2321 | 0.72 under |
| Hope | 3000 | 1700 | 240 / 572 / 710 | 710 | 0.30 | 2674 | 0.60 under |
| Voracity | 3000 | 1050 | 334 / 66 / 197 | 197 | 0.19 | 2200 | 0.72 under |
| Insight | 3300 | 2250 | 181 / 476 / 153 | 153 | 0.12 | 1810 | 0.40 under |
| Oppression | 2700 | 1200 | 80 / 142 / 205 | 205 | 0.12 | 1627 | 0.61 under |
| Furor | 3000 | 1850 | 137 / 439 / -49 | -49 | 0.09 | 1824 | 0.44 under |
| Prosperity | 3300 | 1950 | 22 / 36 / 31 | 765 | 0.02 | 1920 | 0.42 under |
| Strife | 2400 | 1000 | 1 / 1 / 1 | 1703 | 0.00 | 912 | 0.58 under |
| Harmony | 2700 | 1450 | 0 / 0 / 0 | 0 | 0.00 | 1674 | 0.46 under |
| Devotion | 2400 | 1575 | 0 / 0 / 0 | 0 | 0.00 | 1237 | 0.34 under |
| Pestilence | 3000 | 1150 | 0 / 0 / 0 | 0 | 0.00 | 1270 | 0.62 under |
| Retribution | 2400 | 1200 | 0 / 0 / 0 | 0 | 0.00 | 1435 | 0.50 under |
| Inevitability | 3000 | 1100 | 0 / 0 / 0 | 0 | 0.00 | 1419 | 0.63 under |
| Pursuit | 2700 | 600 | 0 / 0 / 0 | 0 | 0.00 | 1970 | 0.78 under |
| Influence | 2700 | 680 | 0 / 0 / 0 | 0 | 0.00 | 3666 | 0.75 under |
| Impulse | 2400 | 900 | 0 / 0 / 0 | 0 | 0.00 | 2089 | 0.62 under |
| Stability | 2400 | 900 | 0 / 0 / 0 | 0 | 0.00 | 2190 | 0.62 under |
| Momentum | 2700 | 950 | 0 / 0 / 0 | 0 | 0.00 | 1588 | 0.65 under |
| Corruption | 2100 | 300 | 0 / 0 / 0 | 0 | 0.00 | 1493 | 0.86 under |
| Grace | 2400 | 950 | 0 / 0 / 0 | 0 | 0.00 | 2115 | 0.60 under |
| Fate | 3000 | 1100 | 0 / 0 / 0 | 0 | 0.00 | 2469 | 0.63 under |
| Duress | 2700 | 1650 | 0 / 0 / 0 | 0 | 0.00 | 1657 | 0.39 under |
| Empathy | 3000 | 1050 | 0 / 0 / 0 | 0 | 0.00 | 2536 | 0.65 under |
| Assimilation | 3000 | 650 | 0 / 0 / 0 | 0 | 0.00 | 2359 | 0.78 under |
| Supremacy | 2700 | 0 | 0 / 0 / 0 | 0 | - | 1928 | 1.00 on |
| Pain | 2400 | 0 | 0 / 0 / 0 | 0 | - | 1997 | 1.00 on |
| Fluidity | 2100 | 0 | 0 / 0 / 0 | 0 | - | 3656 | 1.00 on |

## Salous

Stats, vim of fight value per 1000 vim spent on the stat (1000 = worth its price):

| Stat | 9:00 | 15:00 | 25:00 |
|---|---|---|---|
| Power | 1051 | 937 | 536 |
| Haste | 800 | 877 | 1210 |
| Mastery | 433 | 880 | 961 |
| Penetration | 751 | 1126 | 1015 |
| Health | 1164 | 1088 | 1091 |
| Armor | 704 | 871 | 962 |
| MagicResist | 631 | 972 | 1437 |
| Lifedrain_pct | 475 | 1412 | 1928 |
| MoveSpeed_pct | 1359 | 2243 | 3142 |

Items, highest passive worth / price first (passives priced under 100 vim at the end):

| Item | Price | Passive price | Passive vim 9:00 / 15:00 / 25:00 | Bought early, at 25:00 | Worth / price | Item vim at 25:00 | Vim curve |
|---|---|---|---|---|---|---|---|
| Conquest | 2700 | 750 | 1413 / 1043 / 1362 | 1362 | 1.70 | 3873 | 1.19 over |
| Resonance | 3300 | 450 | 376 / 687 / 534 | 534 | 1.18 | 3434 | 1.02 on |
| Preservation | 2700 | 1050 | 1202 / 1167 / 1033 | 1033 | 1.08 | 2210 | 1.03 on |
| Destruction | 3000 | 1200 | 1103 / 1205 / 1461 | 1461 | 1.05 | 2702 | 1.02 on |
| Ruin | 3000 | 1200 | 1224 / 1309 / 1024 | 1024 | 0.99 | 3031 | 0.99 on |
| Finesse | 3000 | 1200 | 1025 / 1169 / 1252 | 1252 | 0.96 | 2853 | 0.98 on |
| Judgement | 2700 | 400 | 138 / 492 / 432 | 432 | 0.89 | 2608 | 0.98 on |
| Ambition | 2700 | 375 | 272 / 292 / 425 | 425 | 0.88 | 2910 | 0.98 on |
| Betrayal | 3300 | 1450 | 1398 / 1220 / 1106 | 1106 | 0.86 | 2927 | 0.94 on |
| Justice | 3300 | 800 | 621 / 348 / 1004 | 1004 | 0.82 | 3246 | 0.96 on |
| Equilibrium | 2700 | 600 | 309 / 567 / 595 | 595 | 0.82 | 2747 | 0.96 on |
| Voracity | 3000 | 1050 | 1104 / 651 / 776 | 776 | 0.80 | 2655 | 0.93 on |
| Faith | 2700 | 1550 | 912 / 1277 / 1336 | 1336 | 0.76 | 2853 | 0.86 under |
| Rampancy | 2400 | 1300 | 815 / 1023 / 1111 | 1111 | 0.76 | 2288 | 0.87 under |
| Hostility | 3000 | 1080 | 1018 / 678 / 712 | 712 | 0.74 | 2346 | 0.91 on |
| Creation | 2400 | 360 | 102 / 307 / 367 | 367 | 0.72 | 2416 | 0.96 on |
| Potency | 3000 | 600 | 359 / 382 / 532 | 532 | 0.71 | 2645 | 0.94 on |
| Rebirth | 3300 | 1000 | 443 / 772 / 851 | 851 | 0.69 | 3334 | 0.91 on |
| Vengeance | 3000 | 1150 | 771 / 526 / 1055 | 1055 | 0.68 | 2603 | 0.88 under |
| Glory | 2700 | 1300 | 1107 / 1023 / 458 | 458 | 0.66 | 1890 | 0.84 under |
| Order | 2100 | 750 | 296 / 323 / 698 | 698 | 0.59 | 1905 | 0.85 under |
| Adamance | 3000 | 1050 | 424 / 639 / 628 | 628 | 0.54 | 2038 | 0.84 under |
| Zeal | 2700 | 1100 | 863 / 454 / 436 | 436 | 0.53 | 2549 | 0.81 under |
| Wisdom | 3000 | 1200 | 91 / 819 / 961 | 961 | 0.52 | 2202 | 0.81 under |
| Valor | 3000 | 1700 | 840 / 940 / 781 | 781 | 0.50 | 1970 | 0.72 under |
| Decay | 2700 | 1000 | 311 / 482 / 696 | 1011 | 0.50 | 2163 | 0.81 under |
| Chaos | 2700 | 600 | 409 / 107 / 318 | 318 | 0.46 | 2596 | 0.88 under |
| Dominance | 3600 | 600 | 55 / 88 / 652 | 652 | 0.44 | 2877 | 0.91 on |
| Subjugation | 3000 | 1075 | 301 / 569 / 537 | 537 | 0.44 | 2859 | 0.80 under |
| Vibrance | 2700 | 340 | 133 / 179 / 103 | 103 | 0.41 | 2300 | 0.93 on |
| Rage | 2400 | 1200 | 58 / 288 / 937 | 937 | 0.36 | 1937 | 0.68 under |
| Hope | 3000 | 1700 | 203 / 562 / 646 | 646 | 0.28 | 2230 | 0.59 under |
| Divinity | 3300 | 450 | 90 / 137 / 95 | 95 | 0.24 | 2303 | 0.90 under |
| Passion | 3000 | 750 | 129 / 202 / 102 | 102 | 0.19 | 2444 | 0.80 under |
| Insight | 3300 | 2250 | 262 / 419 / 607 | 607 | 0.19 | 2164 | 0.45 under |
| Furor | 3000 | 1850 | 247 / 289 / 342 | 342 | 0.16 | 1756 | 0.48 under |
| Oppression | 2700 | 1200 | 95 / 173 / 205 | 205 | 0.13 | 1591 | 0.61 under |
| Prosperity | 3300 | 1950 | 21 / 41 / 34 | 672 | 0.02 | 1574 | 0.42 under |
| Strife | 2400 | 1000 | 1 / 1 / 0 | 1299 | 0.00 | 1062 | 0.58 under |
| Defiance | 3000 | 1200 | 128 / 179 / -306 | -306 | 0.00 | 1495 | 0.60 under |
| Harmony | 2700 | 1450 | 0 / 0 / 0 | 0 | 0.00 | 1501 | 0.46 under |
| Devotion | 2400 | 1575 | 0 / 0 / 0 | 0 | 0.00 | 936 | 0.34 under |
| Pestilence | 3000 | 1150 | 0 / 0 / 0 | 0 | 0.00 | 1392 | 0.62 under |
| Retribution | 2400 | 1200 | 0 / 0 / 0 | 0 | 0.00 | 1364 | 0.50 under |
| Inevitability | 3000 | 1100 | 0 / 0 / 0 | 0 | 0.00 | 1541 | 0.63 under |
| Pursuit | 2700 | 600 | 0 / 0 / 0 | 0 | 0.00 | 1874 | 0.78 under |
| Influence | 2700 | 680 | 0 / 0 / 0 | 0 | 0.00 | 3231 | 0.75 under |
| Impulse | 2400 | 900 | 0 / 0 / 0 | 0 | 0.00 | 2284 | 0.62 under |
| Stability | 2400 | 900 | 0 / 0 / 0 | 0 | 0.00 | 1925 | 0.62 under |
| Momentum | 2700 | 950 | 0 / 0 / 0 | 0 | 0.00 | 1772 | 0.65 under |
| Corruption | 2100 | 300 | 0 / 0 / 0 | 0 | 0.00 | 2088 | 0.86 under |
| Grace | 2400 | 950 | 0 / 0 / 0 | 0 | 0.00 | 1998 | 0.60 under |
| Fate | 3000 | 1100 | 0 / 0 / 0 | 0 | 0.00 | 2325 | 0.63 under |
| Duress | 2700 | 1650 | 0 / 0 / 0 | 0 | 0.00 | 1558 | 0.39 under |
| Empathy | 3000 | 1050 | 0 / 0 / 0 | 0 | 0.00 | 2234 | 0.65 under |
| Assimilation | 3000 | 650 | 0 / 0 / 0 | 0 | 0.00 | 2498 | 0.78 under |
| Supremacy | 2700 | 0 | 0 / 0 / 0 | 0 | - | 1994 | 1.00 on |
| Pain | 2400 | 0 | 0 / 0 / 0 | 0 | - | 1990 | 1.00 on |
| Fluidity | 2100 | 0 | 0 / 0 / 0 | 0 | - | 3492 | 1.00 on |

## Freia

Stats, vim of fight value per 1000 vim spent on the stat (1000 = worth its price):

| Stat | 9:00 | 15:00 | 25:00 |
|---|---|---|---|
| Power | 989 | 299 | 1013 |
| Haste | 1290 | 1168 | 1187 |
| Mastery | 318 | 212 | 922 |
| Penetration | 1562 | 443 | 1191 |
| Health | 1013 | 1184 | 1023 |
| Armor | 678 | 806 | 834 |
| MagicResist | 606 | 912 | 1283 |
| Lifedrain_pct | 675 | 2376 | 1860 |
| MoveSpeed_pct | 1544 | 3058 | 3014 |

Items, highest passive worth / price first (passives priced under 100 vim at the end):

| Item | Price | Passive price | Passive vim 9:00 / 15:00 / 25:00 | Bought early, at 25:00 | Worth / price | Item vim at 25:00 | Vim curve |
|---|---|---|---|---|---|---|---|
| Conquest | 2700 | 750 | 489 / 1071 / 923 | 923 | 1.10 | 3558 | 1.03 on |
| Ambition | 2700 | 375 | 541 / 531 / 169 | 169 | 1.10 | 3098 | 1.01 on |
| Potency | 3000 | 600 | 168 / 1003 / 198 | 198 | 0.76 | 2375 | 0.95 on |
| Equilibrium | 2700 | 600 | 244 / 568 / 451 | 451 | 0.70 | 2381 | 0.93 on |
| Judgement | 2700 | 400 | 34 / 266 / 518 | 518 | 0.68 | 2359 | 0.95 on |
| Chaos | 2700 | 600 | 291 / 48 / 833 | 833 | 0.65 | 2276 | 0.92 on |
| Valor | 3000 | 1700 | 1463 / 1171 / 597 | 597 | 0.63 | 2083 | 0.79 under |
| Faith | 2700 | 1550 | 603 / 1545 / 761 | 761 | 0.63 | 2167 | 0.79 under |
| Order | 2100 | 750 | 203 / 581 / 603 | 603 | 0.62 | 1748 | 0.86 under |
| Hostility | 3000 | 1080 | 239 / 1308 / 235 | 235 | 0.55 | 1842 | 0.84 under |
| Preservation | 2700 | 1050 | 353 / 1073 / 290 | 290 | 0.54 | 1843 | 0.82 under |
| Rampancy | 2400 | 1300 | 698 / 490 / 878 | 878 | 0.53 | 1995 | 0.74 under |
| Finesse | 3000 | 1200 | 392 / 608 / 831 | 831 | 0.51 | 2428 | 0.80 under |
| Impulse | 2400 | 900 | 190 / 414 / 764 | 764 | 0.51 | 2729 | 0.81 under |
| Ruin | 3000 | 1200 | 180 / 560 / 1018 | 1018 | 0.49 | 2504 | 0.80 under |
| Destruction | 3000 | 1200 | 463 / 710 / 506 | 506 | 0.47 | 1957 | 0.79 under |
| Betrayal | 3300 | 1450 | 691 / 721 / 544 | 544 | 0.45 | 2484 | 0.76 under |
| Creation | 2400 | 360 | 51 / 179 / 241 | 241 | 0.44 | 2043 | 0.92 on |
| Vengeance | 3000 | 1150 | 866 / 108 / 514 | 514 | 0.43 | 2031 | 0.78 under |
| Glory | 2700 | 1300 | 833 / 311 / 534 | 534 | 0.43 | 1919 | 0.73 under |
| Decay | 2700 | 1000 | 191 / 880 / 185 | 347 | 0.42 | 1781 | 0.79 under |
| Justice | 3300 | 800 | 61 / 675 / 193 | 193 | 0.39 | 2420 | 0.85 under |
| Rebirth | 3300 | 1000 | 324 / 403 / 416 | 416 | 0.38 | 2459 | 0.81 under |
| Resonance | 3300 | 450 | 248 / 16 / 242 | 242 | 0.37 | 2771 | 0.92 on |
| Rage | 2400 | 1200 | 24 / 392 / 833 | 833 | 0.35 | 1855 | 0.67 under |
| Subjugation | 3000 | 1075 | 226 / 495 / 303 | 303 | 0.32 | 2397 | 0.76 under |
| Voracity | 3000 | 1050 | 216 / 535 / 212 | 212 | 0.31 | 2358 | 0.76 under |
| Hope | 3000 | 1700 | 176 / 668 / 691 | 691 | 0.30 | 2179 | 0.60 under |
| Wisdom | 3000 | 1200 | 32 / 493 / 459 | 459 | 0.27 | 1910 | 0.71 under |
| Vibrance | 2700 | 340 | 74 / 109 / 73 | 73 | 0.25 | 1999 | 0.91 on |
| Passion | 3000 | 750 | 102 / 381 / 73 | 73 | 0.25 | 2486 | 0.81 under |
| Insight | 3300 | 2250 | 689 / 558 / 347 | 347 | 0.24 | 1565 | 0.48 under |
| Furor | 3000 | 1850 | 407 / 453 / 194 | 194 | 0.19 | 1484 | 0.50 under |
| Oppression | 2700 | 1200 | 198 / 302 / 133 | 133 | 0.18 | 1852 | 0.63 under |
| Dominance | 3600 | 600 | 1 / 175 / 101 | 101 | 0.15 | 2007 | 0.86 under |
| Adamance | 3000 | 1050 | 120 / 179 / 139 | 139 | 0.14 | 1873 | 0.70 under |
| Zeal | 2700 | 1100 | 189 / -32 / 193 | 193 | 0.11 | 1671 | 0.64 under |
| Prosperity | 3300 | 1950 | 20 / 41 / 16 | 560 | 0.01 | 1473 | 0.42 under |
| Divinity | 3300 | 450 | 1 / 7 / 9 | 9 | 0.01 | 1908 | 0.86 under |
| Strife | 2400 | 1000 | 1 / 1 / 1 | 697 | 0.00 | 1427 | 0.58 under |
| Harmony | 2700 | 1450 | 0 / 0 / 0 | 0 | 0.00 | 1267 | 0.46 under |
| Devotion | 2400 | 1575 | 0 / 0 / 0 | 0 | 0.00 | 822 | 0.34 under |
| Pestilence | 3000 | 1150 | 0 / 0 / 0 | 0 | 0.00 | 1781 | 0.62 under |
| Retribution | 2400 | 1200 | 0 / 0 / 0 | 0 | 0.00 | 1358 | 0.50 under |
| Inevitability | 3000 | 1100 | 0 / 0 / 0 | 0 | 0.00 | 1799 | 0.63 under |
| Pursuit | 2700 | 600 | 0 / 0 / 0 | 0 | 0.00 | 2073 | 0.78 under |
| Influence | 2700 | 680 | 0 / 0 / 0 | 0 | 0.00 | 2683 | 0.75 under |
| Stability | 2400 | 900 | 0 / 0 / 0 | 0 | 0.00 | 1710 | 0.62 under |
| Momentum | 2700 | 950 | 0 / 0 / 0 | 0 | 0.00 | 1690 | 0.65 under |
| Corruption | 2100 | 300 | 0 / 0 / 0 | 0 | 0.00 | 1323 | 0.86 under |
| Grace | 2400 | 950 | 0 / 0 / 0 | 0 | 0.00 | 1509 | 0.60 under |
| Fate | 3000 | 1100 | 0 / 0 / 0 | 0 | 0.00 | 1768 | 0.63 under |
| Duress | 2700 | 1650 | 0 / 0 / 0 | 0 | 0.00 | 1218 | 0.39 under |
| Empathy | 3000 | 1050 | 0 / 0 / 0 | 0 | 0.00 | 1887 | 0.65 under |
| Assimilation | 3000 | 650 | 0 / 0 / 0 | 0 | 0.00 | 2256 | 0.78 under |
| Defiance | 3000 | 1200 | -43 / -26 / -104 | -104 | -0.05 | 1485 | 0.58 under |
| Supremacy | 2700 | 0 | 0 / 0 / 0 | 0 | - | 1896 | 1.00 on |
| Pain | 2400 | 0 | 0 / 0 / 0 | 0 | - | 1535 | 1.00 on |
| Fluidity | 2100 | 0 | 0 / 0 / 0 | 0 | - | 2984 | 1.00 on |

