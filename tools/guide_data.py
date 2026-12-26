"""Data for the guide site (site/, GitHub Pages): map routes in image
pixels, camps, per-shaper order, items. Writes site/src/data/guide.json."""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terrain  # noqa: E402
import sim  # noqa: E402
import basko as bk  # noqa: E402
import gamedata  # noqa: E402

ROOT = gamedata.ROOT
OUT = os.path.join(ROOT, "site", "src", "data", "guide.json")
# Routes + orders of the live four: the 12-19 file ON PURPOSE (the guide's routes). Its engine-formula
# re-run (results/engine_rerun/route_order.json) keeps Basko's and Petrus's; for Salous it prefers QWWEW from
# the fish buff by 0.05, kept aside for Muzzy (results/ENGINE_RERUN.md "Routes and ability orders").
RO = json.load(open(os.path.join(ROOT, "results", "route_order.json"), encoding="utf-8"))
pts = terrain.named_points()
md = json.load(open(terrain.MAPDATA, encoding="utf-8"))


def px(pid):
    return terrain.to_px(*pts[pid])


camps = []
for p in md["places"]:
    if p["kind"] == "camp":
        cx, cy = terrain.to_px(p["x"], p["y"])
        camps.append({"id": p["id"], "x": cx, "y": cy, "name": p.get("name", p["id"])})
routes = {"basko": RO["basko"]["current"]["route"], "petrus": RO["petrus"]["current"]["route"],
          "salous": RO["salous"]["best"]["route"]}
orders = {"basko": "QEWQQ", "petrus": "EQWQQ", "salous": "WQWEW"}
# Freia: her own search (tools/freia_pipeline.py -> results/freia.json)
FR = json.load(open(os.path.join(ROOT, "results", "freia.json"), encoding="utf-8"))
routes["freia"], orders["freia"] = FR["pick"]["route"], FR["pick"]["order"]
# Which ability to max after level 5. Freia: Q > W > E (Muzzy 2026-12-21: "her dash is so much more
# important to reduce CD"); the sim calls Q>E>W vs Q>W>E a tie (tools/freia_max_order.py: .742 vs .734).
# Others: basko.ranks_at's default (most points at level 5 first, untested).
# Basko: Q > W > E with the cooldown build (tools/basko_cooldown.py: QWE .894 = WQE .893 = QEW .882, a tie;
# maxing W 2nd makes W and E both 5.3 s at level 16, the steadiest weave for the empowered Q).
MAX_ORDER = {"freia": "QWE", "basko": "QWE"}
# Desecrator + Viridian (2026-12-24, new on the guide). MY CALL: route = the sim's best opening, the first-clear
# tree's human / 2014-humans cell (results/first_clear_tree.json, the cell the build picks read), replayed to get
# the camps in order (tools/guide_routes.py -> results/guide_routes.json). Ability order + max order = the setup
# the tree and the step-g builds ran on (search2.NEW_SHAPERS: Desecrator QEWQQ, max Q>E>W, fastest of 4 orders;
# Viridian QEWEE, max E>Q>W, fastest of 5; notes/sim2/STEP_C.md). The live four keep their routes: their tree
# openings differ from the guide's (guide_routes.json has all six; e.g. they take the Money Pigs, no gank), so the
# same source would change them. The tree opening ends with Money Pigs then a back (no gank), so the map ends at
# the last camp ("end": "back") instead of a lane.
import search2 as s2  # noqa: E402
GR = json.load(open(os.path.join(ROOT, "results", "guide_routes.json"), encoding="utf-8"))["shapers"]
ENDS = {}
for sh in ("desecrator", "viridian"):
    routes[sh] = GR[sh]["route"]
    orders[sh], MAX_ORDER[sh] = s2.NEW_SHAPERS[sh][1], s2.NEW_SHAPERS[sh][2]
    ENDS[sh] = {"end": "back"}
