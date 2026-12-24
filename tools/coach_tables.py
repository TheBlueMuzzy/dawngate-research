"""Sim 2.0 step (g): the coach-basis tables (meant to feed a live coach later).

(a) Worth / price per shaper and per goal ("under / over costed"):
    every legendary's measured worth for this shaper (results/vim_values_g.json,
    made by tools/basic_builds.py --values) against its price, for each goal
    of his in data/goals.json (each goal's own judge weights, never one
    number), plus the split of the price into stats and passive and what the
    passive is worth to him per judge.
(b) Item value vs the enemy's threat:
    - physical vs magic: the same worth at the physical-heavy and the
      magic-heavy enemy mix (data/damage_mix.json; the average enemy).
    - each enemy KIT (the 16 kits of tools/enemy_kits.py + enemy_kits_more.py):
      a duel against that kit at 15:00 (level 11) with the item vs with plain
      stats; read in vim on a ladder against THAT kit. The kits are then
      grouped by what they do to him, measured in the same duel: share of
      their damage that is magic, share landed in the first 3 s (burst vs
      sustained), and seconds of hard crowd control (stun / root / silence /
      fear) per fight.
    MODELLED: the duel (damage, mitigation, shields, heals, CC landing on him).
    NOT modelled: team fights, several enemies at once, the enemy's own items
    beyond plain stats, skill-shot misses in a duel (every ability lands).

    python tools/coach_tables.py            both tables -> results/coach_worth.* + results/coach_threat.*
    python tools/coach_tables.py --worth    only (a) (no sims: reads vim_values_g.json)
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamedata  # noqa: E402
import items as itm  # noqa: E402
import search2 as s2  # noqa: E402
from knobs import KNOBS  # noqa: E402

RESULTS = os.path.join(gamedata.ROOT, "results")
SHAPERS = ("basko", "petrus", "salous", "freia", "desecrator", "viridian")
THREAT_ANCHOR = 1                 # 15:00, level 11: the middle of the game
HARD_CC = ("stun", "root", "silence", "fear", "knock", "taunt", "suppress", "impale", "charm", "sleep")
BURST_WINDOW_S = 3.0
# g review 3: at an even enemy our jungler won every kit duel (jungler_wins 1.0
# for all 16 kits), so the margin ran into its ceiling (1.0 = full Health and
# the kit dead) and 105 item cells were read past the top of the ladder by a
# straight line. The kit duels now face a stronger enemy (2 items' worth more
# vim, i.e. 2 x 2850) on a longer ladder, so the cells are measured; any cell
# still outside the ladder (or at the ceiling) is flagged, never hidden.
THREAT_ENEMY_EXTRA_VIM = 5700.0
THREAT_LADDER = [0, 750, 1500, 2250, 3000, 4500, 6000, 9000, 12000]
CEILING = 1.0 - 1e-9              # the kit duel's best margin: he's at full Health, the kit is dead
# Groups of enemy kits (thresholds on the measured profile; one line why each):
PROFILE_RULES = {
    "physical": "70% or more of what it dealt him was physical",
    "magic": "70% or more was magic",
    "burst": f"the third of the kits that land the biggest share of their damage in the first {BURST_WINDOW_S:.0f} s "
             "(a relative cut: in a duel every kit opens with its abilities, so an absolute line puts nearly all of them in 'burst')",
    "sustained": f"the third that land the smallest share in the first {BURST_WINDOW_S:.0f} s (they win by keeping up the damage)",
    "cc_heavy": "1.5 s or more of hard crowd control on him per fight",
}


def goals_of(sh, goals=None):
    goals = goals or s2.load_goals()
    return {k: g for k, g in goals.items() if g["shaper"] == sh}


# ------------------------------------------------------------ (a) worth / price
def worth_rows(vv, goals_sh):
    """One row per legendary: price split (stats / passive), and per goal the
    item's efficiency (stats at vim rates + measured passive worth) / price
    with its verdict (over / on / under the curve), and the passive's worth
    per judge (vim, mean over the three moments)."""
    rows = []
    A = len(vv["anchors"])
    for n, d in vv["items"].items():
        r = {"item": n, "price": d["price"], "stat_price": d["stat_price"], "passive_price": d["passive_price"],
             "stat_share": round(d["stat_price"] / d["price"], 3), "goals": {}, "passive_by_judge": {}}
        for k in s2.JUDGES:
            xs = []
            for j in range(A):
                w, so = d["with"][f"{j}/{j}"].get(k), d["stats_only"][str(j)].get(k)
                if w is not None and so is not None:
                    xs.append(w - so)
            r["passive_by_judge"][k] = round(float(np.mean(xs)), 1) if xs else None
        for gk, g in goals_sh.items():
            c = s2.item_curve(vv, n, g["judge"])
            r["goals"][gk] = {"efficiency": c["efficiency"], "verdict": c["verdict"], "passive_worth": c["passive_worth"],
                              "passive_ratio": round(c["passive_worth"] / d["passive_price"], 3) if d["passive_price"] > 100 else None,
                              # the same efficiency at each moment (the shaper's anchors: 9:00 / 15:00 / 25:00 on his curve)
                              "by_anchor": [round((d["stat_price"] + p) / d["price"], 3) for p in c["passive_by_anchor"]]}
            r["goals"][gk].update(grown_worth(d, g["judge"], A))
        rows.append(r)
    return rows


def grown_worth(d, weights, A):
    """g review 2: items that GROW after you buy them (kill stacks: Strife,
    Decay, Prosperity) are worth more when bought early. The worth runs
    already measure an item bought at anchor i and read at a later anchor j
    (vim_values "with" key "j/i"); `efficiency` above only reads i = j.
      by_bought[i][j] = efficiency bought at anchor i, read at anchor j (None for j < i)
      to_end[i]       = by_bought[i][last]: bought at anchor i, worth at the last one (25:00)
      grown_passive   = the passive's vim bought at the first anchor, read at the last."""
    ws = {k: w for k, w in weights.items() if w}
    mat, pas = [], []
    for i in range(A):
        row, prow = [], []
        for j in range(A):
            cell = d["with"].get(f"{j}/{i}") if j >= i else None
            if cell is None:
                row.append(None)
                prow.append(None)
                continue
            p = s2._weighted(cell, ws) - s2._weighted(d["stats_only"][str(j)], ws)
            prow.append(p)
            row.append(round((d["stat_price"] + p) / d["price"], 3))
        mat.append(row)
        pas.append(prow)
    return {"by_bought": mat, "to_end": [mat[i][A - 1] for i in range(A)],
            "grown_passive": None if pas[0][A - 1] is None else round(pas[0][A - 1], 1)}


