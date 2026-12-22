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
out ={"image_size": terrain.size(), "camps": camps, "shapers": {}}
for sh, route in routes.items():
    stops = [sim.FOUNTAIN_ID] + route
    lane, _ = sim.nearest_lane(route[-1])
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
                          "levels": seq}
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
# The sim's own pick after the first clear (tools/item_builds.py), for the
# site's "Game's pick | Sim's pick" switch.
IB = os.path.join(ROOT, "results", "item_builds.json")
sim_builds = {}
if os.path.exists(IB):
    for sh, r in json.load(open(IB, encoding="utf-8"))["shapers"].items():
        sim_builds[sh] = {"first_back": r["first_back"]["best"]["buys"],
                          "core": r["core"]["triple"]["best"]["items"],
                          "full": r["full"]["best"]["items"]}
        for k in ("first_back", "core", "full"):
            names |= set(sim_builds[sh][k])
# Basko's Sim's pick = the cooldown bruiser build (Muzzy 2026-12-21: "get his cooldowns low so he can
# cycle his abilities better ... bruiser with cooldowns"; "update the basko page"). tools/basko_cooldown.py.
BC = json.load(open(os.path.join(ROOT, "results", "basko_cooldown.json"), encoding="utf-8"))
sim_builds["basko"] = {k: BC["pick"][k] for k in ("first_back", "core", "full")}
# Muzzy (2026-12-21): Creation out, "another haste defense or haste health item in it's place" -> Rebirth
sim_builds["basko"]["full"] = json.load(open(os.path.join(ROOT, "results", "basko_last_slot.json"), encoding="utf-8"))["pick"]
# Muzzy (2026-12-21): Subjugation 3rd for survivability, Betrayal 6th (tools/basko_third.py; core .668 vs .762)
_B3 = json.load(open(os.path.join(ROOT, "results", "basko_third.json"), encoding="utf-8"))["pick"]
sim_builds["basko"]["core"], sim_builds["basko"]["full"] = _B3["core"], _B3["full"]
# Muzzy's own build (2026-12-21, tools/basko_his_build.py): Command first back, Justice > Ambition >
# Subjugation > Rebirth > Conquest > Finesse (6th searched). Overrides the above.
_HB = json.load(open(os.path.join(ROOT, "results", "basko_his_build.json"), encoding="utf-8"))["pick"]
sim_builds["basko"]["core"], sim_builds["basko"]["full"] = _HB["core"], _HB["full"]
for k in ("first_back", "core", "full"):
    names |= set(sim_builds["basko"][k])
# Freia's Sim's pick = the on-hit / sustain build (Muzzy 2026-12-20)
sim_builds["freia"] = {k: FR["pick"][k] for k in ("first_back", "core", "full")}
# Full build = the search's best (Haste 140). Muzzy picked it (2026-12-20, "140") over the
# 180-Haste build from tools/freia_haste_check.py (Fate, Resonance, Finesse: faster but weaker fights).
# Round 3 (2026-12-21): Muzzy kept the core and asked to test Impulse, Zeal, Justice, Ruin for the
# last 3 (tools/freia_item_test.py). Full build = core + the best 3 from that test.
IT = json.load(open(os.path.join(ROOT, "results", "freia_item_test.json"), encoding="utf-8"))
sim_builds["freia"]["full"] = IT["rows"][0]["items"]
# Round 7 (2026-12-21): Muzzy swapped Betrayal for Zeal (tools/freia_last_slot.py "pick").
sim_builds["freia"]["full"] = json.load(open(os.path.join(ROOT, "results", "freia_last_slot.json"), encoding="utf-8"))["pick"]
# Defence row, only if needed (Muzzy's list; tools/freia_defence.py says which item to sell)
DF = json.load(open(os.path.join(ROOT, "results", "freia_defence.json"), encoding="utf-8"))
# Muzzy (2026-12-21): "Alt Final ... the item you sell, and what you buy instead ... with a statement:
# If you need MR (magic resist). If you need AR (Armor), etc"
NEED = {"Equilibrium": "If you need AR (Armor)", "Stability": "If you need MR (Magic Resist)",
        "Momentum": "If you face lots of CC (stuns, roots)", "Rebirth": "If you keep getting burst down",
        "Betrayal": "If you need MR but want to keep your damage"}
sim_builds["freia"]["defence"] = [{"item": n, "sell": d["sell"], "when": d["when"], "need": NEED[n]}
                                  for n, d in DF["items"].items()]
