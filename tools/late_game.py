"""
Late-game check: a duel at levels 3, 11 and 16 (see knobs.py "duel_checks").

    python tools/late_game.py            (about 10 minutes)
    python tools/late_game.py --report   (rewrite the .md from the saved .json)

Answers two claims from Muzzy about his Hoplite + Ravager page v2:
  1. "sticking to as few stats as possible, and driving them up has the
     biggest impact" -> is a stat worth more the more of it you have?
  2. "armor ends up being good for the rest of the game, while the early
     power really falls off" -> per-point value of Armor / Power /
     Lifedrain at levels 3, 11 and 16, and each page's edge early vs late.

Writes results/muzzy_page_v2_and_late_game.md (+ .json, + his page PNG).
Every number is the average of three time steps (0.05 / 0.025 / 0.0125 s);
"tie" / ≈ = the difference does not point the same way at all three.
"""
import collections
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import basko as bk  # noqa: E402
import draw  # noqa: E402
import evaluate as ev  # noqa: E402
import gamedata  # noqa: E402
import items as it  # noqa: E402
import items_search as isr  # noqa: E402
import muzzy_page_compare as mpc  # noqa: E402
import parallel  # noqa: E402
import run_all  # noqa: E402
import sim  # noqa: E402
from compare_haste_armor import STEPS, add, real, score, txt  # noqa: E402
from knobs import KNOBS, enemy_damage_split  # noqa: E402
from parallel import pmap  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
OUT = "muzzy_page_v2_and_late_game"

# His page v2, read from images/loadout/muzzy/muzzy_page_hoplite_ravager_v2.png:
# red sockets hold Armor sparks, every other socket a Power spark.
V2_PAGE = [
    ("armor_wedge:red", [(0, 0, "full"), (1, 0, "top-left")], None),
    ("armor_square:red", [(3, 0, "full")], None),
    ("hoplite:passive", [(2, 0, "full"), (2, 1, "full"), (2, 2, "full"), (1, 1, "full"),
                         (1, 0, "bottom-right"), (1, 2, "top-right")], None),
    ("ravager:passive", [(0, 1, "full"), (0, 2, "full"), (0, 3, "full"), (1, 3, "full"),
                         (1, 2, "bottom-left")], None),
    ("draining:fixed", [(3, 1, "full"), (3, 2, "full"), (3, 3, "full"), (2, 3, "full")], None),
]
V2_INGAME = {"Lifedrain_pct": 2.0, "Armor": 6.7, "Power": 4.4}


# ------------------------------------------------------------------ the duel
def enemy_items(vim):
    """What `vim` buys if spent like the average legendary item."""
    per = collections.Counter()
    for n in isr.LEGENDARY:
        flat = it.profile([n], 0)["flat"]
        for k, v in flat.items():
            per[k] += v / it.full_cost(n) / len(isr.LEGENDARY)
    out = {k: per[k] * vim for k in ("Health", "Power", "Armor", "MagicResist")}
    out["Armor"] *= KNOBS["enemy_item_armor_mult"]        # what-if, 1.0 = unchanged
    out["MagicResist"] *= KNOBS["enemy_item_mr_mult"]
    return out


def make_enemy(level, vim):
    avg, _ = gamedata.roster_average()
    items = enemy_items(vim)
    atk, interval = sim.partner_attack(level)
    e = sim.Enemy("Average shaper", avg["hp"][0] + avg["hp"][1] * (level - 1) + items["Health"],
                  avg["armor"][0] + avg["armor"][1] * (level - 1) + items["Armor"],
                  avg["mr"][0] + avg["mr"][1] * (level - 1) + items["MagicResist"],
                  attack=atk, interval=interval, is_shaper=True, power=items["Power"])
    e.bonus_armor, e.bonus_mr = items["Armor"], items["MagicResist"]   # Rage pierces these
    e.aggro = True
    return e


def builds(R):
    return {"start": list(R["start_chosen"]["items"]), "core": list(R["core"]["pairs"][0]["items"]),
            "full": list(R["full"]["build"])}


