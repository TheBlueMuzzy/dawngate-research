"""Sim 2.0 step (g): item TYPE tags from what each passive does.

Reads the rules in data/item_type_rules.json (tag, patterns, unless, why)
and every item's passive / active text in data/items.json. Writes
data/item_types.json: per item its tags, and per tag the passive and the
phrase that gave it (so a tag can always be checked against the text).

    python tools/item_types.py          rewrite data/item_types.json
    python tools/item_types.py --show   print the tags, change nothing

Tags are read from the TEXT only (never the stats): they say what the
passive does (on-hit, burst, sustain, anti-heal, cc, shred, shield, ...).
They feed the items page (type column) and the step (g) item pools.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamedata  # noqa: E402

RULES_PATH = os.path.join(gamedata.ROOT, "data", "item_type_rules.json")
ITEMS_PATH = os.path.join(gamedata.ROOT, "data", "items.json")
OUT_PATH = os.path.join(gamedata.ROOT, "data", "item_types.json")


def load_rules(path=RULES_PATH):
    with open(path, encoding="utf-8") as f:
        rules = json.load(f)["rules"]
    for r in rules:
        for k in ("tag", "patterns", "why"):
            if k not in r:
                raise ValueError(f"rule {r.get('tag')}: '{k}' missing")
        r.setdefault("unless", [])
    return rules


def passive_tags(text, rules):
    """{tag: the phrase that matched} for one passive's text."""
    low = (text or "").lower()
    out = {}
    for r in rules:
        if any(re.search(u, low) for u in r["unless"]):
            continue
        for p in r["patterns"]:
            m = re.search(p, low)
            if m:
                out[r["tag"]] = m.group(0)
                break
    return out


def item_tags(item, rules):
    """(sorted tags, {passive name: {tag: phrase}}) for one item (passives + actives)."""
    per = {}
    for p in item.get("passives", []) + item.get("actives", []):
        t = passive_tags(p.get("text", ""), rules)
        if t:
            per[p["name"]] = t
    tags = sorted({t for d in per.values() for t in d})
    return tags, per


def build(items=None, rules=None):
    rules = rules if rules is not None else load_rules()
    if items is None:
        with open(ITEMS_PATH, encoding="utf-8") as f:
            items = json.load(f)
    out = {}
    for it in items:
        if it["tier"] == "consumable":
            continue
        tags, per = item_tags(it, rules)
        out[it["name"]] = {"tier": it["tier"], "tags": tags, "from": per}
    return {"_about": ["Made by tools/item_types.py from data/item_type_rules.json + the passive text in data/items.json.",
                       "Do not edit: change the rules and re-run. 'from' = passive name -> tag -> the phrase that gave it."],
            "schema": ["words.<tag> = what the tag means, in plain words.",
                       "items.<item> = {tier, tags [sorted tag names], from.<passive name>.<tag> = the phrase of the passive's text that gave the tag}.",
                       "Read it with tools/coach_lookup.py (item_tags, items_with_tag)."],
            "words": {r["tag"]: r.get("words", "") for r in rules},
            "items": out}


def main(argv):
    res = build()
    if "--show" in argv:
        for n, d in res["items"].items():
            print(f"{n:14s} {d['tier']:9s} {', '.join(d['tags'])}")
        return
    with open(OUT_PATH, "w", encoding="utf-8", newline="") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(f"wrote {OUT_PATH}: {len(res['items'])} items")


if __name__ == "__main__":
    main(sys.argv[1:])
