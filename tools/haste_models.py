"""Sim 2.0 (b): the two live Haste-heavy builds under both Haste models.

Basko's live cooldown build (results/basko_his_build.json "pick") and
Freia's live full build (results/freia_last_slot.json "pick"), each scored
with the same judge and against the same field as when it was picked (no new
search), under knobs haste_model "flat_pct" (the default since 2026-12-22)
and "ratio" (the old model). Also: each build's Haste at level 16 and how
much of it is past the cooldown cap (it still gives attack and move speed).

    python tools/haste_models.py   -> results/haste_models.json + .md
g review (2026-12-23): the engine's formula (ratio, no cap, attack speed in
one sum) is now the default; this step-(b) study is made on the old set:
run it with env DG_HASTE=old to reproduce results/haste_models.*.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basko_cooldown as bc  # noqa: E402
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
import search2 as s2  # noqa: E402
import sim  # noqa: E402
from knobs import KNOBS  # noqa: E402
from freia_item_test import ITEMS, TRADITIONAL  # noqa: E402

# label -> knobs; "old" = the maths before 2026-12-22 (ratio, no cap), for comparison
MODELS = {"flat_pct": {"haste_model": "flat_pct"}, "ratio": {"haste_model": "ratio"},
          "old (ratio, no cap)": {"haste_model": "ratio", "haste_cut_cap": None}}


def basko_case():
    """The field basko_his_build.py scored: his 5 + every 6th from the
    basko_cooldown pool; the live build = his 5 + Momentum."""
    pick = json.load(open(os.path.join(ib.RESULTS, "basko_his_build.json"), encoding="utf-8"))["pick"]
    BC = json.load(open(os.path.join(ib.RESULTS, "basko_cooldown.json"), encoding="utf-8"))["pick"]
    setup = dict(ib.setups()["basko"], max_order=BC["max_order"])
    _, builds = ib.tl.suggested()
    live = pick["full"]
    his = live[:5]
    field = [his + [c] for c in bc.POOL if c not in his]

    def judge():
        return ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], builds["basko"]["full"]))
    return "basko", setup, live, field, judge


def freia_case():
    """The field freia_last_slot.py scored (its base + every last slot with
    Haste, Power or Health) plus the live pick."""
    d = json.load(open(os.path.join(ib.RESULTS, "freia_last_slot.json"), encoding="utf-8"))
    R = json.load(open(os.path.join(ib.RESULTS, "freia.json"), encoding="utf-8"))["pick"]
    setup = dict(ib.tl.bases()["basko"], shaper="freia", order=R["order"], route=R["route"],
                 page={"Power": 10.3}, passive=("duelist",), max_order="QWE")
    live = d["pick"]
    field = [d["base"] + [r["last"]] for r in d["rows"]]
    if live not in field:
        field.append(live)

    def judge():
        return ib.PhaseJudge(setup, "full", ib.make_checks(setup, KNOBS["duel_checks"][2], TRADITIONAL))
    return "freia", setup, live, field, judge


def haste_at(setup, items, level=16, t=1500):
    e = sim.make_engine(dict(setup, items=items, consumables=[]), level=level, t=t)
    st = e.stats()
    return st.haste, st.cdr, getattr(st, "cdr_coef", 0.0)


def main():
    out = {"note": __doc__.strip(), "cases": {}}
    old = {k: KNOBS[k] for k in ("haste_model", "haste_cut_cap")}
    for case in (basko_case, freia_case):
        name, setup, live, field, judge = case()
        if live not in field:
            field.append(live)
        row = {"live": live, "field_size": len(field), "item_haste": sum(ITEMS[n]["stats"].get("Haste", 0) for n in live)}
        for m, ov in MODELS.items():
            KNOBS.update(old)
            KNOBS.update(ov)
            res = judge().score(field)
            scores = sorted(((r["score"], b) for b, r in zip(field, res)), key=lambda x: -x[0])
            rank = [b for _, b in scores].index(live) + 1
            h, cdr, coef = haste_at(setup, live)
            h_cap, past = s2.haste_past_cap(h, cdr, coef)
            h_cap = h_cap if h_cap is not None else float("nan")
            row[m] = {"score": round(next(s for s, b in scores if b == live), 4), "rank": rank,
                      "best": scores[0][1], "best_score": round(scores[0][0], 4),
                      "haste_lv16": round(h, 1), "haste_cap": round(h_cap, 1), "haste_past_cap": round(past, 1)}
            print(f"{name} {m}: live {row[m]['score']:+.3f} rank {rank}/{len(field)}; best {scores[0][1][-1]} "
                  f"{scores[0][0]:+.3f}; Haste {h:.0f}, cap {h_cap:.0f}, past {past:.0f}", flush=True)
        row["rank_shift"] = row["ratio"]["rank"] - row["flat_pct"]["rank"]
        out["cases"][name] = row
    KNOBS.update(old)
    json.dump(out, open(os.path.join(ib.RESULTS, "haste_models.json"), "w", encoding="utf-8", newline=""), indent=1)
    L = ["# The live Haste builds under both Haste models", "",
         "Made by `tools/haste_models.py`. Same judge and field as when each build was picked; no new search.",
         f"Cooldown cap: {(KNOBS['haste_cut_cap'] or 0):.0%} off (engine hasteMultiplierCap). Haste past it still gives "
         "attack speed and move speed.", "",
         "| Build | Model | Score | Rank in its field | Field's best | Haste (lv16) | Cap at | Past the cap |",
         "|---|---|---|---|---|---|---|---|"]
    for name, row in out["cases"].items():
        for m in MODELS:
            x = row[m]
            L.append(f"| {name.capitalize()}: {' > '.join(row['live'])} | {m} | {x['score']:+.3f} | {x['rank']}/{row['field_size']} | "
                     f"{x['best'][-1]} {x['best_score']:+.3f} | {x['haste_lv16']:.0f} | {'no cap' if x['haste_cap'] != x['haste_cap'] else round(x['haste_cap'])} | {x['haste_past_cap']:.0f} |")
    L.append("")
    for name, row in out["cases"].items():
        L.append(f"- {name.capitalize()}: rank {row['flat_pct']['rank']} under flat_pct, {row['ratio']['rank']} under ratio "
                 f"(shift {row['rank_shift']:+d}); {row['old (ratio, no cap)']['rank']} under the old maths.")
    open(os.path.join(ib.RESULTS, "haste_models.md"), "w", encoding="utf-8", newline="").write(chr(10).join(L) + chr(10))
    parallel.shutdown()


if __name__ == "__main__":
    main()