out ={"image_size": terrain.size(), "camps": camps, "shapers": {}}
for sh, route in routes.items():
    stops = [sim.FOUNTAIN_ID] + route
    lane, _ = sim.nearest_lane(route[-1])
    if sh not in ENDS:
        stops.append(lane)
    legs = []
    for a, b in zip(stops, stops[1:]):
        path, m = terrain.path_px(pts[a], pts[b])
        legs.append({"from": a, "to": b, "m": round(m), "pts": path[::4] + [path[-1]]})
    seq = []
    for lvl in range(1, 21):   # levels 10 and 20 give a spell point, no ability rank (game files) -> ""
        mo = MAX_ORDER.get(sh)
        r0, r1 = bk.ranks_at(orders[sh], lvl - 1, mo), bk.ranks_at(orders[sh], lvl, mo)
        seq.append(next((a for a in "QWER" if r1[a] > r0[a]), ""))
    out["shapers"][sh] = {"route": route, "lane": lane, "legs": legs,
                          "stops": [{"id": s, "x": px(s)[0], "y": px(s)[1]} for s in stops],
                          "levels": seq, "end": "gank", **ENDS.get(sh, {})}
json.dump(out, open(OUT, "w", encoding="utf-8"), default=int)
for sh, d in out["shapers"].items():
    print(sh, d["lane"], "".join(d["levels"]), [l["m"] for l in d["legs"]])

# items and ability names for the page
db = {i["name"]: i for i in json.load(open(os.path.join(ROOT, "data", "items.json"), encoding="utf-8"))}
S = json.load(open(os.path.join(ROOT, "data", "suggested_builds.json"), encoding="utf-8"))
names = set(S["start"]["items"]) | {"Vitality Potion", "Life", "Pride", "Form"}
for b in S["shapers"].values():
    for k in ("core", "offensive", "defensive"):
        names |= set(b[k])
# The sim's picks for the site's "Game's pick | Sim's pick" switch.
# 2026-12-24 guide update (Muzzy: "you're supposed to be the guide here. I just make comments"): the guide shows
# the sim's picks; his gut calls become notes, never overrides. Every first back / core / full below is the
# engine-Haste-formula result named in its comment (results/ENGINE_RERUN.md; step g: results/basic_builds.md).
# Each build may carry "note" (the text under the items) and "blind" (one-sentence notes on what the sim
# can't see; STATE.md 2026-12-24 rule).
sim_builds = {}
_RJ = lambda f: json.load(open(os.path.join(ROOT, "results", f), encoding="utf-8"))  # noqa: E731
_HOLD = lambda fb: [n for n in fb["inventory"] if n != "Resilience"]  # noqa: E731   what he HOLDS after the shop
CC_BLIND = ("The sim's enemy never stuns or roots you, so stun cuts (Momentum, Stability's shorter stuns) are "
            "worth more against a team with lots of crowd control than the sim can show.")
ARMOR_BLIND = ("The sim's enemy buys average items and never stacks Armor or Magic Resist against you, so items "
               "that cut Armor or Magic Resist are worth more against a tanky team than the sim can show.")

# Basko = Muzzy's cooldown-bruiser build (tools/basko_his_build.py: "command > justice > ambition > subjugation >
# rebirth > something that creates a burst after I do an ability"; 2026-12-21). Was Momentum 6th (his role call);
# now the sim's best 6th, Betrayal (basko_his_build.json "sixth", engine formula: Betrayal +0.829 vs Momentum
# +0.644, gap 0.185; Muzzy "sure" 2026-12-24). First back: Hunger + Command, the search's best on the engine
# formula (basko_his_build.json first_back best +0.051 vs Command alone -0.022; it fits now: 1,794 Vim at the
# back). Older layers (basko_cooldown -> basko_last_slot -> basko_third) were all overwritten by his build and are
# dropped here; their history is in git.
_HB = _RJ("basko_his_build.json")
import basko_alt  # noqa: E402
sim_builds["basko"] = {"first_back": _HOLD(_HB["first_back"]["best"]), "core": _HB["pick"]["core"],
                       "full": basko_alt.guide_full()}
