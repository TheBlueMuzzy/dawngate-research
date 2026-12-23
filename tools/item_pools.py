"""Sim 2.0 step (g): the item pool per shaper for his basic build.

The pool = every legendary that fits his kit and the Hunter (jungler) role,
by the plain rules in data/item_pools.json (each rule carries its reason).
Kit facts ("traits") come from notes/sim2/kits.md + damage_mix.md; item tags
from data/item_types.json (tools/item_types.py); the share of his damage
from basic attacks / abilities is MEASURED in the sim (measure_shares).

    python tools/item_pools.py              measure the shares, apply the rules, write
                                            'measured' + 'pools' + 'dropped' into data/item_pools.json
    python tools/item_pools.py --no-measure apply the rules to the stored shares only

Not a cut by worth: the pool says what can go in; the build search ranks it.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamedata  # noqa: E402
import items as itm  # noqa: E402
import items_search as isr  # noqa: E402

POOLS_PATH = os.path.join(gamedata.ROOT, "data", "item_pools.json")
TYPES_PATH = os.path.join(gamedata.ROOT, "data", "item_types.json")
SHAPERS = ("basko", "petrus", "salous", "freia", "desecrator", "viridian")


def load(path=POOLS_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_types(path=TYPES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["items"]


# ------------------------------------------------------------ measured shares
def _share_job(sh, dt):
    import late_game as lg
    import search2 as s2
    from knobs import KNOBS
    KNOBS["dt"] = dt
    KNOBS["enemy_magic_share"] = s2.centre_mix()
    setup = s2.shaper_setup(sh)
    j = 1                                   # the 15:00 moment
    ref = s2.anchor_setup(setup, j, 2850.0)
    ctx = s2._anchor_ctx(sh, j)
    base = {"level": ctx["level"], "game_time_s": ctx["t"], "creature_kills": ctx["kills"], "enemy_vim": ctx["enemy_vim"]}
    out = {"basic": 0.0, "ability": 0.0, "item": 0.0}
    for hpm in (1.0, 2.0):
        c = dict(base, hp_mult=hpm)
        c["dmg_mult"] = s2._calib(ref, c)
        r = lg.duel(ref, c, dt)
        tot = sum(r["dealt_by"].values()) or 1.0
        for k in out:
            out[k] += r["dealt_by"].get(k, 0.0) / tot / 2.0
    return out


def measure_shares(shapers=SHAPERS):
    """{shaper: {basic, ability, item}}: his share of duel damage from each
    source (15:00, plain-stats shaper, centre mix; mean of the time steps
    and of the even / tanky enemy)."""
    import search2 as s2
    from parallel import pmap
    args = [(sh, dt) for sh in shapers for dt in s2.STEPS]
    res = pmap(_share_job, args)
    n = len(s2.STEPS)
    out = {}
    for q, sh in enumerate(shapers):
        rs = res[q * n:(q + 1) * n]
        out[sh] = {k: round(float(np.mean([r[k] for r in rs])), 3) for k in ("basic", "ability", "item")}
    return out


# ------------------------------------------------------------ the rules
def tagged_passives(name, types):
    """[set of tags] for each of the item's passives that has a tag."""
    return [set(t) for t in types[name]["from"].values()]


def item_test(name, test, types):
    ps = tagged_passives(name, types)
    if test == "basic_attack_item":
        return bool(ps) and all("on-hit" in p for p in ps) and not any("after-cast" in p for p in ps)
    if test.startswith("every_tagged_passive:"):
        tag = test.split(":", 1)[1]
        return bool(ps) and all(tag in p for p in ps)
    raise ValueError(f"unknown item test {test}")


def rule_drops(rule, name, trait, shares, types):
    """True if this rule keeps the item out of this shaper's pool."""
    k = rule["kind"]
    when = rule.get("when") or {}
    if any(trait.get(a) != b for a, b in when.items()):
        return False
    if k == "drop_items":
        return name in rule["items"]
    if k == "drop_if_every_tagged_passive":
        ps = tagged_passives(name, types)
        return bool(ps) and all(rule["tag"] in p for p in ps)
    if k == "drop_if_any_passive":
        return any(rule["tag"] in p for p in tagged_passives(name, types))
    if k == "drop_if_no_stats":
        un = rule.get("unless") or {}
        if "haste_to_attack_speed_at_least" in un and trait["haste_to_attack_speed"] >= un["haste_to_attack_speed_at_least"]:
            return False
        stats = itm.item(name)["stats"]
        return not any(stats.get(s, 0) for s in rule["stats"])
    if k == "needs_share":
        if not item_test(name, rule["item_test"], types):
            return False
        if rule.get("needs_sticks") and not trait.get("sticks"):
            return True
        return shares[rule["share"]] < rule["at_least"]
    if k == "needs_trait":
        if not item_test(name, rule["item_test"], types):
            return False
        return trait[rule["trait"]] < rule["at_least"]
    raise ValueError(f"unknown rule kind {k}")


def pool_for(sh, data=None, types=None):
    """(pool, dropped {item: [rule ids]}) for one shaper, legendaries in the
    sim's order (items_search.LEGENDARY)."""
    data = data or load()
    types = types or load_types()
    trait = data["traits"][sh]
    shares = data["measured"][sh]
    pool, dropped = [], {}
    for n in isr.LEGENDARY:
        why = [r["id"] for r in data["rules"] if rule_drops(r, n, trait, shares, types)]
        if why:
            dropped[n] = why
        else:
            pool.append(n)
    return pool, dropped


def main(argv):
    data = load()
    if "--no-measure" not in argv:
        data["measured"] = measure_shares()
        import parallel
        parallel.shutdown()
    types = load_types()
    data["pools"], data["dropped"] = {}, {}
    for sh in SHAPERS:
        pool, dropped = pool_for(sh, data, types)
        data["pools"][sh] = pool
        data["dropped"][sh] = dropped
        print(f"{sh:11s} {data['measured'][sh]}  pool {len(pool)}  dropped {sorted(dropped)}")
    with open(POOLS_PATH, "w", encoding="utf-8", newline="") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv[1:])
