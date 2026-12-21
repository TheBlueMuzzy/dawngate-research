"""Petrus Scaling tab = the Glory tank (Muzzy 2026-12-21: "glory fits a tanky
build best. put it in whichever is the tanky build"): its first back (parts of
its own core only) and its Alt final (Faith = MR item, Stability = vs high CC:
which item each replaces best on the tab judge, gank + duel).

    python tools/petrus_scaling_alt.py -> results/petrus_scaling_alt.json + .log
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
import petrus_round3 as r3  # noqa: E402

ORDER = ["Strife", "Glory", "Justice", "Prosperity", "Rebirth", "Subjugation"]
KEEP = ["Glory", "Strife", "Prosperity"]


def main():
    ctx = r3.Ctx()
    lines = []
    base = ctx.score([ORDER])[0]
    lines.append(f"Glory tank {ORDER} {base['score']:+.3f} duel16 {base['duel16']:+.3f}")
    out = {"note": __doc__.strip(), "order": ORDER, "base": base, "alt": {}}
    for a in ("Faith", "Stability"):
        rows = r3.best_swap(ctx, ORDER, a, KEEP)
        sold = [n for n in ORDER if n not in rows[0]["order"]][0]
        out["alt"][a] = {"sell": sold, **rows[0]}
        lines.append(f"alt {a}: sell {sold} {rows[0]['score']:+.3f} duel16 {rows[0]['duel16']:+.3f}")
    allowed = set()
    for n in ORDER[:3]:
        allowed |= set(ib.itm.components(n))
    fb = ib.first_back("petrus", ctx.setup, ctx.sugg["core"][0], allowed=allowed)
    out["first_back"] = fb["best"]
    lines.append(f"first back {fb['best']['inventory']} ({fb['best']['score']:+.3f}) from {sorted(allowed)}")
    print(*lines, sep="\n")
    json.dump(out, open(os.path.join(ib.RESULTS, "petrus_scaling_alt.json"), "w", encoding="utf-8"), indent=1, default=str)
    open(os.path.join(ib.RESULTS, "petrus_scaling_alt.log"), "w", encoding="utf-8", newline="").write("\n".join(lines) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
