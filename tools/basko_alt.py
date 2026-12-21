"""Basko's Alt final row (Muzzy 2026-12-21: "i think stability is out honestly.
i think if I need more tankiness, we remove conquest and put in something with
HIGH MR and HP. if i need more armor, i should swap out momentum with some
HIGH ARMOR and HP item."). Every legendary with Health + MR (sells Conquest) or
Health + Armor (sells Momentum), scored with the full judge (as basko_his_build).
The site shows the best of each kind. Passives the sim ignores: Faith's Fervor
and Arcane Aegis, Retribution's Fervor and Mage Slayer.

    python tools/basko_alt.py   -> results/basko_alt.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
from knobs import KNOBS  # noqa: E402

KINDS = {
    "MR": {"sell": "Conquest", "need": "If you need MR (Magic Resist)", "items": ["Faith", "Retribution", "Oppression"]},
    "AR": {"sell": "Momentum", "need": "If you need AR (Armor)", "items": ["Glory", "Vengeance", "Prosperity", "Devotion"]},
}
ITEMS = {i["name"]: i for i in json.load(open(os.path.join(ib.gamedata.ROOT, "data", "items.json"), encoding="utf-8"))}


def main():
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    full = json.load(open(os.path.join(ib.RESULTS, "basko_his_build.json"), encoding="utf-8"))["pick"]["full"]
    setup = dict(ib.setups()["basko"], max_order=BC["max_order"])
    _, builds = ib.tl.suggested()
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], builds["basko"]["full"]))
    tries = [full] + [[n if x == k["sell"] else x for x in full] for k in KINDS.values() for n in k["items"]]
    rows = judge.score(tries)
    base = rows[0]
    print(f"full {' > '.join(full)}: {base['score']:+.3f}")
    out, i = {"full": full, "full_score": base["score"], "kinds": {}}, 1
    for kind, k in KINDS.items():
        res = []
        for n in k["items"]:
            r = rows[i]
            i += 1
            st = ITEMS[n]["stats"]
            res.append({"item": n, "score": r["score"], "duel16": r["duel"], "hp_left": r["hp_left"], "stats": st})
            print(f"  {kind} sell {k['sell']:9s} buy {n:12s} {r['score']:+.3f}  duel16 {r['duel']:+.3f}  {st}")
        best = max(res, key=lambda x: x["score"])
        out["kinds"][kind] = {"sell": k["sell"], "need": k["need"], "best": best["item"], "rows": res}
    json.dump(out, open(os.path.join(ib.RESULTS, "basko_alt.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
