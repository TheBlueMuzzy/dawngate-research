"""Basko's Alt final row (Muzzy 2026-12-21: "i think stability is out honestly.
i think if I need more tankiness, we remove conquest and put in something with
HIGH MR and HP. if i need more armor, i should swap out momentum with some
HIGH ARMOR and HP item."). Every legendary with Health + MR (sells Conquest) or
Health + Armor, scored with the full judge (as basko_his_build).
The site shows the best of each kind. Passives the sim ignores: Faith's Fervor
and Arcane Aegis, Retribution's Fervor and Mage Slayer.

2026-12-24 guide update (Muzzy's yes): the full build's 6th is Betrayal (the
sim's best 6th, basko_his_build.json "sixth"), so Momentum is gone. The AR row
now lets the sim pick what to sell: each Armor item is tried in place of each
non-core item (slots 4-6), like tools/freia_defence.py; "sell" = the slot that
keeps the best score for that item. The MR row keeps Muzzy's rule (sell
Conquest, still in the build).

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
    "MR": {"sell": ["Conquest"], "need": "If you need MR (Magic Resist)", "items": ["Faith", "Retribution", "Oppression"]},
    # sell: any of slots 4-6 (filled in main from the full build)
    "AR": {"sell": None, "need": "If you need AR (Armor)", "items": ["Glory", "Vengeance", "Prosperity", "Devotion"]},
}
ITEMS = {i["name"]: i for i in json.load(open(os.path.join(ib.gamedata.ROOT, "data", "items.json"), encoding="utf-8"))}


def guide_full():
    """The guide's Basko full build: Muzzy's 5 (basko_his_build.json pick) + the sim's best 6th."""
    hb = json.load(open(os.path.join(ib.RESULTS, "basko_his_build.json"), encoding="utf-8"))
    return list(max(hb["sixth"], key=lambda r: r["score"])["items"])


def main():
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    full = guide_full()
    setup = dict(ib.setups()["basko"], max_order=BC["max_order"])
    _, builds = ib.tl.suggested()
    judge = ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], builds["basko"]["full"]))
    sells = {kind: (k["sell"] or full[3:]) for kind, k in KINDS.items()}
    tries, keys = [full], [None]
    for kind, k in KINDS.items():
        for n in k["items"]:
            for s in sells[kind]:
                tries.append([n if x == s else x for x in full])
                keys.append((kind, n, s))
    rows = judge.score(tries)
    base = rows[0]
    print(f"full {' > '.join(full)}: {base['score']:+.3f}")
    by = dict(zip(keys[1:], rows[1:]))
    out = {"full": full, "full_score": base["score"], "kinds": {}}
    for kind, k in KINDS.items():
        res = []
        for n in k["items"]:
            swaps = [{"sell": s, "score": by[(kind, n, s)]["score"]} for s in sells[kind]]
            s_best = max(swaps, key=lambda x: x["score"])["sell"]
            r = by[(kind, n, s_best)]
            st = ITEMS[n]["stats"]
            res.append({"item": n, "sell": s_best, "score": r["score"], "duel16": r["duel"], "hp_left": r["hp_left"],
                        "stats": st, "swaps": swaps})
            print(f"  {kind} sell {s_best:9s} buy {n:12s} {r['score']:+.3f}  duel16 {r['duel']:+.3f}  {st}  "
                  f"[{', '.join(f'{x['sell']} {x['score']:+.3f}' for x in swaps)}]")
        best = max(res, key=lambda x: x["score"])
        # "sell" per kind = the best item's; each row also has its own (the guide reads its item's row)
        out["kinds"][kind] = {"sell": best["sell"], "need": k["need"], "best": best["item"], "rows": res}
    json.dump(out, open(os.path.join(ib.RESULTS, "basko_alt.json"), "w", encoding="utf-8"), indent=1)
    parallel.shutdown()


if __name__ == "__main__":
    main()
