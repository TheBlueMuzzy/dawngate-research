"""Petrus without Glory (Muzzy, 2026-12-21, after two watched practice matches):
"i still don't like Glory here ... it feels like it doesnt' fit the build somehow"
and, asked why: 1.b "I'm not near enemies long enough for it to matter".
His match-1 build (felt strong): Strife > Glory > Justice > Decay > Rampancy > Faith
(Faith vs magic teams, Stability vs stun teams). Glory's slot (2nd) gets every
sensible tank / mobility / damage-now item instead; each build is scored with the
round-3 judges (gank + duel after the first back; score = mean of core = first 3
items and full = all 6), i.e. his early-to-mid window. Enemy damage stays the sim's
default mix. Plus the best slot for each replacement (not only Glory's).

    python tools/petrus_no_glory.py -> results/petrus_no_glory.json + .log
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import item_builds as ib  # noqa: E402
import parallel  # noqa: E402
import petrus_round3 as r3  # noqa: E402

LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(m)


BASE = ["Strife", "Glory", "Justice", "Decay", "Rampancy", "Faith"]
CANDS = ["Subjugation", "Rebirth", "Defiance", "Adamance", "Equilibrium", "Hope", "Stability", "Momentum",
         "Prosperity", "Ambition", "Judgement", "Vengeance", "Empathy", "Valor", "Retribution", "Oppression",
         "Devotion", "Zeal", "Influence", "Grace", "Potency", "Destruction", "Conquest", "Rage"]


def main():
    ctx = r3.Ctx()
    out = {"note": __doc__.strip(), "base": BASE}
    cands = []
    for c in CANDS:
        try:
            ib.itm.item(c)
            if c not in BASE:
                cands.append(c)
        except Exception:
            log(f"  (no item data for {c}, skipped)")
    rows = [(BASE, "Glory (his match-1 build)")]
    rows += [(["Strife", "Glory", "Justice", "Decay", "Rampancy", "Stability"], "Glory, Stability last")]
    for c in cands:
        o = [c if n == "Glory" else n for n in BASE]
        if not ib.isr.same_passive_clash(o):
            rows.append((o, c))
    res = ctx.score([o for o, _ in rows])
    for r, (_, name) in zip(res, rows):
        r["swap"] = name
    base = res[0]
    res_sorted = [res[0], res[1]] + sorted(res[2:], key=lambda r: -r["score"])
    log(f"{'build (Glory slot)':28s} score  core   full   duel16  vs Glory")
    for r in res_sorted:
        log(f"{r['swap']:28s} {r['score']:+.3f} {r['core']:+.3f} {r['full']:+.3f} {r['duel16']:+.3f}  {r['score'] - base['score']:+.3f}")
    out["swaps"] = res_sorted
    top = [r for r in res_sorted[2:6]]
    out["detail"] = {}
    for r in [base] + top:
        st = ctx.stats25(r["order"])
        dd = ctx.duel_detail(r["order"])
        log(f"  {r['swap']:26s} 25:00 {st}  duel16 {dd}")
        out["detail"][r["swap"]] = {"stats25": st, "duel": dd}
    # best buy slot for the top 4 replacements
    out["slots"] = {}
    for r in top:
        c = r["swap"]
        rest = [n for n in BASE if n != "Glory"]
        orders = [rest[:p] + [c] + rest[p:] for p in range(6)]
        sr = ctx.score(orders)
        line = "  ".join(f"#{p + 1} {x['score']:+.3f}" for p, x in enumerate(sr))
        log(f"  slot for {c:12s} {line}")
        out["slots"][c] = sr
    json.dump(out, open(os.path.join(ib.RESULTS, "petrus_no_glory.json"), "w", encoding="utf-8"), indent=1, default=str)
    open(os.path.join(ib.RESULTS, "petrus_no_glory.log"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
    parallel.shutdown()


if __name__ == "__main__":
    main()
