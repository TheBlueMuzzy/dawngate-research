"""
Loads the JSON files in data/ and gives them simple, uniform names.

Stat names used everywhere in tools/:
  flat:  Power, Penetration, Mastery, Lifedrain_pct, Health, HealthRegen_per5,
         Armor, MagicResist, Haste, CDR_pct, MoveSpeed_pct, Vim_per5,
         Experience_pct
  "%":   Power_pct, Health_pct, Armor_pct, MagicResist_pct, Haste_pct
         (these multiply the total of that stat; see page_stats.py)
"""
import json
import os
from functools import lru_cache

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

ALL_STATS = [
    "Power", "Penetration", "Mastery", "Lifedrain_pct",
    "Health", "HealthRegen_per5", "Armor", "MagicResist",
    "Haste", "CDR_pct", "MoveSpeed_pct", "Vim_per5", "Experience_pct",
    "Power_pct", "Health_pct", "Armor_pct", "MagicResist_pct", "Haste_pct",
]


def _load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


@lru_cache(None)
def stones_final():
    return _load("stones_final.json")


@lru_cache(None)
def passive_stones():
    """The 11 passive stones, keyed by id, with outline + sockets."""
    out = {}
    for s in _load("spirit_stones.json")["spirit_stones"]:
        if s.get("category") == "Passive" and (s.get("shape") or {}).get("outline"):
            out[s["id"]] = s
    return out


# Spark list -> our stat names.
_SPARK_STAT = {
    ("Power", "flat"): "Power",
    ("Power", "percent"): "Power_pct",
    ("Defense Penetration", "flat"): "Penetration",
    ("Mastery", "flat"): "Mastery",
    ("Health Regen per 5 Seconds", "flat"): "HealthRegen_per5",
    ("Health", "flat"): "Health",
    ("Health", "percent"): "Health_pct",
    ("Armor", "flat"): "Armor",
    ("Armor", "percent"): "Armor_pct",
    ("Magic Resistance", "flat"): "MagicResist",
    ("Magic Resistance", "percent"): "MagicResist_pct",
    ("Ability Cooldown Reduction", "percent"): "CDR_pct",
    ("Haste", "flat"): "Haste",
    ("Haste", "percent"): "Haste_pct",
    ("Vim per 5 Seconds", "flat"): "Vim_per5",
}


@lru_cache(None)
def sparks():
    """List of dicts: id, colour, stat (our name), value."""
    out = []
    for s in _load("sparks.json")["sparks"]:
        out.append({
            "id": s["id"],
            "name": s["name"],
            "colour": s["colour"],
            "stat": _SPARK_STAT[(s["stat"], s["op"])],
            "value": s["value_final"],
        })
    return out


@lru_cache(None)
def shapers():
    return _load("shapers_A-K.json") + _load("shapers_L-Z.json")


def basko():
    return next(s for s in shapers() if s["name"] == "Basko")


def _stat_line(bs, *keys):
    for k in keys:
        if k in bs:
            return bs[k]
    raise KeyError(keys)


@lru_cache(None)
def roster_average():
    """Average base Health / Armor / MR (base and per level) over all 35."""
    tot = {"hp": [0, 0], "armor": [0, 0], "mr": [0, 0]}
    rows = shapers()
    for s in rows:
        bs = s["base_stats"]
        for key, names in (("hp", ("health", "Health")),
                           ("armor", ("armor", "Armor")),
                           ("mr", ("magic_resistance", "Magic Resistance"))):
            line = _stat_line(bs, *names)
            tot[key][0] += line["base"]
            tot[key][1] += line["per_level"] or 0
    n = len(rows)
    return {k: (v[0] / n, v[1] / n) for k, v in tot.items()}, n


def _num(v):
    """'3% attack speed' -> 3.0; numbers pass through; None -> 0."""
    if v is None:
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    import re
    m = re.search(r"[-+]?\d+(\.\d+)?", str(v))
    return float(m.group()) if m else 0.0


@lru_cache(None)
def roster_combat():
    """Every shaper except Basko: movement speed and basic attack numbers
    (both file formats). Used for the chase and for the enemy hitting back
    in a gank."""
    out = []
    for s in shapers():
        if s["name"] == "Basko":
            continue
        bs = s["base_stats"]
        ms = _stat_line(bs, "movement_speed", "Movement Speed")
        ad = _stat_line(bs, "basic_attack_damage", "Basic attack damage")
        if "base_attack_time_seconds" in bs:
            interval = bs["base_attack_time_seconds"]
            growth = _num(bs.get("attack_speed_growth_pct_per_level"))
        else:
            interval = bs["Attack interval (s)"]["base"]
            growth = _num(bs["Attacks per second"]["per_level"])
        out.append({"name": s["name"],
                    "move": ms["base"] if isinstance(ms, dict) else ms,
                    "ad": (ad["base"], ad["per_level"] or 0.0),
                    "interval": interval, "as_growth_pct": growth})
    return out


@lru_cache(None)
def jungle():
    return _load("jungle.json")


@lru_cache(None)
def map_data():
    return _load("map_and_objectives.json")


@lru_cache(None)
def items():
    return {it["name"]: it for it in _load("items.json")}


# Item stat names -> ours.
ITEM_STAT = {
    "Health": "Health",
    "Health Regen per 5 Seconds": "HealthRegen_per5",
    "Armor": "Armor",
    "Magic Resistance": "MagicResist",
    "Power": "Power",
    "Haste": "Haste",
    "Defense Penetration": "Penetration",
    "Mastery": "Mastery",
    "Lifedrain (%)": "Lifedrain_pct",
    "Movement Speed (%)": "MoveSpeed_pct",
}
