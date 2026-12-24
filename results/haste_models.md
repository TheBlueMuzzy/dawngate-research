# The live Haste builds under both Haste models

Made by `tools/haste_models.py`. Same judge and field as when each build was picked; no new search.
Cooldown cap: 0% off (engine hasteMultiplierCap). Haste past it still gives attack speed and move speed.

| Build | Model | Score | Rank in its field | Field's best | Haste (lv16) | Cap at | Past the cap |
|---|---|---|---|---|---|---|---|
| Basko: Justice > Ambition > Subjugation > Rebirth > Conquest > Momentum | flat_pct | -2.596 | 13/16 | Influence -1.825 | 155 | no cap | 0 |
| Basko: Justice > Ambition > Subjugation > Rebirth > Conquest > Momentum | ratio | +0.644 | 11/16 | Betrayal +0.829 | 155 | no cap | 0 |
| Basko: Justice > Ambition > Subjugation > Rebirth > Conquest > Momentum | old (ratio, no cap) | +0.644 | 11/16 | Betrayal +0.829 | 155 | no cap | 0 |
| Freia: Voracity > Ambition > Creation > Justice > Zeal > Rebirth | flat_pct | +0.791 | 32/52 | Prosperity +0.954 | 150 | no cap | 0 |
| Freia: Voracity > Ambition > Creation > Justice > Zeal > Rebirth | ratio | +0.776 | 32/52 | Prosperity +0.936 | 150 | no cap | 0 |
| Freia: Voracity > Ambition > Creation > Justice > Zeal > Rebirth | old (ratio, no cap) | +0.776 | 32/52 | Prosperity +0.936 | 150 | no cap | 0 |

- Basko: rank 13 under flat_pct, 11 under ratio (shift -2); 11 under the old maths.
- Freia: rank 32 under flat_pct, 32 under ratio (shift +0); 32 under the old maths.
