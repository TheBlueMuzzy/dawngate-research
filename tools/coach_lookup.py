"""Read-only lookups over the step (g) coach tables: the small API a Live
Coach could import. This file only READS; the tables are made by:
  results/coach_worth.json   tools/coach_tables.py --worth  (worth per shaper / goal / moment)
  results/coach_threat.json  tools/coach_tables.py          (item value vs each enemy kit and threat group)
  data/item_types.json       tools/item_types.py            (type tags from the passive text)
  results/basic_builds.json  tools/basic_builds.py --report (the basic build, buy times, swaps)
Each file has a "schema" list at the top saying its keys.

Game state each lookup needs: the shaper (always), the minute or his level
(worth_at, best_value), the items he owns (best_value, answers_to,
next_buy), the enemy picks (answers_to). Gold is not an input yet: buy
times on his curve stand in for it.

Every function takes `tables` (a dict from load_all()) so tests and a coach
can pass their own; None reads the files once."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATHS = {"worth": os.path.join(ROOT, "results", "coach_worth.json"),
         "threat": os.path.join(ROOT, "results", "coach_threat.json"),
         "types": os.path.join(ROOT, "data", "item_types.json"),
         "builds": os.path.join(ROOT, "results", "basic_builds.json")}
_CACHE = {}


def load_all(paths=PATHS):
    """{"worth", "threat", "types", "builds"} -> the parsed JSON."""
    return {k: json.load(open(p, encoding="utf-8")) for k, p in paths.items()}


def _t(tables):
    if tables is not None:
        return tables
    if "worth" not in _CACHE:          # (step h's tables share the cache: they're loaded one by one)
        _CACHE.update(load_all())
    return _CACHE


def _goal(shaper, goal):
    return goal or f"{shaper}_basic"


# ------------------------------------------------------------ worth
def worth(shaper, item, goal=None, tables=None):
    """The item's worth for him under a goal (default his basic goal):
    {efficiency, verdict, passive_worth, passive_ratio, by_anchor}, or None
    when the item isn't in his table."""
    row = _t(tables)["worth"]["shapers"][shaper]["items"].get(item)
    return None if row is None else row["goals"].get(_goal(shaper, goal))


def worth_at(shaper, item, minute=None, level=None, goal=None, tables=None):
    """Efficiency at a moment: give the minute OR his level. Straight line
    between his anchors (9:00 / 15:00 / 25:00 on his curve), held flat
    before the first and after the last."""
    w = worth(shaper, item, goal, tables)
    if w is None:
        return None
    anchors = _t(tables)["worth"]["shapers"][shaper]["anchors"]
    if (minute is None) == (level is None):
        raise ValueError("give minute or level, not both / neither")
    xs = [a["t"] / 60 for a in anchors] if minute is not None else [a["level"] for a in anchors]
    x = minute if minute is not None else level
    ys = w["by_anchor"]
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            f = (x - xs[i - 1]) / (xs[i] - xs[i - 1]) if xs[i] > xs[i - 1] else 1.0
            return round(ys[i - 1] + f * (ys[i] - ys[i - 1]), 3)
    return ys[-1]


def _line(xs, ys, x):
    """Straight line through (xs, ys), held flat before the first / after the last."""
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            f = (x - xs[i - 1]) / (xs[i] - xs[i - 1]) if xs[i] > xs[i - 1] else 1.0
            return round(ys[i - 1] + f * (ys[i] - ys[i - 1]), 3)
    return ys[-1]


def worth_to_end(shaper, item, minute=None, level=None, goal=None, tables=None):
    """g review 2: the item bought NOW and read at the last moment (25:00 on
    his curve): what it pays by the end, so items that grow after you buy
    them (Strife, Decay) count their stacks. Give the minute OR his level.
    Straight line between his anchors (to_end), held flat outside them."""
    w = worth(shaper, item, goal, tables)
    if w is None or not w.get("to_end"):
        return None
    if (minute is None) == (level is None):
        raise ValueError("give minute or level, not both / neither")
    anchors = _t(tables)["worth"]["shapers"][shaper]["anchors"]
    xs = [a["t"] / 60 for a in anchors] if minute is not None else [a["level"] for a in anchors]
    return _line(xs, w["to_end"], minute if minute is not None else level)