def worth_table(vvg=None, goals=None):
    vvg = vvg or json.load(open(os.path.join(RESULTS, "vim_values_g.json"), encoding="utf-8"))
    goals = goals or s2.load_goals()
    pools = json.load(open(os.path.join(gamedata.ROOT, "data", "item_pools.json"), encoding="utf-8"))["pools"]
    out = {"note": "tools/coach_tables.py (a): per shaper, per goal, each legendary's efficiency = (its stats at the vim "
                   "rates + its passive's measured worth for him) / price. over > 1 + band, under < 1 - band "
                   f"(band {KNOBS['sim2_curve_band']}). passive_ratio = passive worth / passive price.",
           "schema": WORTH_SCHEMA, "band": KNOBS["sim2_curve_band"], "shapers": {}}
    for sh, vv in vvg["shapers"].items():
        gs = goals_of(sh, goals)
        rows = worth_rows(vv, gs)
        for r in rows:
            r["in_basic_pool"] = r["item"] in pools.get(sh, [])
        out["shapers"][sh] = {"goals": {k: {"name": g["name"], "judge": g["judge"]} for k, g in gs.items()},
                              "anchors": [{"t": a["t"], "level": a["level"]} for a in vv["anchors"]],
                              "items": {r["item"]: r for r in rows}}
    return out