names |= set(DF["items"])
# Basko's Alt final row, same as Freia's (Muzzy 2026-12-21: "it's a Sim section like you did for Freia")
# Muzzy (2026-12-21): "i think stability is out honestly. i think if I need more tankiness, we remove conquest
# and put in something with HIGH MR and HP. if i need more armor, i should swap out momentum with some HIGH
# ARMOR and HP item." tools/basko_alt.py scored every Health + MR / Health + Armor legendary:
#   MR (sell Conquest): Faith .867, Retribution .866, Oppression .883 (tie) -> Faith, the most MR + Health.
#   AR (sell Momentum): Prosperity 1.026 (only 20 Armor; its lead is farming), Vengeance .995 (30 Armor + Power),
#   Glory .935 -> Glory, the most Armor + Health, as asked (Vengeance's edge is damage, not tankiness).
BD = json.load(open(os.path.join(ROOT, "results", "basko_alt.json"), encoding="utf-8"))["kinds"]
ALT_PICK = {"MR": ("Faith", "heavy magic damage: Magic Resist 50, Health 325"),
            "AR": ("Glory", "heavy physical damage: Armor 40, Health 400, and it burns nearby enemies")}
sim_builds["basko"]["defence"] = [{"item": ALT_PICK[k][0], "sell": BD[k]["sell"], "when": ALT_PICK[k][1],
                                   "need": BD[k]["need"]} for k in ("MR", "AR")]
names |= {"Faith", "Glory"}
for k in ("first_back", "core", "full"):
    names |= set(sim_builds["freia"][k])
# First back = only pieces of the shaper's own core / full build (Muzzy 2026-12-21: "don't make me buy
# things that don't build into the core or final build"). tools/first_back_in_build.py.
FB = json.load(open(os.path.join(ROOT, "results", "first_back_in_build.json"), encoding="utf-8"))
for sh in ("basko", "petrus", "salous"):
    # show what he HOLDS after the shop, not the steps: "Power, Command" = Power completed into Command
    sim_builds[sh]["first_back"] = [n for n in FB[sh]["best"]["inventory"] if n not in ("Resilience",)]
    names |= set(sim_builds[sh]["first_back"])
sim_builds["basko"]["first_back"] = _HB["first_back"]   # Muzzy: Command (Hunger doesn't fit: 249 vim left)

# Petrus: three build tabs (Muzzy 2026-12-21: "I think we need a few build tabs for Petrus. Armor Bruiser,
# Scaling, and Burst"; put live "1a"). Sources: tools/petrus_tabs.py + petrus_tabs_detail.py (Armor),
# petrus_round3.py + petrus_scaling_alt.py (Scaling = Glory tank: "glory fits a tanky build best"),
# petrus_burst.py (Burst: "high dmg output on hit with my Q and items that reduce their resistances").
# Alt final, Muzzy: "faith is generally good for a roaming shaper because it gives the shield time to tick up.
# stability is the option against high CC enemy teams."
_R = lambda f: json.load(open(os.path.join(ROOT, "results", f), encoding="utf-8"))  # noqa: E731
_PT, _PD, _PS, _PB = _R("petrus_tabs.json"), _R("petrus_tabs_detail.json"), _R("petrus_scaling_alt.json"), _R("petrus_burst.json")
_INV = lambda fb: [n for n in fb["inventory"] if n != "Resilience"]  # noqa: E731
_ALT = {"Faith": ("If you need MR (Magic Resist)",
                  "heavy magic damage, or roaming: Magic Resist 50, Health 325, and a magic shield that builds while you roam"),
        "Stability": ("If you face lots of CC (stuns, roots)",
                      "30% shorter stuns and a speed burst after each one; Magic Resist 30, Health 300, Haste 20")}


def _alt(sells):
    return [{"item": a, "sell": s, "need": _ALT[a][0], "when": _ALT[a][1]} for a, s in sells.items()]