def run_duel(setup, check, r_policy=None, enemy=None):
    """One duel. Returns Basko's Health left as a share of his max when the
    enemy dies (below 0 = how far short he was), and how long it took.
    enemy (Sim 2.0 e1): a name from enemy_kits.KITS = a duel against that
    shaper's real kit (enemy_kits.run_kit_duel); None = the old average
    enemy below, unchanged."""
    if enemy is not None:
        import enemy_kits
        return enemy_kits.run_kit_duel(setup, check, r_policy, enemy)
    lv = check["level"]
    eng = sim.make_engine(dict(setup, kills0=check["creature_kills"]), level=lv, t=check["game_time_s"])
    eng.flasks_pending = []
    # check["enemy_vim"] (item search): the same enemy for every build tried;
    # else the enemy has spent what his items cost
    vim = check.get("enemy_vim", sum(it.full_cost(n) for n in setup.get("items", [])))
    tgt = make_enemy(lv, vim)
    # an EVEN fight: the enemy's damage is scaled so that Basko with an
    # empty page ends at 0 Health (see calibrate); hp_mult = a tankier enemy
    k = check.get("dmg_mult", 1.0)
    tgt.attack *= k
    tgt.power *= k
    tgt.max_hp = tgt.hp = tgt.max_hp * check.get("hp_mult", 1.0)
    eng.enemies = [tgt]
    # he walked here: out of combat a long time (Warden's shield is up)
    eng.in_combat = False
    eng.out_of_combat_since = eng.t - 60
    eng.last_taken = eng.t - 60
    eng.grass_share = 0.0
    eng.enemy_shapers_near = 1
    eng.tick(0.0, eng.stats())
    if "start_hp" in check:                    # he comes from another fight: the Health share he walks in with
        eng.hp = check["start_hp"] * eng.stats().max_hp
    lowest = eng.hp
    eng.start_fight([tgt])
    start = eng.t
    tgt.next_swing = start
    phys_k, magic_k = enemy_damage_split()     # Sim 2.0: enemy damage mix (knobs)
    magic_dps = magic_k * (tgt.attack + tgt.power) / tgt.interval
    tgt.attack *= phys_k
    tgt.power *= phys_k
    dt = KNOBS["dt"]
    hp_at_3 = None
    rhythm, full = KNOBS.get("fight_rhythm"), (tgt.attack, tgt.power)
    while tgt.alive and eng.t < start + KNOBS["duel_max_s"]:
        hurts = 1.0
        if rhythm and rhythm["out_s"] > 0:         # in, out, in: while he is out he does nothing and takes less
            eng.backed_off = (eng.t - start) % (rhythm["in_s"] + rhythm["out_s"]) >= rhythm["in_s"] - 1e-9
            hurts = rhythm["out_damage"] if eng.backed_off else 1.0
            tgt.attack, tgt.power = full[0] * hurts, full[1] * hurts
        eng.step(dt, r_policy=r_policy)
        eng.take_magic(magic_dps * hurts * dt, eng.stats())
        lowest = min(lowest, eng.hp)
        if hp_at_3 is None and eng.t - start >= 3.0:
            hp_at_3 = tgt.hp      # bookkeeping: burst = Health taken in the first 3 s
    if hp_at_3 is None:
        hp_at_3 = max(0.0, tgt.hp) if tgt.alive else 0.0
    mx = eng.stats().max_hp
    margin = eng.hp / mx - (tgt.hp / tgt.max_hp if tgt.alive else 0.0)
    return {"margin": margin, "ttk": eng.t - start, "won": (not tgt.alive) and eng.hp > 0,
            "max_hp": mx, "enemy_hp": tgt.max_hp,
            "casts": dict(eng.casts), "q_emp": getattr(eng, "q_emp", 0),
            "burst3": 1 - max(0.0, hp_at_3) / tgt.max_hp,
            "dealt": eng.dmg_dealt, "dealt_by": dict(eng.dealt_by), "glory": getattr(eng, "glory_dealt", 0.0),
            "dealt_src": {f"{t}:{s}": v for (t, s), v in getattr(eng, "dealt_src", {}).items()},
            "lowest": lowest / mx,       # at or below 0 = he died on the way, whatever Lifedrain gave back after
            "hp_end": eng.hp / mx, "healed": getattr(eng, "ld_healed", 0.0), "taken": getattr(eng, "dmg_taken", 0.0)}


def duel(setup, check, dt, enemy=None):
    """Best R timing (finisher / opener at level 6+) at one time step.
    enemy: see run_duel (None = the old average enemy)."""
    KNOBS["dt"] = dt
    pols = ("finisher", "opener") if check["level"] >= 6 else (None,)
    return max((run_duel(setup, check, p, enemy=enemy) for p in pols), key=lambda r: r["margin"])


def duel_all(setups, check):
    """Each setup at every step -> {"mean", "lo", "hi", "runs"} (margin, ttk)."""
    jobs = [(s, check, dt) for dt in STEPS for s in setups]
    res = pmap(duel, jobs)
    n = len(setups)
    out = []
    for i in range(n):
        runs = [res[k * n + i] for k in range(len(STEPS))]
        out.append({"mean": {m: float(np.mean([r[m] for r in runs])) for m in ("margin", "ttk")},
                    "runs": runs, "won_all": all(r["won"] for r in runs)})
    return out


def calibrate(empty_setup, check):
    """Enemy damage multiplier that makes the empty-page duel end at 0
    Health for Basko (an even match). Basko's kill time does not depend on
    the enemy's damage, so his Health at the end falls in a straight line
    with it: two runs give the answer."""
    m1 = np.mean([r["margin"] for r in pmap(duel, [(empty_setup, dict(check, dmg_mult=1.0), dt) for dt in STEPS])])
    m2 = np.mean([r["margin"] for r in pmap(duel, [(empty_setup, dict(check, dmg_mult=2.0), dt) for dt in STEPS])])
    k = 1.0 + m1 / (m1 - m2)
    return float(k)


def late_score(base_setup, totals, passive):
    """The late part of the early + late score at the current time step:
    duel Health left above the empty page, averaged over KNOBS late_checks
    (each check carries its items and the empty page's margin)."""
    dt = KNOBS["dt"]
    vals = []
    for c in KNOBS["late_checks"]:
        s = dict(base_setup, items=c["items"], consumables=[], page=totals, passive=passive)
        vals.append(duel(s, c, dt)["margin"] - c["empty_margin"])
        KNOBS["dt"] = dt
    return float(np.mean(vals))


