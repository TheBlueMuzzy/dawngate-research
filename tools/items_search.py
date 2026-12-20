"""
Item build search, using the same fight sim.

Four buys, each judged by the same three metrics (clear time, Health left
after a clear, gank burst) at the moment of the game it is for:

  start      - 0:00, with the starting vim (knob). Judged on the first clear
               and the level 3 / level 6 ganks.
  first back - after the first clear, with the vim the clear earned
               (creature vim + Hunter bonus + passive income + loadout vim).
               Judged on a second clear that starts at the level and time
               the first one ended, and a gank at that level.
  core       - the first two finished (Legendary) items. Judged at the
               "core" phase in knobs.py (level 9, 11:00).
  full       - six items. Judged at the "full" phase (level 16, 25:00).
               Built greedily (add the item that helps most), then improved
               by swapping one item at a time until no swap helps.

Every phase has its own reference (the same page with no items bought for
that phase), so a phase's score says "how much these items add".
"""
import itertools

import gamedata
import items as itm
from evaluate import gank_summary, parts, score_parts
from knobs import KNOBS
from parallel import pmap
import sim

ALL = gamedata.items()
BASICS = [n for n, it in ALL.items() if it["tier"] == "basic"]
ADVANCED = [n for n, it in ALL.items() if it["tier"] == "advanced"]
LEGENDARY = [n for n, it in ALL.items() if it["tier"] == "legendary"]
POTION = "Vitality Potion"


# ------------------------------------------------------------ phase runner
class Phase:
    """A moment in the game: Basko's level, the game time, kills so far."""

    def __init__(self, name, level, game_time_s, kills0=0, xp=0.0):
        self.name, self.level, self.t, self.kills0, self.xp = name, level, game_time_s, kills0, xp

    def run(self, setup):
        s = dict(setup, kills0=self.kills0)
        clears = []
        for tac in ("all_in", "one_by_one"):
            r = sim.run_clear(dict(s, tactic=tac), start_level=self.level,
                              start_time=self.t, start_xp=self.xp)
            r["tactic"] = tac
            clears.append(r)
        levels = KNOBS["gank_levels"] if self.name == "start" else [self.level]
        ganks = {lv: sim.best_gank(s, lv) for lv in levels}
        return clears, ganks, gank_summary(ganks)


class PhaseRef:
    def __init__(self, phase, setup):
        clears, ganks, gank = phase.run(setup)
        self.time = min(c["clear_time"] for c in clears)
        self.max_hp = max(c["max_hp"] for c in clears)
        self.dealt = gank["pct"]
        self.trade = gank["net"]


def judge(phase, ref, setup, weights=None):
    clears, ganks, gank = phase.run(setup)
    best = None
    for c in clears:
        p = parts(c, gank, ref)
        sc = score_parts(p, weights)
        if best is None or sc > best["score"]:
            best = {"score": sc, "parts": p, "clear": c}
    best.update(gank=gank, ganks=ganks)
    return best


def summary(r):
    c = r["clear"]
    g = r["gank"]
    return {"score": round(r["score"], 4), "clear_s": round(c["clear_time"], 1),
            "hp_left": round(c["hp_left"]), "gank_dealt_pct": round(100 * g["pct"], 1),
            "gank_lost_pct": round(100 * g["lost_pct"], 1), "gank_trade": round(100 * g["net"], 1),
            "tactic": c["tactic"]}