assert sim_builds["basko"]["full"][:5] == _HB["pick"]["full"][:5], "Basko's first 5 must stay Muzzy's"
sim_builds["basko"]["note"] = (
    "Cooldown bruiser build: Haste items with Health, Armor or MR. Q is only empowered after W or E, so faster W "
    "and E = more empowered Qs (and Haste is his attack speed too). Justice gives +20% Haste after every ability; "
    "Conquest makes the next basic attack after an ability hit hard. Order (Muzzy's): Subjugation for Haste + "
    "defences, then Rebirth so the defences have Health behind them. Betrayal last: Magic Resist, Power and Haste, "
    "and your hits steal the enemy's Magic Resist. First back: Hunger (it builds into Ambition) + Command.")
sim_builds["basko"]["blind"] = [
    "The sim's enemy never stuns, so it can't see Momentum's stun block (Muzzy's old 6th): against a team with "
    "lots of stuns it is worth more than the sim says."]
# Basko's Alt final row (Muzzy 2026-12-21: "if I need more tankiness, we remove conquest and put in something
# with HIGH MR and HP. if i need more armor, i should swap out momentum with some HIGH ARMOR and HP item").
# Items picked by those stats, as asked: Faith (most MR + Health), Glory (most Armor + Health).
# Sells: tools/basko_alt.py re-run on the new full build (results/basko_alt.json, 2026-12-24). Momentum is gone,
# so the AR row's sell is now the sim's: Glory scores best selling Conquest (+0.829 = the full build's own score;
# Rebirth +0.767, Betrayal +0.717). MR keeps his rule (sell Conquest); Faith is now also the best MR item by score
# (+0.806 vs Oppression +0.779).
BD = _RJ("basko_alt.json")["kinds"]
ALT_PICK = {"MR": ("Faith", "heavy magic damage: Magic Resist 50, Health 325"),
            "AR": ("Glory", "heavy physical damage: Armor 40, Health 400, and it burns nearby enemies")}
sim_builds["basko"]["defence"] = [{"item": ALT_PICK[k][0], "need": BD[k]["need"], "when": ALT_PICK[k][1],
                                   "sell": next(r["sell"] for r in BD[k]["rows"] if r["item"] == ALT_PICK[k][0])}
                                  for k in ("MR", "AR")]
names |= {"Faith", "Glory"}

# Freia's Sim's pick = the on-hit / sustain build (Muzzy 2026-12-20). Route, order, page, core: her own search
# (results/freia.json, 12-20; its engine re-run picks another core, kept aside in results/engine_rerun/freia.json).
# Full = core + the best 3 of Muzzy's list (tools/freia_item_test.py, re-run on the engine formula in place:
# Justice, Betrayal, Resonance +0.898). Was Zeal / Rebirth in slots 5-6 (his calls: freia_last_slot.json, +0.776
# on the engine formula, gap 0.122; Muzzy "sure" 2026-12-24).
FR = json.load(open(os.path.join(ROOT, "results", "freia.json"), encoding="utf-8"))
IT = _RJ("freia_item_test.json")
sim_builds["freia"] = {"core": FR["pick"]["core"], "full": IT["rows"][0]["items"]}
assert sim_builds["freia"]["full"][:3] == sim_builds["freia"]["core"]
# First back: Hunger + Clarity (freia.json) no longer fits the guide's rule (Clarity only built into Zeal).
# tools/freia_first_back.py, the same search as first_back_in_build on her new build: Hunger + Consumption
# (results/freia_first_back.json); she holds Consumption, which builds into Voracity.
sim_builds["freia"]["first_back"] = _HOLD(_RJ("freia_first_back.json")["best"])
sim_builds["freia"]["note"] = (
    "On-hit / Haste / sustain build. Core = the first 3 items in buy order; full build = the core + the best 3 "
    "from Muzzy's list (Impulse, Zeal, Justice, Ruin, Finesse, Betrayal, Fate, Resonance). First back: Hunger "
    "into Consumption, which builds into Voracity. Muzzy's Zeal and Rebirth (from play) score lower in the sim; "
    "Rebirth is in the Alt final row.")