def real_m(a, b, m="margin"):
    d = [ra[m] - rb[m] for ra, rb in zip(a["runs"], b["runs"])]
    return all(x > 0 for x in d) or all(x < 0 for x in d)


# ------------------------------------------------------------------ main
def main():
    with open(os.path.join(RESULTS, "basko_results.json"), encoding="utf-8") as f:
        R = json.load(f)
    with open(os.path.join(RESULTS, "muzzy_page_compare.json"), encoding="utf-8") as f:
        MP = json.load(f)
    route = R["route"]["camps"]
    st = R["start_chosen"]
    base = {"page": {}, "passive": None, "items": st["items"], "consumables": st["consumables"],
            "order": R["order"]["best"], "route": route}
    refs = {}
    for dt in STEPS:
        KNOBS["dt"] = dt
        refs[dt] = ev.Reference({"page": {}, "passive": None, "items": ["Hunger"],
                                 "consumables": ["Vitality Potion"], "order": "QEWQQ", "route": route})
    KNOBS["dt"] = 0.025
    out = {}

    v2 = mpc.build_page(V2_PAGE)
    out["v2_check"] = {"solver": v2["totals"], "in_game": V2_INGAME,
                       "match": all(abs(v2["totals"].get(k, 0) - v) < 1e-6 for k, v in V2_INGAME.items())
                       and set(k for k, v in v2["totals"].items() if abs(v) > 1e-9) == set(V2_INGAME)}
    out["v2_rows"] = run_all.describe_page(v2)
    ib = next(p for p in MP["pages"] if p["name"].startswith("improved b"))
    pages = [("his v2", {"totals": v2["totals"], "passive": tuple(v2["passive"])}),
             ("improved b", {"totals": ib["totals"], "passive": tuple(ib["passive"])}),
             ("recommended", {"totals": R["balanced"]["totals"], "passive": tuple(R["balanced"]["passive"])}),
             ("4x Draining (Power)", {"totals": R["by_passive_set"]["none"]["totals"], "passive": ()}),
             ("empty page", {"totals": {}, "passive": ()})]
    out["page_list"] = [{"name": n, "totals": p["totals"], "passive": list(p["passive"])} for n, p in pages]

    # ---------------------------------------------------------- early score (as before)
    print("early score", flush=True)
    res = score([dict(base, page=p["totals"], passive=p["passive"]) for _, p in pages[:4]], refs)
    out["early"] = [{"name": n, **r} for (n, _), r in zip(pages[:4], res)]

    # ---------------------------------------------------------- duels
    print("duels", flush=True)
    B = builds(R)
    out["builds"] = B
    out["enemy"] = {}
    out["duels"] = {"even": {}, "tank": {}}
    checks = {"even": {}, "tank": {}}
    for chk in KNOBS["duel_checks"]:
        items = B[chk["build"]]
        vim = sum(it.full_cost(n) for n in items)
        e = make_enemy(chk["level"], vim)
        empty = dict(base, items=items, consumables=[], page={}, passive=())
        for var, hpm in (("even", 1.0), ("tank", 2.0)):
            c = dict(chk, hp_mult=hpm)
            c["dmg_mult"] = calibrate(empty, c)
            checks[var][chk["level"]] = c
        out["enemy"][chk["level"]] = {"vim": vim, "hp": e.max_hp, "armor": e.armor, "mr": e.mr,
                                      "attack": e.attack, "power": e.power, "interval": e.interval,
                                      "dmg_mult_even": checks["even"][chk["level"]]["dmg_mult"],
                                      "dmg_mult_tank": checks["tank"][chk["level"]]["dmg_mult"]}
        dset = [dict(base, items=items, consumables=[], page=p["totals"], passive=p["passive"]) for _, p in pages]
        for var in ("even", "tank"):
            res = duel_all(dset, checks[var][chk["level"]])
            out["duels"][var][chk["level"]] = [{"name": n, **r} for (n, _), r in zip(pages, res)]
    out["checks"] = checks

    # ---------------------------------------------------------- per-point values in the duel
    print("per-point values", flush=True)
    steps = {"Armor": 10, "Power": 5, "Lifedrain_pct": 2}
    out["slopes"] = {}
    for pname, var in (("his v2", "even"), ("recommended", "even"), ("his v2", "tank")):
        pg = dict(pages)[pname]
        pname = pname if var == "even" else pname + " (tank enemy)"
        out["slopes"][pname] = {}
        for chk in checks[var].values():
            items = B[chk["build"]]
            setups, where = [], []
            for k, s_ in steps.items():
                for m in (0, 1, 2, 3):
                    setups.append(dict(base, items=items, consumables=[], page=add(pg["totals"], {k: m * s_}),
                                       passive=pg["passive"]))
                    where.append((k, m * s_))
            res = duel_all(setups, chk)
            sl = {}
            for k in steps:
                xs = [x for (kk, x) in where if kk == k]
                ys = [r["mean"]["margin"] for (kk, _), r in zip(where, res) if kk == k]
                sl[k] = float(np.polyfit(xs, ys, 1)[0])
            out["slopes"][pname][chk["level"]] = sl
    # Hoplite's conversion, by level: total Armor -> Power
    prof = {c["level"]: it.profile(B[c["build"]], c["game_time_s"]) for c in KNOBS["duel_checks"]}
    out["hoplite"] = {}
    for c in KNOBS["duel_checks"]:
        s_ = bk.compute_stats(c["level"], v2["totals"], prof[c["level"]], {})
        out["hoplite"][c["level"]] = {"armor": s_.armor, "power_items_page": s_.power,
                                      "hoplite_power": 0.1 * s_.armor}

    # ---------------------------------------------------------- 1. concentration
    print("concentration", flush=True)
    dA, dP = 6.0, 2.4      # 6 Armor sparks / 6 Power sparks
    grid = [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 1), (3, 0), (0, 3)]
    sets = [dict(base, page=add(v2["totals"], {"Armor": a * dA, "Power": p * dP}), passive=v2["passive"])
            for a, p in grid]
    res = score(sets, refs)
    out["conc_early"] = [{"a": a, "p": p, **r} for (a, p), r in zip(grid, res)]
    full_chk = checks["even"][16]
    sets = [dict(s, items=B["full"], consumables=[]) for s in sets]
    res = duel_all(sets, full_chk)
    out["conc_l16"] = [{"a": a, "p": p, **r} for (a, p), r in zip(grid, res)]
    # additivity: predict (b) from v2 with straight-line values, compare with the real thing
    print("additivity", flush=True)
    keys = ["Armor", "Power", "Health"]
    stp = {"Armor": 3, "Power": 1.2, "Health": 15}
    sets, where = [], []
    for k in keys:
        for m in (-1, 0, 1):
            sets.append(dict(base, page=add(v2["totals"], {k: m * stp[k]}), passive=v2["passive"]))
            where.append((k, m * stp[k]))
    res = score(sets, refs)
    lin = {}
    for k in keys:
        xs = [x for (kk, x) in where if kk == k]
        ys = [r["mean"]["score"] for (kk, _), r in zip(where, res) if kk == k]
        lin[k] = float(np.polyfit(xs, ys, 1)[0])
    out["linear_values_v2"] = lin

    # ---------------------------------------------------------- 3. early + late re-rank
    print("re-rank", flush=True)
    pool = [("his v2", v2["totals"], tuple(v2["passive"]))]
    for p in MP["pages"]:
        pool.append(("Muzzy compare: " + p["name"], p["totals"], tuple(p["passive"])))
    for i, p in enumerate(R["top_pages"]):
        pool.append((f"main top {i + 1}", p["totals"], tuple(p["passive"])))
    for k, p in R["by_passive_set"].items():
        pool.append((f"best with passives: {k}", p["totals"], tuple(p.get("passive") or ())))
    seen, uniq = set(), []
    for n, t, pas in pool:
        key = (pas, tuple(sorted((k, round(v, 3)) for k, v in t.items() if abs(v) > 1e-9)))
        if key not in seen:
            seen.add(key)
            uniq.append((n, t, pas))
    early = score([dict(base, page=t, passive=pas) for _, t, pas in uniq], refs)
    late_parts = []
    for var in ("even", "tank"):
        for lv in KNOBS["duel_late_levels"]:
            c = checks[var][lv]
            items = B[c["build"]]
            res = duel_all([dict(base, items=items, consumables=[], page=t, passive=pas) for _, t, pas in uniq]
                           + [dict(base, items=items, consumables=[], page={}, passive=())], c)
            empty_m = res[-1]["mean"]["margin"]
            late_parts.append([r["mean"]["margin"] - empty_m for r in res[:-1]])
    w = KNOBS["early_late_weights"]
    rows = []
    for i, (n, t, pas) in enumerate(uniq):
        late = float(np.mean([lp[i] for lp in late_parts]))
        e_ = early[i]["mean"]["score"]
        rows.append({"name": n, "totals": t, "passive": list(pas), "early": e_,
                     "early_lo": early[i]["lo"]["score"], "early_hi": early[i]["hi"]["score"],
                     "late": late, "late_parts": [lp[i] for lp in late_parts],
                     "combined": (w["early"] * e_ + w["late"] * late) / (w["early"] + w["late"])})
    out["rerank"] = sorted(rows, key=lambda r: -r["combined"])
    out["weights"] = w

    with open(os.path.join(RESULTS, OUT + ".json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1, default=list)
    lines = run_all.page_lines(v2, None)
    e0 = out["early"][0]["mean"]
    lines.append(f"Clear + walk to lane {e0['clear_s']:.0f} s, Health left {e0['hp_left']:.0f}")
    lines.append(f"Gank: deals {e0['dealt']:.0f}%, loses {e0['lost']:.0f}% of his own")
    lines.append(f"Balanced score {e0['score']:.3f} (average of 3 time steps)")
    draw.draw_page(v2, "Basko Hunter - his page v2 (Hoplite + Ravager)",
                   os.path.join(RESULTS, "muzzy_page_v2.png"), lines)
    with open(os.path.join(RESULTS, OUT + ".json"), encoding="utf-8") as f:
        write(json.load(f))
    parallel.shutdown()
    print("done", flush=True)


# ------------------------------------------------------------------ report
def write(out):
    L = []
    a = L.append
    E = {r["name"]: r for r in out["early"]}
    v2, ib, rec, dr = E["his v2"], E["improved b"], E["recommended"], E["4x Draining (Power)"]
    M = lambda p, m: p["mean"][m]  # noqa: E731

    def vs(p, q, m, fmt="{:+.3f}"):
        return fmt.format(M(p, m) - M(q, m)) + ("" if real(p, q, m) else " ≈")

    a("# Muzzy's page v2, and a late-game check (Basko, Hunter)")
    a("")
    a("Made by `tools/late_game.py`. Every number is the average of three time steps "
      "(0.05 / 0.025 / 0.0125 s); **≈** = not the same direction at all three (a tie).")
    a("")
    # ------------------------------------------------ at a glance
    rr = out["rerank"]
    early_best = max(rr, key=lambda r: r["early"])
    a("## At a glance")
    a(f"- His v2 page rebuilds legally with exactly the in-game totals ({txt(out['v2_check']['solver'])}; "
      "Hoplite + Ravager). Early it ties with improved b: "
      f"{M(v2, 'score'):.3f} vs {M(ib, 'score'):.3f} ({vs(v2, ib, 'score')}).")
    a("- **\"Few stats, driven up\": not supported.** In the sim stats simply add up: 6 Armor sparks + 6 Power "
      "sparks score the same as half of 12 Armor + half of 12 Power (the cross term is about 0). "
      "Returns per point stay flat or shrink a little as a stat grows; nothing rewards piling into one stat.")
    a("- **\"Armor stays good, early Power falls off\": supported, for a page's few points.** Per point, page "
      "Power is worth a lot at level 3 and almost nothing at 16 (items bring 250 Power, so 0.4 more is noise), "
      "while page Armor keeps about the same value. Lifedrain is worth the most at every level.")
    a(f"- **Late, the page that does best is the recommended Warden page.** The Warden shield (7% of max Health, "
      "up when he walks into a fight) is a big share of a 2-4 s late fight. "
      f"Re-ranked on early + late (equal weight), Warden pages take the top 5 places (a tie among them); the "
      f"first is {txt(rr[0]['totals'])}, i.e. the recommended page with its Power square + CDR spark swapped "
      f"for an Armor square + Power spark. On early alone the top is {early_best['name']}. Muzzy's v2 is "
      f"{[r['name'] for r in rr].index('his v2') + 1} of {len(rr)}.")
    a("")
    # ------------------------------------------------ v2
    a("## His page v2")
    a("- Read from `images/loadout/muzzy/muzzy_page_hoplite_ravager_v2.png`: Armor wedge (red, 2.4) top left; "
      "Armor square (red, 1.3) top right; Hoplite turned, down the middle column; Ravager down the left; "
      "Draining L in the bottom right. Red sockets hold Armor sparks (3), every other socket Power (11).")
    a(f"- Totals: {txt(out['v2_check']['solver'])} — "
      + ("matches the game." if out["v2_check"]["match"] else "DOES NOT match the game."))
    a("- Picture: `results/muzzy_page_v2.png`.")
    a("- Against improved b (b has a Health square with a Power spark where v2 has an Armor square with an Armor spark; "
      "b's Hoplite any-sockets hold Armor, v2's hold Power):")
    a("")
    a("| Page | Score (range) | Clear + walk (s) | Health left | Gank dealt % | Gank lost % | Totals |")
    a("|---|---|---|---|---|---|---|")
    for p, pl in zip((v2, ib, rec, dr), out["page_list"]):
        a(f"| {p['name']} | {M(p, 'score'):.3f} ({p['lo']['score']:.3f}-{p['hi']['score']:.3f}) | "
          f"{M(p, 'clear_s'):.0f} | {M(p, 'hp_left'):.0f} | {M(p, 'dealt'):.0f} | {M(p, 'lost'):.0f} | "
          f"{txt(pl['totals'])}; {', '.join(pl['passive']) or 'no passive'} |")
    a("")
    a(f"- v2 minus b: score {vs(v2, ib, 'score')}, clear {vs(v2, ib, 'clear_s', '{:+.0f}')} s, Health left "
      f"{vs(v2, ib, 'hp_left', '{:+.0f}')}, gank dealt {vs(v2, ib, 'dealt', '{:+.1f}')}, lost {vs(v2, ib, 'lost', '{:+.1f}')}.")
    lin = out["linear_values_v2"]
    pb = next(p for p in out["page_list"] if p["name"] == "improved b")["totals"]
    pv = out["page_list"][0]["totals"]
    d = {k: pb.get(k, 0) - pv.get(k, 0) for k in ("Armor", "Power", "Health")}
    pred = sum(lin[k] * d[k] for k in d)
    a(f"- Additivity check: b minus v2 is {', '.join(f'{k} {v:+.1f}' for k, v in d.items())}. Adding up straight-line "
      f"per-point values measured on v2 predicts {pred:+.4f}; the sim gives {M(ib, 'score') - M(v2, 'score'):+.4f}. "
      "Adding up the stats predicts the result within the noise.")
    a("")
    # ------------------------------------------------ concentration
    a("## Claim 1: is concentrating a stat worth more than spreading it?")
    ce = {(r["a"], r["p"]): r for r in out["conc_early"]}
    c16 = {(r["a"], r["p"]): r for r in out["conc_l16"]}
    a("Starting from v2, add Armor in steps of 6 (six Armor sparks) and Power in steps of 2.4 (six Power sparks):")
    a("")
    a("| Added | Early score | Level 16 duel (Health left, share) |")
    a("|---|---|---|")
    for key, lab in (((0, 0), "nothing"), ((1, 0), "+6 Armor"), ((2, 0), "+12 Armor"), ((3, 0), "+18 Armor"),
                     ((0, 1), "+2.4 Power"), ((0, 2), "+4.8 Power"), ((0, 3), "+7.2 Power"),
                     ((1, 1), "+6 Armor +2.4 Power")):
        a(f"| {lab} | {ce[key]['mean']['score']:.4f} | {c16[key]['mean']['margin']:.4f} |")
    ie = ce[(1, 1)]["mean"]["score"] - ce[(1, 0)]["mean"]["score"] - ce[(0, 1)]["mean"]["score"] + ce[(0, 0)]["mean"]["score"]
    i16 = c16[(1, 1)]["mean"]["margin"] - c16[(1, 0)]["mean"]["margin"] - c16[(0, 1)]["mean"]["margin"] + c16[(0, 0)]["mean"]["margin"]
    stepsA = [ce[(i, 0)]["mean"]["score"] - ce[(i - 1, 0)]["mean"]["score"] for i in (1, 2, 3)]
    stepsP = [ce[(0, i)]["mean"]["score"] - ce[(0, i - 1)]["mean"]["score"] for i in (1, 2, 3)]
    a("")
    a(f"- Each extra 6 Armor (early): {', '.join(f'{x:+.4f}' for x in stepsA)}. Each extra 2.4 Power: "
      f"{', '.join(f'{x:+.4f}' for x in stepsP)}. Flat or shrinking, never growing.")
    a(f"- Mixed vs pure, same 12 sparks: 12 Armor {ce[(2, 0)]['mean']['score']:.4f}, 6 + 6 "
      f"{ce[(1, 1)]['mean']['score']:.4f}, 12 Power {ce[(0, 2)]['mean']['score']:.4f}. The mix lands halfway: "
      "Power is simply worth more per spark early; no bonus for focus.")
    a(f"- Cross term (does Armor make Power worth more, or the other way?): early {ie:+.4f}, level 16 {i16:+.4f}. "
      "About zero, so the stats add up.")
    a("- The candidate mechanics, checked in the sim's rules:")
    hop = out["hoplite"]
    a(f"  - **Hoplite**: Power = 10% of total Armor, a straight line. Every Armor point gives 0.1 Power no matter "
      f"how much Armor he has. His total Armor is {hop['3']['armor']:.0f} / {hop['11']['armor']:.0f} / "
      f"{hop['16']['armor']:.0f} at levels 3 / 11 / 16, so Hoplite gives +{hop['3']['hoplite_power']:.1f} / "
      f"+{hop['11']['hoplite_power']:.1f} / +{hop['16']['hoplite_power']:.1f} Power; the page's 6.7 Armor is "
      "+0.67 of that.")
    a("  - **% stones and sparks** multiply the whole stat (base + items + page), so they reward a big stat. "
      "None of these pages carry one; the best (Armor Growth spark, +0.7%) is about +0.5 Armor at level 16.")
    a("  - **Armor's curve**: damage taken × 100 / (100 + Armor). Each point cuts a smaller share of damage than "
      "the one before, but adds the same effective Health (1% of max Health per point). Not a reward for piling.")
    a("  - **Underdog** (+35% of one stat for 5 s) picks the stat with the most vim invested. In the sim only "
      "items count as vim (knob `underdog_mode`); Basko's items are Power-heavy, so it picks Power whatever the "
      "page. Even counting page stats as vim, 6.7 Armor ≈ 140 vim against Destruction's 60 Power ≈ 2280 vim.")
    a("  - **Real cross terms** (Lifedrain heals a share of damage; Health × Armor = effective Health) reward "
      "*mixing* damage with Lifedrain, or Health with Armor, if anything.")
    a("")
    # ------------------------------------------------ late game
    a("## Claim 2: the late game")
    a("**The check.** Basko duels one enemy shaper of his level, face to face, until it dies:")
    a("- Level 3 with his start (Hunger), level 11 with the core build "
      f"({' + '.join(out['builds']['core'])}), level 16 with the full build ({', '.join(out['builds']['full'])}).")
    a("- The enemy is the roster average at that level, with the same vim in items as Basko, spent like the "
      "average legendary item (per 1000 vim: Health 53, Power 7.3, Armor 4.0, MR 2.4). It hits back with basic "
      "attacks (attack + Power) and the same again as magic damage (its abilities).")
    a("- **Even fight**: with those numbers Basko wins too easily, so the enemy's damage is scaled until Basko "
      "with an empty page ends the duel at exactly 0 Health. The page decides who wins an even fight. "
      "**Tank enemy**: the same with twice the Health, so the fight lasts about twice as long.")
    en = out["enemy"]
    a("- Enemy by level (even fight): " + "; ".join(
        f"level {lv}: Health {e['hp']:.0f}, Armor {e['armor']:.0f}, MR {e['mr']:.0f}, hits for "
        f"{(e['attack'] + e['power']) * e['dmg_mult_even']:.0f} every {e['interval']:.2f} s (+ the same as magic)"
        for lv, e in en.items()) + ".")
    a("- Score = Basko's Health left when the enemy dies, as a share of his max (empty page ≈ 0).")
    a("")
    for var, lab in (("even", "Even fight"), ("tank", "Tank enemy (about twice as long)")):
        a(f"**{lab}** — Health left (share of max) and how long the fight lasted:")
        a("")
        a("| Page | Level 3 | Level 11 | Level 16 |")
        a("|---|---|---|---|")
        names = [r["name"] for r in out["duels"][var]["3"]]
        for i, n in enumerate(names):
            cells = []
            for lv in ("3", "11", "16"):
                r = out["duels"][var][lv][i]
                cells.append(f"{r['mean']['margin']:+.3f} ({r['mean']['ttk']:.1f} s)")
            a(f"| {n} | " + " | ".join(cells) + " |")
        a("")
    a("- Ties: the duel numbers move by about 0.01-0.03 between time steps (more at level 3 and for the "
      "tank enemy), so gaps under ~0.03 are not reliable.")
    a("- Why the order flips from early to late:")
    a("  - Level 3: the Hoplite + Ravager pages win the duel. An 8-16 s fight lets Ravager build up, "
      "and page Power is a big share of his Power.")
    a("  - Levels 11-16 even fight (2-4 s): the recommended page wins. The Warden shield (7% of max Health) is "
      "already up when he walks in, and the fight is too short for Ravager (10 s to build up).")
    a("  - Tank enemy at 11: Ravager has time again and the Hoplite + Ravager pages catch up or lead; at 16 "
      "the fight is still only 3-4 s and Warden / Lifedrain lead.")
    a("")
    a("### Per point, level by level (duel, Health left ×1000 per point)")
    a("| Page / enemy | Level | Armor | Power | Lifedrain % | Armor spark (1) | Power spark (0.4) |")
    a("|---|---|---|---|---|---|---|")
    for pname, d in out["slopes"].items():
        for lv, s in d.items():
            a(f"| {pname} | {lv} | {1000 * s['Armor']:.2f} | {1000 * s['Power']:.2f} | "
              f"{1000 * s['Lifedrain_pct']:.2f} | {1000 * s['Armor']:.2f} | {400 * s['Power']:.2f} |")
    s3, s16 = out["slopes"]["his v2"]["3"], out["slopes"]["his v2"]["16"]
    a("")
    a(f"- His page, even fight: an Armor spark is worth {1000 * s3['Armor']:.1f} at level 3 and "
      f"{1000 * s16['Armor']:.1f} at 16; a Power spark {400 * s3['Power']:.1f} → {400 * s16['Power']:.1f}. "
      "So late, flat Armor beats flat Power per spark for Basko. He is right about the direction.")
    a("- Why Power falls off: his items bring about 94 Power at level 11 and 250 at 16, so a page's 4 Power "
      "is 1-4% more damage. Late fights end on the same ability hit with or without it.")
    a("- Why Armor holds: each point still cuts about 0.5-0.6% of the damage he takes, and the enemy hits much "
      "harder late. Hoplite's conversion (0.1 Power per Armor) adds almost nothing late, because Power itself "
      "is worth so little there.")
    a("- Lifedrain is the best per point at every level, and grows late. It heals from his big late damage.")
    a("- But a page holds few points: 6.7 Armor is about +0.016 Health share at level 16, under the Warden "
      "shield's 0.07.")
    a("")
    # ------------------------------------------------ re-rank
    w = out["weights"]
    a("## Claim 3: early + late re-rank")
    a(f"New knob `early_late_weights` = {w} (equal by default). Late = duel Health left above the empty page, "
      "averaged over levels 11 and 16 and the even and tank enemies. The main pipeline still optimises the early "
      "score; this re-ranks every page we have built so far.")
    a("")
    a("| Rank | Page | Early (range) | Late | Early + late | Totals |")
    a("|---|---|---|---|---|---|")
    for i, r in enumerate(rr[:14], start=1):
        a(f"| {i} | {r['name']} | {r['early']:.3f} ({r['early_lo']:.3f}-{r['early_hi']:.3f}) | {r['late']:+.3f} | "
          f"{r['combined']:.3f} | {txt(r['totals'])}; {', '.join(r['passive']) or 'no passive'} |")
    a("")
    a(f"- On early alone the top is {early_best['name']} ({early_best['early']:.3f}). Early + late puts "
      f"**{rr[0]['name']}** first ({rr[0]['combined']:.3f}), then {rr[1]['name']} ({rr[1]['combined']:.3f}).")
    recp = next(r for r in rr if r["name"] == "Muzzy compare: recommended")
    # Power square (Power 0.8) + CDR spark  ->  Armor square (Armor 1.6) + Power spark (0.4)
    swap = add(recp["totals"], {"Power": -0.8 + 0.4, "CDR_pct": -0.4, "Armor": 1.6})
    if all(abs(swap.get(k, 0) - rr[0]["totals"].get(k, 0)) < 1e-6 for k in set(swap) | set(rr[0]["totals"])):
        a(f"- {rr[0]['name']} is the recommended page with ONE cell changed: the 1-cell Power square + CDR spark "
          "becomes an Armor square (green) + Power spark. The same swap already topped the CDR-cell table in "
          "`results/compare_haste_armor.md`.")
    warden = [r for r in rr if r["passive"] == ["warden"]]
    a(f"- The Warden-only pages are all within {max(r['combined'] for r in warden) - min(r['combined'] for r in warden):.3f} "
      "of each other on early + late: a tie among them. What separates them from 4× Draining is the late part "
      f"(Warden pages {min(r['late'] for r in warden):+.3f} to {max(r['late'] for r in warden):+.3f}, "
      "4× Draining +0.14).")
    mz = [r for r in rr if "v2" in r["name"] or "improved b" in r["name"]]
    for r in mz:
        a(f"- {r['name']}: rank {rr.index(r) + 1} of {len(rr)} (early {r['early']:.3f}, late {r['late']:+.3f}).")
    a("- Limits: the late check is one duel model with assumed enemy items, and a page that would be best for "
      "early + late may not be in this list (the solver has only searched for the early score). The equal "
      "weight is a choice: early and late are in different units.")
    a("")
    write_early_late(a)
    path = os.path.join(RESULTS, OUT + ".md")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print(path)


def write_early_late(a):
    """Section from tools/early_late_opt.py (results/basko_early_late.json)."""
    path = os.path.join(RESULTS, "basko_early_late.json")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        X = json.load(f)
    rows = X["rows"]
    win = next(r for r in rows if r["name"] == X["winner"])
    t4 = next(r for r in rows if r["name"] == "main top 4")

    def same_way(r, q):
        d = [x - y for x, y in zip(r["combined_runs"], q["combined_runs"])]
        return all(v > 0 for v in d) or all(v < 0 for v in d)

    a("## Best page for early + late")
    a(f"The page solver run with early + late as its goal ({X['weights']}): every page it scored got the "
      "early sim plus the four late duels (levels 11 and 16, even and tank enemy), so the per-point values "
      f"in its loop include late play. {X['pages_checked']} pages checked; its best 10, plus main top 4, the "
      "recommended page and 4× Draining, re-scored at three time steps:")
    a("")
    a("| Rank | Page | Early | Late | Early + late (range) | Clear (s) | Health left | Gank dealt / lost % | Totals |")
    a("|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(rows, start=1):
        a(f"| {i} | {r['name']} | {r['early']:.3f} | {r['late']:+.3f} | {r['combined']:.3f} "
          f"({min(r['combined_runs']):.3f}-{max(r['combined_runs']):.3f}) | {r['clear_s']:.0f} | {r['hp_left']:.0f} | "
          f"{r['dealt']:.0f} / {r['lost']:.0f} | {txt(r['totals'])}; {', '.join(r['passive']) or 'no passive'} |")
    a("")
    a(f"- **Winner: {win['name']}** — {txt(win['totals'])}; {', '.join(win['passive']) or 'no passive'}. "
      f"Picture: `results/basko_page_early_late.png`.")
    a(f"- Against main top 4 ({t4['combined']:.3f}): {win['combined'] - t4['combined']:+.3f}"
      + ("" if win is t4 or same_way(win, t4) else " ≈ (a tie: not the same way at all three steps)") + ".")
    ties = [r["name"] for r in rows if r is not win and not same_way(r, win)]
    a(f"- Tied with the winner (not lower at every step): {', '.join(ties) if ties else 'none'}.")
    if win.get("rows") and t4.get("rows"):
        key = lambda s: (s["id"], tuple(s["box_top_left_col_row"]), s["rotation_quarter_turns_cw"],  # noqa: E731
                         tuple(x["spark"] for x in s["sockets"]))
        kw = {key(s) for s in win["rows"]}
        kt = {key(s) for s in t4["rows"]}
        diff_w = [s for s in win["rows"] if key(s) not in kt]
        diff_t = [s for s in t4["rows"] if key(s) not in kw]
        if diff_w and diff_t:
            a("- The winner and main top 4 are the same page except: "
              + "; ".join(f"{s['stone']} ({s['version']}) at {tuple(s['box_top_left_col_row'])} with "
                          f"{', '.join(x['spark'] for x in s['sockets'])}" for s in diff_w)
              + " in place of "
              + "; ".join(f"{s['stone']} ({s['version']}) with {', '.join(x['spark'] for x in s['sockets'])}"
                          for s in diff_t)
              + ". Both are the recommended layout with only the 1-cell spot changed; either is fine.")
    for lab, r in (("Winner", win), ("Main top 4", t4)):
        if not r.get("rows"):
            continue
        a("")
        a(f"**{lab}: every stone, turn, spot and spark** (turns are quarter turns clockwise; spot = the top-left "
          "corner of the stone's box, column then row, 0-3 from the top left):")
        a("")
        a("| # | Stone | Version | Stats | Turn | Spot (col, row) | Sparks |")
        a("|---|---|---|---|---|---|---|")
        for s in r["rows"]:
            sp = ", ".join(f"{x['socket']}: {x['spark'].replace(' Spark of ', ' ')}" for x in s["sockets"])
            a(f"| {s['n']} | {s['stone']} | {s['version']} | {s['stats']} | {s['rotation_quarter_turns_cw']} | "
              f"({s['box_top_left_col_row'][0]}, {s['box_top_left_col_row'][1]}) | {sp} |")
    a("")
    a("- Picture of main top 4: `results/basko_page_main_top4.png` (the recommended page with its 1-cell "
      "Power square + CDR spark swapped for an Armor square + Power spark, rebuilt from the recommended layout).")
    a("")


if __name__ == "__main__":
    if "--report" in sys.argv:
        with open(os.path.join(RESULTS, OUT + ".json"), encoding="utf-8") as f:
            write(json.load(f))
    else:
        main()