WORTH_SCHEMA = [
    "shapers.<shaper>.anchors = [{t (s), level}]: the moments worth is measured at, on his own tree curve.",
    "shapers.<shaper>.goals.<goal> = {name, judge weights}.",
    "shapers.<shaper>.items.<item> = {price, stat_price, passive_price, stat_share, in_basic_pool, passive_by_judge.<judge> (vim, mean of the anchors),",
    "  goals.<goal> = {efficiency (mean of the anchors), verdict under/on/over, passive_worth (vim), passive_ratio, by_anchor [efficiency per anchor],",
    "    by_bought [i][j] (efficiency bought at anchor i, read at anchor j; null for j < i), to_end [i] (bought at anchor i, read at the last),",
    "    grown_passive (passive vim bought at the first anchor, read at the last)}}.",
    "efficiency / by_anchor read each moment's item as bought THEN (no kill stacks yet); to_end sees the items that grow after you buy them.",
    "efficiency = (stats at the shop's vim rates + passive worth for him) / price; 1.0 = fair price for him.",
    "Read it with tools/coach_lookup.py (worth, worth_at, worth_to_end, best_value(read='now' | 'end'))."]

THREAT_SCHEMA = [
    "profiles.<enemy kit> = {magic_share, burst_share (first 3 s), hard_cc_s, slow_s, groups [physical|magic|burst|sustained|cc_heavy]}: measured vs our 6.",
    "shapers.<shaper>.vs_kits.<enemy kit> = {ladder [plain-stat ladder margins, on ladder_vim], items.<item> = vim of the item in a 15:00 duel vs that kit,",
    "  margins.<item> = its duel margin, extrapolated.<item> = above_ladder | below_ladder | saturated (only the cells NOT measured inside the ladder)}.",
    "shapers.<shaper>.groups.<item> = {all (mean vim vs the 16 kits), n_kits, extrapolated (any kit cell flagged), extrapolated_kits,",
    "  groups.<group> = {vs_all (vim more than vs the average kit), n, n_extrapolated, extrapolated} or null}.",
    "enemy = the even enemy + enemy_extra_vim (so the duels don't all end at the ceiling); ladder_vim = the plain-stat ladder.",
    "shapers.<shaper>.mix.<item> = {physical_heavy, centre, magic_heavy}: efficiency vs the average enemy at that damage mix.",
    "Read it with tools/coach_lookup.py (enemy_groups, answers_to)."]