sim_builds["freia"]["blind"] = [CC_BLIND]
# Defence row, only if needed (Muzzy's list; tools/freia_defence.py says which item to sell). Re-run on the new
# full build (2026-12-24, results/freia_defence.json): every item sells Resonance; Betrayal is in the build now,
# so it has no row.
DF = _RJ("freia_defence.json")
# Muzzy (2026-12-21): "Alt Final ... the item you sell, and what you buy instead ... with a statement:
# If you need MR (magic resist). If you need AR (Armor), etc"
NEED = {"Equilibrium": "If you need AR (Armor)", "Stability": "If you need MR (Magic Resist)",
        "Momentum": "If you face lots of CC (stuns, roots)", "Rebirth": "If you keep getting burst down",
        "Betrayal": "If you need MR but want to keep your damage"}
sim_builds["freia"]["defence"] = [{"item": n, "sell": d["sell"], "when": d["when"], "need": NEED[n]}
                                  for n, d in DF["items"].items()]
names |= set(DF["items"])

# Salous, Desecrator, Viridian = their step-g basic build (results/basic_builds/<shaper>_basic.json "climb" ->
# "final" = results/basic_builds.md "Basic build"; Muzzy approved step g 2026-12-24). Salous's old Sim's pick
# (item_builds.json + first_back_in_build.json) is replaced, so neither file is read any more.
# First back: the basic builds buy none ("all into legendaries": search2.default_first_back). MY CALL for the
# page: show the biggest part of the first legendary that the Vim at the first back pays for (the basic build's
# own curve, "curves" vim point 2): Aggression (1,500) for Judgement / Destruction, Abolition (1,500) for Conquest
# (1,697-1,765 Vim there). It builds into the core, so the guard below holds.
BASIC_NOTE = ("The sim's basic build: items that fit the kit and role, each tried in fights at the minute you "
              "would buy it; it beats the game's suggested build in the sim. First back: the sim puts all your "
              "Vim toward the first legendary, so buy its part {part} and finish {first} next.")
for sh in ("salous", "desecrator", "viridian"):
    bb = _RJ(os.path.join("basic_builds", f"{sh}_basic.json"))
    order = bb["climb"]["final"]["order"]
    vim_fb = bb["curves"]["vim"][1][1]
    parts = [p for p in db[order[0]]["builds_from"] if db[p]["cost_total"] <= vim_fb]
    sim_builds[sh] = {"first_back": parts[:1], "core": order[:3], "full": order,
                      "note": BASIC_NOTE.format(part=parts[0] if parts else "-", first=order[0]),
                      "blind": [CC_BLIND, ARMOR_BLIND]}
for sh in ("desecrator", "viridian"):
    sim_builds[sh]["blind"].append("Its camp times are the sim's alone: no real clear has been logged to check "
                                   "them yet, and the loadout page was picked by kit, not tested in the sim.")
for sh in sim_builds:
    for k in ("first_back", "core", "full"):
        names |= set(sim_builds[sh][k])

