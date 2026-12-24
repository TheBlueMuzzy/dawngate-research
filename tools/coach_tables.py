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
        rows.append(r)
    return rows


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
    "  goals.<goal> = {efficiency (mean of the anchors), verdict under/on/over, passive_worth (vim), passive_ratio, by_anchor [efficiency per anchor]}}.",
    "efficiency = (stats at the shop's vim rates + passive worth for him) / price; 1.0 = fair price for him.",
    "Read it with tools/coach_lookup.py (worth, worth_at, best_value)."]

THREAT_SCHEMA = [
    "profiles.<enemy kit> = {magic_share, burst_share (first 3 s), hard_cc_s, slow_s, groups [physical|magic|burst|sustained|cc_heavy]}: measured vs our 6.",
    "shapers.<shaper>.vs_kits.<enemy kit> = {ladder [plain-stat ladder margins], items.<item> = vim of the item in a 15:00 duel vs that kit}.",
    "shapers.<shaper>.groups.<item> = {all (mean vim vs the 16 kits), n_kits, groups.<group> = {vs_all (vim more than vs the average kit), n} or null}.",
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
         "- `pool` = in his basic-build pool (data/item_pools.json).", ""]
    for sh, d in out["shapers"].items():
        gks = list(d["goals"])
        L.append(f"## {sh.capitalize()}")
        L.append("")
        L.append("| Item | Price | Stats % | " + " | ".join(f"{d['goals'][g]['name']} ({g})" for g in gks)
                 + " | Passive: duel / gank / kill / reach | pool |")
        L.append("|---|---|---|" + "---|" * len(gks) + "---|---|")
        basic = next((g for g in gks if g.endswith("_basic")), gks[0])
        for r in sorted(d["items"].values(), key=lambda r: -r["goals"][basic]["efficiency"]):
            cells = [f"{r['goals'][g]['efficiency']:.2f} {r['goals'][g]['verdict']}" for g in gks]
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
    ctx = s2._anchor_ctx(sh, THREAT_ANCHOR)
    check = {"level": ctx["level"], "game_time_s": ctx["t"], "creature_kills": ctx["kills"], "enemy_vim": ctx["enemy_vim"]}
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
    ctx = s2._anchor_ctx(sh, j)
    check = {"level": ctx["level"], "game_time_s": ctx["t"], "creature_kills": ctx["kills"], "enemy_vim": ctx["enemy_vim"]}
    ladder = KNOBS["sim2_bundle_ladder"]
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
        out[e] = {"ladder": [round(x, 4) for x in lad],
                  "items": {nm: to_vim(y) for nm, y in zip(items, its)}}
    return out


def ladder_reader(ladder, ys):
    """margin -> vim on one ladder (search2.converter's reading, one judge);
    None when the ladder doesn't move (the fight is decided whatever he has)."""
    to_vim, _ = s2.converter(ladder, {0: {k: list(ys) for k in s2.JUDGES}})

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
        row = {"all": None if mean_all is None else round(mean_all, 1), "n_kits": len(allv), "groups": {}}
        for g in PROFILE_RULES:
            vs = [vs_kits[e]["items"][n] for e in vs_kits if g in profiles[e]["groups"] and vs_kits[e]["items"].get(n) is not None]
            row["groups"][g] = None if not vs or mean_all is None else {"vs_all": round(float(np.mean(vs)) - mean_all, 1), "n": len(vs)}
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
           "profile_rules": PROFILE_RULES, "burst_window_s": BURST_WINDOW_S, "profiles": prof, "mixes": vvg["mixes"], "shapers": {}}
    for sh in shapers:
        t = time.time()
        items = pools[sh]
        vk = items_vs_kits(sh, items, enemies, log=log)
        basic = goals[f"{sh}_basic"]["judge"]
        out["shapers"][sh] = {"vs_kits": vk, "groups": group_values(vk, prof, items),
                              "mix": mix_values(vvg, sh, items, basic)}
        log(f"  {sh}: {time.time() - t:.0f} s")
    return out


def write_threat(out):
    with open(os.path.join(RESULTS, "coach_threat.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, indent=1)
    L = ["# Coach table (b): item value vs the enemy's threat (Sim 2.0 step g)", "",
         "Made by `tools/coach_tables.py`. Honest scope: **modelled** = a 1v1 duel at 15:00 (level 11) against each enemy kit "
         "(its real abilities, damage types and crowd control on him), and the average enemy at the physical-heavy / magic-heavy mix.",
         "**Not modelled**: " + "; ".join(out["not_modelled"]) + ".", "",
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
                 "than against the average kit; then efficiency vs a physical-heavy / magic-heavy team (the average enemy).")
        L.append("")
        L.append("| Item | vs kits (vim) | physical | magic | burst | sustained | cc heavy | eff. phys-heavy / magic-heavy |")
        L.append("|---|---|---|---|---|---|---|---|")
        rows = sorted(d["groups"].items(), key=lambda kv: -(kv[1]["all"] if kv[1]["all"] is not None else -1e9))
        for n, r in rows:
            cells = []
            for g in ("physical", "magic", "burst", "sustained", "cc_heavy"):
                x = r["groups"].get(g)
                cells.append("-" if not x else f"{x['vs_all']:+.0f}")
            m = d["mix"][n]
            allv = "-" if r["all"] is None else f"{r['all']:.0f}"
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
