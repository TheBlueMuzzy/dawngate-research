"""Freia's first back under the guide's rule (Muzzy 2026-12-21: "don't make me
buy things that don't build into the core or final build"), for her full build
after the 2026-12-24 guide update (slots 5-6 Betrayal / Resonance, Muzzy's yes).

Her old first back Hunger + Clarity came from freia.json; Clarity only built
into Zeal, which left the build, so it no longer passes the guide's guard
(tools/guide_data.py). Same search as tools/first_back_in_build.py
(item_builds.first_back, same judges) with allowed = every item her core +
full items are built from. Setup = tools/freia_defence.py's (her guide page,
route, order, max order).

    python tools/freia_first_back.py   -> results/freia_first_back.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import first_back_in_build as fbb  # noqa: E402
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402


def main():
    R = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))["pick"]
    # = tools/freia_defence.py / tools/guide_data.py (freia_item_test.json rows[0])
    full = json.load(open(os.path.join(ib.RESULTS, "freia_item_test.json"), encoding="utf-8"))["rows"][0]["items"]
    setup = dict(ib.tl.bases()["basko"], shaper="freia", order=R["order"], route=R["route"],
                 page={"Power": 10.3}, passive=("duelist",), max_order="QWE")   # = guide_data MAX_ORDER
    sugg = json.load(open(os.path.join(ib.gamedata.ROOT, "data", "suggested_builds.json"), encoding="utf-8"))
    allowed = fbb.build_parts(full)
    fb = ib.first_back("freia", setup, sugg["shapers"]["freia"]["core"][0], allowed=allowed)
    old = next((r for r in fb["top5"] if sorted(r["buys"]) == sorted(R["first_back"])), None)
    out = {"note": __doc__.strip(), "full": full, "allowed": sorted(allowed), "old": R["first_back"],
           "vim_at_first_back": fb["vim_at_first_back"], "best": fb["best"], "top5_any": fb["top5"],
           "old_row_if_top5": old}
    print(f"freia old {R['first_back']} -> {fb['best']['buys']} (holds {fb['best']['inventory']}) "
          f"score {fb['best']['score']:+.3f}; best of any {fb['top5'][0]['buys']} {fb['top5'][0]['score']:+.3f}")
    json.dump(out, open(os.path.join(ib.RESULTS, "freia_first_back.json"), "w", encoding="utf-8"), indent=1, default=str)
    parallel.shutdown()


if __name__ == "__main__":
    main()