# Petrus: three build tabs (Muzzy 2026-12-21: "I think we need a few build tabs for Petrus. Armor Bruiser,
# Scaling, and Burst"; put live "1a"). Items: the Sim 2.0 picks (results/sim2_picks_tree.md). First backs and
# alt sells: 2026-12-24 guide update (results/ENGINE_RERUN.md, Muzzy "sure"). Numbers in the notes: one tool,
# tools/guide_numbers.py -> results/engine_rerun/guide_numbers.json (stats at 25:00 = petrus_round3 stats25,
# level 16; Burst kill times = petrus_burst's kill-time judge, as results/ground_truth_rerun.md).
# NB tools/sim2_picks.py live_tabs() runs this block on its own (names: json, os, ROOT only).
_R = lambda f: json.load(open(os.path.join(ROOT, "results", f), encoding="utf-8"))  # noqa: E731
_INV = lambda fb: [n for n in fb["inventory"] if n != "Resilience"]  # noqa: E731
_GN = _R(os.path.join("engine_rerun", "guide_numbers.json"))["tabs"]
_AS = _R("alt_sells.json")   # tools/alt_sells.py on these tabs (2026-12-24)
_ALT = {"Faith": ("If you need MR (Magic Resist)",
                  "heavy magic damage, or roaming: Magic Resist 50, Health 325, and a magic shield that builds while you roam"),
        "Stability": ("If you face lots of CC (stuns, roots)",
                      "30% shorter stuns and a speed burst after each one; Magic Resist 30, Health 300, Haste 20")}
_STUN = "Stability's shorter stuns are not in the sim (its enemy never stuns), so its row sells on stats alone."


def _alt(goal):
    return [{"item": a, "sell": _AS[goal][a]["sell"], "need": _ALT[a][0], "when": _ALT[a][1]}
            for a in ("Faith", "Stability") if a in _AS[goal]]


def _st(tab):
    s = _GN[tab]["stats25"]
    return f"Health {s['max_hp']}, Armor {s['armor']}, Magic Resist {s['mr']}, Power {s['power']} at 25:00."


