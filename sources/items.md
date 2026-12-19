# Dawngate items: sources

Covers `data/items.json` (92 items) and `data/stats_and_economy.json`.

## Patch reflected
- **37.1** (official notes dated 2014-11-04). This was the last patch found: the 2014-11-05 site captures list nothing later. The shutdown date was not checked here.
- Item numbers come from **game build 1.0.903.854**, read by OpenDawngate from the game files.
- I checked them against the official patch notes from 26 to 37.1. That is 188 stat and price changes that can be matched to items. 185 agree; the 3 that don't are listed under Conflicts.

## Primary source
- **OpenDawngate wiki**: https://opendawngate.com/wiki/items/ plus one page per item, `https://opendawngate.com/wiki/items/<slug>` (fetched 2026-12-19, live site).
  - It gives price, sell value, components, "builds into for X more", stats, passive text with Power ratios, shop filter tags, and consumable stack size.
  - The site's own note: "The values here are read from the 2014 game's own files (build 1.0.903.854)."
  - The ratio colour codes (e.g. green = Power) were turned into text such as "(+120% Power)".
- **OpenDawngateServer source** (fan server, AGPL): https://github.com/Aisoga/OpenDawngateServer
  - `gms/core/rules/items.h`: 106 match items with internal names and ids (92 shop items, 12 spells, 2 debug cheat items).
  - `client_ui/itemshop/ShopRefund.as`: the original shop UI has inventory slots `mcInv0`-`mcInv5` (6) and consumable slots `mcCons0`-`mcCons1` (2). Shop tabs are Items, Consumables and Search. The sell tooltip "Sells for: 190" on a 380 item confirms 50% sell-back. The full-price refund is the fan server's own addition, not the original game's.
- **OpenDawngate glossary** (stat tooltips, formulas, tutorial tips quoted from the game): https://opendawngate.com/wiki/glossary/

## Official patch notes (dawngate.com via Wayback Machine)
Each link includes its archive timestamp.
- Patch 26 "Itempalooza" (2014-02-27, the item system rework that set the final item list): https://web.archive.org/web/20140817102906/https://www.dawngate.com/news/detail/closed-beta_-patch-26---notes_20114
- 26.1 (2014-03-05): https://web.archive.org/web/20140815150310/https://www.dawngate.com/news/detail/closed-beta_-patch-26_1---notes_20282
- 27 (2014-03-18): https://web.archive.org/web/20140815144720/https://www.dawngate.com/news/detail/closed-beta_-patch-27---notes_20538
- 28 (2014-04-08): https://web.archive.org/web/20140815134718/https://www.dawngate.com/news/detail/closed-beta_-patch-28---notes_21696
- 28.1 (2014-04-24): https://web.archive.org/web/20140816171641/https://www.dawngate.com/releaseNote/detail/closed-beta_-patch-28_1---notes_22231
- 29 (2014-05-06, shop Archon added): https://web.archive.org/web/20140816161057/https://www.dawngate.com/releaseNote/detail/closed-beta_-patch-29---notes_22472
- 30 (2014-05-27): https://web.archive.org/web/20141105065935/https://www.dawngate.com/news/detail/beta_-patch-30---notes_23456
- 31 (2014-06-16): https://web.archive.org/web/20140816164736/https://www.dawngate.com/releaseNote/detail/beta_-patch-31---notes_24577
- 32 (2014-07-08): https://web.archive.org/web/20141105074351/https://www.dawngate.com/releaseNote/detail/beta_-patch-32---notes_25585
- 32.1 (2014-07-17): https://web.archive.org/web/20141105065619/https://www.dawngate.com/news/detail/beta_-patch-32_1-notes_25841
- 33 (2014-07-29): https://web.archive.org/web/20141105074355/https://www.dawngate.com/releaseNote/detail/beta_-patch-33---notes_26319
- 33.1 hotfix (2014-07-29): https://web.archive.org/web/20141105065623/https://www.dawngate.com/news/detail/beta_-patch-33_1-hotfix---notes_26386
- 34 (2014-08-19, first mention of "Potions of Vitality"): https://web.archive.org/web/20141105065423/https://www.dawngate.com/news/detail/beta_-patch-34---notes_27115
- 34.1 / 35.1 hotfixes (no item changes): https://web.archive.org/web/20141105065448/https://www.dawngate.com/news/detail/patch-34_1---hotfix-notes_27769 , https://web.archive.org/web/20141105065615/https://www.dawngate.com/news/detail/patch-35_1---hotfix-notes_28923
- 35 (2014-09-11): https://web.archive.org/web/20141105074353/https://www.dawngate.com/releaseNote/detail/beta_-patch-35---notes_28366
- 36 (2014-09-30): https://web.archive.org/web/20141105065523/https://www.dawngate.com/news/detail/beta_-patch-notes---36_29446
- 36.1 (2014-10-07): https://web.archive.org/web/20141105065643/https://www.dawngate.com/news/detail/beta_-patch-notes---36_1_30412
- 37 (2014-10-21): https://web.archive.org/web/20141105070148/https://www.dawngate.com/releaseNote/detail/beta_-patch-notes---37_31306
- **37.1 (2014-11-04, price normalisation and Haste cuts)**: https://web.archive.org/web/20141105065727/https://www.dawngate.com/news/detail/beta_-patch-notes---37_1_32920
- Older shop rules (patch 2, right-click to buy recommended items): https://web.archive.org/web/20141105074402/https://www.dawngate.com/releaseNote/detail/closed-beta_-patch-2---notes_15069