_tabs = [
    {"id": "armor", "name": "Armor Bruiser", "first_back": _INV(_PT["tabs"]["armor"]["first_back"]),
     # Sim 2.0 pick with weaving (Muzzy 2026-12-22 "1. sims"; results/sim2_picks.md: +0.096, top share 100%;
     # his earlier Decay > Ambition > Justice > Faith > Adamance > Defiance ties at +0.085 / 88%). Alt sells:
     # tools/alt_sells.py (results/alt_sells.json) (60% magic game; Stability's anti-stun passive is not in the sim).
     "full": ["Decay", "Vengeance", "Ambition", "Subjugation", "Adamance", "Defiance"],
     "defence": _alt({"Faith": "Defiance", "Stability": "Defiance"}),
     "note": "Armor bruiser: Decay, then Vengeance (Health, Armor, and basic attacks that burn), then Ambition "
             "(more Haste and Lifedrain the lower your Health). Subjugation cuts the damage of whoever you hit; "
             "Adamance and Defiance finish it. Land a basic attack between abilities. Health 3318, Armor 246 "
             "at 25:00."},
    # Scaling, updated after two watched practice matches (Muzzy 2026-12-21). Was the Glory tank (Strife > Glory >
    # Justice > Prosperity > Rebirth > Decay); Glory out ("I'm not near enemies long enough for it to matter"),
    # Subjugation in (tools/petrus_no_glory.py: 1.531 vs 1.493, tie, best duel survival). Order is Muzzy's:
    # "Strife ... get might right after strife so that it can build up the stacks, but then build discipline out
    # of the original resilience ... subjugation as the 2nd legendary item. then maybe decay (building off that
    # might), then back to justice, then rampancy, then faith." Sim: 1.525 (ties the other orders, <= .006).
    {"id": "scaling", "name": "Scaling", "first_back": ["Might", "Life"],
     # Justice before Decay (Muzzy 2026-12-23 "1. yes"; ground-truth sim: +1.506 vs +1.306, core +1.364 vs
     # +0.964, results/ground_truth_rerun.md "Scaling A").
     # Sim 2.0 pick with weaving (Muzzy 2026-12-22 "1. sims"); 6th = Rampancy: his rule "whichever one keeps me
     # alive for longer" -> sim survival: Rampancy duel lead .028, Health 3674, worst -0.128 vs Rebirth .017,
     # 3536, -0.130 and Justice .025, 3336, -0.135 (results/sim2_picks.json playstyle + grid; Rebirth's Ashborn
     # heal is in the sim). Mean +0.053, tie with Justice +0.054.
     "full": ["Strife", "Subjugation", "Judgement", "Decay", "Faith", "Rampancy"],
     "defence": _alt({"Stability": "Rampancy"}),
     "note": "Strife first. Then buy a second Might straight away: Strife replaces Might's Soul Collector, so a "
             "new Might starts its stacks again (up to 30: +120 Health, +15 Power) and carries them into Decay. "
             "Turn your starting Resilience into Discipline, then Subjugation: it cuts the damage of whoever you "
             "hit, so you don't need to stay on them. Then Judgement, Decay, Faith (Magic Resist and a magic "
             "shield) and Rampancy (Power = 1.5% of your max Health). Health 3674, Armor 127, Magic Resist 132 "
             "at 25:00."},
    {"id": "burst", "name": "Burst", "first_back": _INV(_PB["first_back"]),
     # Conquest 4th (Muzzy 2026-12-23 "2. yes"; ground-truth sim: level-11 kill 2.85 s vs 3.88 s with
     # Conquest 3rd, level 16 the same 2.83 s, results/ground_truth_rerun.md "Burst H").
     # Burst check pick (notes/sim2/BURST_CHECK.md: +0.987, top share 78%; Muzzy 2026-12-22 "1. sims").
     # Alt sells: tools/alt_sells.py (results/alt_sells.json) (Faith sells Divinity; Stability sells Conquest on stats
     # only, its anti-stun passive is not in the sim).
     "full": ["Destruction", "Judgement", "Rage", "Potency", "Conquest", "Divinity"],
     "defence": _alt({"Faith": "Divinity", "Stability": "Conquest"}),
     # Muzzy (2026-12-21): Decay out ("it takes 3 seconds for the dmg to come through ... a great dmg item for
     # when you're tanky"). Kill times: BURST_CHECK.md "Conquest's passive, with weaving".
     "note": "Armor cut first: Destruction and Judgement, then Rage (ignores half their bonus Armor) so every hit "
             "lands harder. Potency adds lightning to your Q; Conquest makes the basic attack after each ability "
             "hit hard, so land a basic between abilities. Divinity finishes it. Kills a level-11 enemy in about "
             "1.6 s, level 16 in about 1.1 s. Power 239 but only 1948 Health: get in, kill, get out."},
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
PICK = {"basko": "warden", "petrus": "ravager", "salous": "warden", "freia": "duelist"}   # = site/src/guide.ts PICK
bases = tl.bases()
bases["freia"] = dict(bases["basko"], shaper="freia")
HIS = dict(tl.HIS, duelist=("his Duelist page", {"Power": 10.3}))   # = freia_pipeline.PAGES
for sh, route in routes.items():
    _, page = HIS[PICK[sh]]
    r = sim.run_clear(dict(bases[sh], page=page, passive=(PICK[sh],), order=orders[sh], route=route))
    out["shapers"][sh]["camps"] = [{"id": x["camp"], "fight_s": round(x["end"] - x["start"], 1),
                                    "walk_s": round(x["walk_s"], 1), "start_s": round(x["start"], 1),
                                    "level": x["level"], "hp": round(x["hp"]), "vanquish": x["vanquish"]}
                                   for x in r["log"][:len(route)]]   # route stops only (run_clear adds a pigs row after)
    print(sh, [(c["id"], c["fight_s"], c["vanquish"]) for c in out["shapers"][sh]["camps"]])
json.dump(out, open(OUT, "w", encoding="utf-8"), default=int)
print(abil)