_tabs = [
    {"id": "armor", "name": "Armor Bruiser",
     # Hunger + Might: the guide-rule first back on the engine formula (results/engine_rerun/first_back_in_build.json
     # petrus best +0.155 vs Might alone +0.103; = the review's fb_guide_rule.json "armor"). Was Might.
     "first_back": _INV(_R(os.path.join("engine_rerun", "first_back_in_build.json"))["petrus"]["best"]),
     # Sim 2.0 pick with weaving (Muzzy 2026-12-22 "1. sims"; results/sim2_picks.md: +0.096, top share 100%).
     # Engine re-run: slot 4 Justice is a tie-break inside the tie (live +0.018 ahead on mean) -> kept.
     # 2026-12-26, real clock (results/clock_petrus_armor-bruiser.json, Muzzy "all 4"): Judgement in for Vengeance,
     # Adamance before Subjugation. No "at 25:00" numbers any more: real junglers have 4 legendaries by then, not 6.
     "full": ["Decay", "Judgement", "Ambition", "Adamance", "Subjugation", "Defiance"],
     "defence": _alt("petrus_armor"),
     "note": "Armor bruiser: Decay, then Judgement (every hit cuts their Armor or Magic Resist, up to 20%), then "
             "Ambition (more Haste and Lifedrain the lower your Health). Adamance adds 10% of your Armor to your "
             "abilities, Subjugation cuts the damage of whoever you hit, and Defiance finishes it. Land a basic "
             "attack between abilities. First back: Hunger (it builds into Ambition) + Might (into Decay).",
     "blind": [_STUN]},
    # Scaling, updated after two watched practice matches (Muzzy 2026-12-21): Glory out, Subjugation in; his order.
    # Justice before Decay (Muzzy 2026-12-23 "1. yes"). Sim 2.0 pick with weaving; 6th = Rampancy: his rule
    # "whichever one keeps me alive for longer". Engine re-run: Rampancy vs Justice 6th is a coin flip (gap 0.0006)
    # -> keep Rampancy (Muzzy "sure" 2026-12-24).
    # 2026-12-26, real clock (results/clock_petrus_scaling-bruiser.json, Muzzy "all 4"): the same six, new order.
    {"id": "scaling", "name": "Scaling", "first_back": ["Might", "Life"],
     "full": ["Strife", "Judgement", "Decay", "Subjugation", "Rampancy", "Faith"],
     "defence": _alt("petrus_scaling"),
     "note": "Strife first. Then buy a second Might straight away: Strife replaces Might's Soul Collector, so a "
             "new Might starts its stacks again (up to 30: +120 Health, +15 Power) and carries them into Decay. "
             "Judgement second (every hit cuts their Armor or Magic Resist), then Decay. Subjugation (your starting "
             "Resilience builds into it) cuts the damage of whoever you hit, so you don't need to stay on them. "
             "Rampancy (Power = 1.5% of your max Health) and Faith (Magic Resist and a magic shield) last.",
     "blind": [_STUN]},
    {"id": "burst", "name": "Burst",
     # Aggression: the guide-rule first back on the engine formula (results/engine_rerun/fb_guide_rule.json "burst",
     # the engine review's run: +0.112 vs the old Power + Time -0.052). Was Power + Time.
     "first_back": _INV(_R(os.path.join("engine_rerun", "fb_guide_rule.json"))["burst"]["best"]),
     # Same six items (Burst check pick, notes/sim2/BURST_CHECK.md). Engine re-run: Divinity 4th, before the two
     # Haste items (+0.9956 vs the old order +0.9415; ties Divinity 3rd, keeps the core; Muzzy "sure" 2026-12-24).
     # Rage vs an enemy stacking Armor: Rage wants to be earlier, Divinity 4th is top-2 at x1/x2/x4 enemy Armor
     # (ENGINE_RERUN "Rage vs an enemy that stacks Armor"). Muzzy's Conquest-earlier idea: wins duels, kills
     # slower (ENGINE_RERUN "Muzzy's two Burst ideas").
     "full": ["Destruction", "Judgement", "Rage", "Divinity", "Potency", "Conquest"],
     "defence": _alt("petrus_burst"),
     "note": "Armor cut first: Destruction and Judgement, then Rage (ignores half their bonus Armor) so every hit "
             "lands harder. Then Divinity (+7.5% ability damage) before the two Haste items: Potency adds "
             "lightning to your Q; Conquest makes the basic attack after each ability hit hard, so land a basic "
             "between abilities. First back: Aggression (it builds into Destruction and Judgement). Kills a "
             f"level-11 enemy in about {_GN['burst']['kill']['ttk11']:.1f} s, level 16 in about "
             f"{_GN['burst']['kill']['ttk16']:.1f} s. " + _st("burst") + " Get in, kill, get out. "
             "Buy Rage earlier (next) when the enemy starts stacking Armor. Conquest earlier (Muzzy's idea) wins "
             "more duels in the sim but kills slower, so this fast-kill tab keeps it last.",
     "blind": ["The sim's enemy never stacks Armor against you, so it can't time Rage for you: watch for it.",
               _STUN]},
]
for t in _tabs:
    t["core"] = t["full"][:3]
    names |= set(t["first_back"]) | set(t["full"]) | {d["item"] for d in t["defence"]}
sim_builds["petrus"] = dict({k: _tabs[0][k] for k in ("first_back", "core", "full", "defence")}, tabs=_tabs)


def _parts(n):
    o = set()
    for p in db[n]["builds_from"]:
        o |= {p} | _parts(p)
    return o


# One tab per playstyle, straight from the Live Coach's own file, so the site and the coach always show the same
# builds (Muzzy 2026-12-26: "new builds should go live"). The builds above stay as the shaper's top-level fields
# (the coach's "Guide Build" and older tools read them); the page shows the tabs.
# First back: the builds were tested with all Vim going into the first item, so: the biggest part of the first item
# he can pay for at the first shop, then the biggest affordable part of the next ones. By rule, not searched.
# Alt final = what the coach itself would sell and buy (tools/live_coach/guide_alts.mjs -> results/guide_alts.json).
# Petrus's three older tabs keep their own first back, note and alts (_tabs above).
_FIRST_SHOP = {"basko": 1838, "petrus": 1605, "salous": 1697, "freia": 1726, "desecrator": 1714, "viridian": 1765}   # basic_builds.tree_curves: Vim at the first shop
_PLAY = json.load(open(os.path.join(ROOT, "tools", "live_coach", "playstyles.json"), encoding="utf-8"))
_COACH_ALTS = _R("guide_alts.json")
_OLD_TABS = {"armor-bruiser": "armor", "scaling-bruiser": "scaling", "burst": "burst"}
_NEED = {"AR": ("If you need AR (Armor)", "heavy physical damage"), "MR": ("If you need MR (Magic Resist)", "heavy magic damage")}
_STAT = (("Magic Resistance", "Magic Resist"), ("Armor", "Armor"), ("Health", "Health"), ("Power", "Power"), ("Haste", "Haste"))
NEW_BLIND = "New on 26 December 2026: picked in the sim. Real matches have not proven it yet."