## Secondary sources (older; used only for definitions and cross-checks)
- Dawngate Wikia/Fandom wiki (live; item pages last edited 2014-03-18 to 03-27, roughly patch 26.1). It still lists items removed in patch 26 (Action, Fortitude, Luck, Progress, Protection, Stamina, Unity). Those are excluded from items.json. It reads Command, Form and Purity as Legendary; they are Advanced.
  - Pages: https://dawngate.fandom.com/wiki/Items , /Stats , /Vim , /Locus , /Consumable , /Healing_Potion
  - Raw data was fetched via the MediaWiki API (`api.php?action=query&prop=revisions`).
- Dawngate Gamepedia wiki (Wayback, captures from April 2014): stat pages Haste, Mastery, Lifedrain, Magic Resistance, Power.
  - e.g. https://web.archive.org/web/2015/http://dawngate.gamepedia.com/Haste (redirects to the 2014-04-18 capture)
  - These give the Haste cooldown formula and the per-shaper ratio tables (pre-final).
- Lane-Pushing Games, "Dawngate, Part 2" (2015-02-05): https://lanepushinggames.com/article/dawngate-part-2 . It describes tiers, says "60+ Legendary items" and mentions two potion slots.

## Conflicts (both values kept in each item's `conflicts` field)
| Item | Field | Game files (used) | Other source |
|---|---|---|---|
| Judgement | Power | 40 | Patch 37.1 notes: "reduced to 30, down from 35" |
| Betrayal | Haste | 20 | Patch 32 notes: "reduced to 25"; no later note |
| Devotion | Magic Resistance stat | none (aura gives 15) | Patch 31: "increased to 20"; 37.1 cut only its Armor |
| Vitality Potion | stack size | 5 | Fandom 2013 (as "Healing Potion"): 10 |

Other notes:
- Several 37.1 "down from X" values don't match the previous official notes (e.g. Duress Haste "up from 30" when 36.1 set 40; Decay price "down from 2715"). Unpublished in-between changes may explain this. It doesn't affect the final values.
- Wisdom: the site shows a pre-computed figure ("16.7% of Power"). The passive was rewritten to the game's rule, "bonus Power equal to 20% of your total Power" (patch 32 set 20%).

## Field notes
- `tier`: Dawngate's own tiers (basic/advanced/legendary/consumable). `tier_generic` maps them: basic = base, advanced = upgraded (it is also the legendary's component), legendary = final.
- `cost_total` = shop price. `cost_combine` = price minus its components' prices, i.e. the Vim paid at the upgrade step.
- `category` = the shop's filter groups (Offense/Utility/Defense). `shop_filters` gives the exact sub-filters.
- `passives[].values` holds numbers pulled from the text by pattern (cooldowns, durations, stack caps, ranges, all numbers). Nothing was added beyond the text.
- No item has a clickable active. Only consumables have a "Use" effect, stored in `actives`.
- `recommended_for_approx`: OpenDawngate matches the game's recommended builds to shapers by name and marks this "approximate".

## Gaps
- Starting Vim: not found.
- Passive Vim income per minute at the final patch: not found. The patch 26 wording is ambiguous.
- Full final Vim bounty tables (minions, kills, wells) are not covered; only the patch 26 values are recorded.
- Exact per-shaper Haste and Power ratios at 37.1 belong to the shaper data. Only the April 2014 wiki tables are cited.
- The Mastery overload value (0.5% per point) is marked "approximate" by OpenDawngate.
- Exact internal values behind passives (e.g. the "short duration" wording) are only as precise as the tooltip text.
- Flask of Moxie's internal id (`Consumable_Flask_Vim`) was matched by elimination.
- Reddit r/dawngate could not be read (blocked). No community item spreadsheet was found.
