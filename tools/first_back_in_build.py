"""First back = only pieces of the shaper's own core / full build (Muzzy
2026-12-21: "again, you built clarity, but nothing uses it in the final build.
don't make me buy things that don't build into the core or final build.").

For each shaper whose Sim's pick comes from item_builds / basko_cooldown
(Basko, Petrus, Salous), the first-back search (item_builds.first_back, same
judges) is re-run with `allowed` = every item the site's core + full items are
built from. Freia's pick already passes. guide_data.py reads the result and
refuses to write the site if any first-back item builds into nothing.

    python tools/first_back_in_build.py   -> results/first_back_in_build.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamedata  # noqa: E402
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402

ITEMS = {i["name"]: i for i in json.load(open(os.path.join(gamedata.ROOT, "data", "items.json"), encoding="utf-8"))}


def parts(name):
    out = set()
    for p in ITEMS[name]["builds_from"]:
        out |= {p} | parts(p)
    return out


def build_parts(items):
    return set().union(*(parts(n) for n in items))


def main():
    G = json.load(open(os.path.join(gamedata.ROOT, "site", "src", "data", "guide.json"), encoding="utf-8"))["builds_sim"]
    raw = json.load(open(os.path.join(gamedata.ROOT, "data", "suggested_builds.json"), encoding="utf-8"))["shapers"]
    S = ib.setups()
    bc = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    S["basko"] = dict(S["basko"], max_order=bc["max_order"])
    out = {"note": __doc__.strip()}
    for sh in ("basko", "petrus", "salous"):
        b = G[sh]
        allowed = build_parts(set(b["core"]) | set(b["full"]))
        fb = ib.first_back(sh, S[sh], raw[sh]["core"][0], allowed=allowed)
        out[sh] = {"allowed": sorted(allowed), "old": b["first_back"], "best": fb["best"],
                   "top5_any": fb["top5"]}
        print(f"{sh:7s} old {b['first_back']} -> {fb['best']['buys']} score {fb['best']['score']:+.3f} "
              f"(loop {fb['best']['loop_part']:+.3f}, duel8 {fb['best']['duel8']:+.3f}); "
              f"best of any {fb['top5'][0]['buys']} {fb['top5'][0]['score']:+.3f}")
    json.dump(out, open(os.path.join(ib.RESULTS, "first_back_in_build.json"), "w", encoding="utf-8"), indent=1, default=str)
    parallel.shutdown()


if __name__ == "__main__":
    main()