def best_value(shaper, minute=None, level=None, goal=None, owned=(), pool_only=True, n=5, read="now", tables=None):
    """The n best-value items for him at that moment, not owned, from his
    pool (pool_only): [(item, efficiency)], best first. read "now" = worth
    at that moment (worth_at); "end" = bought now, worth at 25:00
    (worth_to_end: sees the items that grow). Value only: it doesn't know
    the build, so a coach still checks the fight (the swap)."""
    if read not in ("now", "end"):
        raise ValueError(f"read {read!r}: now or end")
    items = _t(tables)["worth"]["shapers"][shaper]["items"]
    fn = worth_at if read == "now" else worth_to_end
    rows = [(k, fn(shaper, k, minute, level, goal, tables)) for k, r in items.items()
            if k not in owned and (r["in_basic_pool"] or not pool_only)]
    rows = [r for r in rows if r[1] is not None]
    return sorted(rows, key=lambda r: (-r[1], r[0]))[:n]


# ------------------------------------------------------------ threat
def enemy_groups(kit, tables=None):
    """The threat groups of an enemy kit (physical / magic / burst /
    sustained / cc_heavy), or None for a shaper with no kit model."""
    p = _t(tables)["threat"]["profiles"].get(kit)
    return None if p is None else list(p["groups"])


def threat_value(shaper, item, group, tables=None, with_flag=False):
    """How much more vim the item is worth to him against one threat group
    (physical / magic / burst / sustained / cc_heavy) than against the
    average kit, or None when no kit in the group has a number for it.
    with_flag: (value, extrapolated) - extrapolated = a kit cell in the
    group is not measured inside the ladder (g review 3)."""
    g = _t(tables)["threat"]["shapers"][shaper]["groups"].get(item)
    v = None if g is None else g["groups"].get(group)
    val = None if v is None else v["vs_all"]
    return (val, bool(v and v.get("extrapolated"))) if with_flag else val


def answers_to(shaper, enemies, owned=(), n=5, tables=None):
    """The items worth most to him against THESE enemy picks (the mean of
    his 15:00 duel vim vs each picked kit), not owned:
    [{item, vim, vs_average, kits, extrapolated}] best first; extrapolated =
    how many of those kit cells are NOT measured inside the ladder (g review
    3: a guess in size). Picks without a kit model are skipped and listed
    in the result's last entry 'unmodelled'."""
    vk = _t(tables)["threat"]["shapers"][shaper]["vs_kits"]
    grp = _t(tables)["threat"]["shapers"][shaper]["groups"]
    known = [e for e in enemies if e in vk]
    out = []
    for item, g in grp.items():
        if item in owned or g["all"] is None:
            continue
        ks = [e for e in known if vk[e]["items"].get(item) is not None]
        vs = [vk[e]["items"][item] for e in ks]
        if vs:
            m = sum(vs) / len(vs)
            ex = sum(1 for e in ks if (vk[e].get("extrapolated") or {}).get(item))
            out.append({"item": item, "vim": round(m, 1), "vs_average": round(m - g["all"], 1), "kits": len(vs),
                        "extrapolated": ex})
    out.sort(key=lambda r: (-r["vim"], r["item"]))
    return {"answers": out[:n], "unmodelled": [e for e in enemies if e not in vk]}


# ------------------------------------------------------------ types
def item_tags(item, tables=None):
    d = _t(tables)["types"]["items"].get(item)
    return None if d is None else list(d["tags"])


def items_with_tag(tag, tables=None):
    return sorted(k for k, d in _t(tables)["types"]["items"].items() if tag in d["tags"])


# ------------------------------------------------------------ the basic build
def basic_build(shaper, tables=None):
    """[(item, buy time s, his level)] in buy order."""
    g = _t(tables)["builds"]["goals"][f"{shaper}_basic"]
    return list(zip(g["basic_build"], g["buy_times"], g["levels"]))


def next_buy(shaper, owned=(), tables=None):
    """The next basic-build item he doesn't own: (item, planned time s,
    level), or None when he has them all."""
    return next((b for b in basic_build(shaper, tables) if b[0] not in owned), None)


def swaps_at(shaper, slot=None, beats_tie_only=False, start="basic_build", tables=None):
    """The swaps that win at the centre, for one slot or all:
    [{slot, t, level, old, new, margin, at_buy, beats_tie}].
    start "basic_build" (default, g review 7): swaps from the FINAL build
    (the climb's last round), so `old` is the item basic_build / next_buy
    give for that slot. "search_pick": the swaps from the search's pick."""
    if start not in ("basic_build", "search_pick"):
        raise ValueError(f"start {start!r}: basic_build or search_pick")
    ws = _t(tables)["builds"]["goals"][f"{shaper}_basic"][f"winning_swaps_from_{start}"]
    return [w for w in ws if (slot is None or w["slot"] == slot) and (w["beats_tie"] or not beats_tie_only)]


