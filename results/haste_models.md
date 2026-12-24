# The live Haste builds under both Haste models

> **OLD HASTE (g review 2026-12-23): made on the step b-g Haste formula (flat_pct + 40% cap + attack speed as a product), not the engine's. Kept as it was; re-run on the engine formula before /deliver (results/OLD_HASTE.md). Reproduce byte for byte with env DG_HASTE=old.**

Made by `tools/haste_models.py`. Same judge and field as when each build was picked; no new search.
Cooldown cap: 40% off (engine hasteMultiplierCap). Haste past it still gives attack speed and move speed.

| Build | Model | Score | Rank in its field | Field's best | Haste (lv16) | Cap at | Past the cap |
|---|---|---|---|---|---|---|---|
| Basko: Justice > Ambition > Subjugation > Rebirth > Conquest > Momentum | flat_pct | +0.557 | 6/16 | Betrayal +0.775 | 155 | 67 | 88 |
| Basko: Justice > Ambition > Subjugation > Rebirth > Conquest > Momentum | ratio | +0.588 | 6/16 | Betrayal +0.800 | 155 | 111 | 44 |
| Basko: Justice > Ambition > Subjugation > Rebirth > Conquest > Momentum | old (ratio, no cap) | +0.658 | 10/16 | Betrayal +0.842 | 155 | no cap | 0 |
| Freia: Voracity > Ambition > Creation > Justice > Zeal > Rebirth | flat_pct | +0.664 | 37/52 | Prosperity +0.852 | 150 | 200 | 0 |
| Freia: Voracity > Ambition > Creation > Justice > Zeal > Rebirth | ratio | +0.680 | 37/52 | Strife +0.880 | 150 | 333 | 0 |
| Freia: Voracity > Ambition > Creation > Justice > Zeal > Rebirth | old (ratio, no cap) | +0.680 | 37/52 | Strife +0.880 | 150 | no cap | 0 |

- Basko: rank 6 under flat_pct, 6 under ratio (shift +0); 10 under the old maths.
- Freia: rank 37 under flat_pct, 37 under ratio (shift +0); 37 under the old maths.