def write_worth(out):
    with open(os.path.join(RESULTS, "coach_worth.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1)
    L = ["# Coach table (a): item worth / price per shaper and goal (Sim 2.0 step g)", "",
         "Made by `tools/coach_tables.py` from results/vim_values_g.json (worth on today's sim, his own curve).",
         "- **Efficiency** = (the item's stats at the shop's vim rates + what its passive is measured to be worth for him) / price.",
         f"  Over the curve (a bargain for him) above {1 + out['band']:.2f}, under (overpriced for him) below {1 - out['band']:.2f}.",
         "- One column per goal: each goal weighs the judges its own way (duel / gank / kill / clear Health / reach), so the same item can be a bargain in one goal and overpriced in another.",
         "- **Passive by judge** = vim of the passive alone (item minus its stats), mean of 9:00 / 15:00 / 25:00. No clear-speed judge (Muzzy: clear speed only matters for the first back).",
         "- `pool` = in his basic-build pool (data/item_pools.json).",
         "- **Worth at 25:00: bought then / bought at 9:00** (g review): the goal columns read each moment's item as bought at that moment, "
         "so an item that grows after you buy it (kill stacks: Strife, Decay, Prosperity) looks poor there. This column reads it at the last "
         "moment (25:00 on his curve) twice: bought at 25:00, and bought at the first moment (9:00). A bigger second number = it grows.", ""]
    for sh, d in out["shapers"].items():
        gks = list(d["goals"])
        L.append(f"## {sh.capitalize()}")
        L.append("")
        basic = next((g for g in gks if g.endswith("_basic")), gks[0])
        L.append("| Item | Price | Stats % | " + " | ".join(f"{d['goals'][g]['name']} ({g})" for g in gks)
                 + f" | {d['goals'][basic]['name']}: worth at 25:00, bought then / bought at 9:00"
                 + " | Passive: duel / gank / kill / reach | pool |")
        L.append("|---|---|---|" + "---|" * len(gks) + "---|---|---|")
        for r in sorted(d["items"].values(), key=lambda r: -r["goals"][basic]["efficiency"]):
            cells = [f"{r['goals'][g]['efficiency']:.2f} {r['goals'][g]['verdict']}" for g in gks]
            te = r["goals"][basic].get("to_end") or [None]
            cells.append("-" if te[0] is None else f"{r['goals'][basic]['by_anchor'][-1]:.2f} / {te[0]:.2f}")
            pj = r["passive_by_judge"]
            pv = " / ".join("-" if pj.get(k) is None else f"{pj[k]:.0f}" for k in ("duel", "gank", "kill", "reach"))
            L.append(f"| {r['item']} | {r['price']} | {r['stat_share']:.0%} | " + " | ".join(cells)
                     + f" | {pv} | {'yes' if r['in_basic_pool'] else '-'} |")
        L.append("")
    with open(os.path.join(RESULTS, "coach_worth.md"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(L) + "\n")


# ------------------------------------------------------------ (b) the enemy kits' profiles
def _recording_fight():
    import enemy_kits as ek

    class RecFight(ek.Fight):
        """ek.Fight that books every hit on the jungler: (t, physical / magic, Health lost)."""
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self.book = []

        def _booked(self, kind, fn, *a, **kw):
            before = self.eng.hp
            fn(*a, **kw)
            self.book.append((self.t, kind, max(0.0, before - self.eng.hp)))

        def magic(self, raw):
            self._booked("magic", super().magic, raw)

        def phys(self, raw, src=None):
            self._booked("physical", super().phys, raw, src)

        def basic(self, enemy):
            self._booked("physical", super().basic, enemy)
    return RecFight


def profile_from_book(book, cc_log, start):
    """A fight's booked hits + CC log -> {magic_share, burst_share, hard_cc_s, slow_s, dealt}."""
    tot = sum(x[2] for x in book)
    mag = sum(x[2] for x in book if x[1] == "magic")
    early = sum(x[2] for x in book if x[0] - start <= BURST_WINDOW_S + 1e-9)
    hard = sum(c[2] for c in cc_log if any(h in c[1] for h in HARD_CC))
    slow = sum(c[2] for c in cc_log if "slow" in c[1])
    return {"dealt": tot, "magic_share": mag / tot if tot else 0.0, "burst_share": early / tot if tot else 0.0,
            "hard_cc_s": hard, "slow_s": slow}


def _profile_job(sh, enemy, dt):
    """One kit duel (the jungler = his plain-stats shaper at 15:00) with every
    hit on him booked: the enemy kit's profile against him."""
    import enemy_kits as ek
    import late_game as lg
    KNOBS["dt"] = dt
    setup = s2.shaper_setup(sh)
    ref = s2.anchor_setup(setup, THREAT_ANCHOR, 2850.0)
    check = threat_check(sh)
    rec = _recording_fight()
    old = ek.Fight
    seen = []

    class Hook(rec):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            seen.append(self)
    ek.Fight = Hook
    try:
        r = lg.run_duel(ref, check, "opener", enemy=enemy)
    finally:
        ek.Fight = old
    f = seen[-1]                         # one run_duel (R as opener) = one Fight
    start = min((x[0] for x in f.book), default=0.0)
    p = profile_from_book(f.book, f.cc_log, start)
    p.update({"won": r["won"], "ttk": r["ttk"], "margin": r["margin"]})
    return p


def burst_cuts(shares):
    """(sustained at or below, burst at or above): the kits' first-3 s shares split in thirds."""
    xs = np.array(sorted(shares), dtype=float)
    return float(np.quantile(xs, 1 / 3)), float(np.quantile(xs, 2 / 3))


def classify(p, cuts=(1 / 3, 0.5)):
    """The groups an enemy kit's profile falls in (PROFILE_RULES); cuts =
    burst_cuts over all kits (sustained <= cuts[0], burst >= cuts[1])."""
    g = []
    if p["magic_share"] <= 0.3:
        g.append("physical")
    if p["magic_share"] >= 0.7:
        g.append("magic")
    if p["burst_share"] >= cuts[1]:
        g.append("burst")
    if p["burst_share"] <= cuts[0]:
        g.append("sustained")
    if p["hard_cc_s"] >= 1.5:
        g.append("cc_heavy")
    return g


def enemy_profiles(enemies=None, shapers=SHAPERS):
    import enemy_kits as ek
    from parallel import pmap
    enemies = enemies or sorted(ek.all_kits())
    args = [(sh, e, dt) for e in enemies for sh in shapers for dt in s2.STEPS]
    res = pmap(_profile_job, args)
    n = len(shapers) * len(s2.STEPS)
    out = {}
    for q, e in enumerate(enemies):
        rs = res[q * n:(q + 1) * n]
        p = {k: round(float(np.mean([r[k] for r in rs])), 3) for k in ("magic_share", "burst_share", "hard_cc_s", "slow_s", "dealt", "ttk")}
        p["jungler_wins"] = round(float(np.mean([r["won"] for r in rs])), 3)
        out[e] = p
    cuts = burst_cuts([p["burst_share"] for p in out.values()])
    for p in out.values():
        p["groups"] = classify(p, cuts)
        p["burst_cuts"] = [round(c, 3) for c in cuts]
    return out


# ------------------------------------------------------------ (b) items vs each kit
def threat_check(sh):
    """The kit duel's moment (15:00, level 11) with the enemy THREAT_ENEMY_EXTRA_VIM stronger (g review 3)."""
    ctx = s2._anchor_ctx(sh, THREAT_ANCHOR)
    return {"level": ctx["level"], "game_time_s": ctx["t"], "creature_kills": ctx["kills"],
            "enemy_vim": ctx["enemy_vim"] + THREAT_ENEMY_EXTRA_VIM}


def cell_flag(y, lad):
    """Where an item's margin falls on its kit's ladder (g review 3):
    None = inside (measured); "above_ladder" / "below_ladder" = read by the
    straight-line extension (extrapolated); "saturated" = at the duel's
    ceiling (the vim is a lower bound)."""
    if y >= CEILING:
        return "saturated"
    if y > max(lad):
        return "above_ladder"
    if y < min(lad):
        return "below_ladder"
    return None


def _kit_job(setup, check, enemy, dt):
    import late_game as lg
    KNOBS["dt"] = dt
    return lg.duel(setup, check, dt, enemy=enemy)["margin"]


def items_vs_kits(sh, items, enemies, steps=None, log=print):
    """{enemy: {item: vim}}: the item bought at 15:00 vs plain stats, in a
    duel against that kit, read on a bundle ladder against the same kit."""
    from parallel import pmap
    steps = steps or s2.STEPS
    setup = s2.shaper_setup(sh)
    j = THREAT_ANCHOR
    check = threat_check(sh)
    ladder = THREAT_LADDER
    variants = [("ladder", x) for x in ladder] + [("item", n) for n in items]
    args = []
    for e in enemies:
        for kind, v in variants:
            s = s2.anchor_setup(setup, j, v, bought_i=None) if kind == "ladder" else s2.anchor_setup(setup, j, 0.0, items=[v], bought_i=j)
            for dt in steps:
                args.append((s, check, e, dt))
    log(f"  kit duels {sh}: {len(enemies)} kits x {len(variants)} variants x {len(steps)} steps = {len(args)}")
    res = pmap(_kit_job, args)
    n = len(steps)
    vals = [float(np.mean(res[q * n:(q + 1) * n])) for q in range(len(args) // n)]
    out, q = {}, 0
    for e in enemies:
        lad = vals[q:q + len(ladder)]
        its = vals[q + len(ladder):q + len(variants)]
        q += len(variants)
        to_vim = ladder_reader(ladder, lad)
        flags = {nm: cell_flag(y, lad) for nm, y in zip(items, its)}
        out[e] = {"ladder": [round(x, 4) for x in lad],
                  "items": {nm: to_vim(y) for nm, y in zip(items, its)},
                  "margins": {nm: round(y, 4) for nm, y in zip(items, its)},
                  "extrapolated": {nm: f for nm, f in flags.items() if f is not None}}
    return out


def ladder_reader(ladder, ys):
    """margin -> vim on one ladder (search2.converter's reading, one judge);
    None when the ladder doesn't move (the fight is decided whatever he has).
    Only the duel judge gets the kit duel's ladder (the others get a flat
    one, so they read None): a reader on the wrong judge can't pass as the
    duel (g review 5)."""
    to_vim, _ = s2.converter(ladder, {0: {k: (list(ys) if k == "duel" else [0.0] * len(ys)) for k in s2.JUDGES}})

    def f(y):
        v = to_vim(0, "duel", y)
        return None if v is None else round(v, 1)
    return f


def group_values(vs_kits, profiles, items):
    """Per item: mean vim over all kits, and per group (physical, magic,
    burst, sustained, cc_heavy) the mean over the kits in it minus the mean
    over all ('+' = worth more against that threat)."""
    out = {}
    for n in items:
        allv = [vs_kits[e]["items"][n] for e in vs_kits if vs_kits[e]["items"].get(n) is not None]
        mean_all = float(np.mean(allv)) if allv else None
        flagged = [e for e in vs_kits if (vs_kits[e].get("extrapolated") or {}).get(n)]
        row = {"all": None if mean_all is None else round(mean_all, 1), "n_kits": len(allv), "groups": {},
               "extrapolated_kits": flagged, "extrapolated": bool(flagged)}
        for g in PROFILE_RULES:
            ks = [e for e in vs_kits if g in profiles[e]["groups"] and vs_kits[e]["items"].get(n) is not None]
            vs = [vs_kits[e]["items"][n] for e in ks]
            fl = [e for e in ks if e in flagged]
            row["groups"][g] = None if not vs or mean_all is None else {"vs_all": round(float(np.mean(vs)) - mean_all, 1), "n": len(vs),
                                                                        "n_extrapolated": len(fl), "extrapolated": bool(fl)}
        out[n] = row
    return out


def mix_values(vvg, sh, items, weights):
    """Per item: efficiency at the physical-heavy / centre / magic-heavy mix (the average enemy)."""
    out = {}
    cen = vvg["shapers"][sh]
    for n in items:
        row = {}
        for label in ("physical_heavy", "magic_heavy"):
            vv = dict(cen, items=vvg["by_mix"][sh][label]["items"])
            row[label] = s2.item_curve(vv, n, weights)["efficiency"]
        row["centre"] = s2.item_curve(cen, n, weights)["efficiency"]
        out[n] = row
    return out


def threat_table(shapers=SHAPERS, log=print):
    import enemy_kits as ek
    vvg = json.load(open(os.path.join(RESULTS, "vim_values_g.json"), encoding="utf-8"))
    pools = json.load(open(os.path.join(gamedata.ROOT, "data", "item_pools.json"), encoding="utf-8"))["pools"]
    goals = s2.load_goals()
    enemies = sorted(ek.all_kits())
    t = time.time()
    prof = enemy_profiles(enemies, shapers)
    log(f"  enemy profiles: {len(enemies)} kits in {time.time() - t:.0f} s")
    out = {"note": __doc__.strip().split("\n\n")[0], "schema": THREAT_SCHEMA, "modelled": "duel at 15:00 (level 11) vs each kit; physical/magic from the average enemy at the damage-mix file's mixes",
           "not_modelled": ["team fights / several enemies at once", "enemy items beyond plain stats", "skill-shot misses in a duel (every ability lands)",
                            "the enemy jungler's own build"],
           "profile_rules": PROFILE_RULES, "burst_window_s": BURST_WINDOW_S, "enemy_extra_vim": THREAT_ENEMY_EXTRA_VIM,
           "ladder_vim": THREAT_LADDER, "profiles": prof, "mixes": vvg["mixes"], "shapers": {}}
    for sh in shapers:
        t = time.time()
        items = pools[sh]
        vk = items_vs_kits(sh, items, enemies, log=log)
        basic = goals[f"{sh}_basic"]["judge"]
        out["shapers"][sh] = {"vs_kits": vk, "groups": group_values(vk, prof, items),
                              "mix": mix_values(vvg, sh, items, basic)}
        log(f"  {sh}: {time.time() - t:.0f} s")
    return out


def count_flags(out):
    """'n of N item-vs-kit cells (above / below / saturated)' over all shapers."""
    from collections import Counter
    c, n = Counter(), 0
    for d in out["shapers"].values():
        for k in d["vs_kits"].values():
            n += sum(v is not None for v in k["items"].values())
            c.update((k.get("extrapolated") or {}).values())
    tot = sum(c.values())
    return (f"{tot} of {n} item-vs-kit cells (" + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) + ")") if tot else f"none of {n}"


def write_threat(out):
    with open(os.path.join(RESULTS, "coach_threat.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1)
    L = ["# Coach table (b): item value vs the enemy's threat (Sim 2.0 step g)", "",
         "Made by `tools/coach_tables.py`. Honest scope: **modelled** = a 1v1 duel at 15:00 (level 11) against each enemy kit "
         "(its real abilities, damage types and crowd control on him), and the average enemy at the physical-heavy / magic-heavy mix.",
         "**Not modelled**: " + "; ".join(out["not_modelled"]) + ".",
         f"The kit duels face an enemy {out['enemy_extra_vim']:.0f} vim stronger than even (g review: at even, our jungler won every "
         f"duel and the margins hit their ceiling); items are read in vim on a plain-stat ladder of {out['ladder_vim']}.",
         f"Cells NOT measured inside the ladder: {count_flags(out)}.", "",
         "## The enemy kits, measured against our six junglers (mean)", "",
         "| Enemy | magic share | first 3 s share | hard CC s | slow s | groups |", "|---|---|---|---|---|---|"]
    for e, p in sorted(out["profiles"].items()):
        L.append(f"| {e} | {p['magic_share']:.0%} | {p['burst_share']:.0%} | {p['hard_cc_s']:.1f} | {p['slow_s']:.1f} | {', '.join(p['groups']) or '-'} |")
    L.append("")
    L += [f"- **{g}**: {why}" for g, why in out["profile_rules"].items()]
    L.append("")
    for sh, d in out["shapers"].items():
        L.append(f"## {sh.capitalize()}")
        L.append("")
        L.append("Vim vs all 16 kits (mean), then how much more (+) or less (-) the item is worth against each threat group "
                 "than against the average kit; then efficiency vs a physical-heavy / magic-heavy team (the average enemy). "
                 "**(e)** = at least one kit cell in it is NOT measured inside the ladder (read past its ends, or at the duel's ceiling): "
                 "its size is a guess (coach_threat.json `extrapolated`).")
        L.append("")
        L.append("| Item | vs kits (vim) | physical | magic | burst | sustained | cc heavy | eff. phys-heavy / magic-heavy |")
        L.append("|---|---|---|---|---|---|---|---|")
        rows = sorted(d["groups"].items(), key=lambda kv: -(kv[1]["all"] if kv[1]["all"] is not None else -1e9))
        for n, r in rows:
            cells = []
            for g in ("physical", "magic", "burst", "sustained", "cc_heavy"):
                x = r["groups"].get(g)
                cells.append("-" if not x else f"{x['vs_all']:+.0f}" + (" (e)" if x.get("extrapolated") else ""))
            m = d["mix"][n]
            allv = "-" if r["all"] is None else f"{r['all']:.0f}" + (" (e)" if r.get("extrapolated") else "")
            L.append(f"| {n} | {allv} | " + " | ".join(cells)
                     + f" | {m['physical_heavy']:.2f} / {m['magic_heavy']:.2f} |")
        L.append("")
    with open(os.path.join(RESULTS, "coach_threat.md"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(L) + "\n")


def main(argv):
    w = worth_table()
    write_worth(w)
    print("wrote results/coach_worth.*")
    if "--worth" in argv:
        return
    import parallel
    t = threat_table(log=lambda m: print(m, flush=True))
    write_threat(t)
    parallel.shutdown()
    print("wrote results/coach_threat.*")


if __name__ == "__main__":
    main(sys.argv[1:])