# ------------------------------------------------------------ step (h): matchup builds
# Tables of step (h), loaded on first use (so the step-g lookups above work
# without them):
#   data/matchup.json           the archetype rules (tools/matchup_builds.py reads the same file)
#   data/enemy_pools.json       each enemy shaper's slot and physical share
#   results/matchup_builds.json tools/matchup_builds.py --report: the build per [shaper][archetype][weights]
PATHS_H = {"matchup_rules": os.path.join(ROOT, "data", "matchup.json"),
           "pools": os.path.join(ROOT, "data", "enemy_pools.json"),
           "matchup": os.path.join(ROOT, "results", "matchup_builds.json")}


def _h(tables, key):
    if tables is not None and key in tables:
        return tables[key]
    if key in PATHS_H:
        if key not in _CACHE:
            _CACHE[key] = json.load(open(PATHS_H[key], encoding="utf-8"))
        return _CACHE[key]
    return _t(tables)[key]


def is_dealer(shaper, kind, tables=None):
    """Does this enemy shaper count as a `kind` dealer (physical / magic /
    burst / cc / tank) under data/matchup.json dealer_rules? Its kit profile
    (results/coach_threat.json, measured vs our junglers) when it has one;
    else its slot / physical share in data/enemy_pools.json. None when the
    shaper is in neither (unknown name)."""
    prof = _h(tables, "threat")["profiles"].get(shaper)
    pool = _h(tables, "pools")["shapers"].get(shaper)
    if prof is None and pool is None:
        return None
    if kind == "tank":
        return pool is not None and pool["slot"] in ("tank", "bruiser")
    if kind == "physical":
        return "physical" in prof["groups"] if prof else pool["phys"] >= 0.7
    if kind == "magic":
        return prof["magic_share"] >= 0.6 if prof else pool["phys"] <= 0.4
    if kind in ("burst", "cc"):
        return prof is not None and ("cc_heavy" if kind == "cc" else "burst") in prof["groups"]
    raise ValueError(f"kind {kind!r}: physical, magic, burst, cc or tank")


def classify_comp(shapers, tables=None):
    """A real enemy team (5 shaper names) -> its archetype(s), by the plain
    rules in data/matchup.json: {primary, fits [every archetype it fits, in
    the primary order], counts {kind: how many of the 5}, unknown [names
    with no data]}. 'balanced' = it fits none of the others."""
    rules = _h(tables, "matchup_rules")
    kinds = ("physical", "magic", "burst", "cc", "tank")
    marks = {s: {k: is_dealer(s, k, tables) for k in kinds} for s in shapers}
    unknown = [s for s, m in marks.items() if m["physical"] is None]
    counts = {k: sum(1 for s in shapers if marks[s][k]) for k in kinds}
    fits = [a["name"] for a in rules["archetypes"] if a["rule"] and counts[a["rule"]["dealer"]] >= a["rule"]["min"]]
    fits = [a for a in rules["primary_order"] if a in fits] or ["balanced"]
    return {"primary": fits[0], "fits": fits, "counts": counts, "unknown": unknown}


def matchup(shaper, archetype_or_comp, weights="default", tables=None):
    """What he should buy against THIS enemy team. archetype_or_comp: an
    archetype name (physical_heavy, magic_heavy, burst_heavy, cc_heavy,
    tanky, balanced) or a list of the 5 enemy shaper names (classified with
    classify_comp; its primary archetype is looked up). weights: "default"
    (duel 1 / gank 1 / reach 0.25) or "duel_heavy" (1.5 / 1 / 0.25).
    Returns the cell {build, buy_times, basic_build, diff [{slot, basic,
    matchup}], gain, tie, verdict ("TIE" = keep the basic build, "CHANGE"),
    ...} plus 'archetype' and, for a comp, 'classified'."""
    cls = None
    if isinstance(archetype_or_comp, str):
        arch = archetype_or_comp
    else:
        cls = classify_comp(list(archetype_or_comp), tables)
        arch = cls["primary"]
    cell = _h(tables, "matchup")["shapers"][shaper][arch][weights]
    out = dict(cell, archetype=arch, weights=weights)
    if cls is not None:
        out["classified"] = cls
    return out