def _first_shop(sh, full):
    start = S["shapers"][sh]["picked_start"]["item"]
    vim, used, buys = _FIRST_SHOP[sh], False, []
    for n in full[:3]:
        opts = []
        for p in _parts(n) - {start}:
            uses = not used and start in _parts(p)
            cost = db[p]["cost_total"] - (db[start]["cost_total"] if uses else 0)
            # Might twice is a waste at the first shop: both would grow at the same time (Soul Collector is unique)
            if cost <= vim and p not in buys: opts.append((db[p]["cost_total"], p, cost, uses))
        if opts:
            _, p, cost, uses = max(opts)
            buys.append(p); vim -= cost; used = used or uses
    return buys


def _coach_alt(rows):
    return [{"item": r["item"], "sell": r["sell"], "need": _NEED[k][0],
             "when": _NEED[k][1] + ": " + ", ".join(f"{label} {db[r['item']]['stats'][st]:g}" for st, label in _STAT if db[r["item"]]["stats"].get(st))}
            for k, r in sorted(rows.items(), reverse=True)]


for sh in list(sim_builds):
    tabs = []
    for st in _PLAY[sh]:
        old = next((t for t in _tabs if sh == "petrus" and t["id"] == _OLD_TABS.get(st["id"])), None)
        if old:
            assert old["full"] == st["full"], f"petrus {st['id']}: the coach and guide_data.py disagree"
            tabs.append(dict(old, id=st["id"], name=st["name"]))
        else:
            tabs.append({"id": st["id"], "name": st["name"], "first_back": _first_shop(sh, st["full"]), "core": st["full"][:3], "full": st["full"],
                         "defence": _coach_alt(_COACH_ALTS[sh][st["id"]]), "note": st["note"], "blind": [NEW_BLIND, CC_BLIND]})
    sim_builds[sh] = dict(sim_builds[sh], tabs=tabs)
    for t in tabs:
        names |= set(t["first_back"]) | set(t["full"]) | {x for d in t["defence"] for x in (d["item"], d["sell"])}
        print(sh, t["id"], t["first_back"], [(d["sell"], d["item"]) for d in t["defence"]])


# Guard: refuse to write the site if a Sim's-pick first-back item builds into nothing in that build.
for sh, b0 in sim_builds.items():
    for b in [b0] + b0.get("tabs", []):
        used = set().union(*(_parts(n) for n in set(b["core"]) | set(b["full"])))
        orphans = [n for n in b["first_back"] if n not in used]
        if orphans:
            raise SystemExit(f"{sh} {b.get('name', '')}: first back {orphans} builds into nothing in the core/full "
                             f"build (Muzzy's rule). Re-run tools/first_back_in_build.py.")
out["builds_sim"] = sim_builds
# Passive stones' in-game text, shown next to the loadout picture (Muzzy 2026-12-21: "the passive stones in
# the Loadout have an ability. that ability should be present in the empty space next to the loadout image")
out["passive_text"] = {s["passive"]["label"].split(" - ")[-1]: s["passive"]["text_final"]
                       for s in json.load(open(os.path.join(ROOT, "data", "spirit_stones.json"),
                                               encoding="utf-8"))["spirit_stones"]
                       if s.get("category") == "Passive" and s.get("passive")}


