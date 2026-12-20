"""
Adds up what a loadout page gives.

Rules used
  * A stone's own stats count only if every socket holds a spark of the
    right colour (red in red, green in green, blue in blue, any in "any").
    Sparks are unlimited, so we always fill every socket: every stone on the
    page is active.
  * A spark always gives its own stat.
  * Each socket gets the spark that is worth most for the current goal
    (the solver passes in what each stat is worth).
  * "%" stats (Power_pct, Health_pct, ...) are kept separate here. They are
    applied later, in basko.py, to Basko's whole stat total: his base and
    level growth + flat loadout stats + flat item stats. Temporary buffs
    (jungle buffs, flasks, passives) are added after the % and are not
    multiplied.
"""
from collections import defaultdict

import gamedata


def sparks_by_colour():
    by = defaultdict(list)
    for s in gamedata.sparks():
        by[s["colour"]].append(s)
    by["any"] = list(gamedata.sparks())
    return by


def best_spark(colour, stat_values):
    """The spark worth most for a socket of this colour, given what one
    point of each stat is worth. Ties go to the first in the list."""
    from knobs import KNOBS
    allowed = KNOBS.get("page_allowed_stats")
    best, best_val = None, -1e18
    for s in sparks_by_colour()[colour]:
        if allowed is not None and s["stat"] not in allowed:
            continue
        v = stat_values.get(s["stat"], 0.0) * s["value"]
        if v > best_val + 1e-12:
            best, best_val = s, v
    if best is None:                 # no allowed spark fits this colour
        return None, -1e9
    return best, best_val


def placement_allowed(p):
    """Under KNOBS page_allowed_stats / page_allowed_passives: may this
    placement be used? Its own stats must all be allowed and every socket
    must have an allowed spark (else the stone would stay off)."""
    from knobs import KNOBS
    stats = KNOBS.get("page_allowed_stats")
    passives = KNOBS.get("page_allowed_passives")
    if p.passive:
        if passives is not None and p.passive not in passives:
            return False
    elif stats is not None and any(k not in stats for k, v in p.stats.items() if v):
        return False
    if stats is not None:
        for (_, _, c) in p.sockets:
            if best_spark(c, {k: 1.0 for k in stats})[0] is None:
                return False
    return True


def fill_sparks(placements, stat_values):
    """Returns a list, one entry per placement, of the spark chosen for each
    of its sockets."""
    out = []
    for p in placements:
        out.append([best_spark(c, stat_values)[0] for (_, _, c) in p.sockets])
    return out


def page_totals(placements, sparks_per_placement):
    """Sum of all flat and % stats on the page (stones + sparks)."""
    tot = defaultdict(float)
    for p, sp in zip(placements, sparks_per_placement):
        for k, v in p.stats.items():
            tot[k] += v
        for s in sp:
            tot[s["stat"]] += s["value"]
    return dict(tot)


def passive_of(placements):
    """The page's passive stones as a sorted tuple (empty = none)."""
    return tuple(sorted(p.passive for p in placements if p.passive))