# ------------------------------------------------------------ start
def start_options(vim):
    """Every start you can afford: at most one basic item, any flasks,
    potions with what is left (up to 5, the stack size)."""
    flasks = ["Flask of Moxie", "Flask of Prowess"]
    out = []
    for basic in [None] + BASICS:
        for k in range(0, 3):
            for fl in itertools.combinations(flasks, k):
                cost = (itm.full_cost(basic) if basic else 0) + sum(itm.full_cost(f) for f in fl)
                if cost > vim:
                    continue
                pots = min(5, int((vim - cost) // itm.full_cost(POTION)))
                cons = list(fl) + [POTION] * pots
                out.append(([basic] if basic else [], cons, cost + pots * itm.full_cost(POTION)))
    return out


def best_start(setup, vim, weights=None, ref=None):
    """`ref`: pass the pipeline's fixed reference so start scores can be
    compared with page scores; else the empty-handed start is the reference."""
    phase = Phase("start", 1, 0.0)
    ref = ref or PhaseRef(phase, dict(setup, items=[], consumables=[]))
    opts = start_options(vim)
    res = pmap(judge, [(phase, ref, dict(setup, items=i, consumables=c), weights)
                       for i, c, _ in opts])
    rows = [{"items": i, "consumables": c, "cost": cost, "res": r}
            for (i, c, cost), r in zip(opts, res)]
    rows.sort(key=lambda x: -x["res"]["score"])
    return rows, ref


# ------------------------------------------------------------ first back
def upgrade_cost(name, owned):
    """Vim to get `name` given what you own: components you own are used."""
    need = itm.full_cost(name)
    have = list(owned)
    for comp in _direct_components(name):
        if comp in have:
            have.remove(comp)
            need -= itm.full_cost(comp)
        else:
            sub = upgrade_cost(comp, have)
            need -= itm.full_cost(comp) - sub
    return need


def _direct_components(name):
    return list(itm.item(name)["builds_from"])


def apply_buy(owned, name):
    """Inventory after buying `name` (its owned components are used up)."""
    inv = list(owned)

    def consume(n):
        for comp in _direct_components(n):
            if comp in inv:
                inv.remove(comp)
            else:
                consume(comp)
    consume(name)
    inv.append(name)
    return inv


def first_back_options(owned, vim):
    """One or two items (basic or advanced) you can afford right now."""
    pool = BASICS + ADVANCED
    out = [([], 0)]
    seen = set()
    for a in pool:
        ca = upgrade_cost(a, owned)
        if ca > vim:
            continue
        out.append(([a], ca))
        inv = apply_buy(owned, a)
        for b in pool:
            cb = upgrade_cost(b, inv)
            key = tuple(sorted((a, b)))
            if ca + cb <= vim and key not in seen:
                seen.add(key)
                out.append(([a, b], ca + cb))
    return out


def best_first_back(setup, first_clear, vim, weights=None):
    back_time = KNOBS["recall_channel_s"] + KNOBS["fountain_heal_s"]
    phase = Phase("first_back", first_clear["level"], first_clear["end_time"] + back_time,
                  kills0=first_clear["kills"], xp=first_clear["xp"])
    owned = list(setup.get("items", []))
    ref = PhaseRef(phase, dict(setup, consumables=[]))
    rows = []
    for buys, cost in first_back_options(owned, vim):
        inv = owned
        for b in buys:
            inv = apply_buy(inv, b)
        pots = min(5, int((vim - cost) // itm.full_cost(POTION)))
        rows.append({"buys": buys, "inventory": inv, "cost": cost, "potions": pots})
    res = pmap(judge, [(phase, ref, dict(setup, items=r["inventory"],
                                         consumables=[POTION] * r["potions"]), weights)
                       for r in rows])
    for r, x in zip(rows, res):
        r["res"] = x
    rows.sort(key=lambda x: -x["res"]["score"])
    return rows, ref, phase


# ------------------------------------------------------------ core and full
def phase_from_knob(name):
    k = KNOBS[f"{name}_phase"]
    return Phase(name, k["level"], k["game_time_s"], kills0=k["creature_kills"])


def same_passive_clash(names):
    """True if two items share a Unique passive name (only one would count),
    which makes the second one partly wasted - we still allow it, but the
    profile already counts the passive once."""
    seen = set()
    for n in names:
        for p in itm.item(n)["passives"]:
            if p["name"] in seen and p["name"] != "Toughness I":
                return True
            seen.add(p["name"])
    return False


def best_core(setup, start_items, weights=None, top=14):
    phase = phase_from_knob("core")
    ref = PhaseRef(phase, dict(setup, items=[], consumables=[]))
    res = pmap(judge, [(phase, ref, dict(setup, items=[n], consumables=[]), weights)
                       for n in LEGENDARY])
    singles = sorted([(r["score"], n, r) for n, r in zip(LEGENDARY, res)], key=lambda x: -x[0])
    pool = [n for _, n, _ in singles[:top]]
    combos = [(a, b) for a, b in itertools.combinations(pool, 2) if not same_passive_clash([a, b])]
    res = pmap(judge, [(phase, ref, dict(setup, items=list(ab), consumables=[]), weights)
                       for ab in combos])
    pairs = sorted([(r["score"], ab, r, itm.full_cost(ab[0]) + itm.full_cost(ab[1]))
                    for ab, r in zip(combos, res)], key=lambda x: -x[0])
    return singles, pairs, ref, phase


def best_full(setup, core, weights=None, log=print):
    phase = phase_from_knob("full")
    ref = PhaseRef(phase, dict(setup, items=[], consumables=[]))
    build = list(core)

    def many(builds):
        return pmap(judge, [(phase, ref, dict(setup, items=b, consumables=[]), weights)
                            for b in builds])

    steps = []
    while len(build) < 6:
        cands = [n for n in LEGENDARY if n not in build and not same_passive_clash(build + [n])]
        res = many([build + [n] for n in cands])
        sc, n, _ = max(zip([r["score"] for r in res], cands, res), key=lambda x: x[0])
        build.append(n)
        steps.append(("add", n, round(sc, 4)))
        log(f"   full build: add {n} -> {sc:.4f}")
    current = many([build])[0]
    # swap one item at a time while any swap helps (best swap each pass)
    while True:
        trials = []
        for i in range(len(build)):
            for n in LEGENDARY:
                trial = build[:i] + [n] + build[i + 1:]
                if n in build or same_passive_clash(trial):
                    continue
                trials.append((i, n, trial))
        res = many([t for _, _, t in trials])
        best = max(zip(res, trials), key=lambda x: x[0]["score"])
        if best[0]["score"] <= current["score"] + 1e-6:
            break
        i, n, trial = best[1]
        steps.append(("swap", f"{build[i]} -> {n}", round(best[0]["score"], 4)))
        log(f"   full build: swap {build[i]} -> {n} -> {best[0]['score']:.4f}")
        build, current = trial, best[0]
    # what each item adds: take it out and see what is lost
    res = many([[x for x in build if x != n] for n in build])
    without = dict(zip(build, res))
    return build, current, without, ref, phase, steps