def with_parts(n):
    """The item and everything it builds from (for the lineage view)."""
    yield n
    for c in db[n]["builds_from"]:
        yield from with_parts(c)


names = {m for n in names for m in with_parts(n)}
out["items"] = {n: {"cost": db[n]["cost_total"], "stats": db[n]["stats"],
                    "from": db[n]["builds_from"],
                    "passives": [p["name"] for p in db[n].get("passives", [])],
                    # full text for the hover pop-up (Muzzy 2026-12-20)
                    "effects": [{"name": p["name"], "kind": p.get("type", ""), "text": p["text"]}
                                for p in db[n].get("passives", []) + db[n].get("actives", [])]}
                for n in sorted(names)}
out["builds"] = S
abil = {}
for f in ("shapers_A-K.json", "shapers_L-Z.json"):
    D = json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
    L = D if isinstance(D, list) else D.get("shapers", list(D.values()))
    for s in L:
        if isinstance(s, dict) and s.get("name", "").lower() in out["shapers"]:
            abil[s["name"].lower()] = {a["slot"].upper(): a["name"] for a in s["abilities"]}
            out["shapers"][s["name"].lower()]["ability_text"] = {
                a["slot"].upper(): {"text": a.get("description") or a.get("summary") or "",
                                    "cooldown": a.get("cooldown_text")} for a in s["abilities"]}
for sh in out["shapers"]:
    out["shapers"][sh]["abilities"] = abil[sh]

# Each camp's fight time and Vanquish use on the page the guide recommends
# (sim run_clear, no recall), for the map pop-ups.
import three_loadouts as tl  # noqa: E402
# Desecrator Warden, Viridian Ravager: MY CALL, the page the sim ran every fight on (search2.NEW_SHAPERS, by kit:
# Desecrator a tank like Basko/Salous, Viridian a physical damage that ramps like Petrus). No page was scored for
# them (tools/three_loadouts.py has the first four only); the site says "not tested in the sim".
PICK = {"basko": "warden", "petrus": "ravager", "salous": "warden", "freia": "duelist",
        "desecrator": "warden", "viridian": "ravager"}   # = site/src/guide.ts PICK
for sh in ("desecrator", "viridian"):
    assert PICK[sh] == s2.NEW_SHAPERS[sh][0]
bases = tl.bases()
bases["freia"] = dict(bases["basko"], shaper="freia")
for sh in ("desecrator", "viridian"):
    bases[sh] = dict(bases["basko"], shaper=sh, max_order=MAX_ORDER[sh])   # = search2.shaper_setup
HIS = dict(tl.HIS, duelist=("his Duelist page", {"Power": 10.3}))   # = freia_pipeline.PAGES
for sh, route in routes.items():
    _, page = HIS[PICK[sh]]
    # run_clear takes camps only and adds his own Money Pigs after them (knob pigs_after_clear): a tree route that
    # ends on the pigs (Desecrator, Viridian) passes the camps and keeps that pigs row as its last stop.
    clear = [c for c in route if not c.startswith("boar")]
    assert clear == route or clear == route[:-1], f"{sh}: pigs only as the last stop"
    r = sim.run_clear(dict(bases[sh], page=page, passive=(PICK[sh],), order=orders[sh], route=clear))
    out["shapers"][sh]["camps"] = [{"id": x["camp"], "fight_s": round(x["end"] - x["start"], 1),
                                    "walk_s": round(x["walk_s"], 1), "start_s": round(x["start"], 1),
                                    "level": x["level"], "hp": round(x["hp"]), "vanquish": x["vanquish"]}
                                   for x in r["log"][:len(route)]]   # route stops only (run_clear adds a pigs row after)
    assert len(out["shapers"][sh]["camps"]) == len(route)
    print(sh, [(c["id"], c["fight_s"], c["vanquish"]) for c in out["shapers"][sh]["camps"]])
json.dump(out, open(OUT, "w", encoding="utf-8"), default=int)
print(abil)
