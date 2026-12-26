# The sim's Viridian against his real hits, from a recorded match (dgsim.log + matchrec_*.txt).
# python tools/viridian_log_check.py results/live_feed/raw/match_2_20261225-1913
# Recordings are git-ignored (they can hold account numbers): this prints numbers only.
import os, sys, re, glob, bisect
from collections import defaultdict, Counter
from statistics import median
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import viridian as vr

ABILITY = {"BC8D3955": "basic", "BAE5E504": "Q", "67BB448E": "E", "55735175": "R", "7421BAC3": "Vanquish", "236F7837": "Stormcall"}
HIT = re.compile(r"^\s*(\d+) .*?damage: (\w+) (\S+) <- (\w+) DeepOne\S* ability (\w+) inst \w+ desc \w+(.*?): base ([\d.]+) \+ coef ([\d.]+)"
                 r" -> initial ([\d.]+)( CRIT)?, outgoing ([\d.]+), incoming ([\d.]+), x ([\d.]+) -> ([\d.]+), final ([\d.]+).*?dealt ([\d.]+); hp ([\d.]+) -> ([\d.]+)")
STATS = re.compile(r"^\s*(\d+) .*player 0: creature \w+ attributes after the (?:purchase|use).*Power [\d.]+ -> ([\d.]+).*Haste [\d.]+ -> ([\d.]+)")
HUNTER = 1.1


def read(folder):
    """His hits, his snapshots, and the log clock lined up with the match clock (a pause moves them apart)."""
    hits, log_items = [], []
    for line in open(os.path.join(folder, "dgsim.log"), encoding="utf8", errors="replace"):
        if "damage: " in line and "<- " in line and " DeepOne" in line:
            m = HIT.match(line)
            if m:
                g = m.groups()
                hits.append(dict(log=int(g[0]) / 1000, id=g[1], who=g[2], what=ABILITY.get(g[4], g[4]), over="overload" in g[5],
                                 base=float(g[6]), coef=float(g[7]), init=float(g[8]), crit=bool(g[9]), out=float(g[10]),
                                 armor_x=float(g[12]), after=float(g[13]), final=float(g[14]), dealt=float(g[15]), left=float(g[17])))
        elif "attributes after the" in line:
            m = STATS.match(line)
            if m:
                log_items.append((int(m[1]) / 1000, float(m[2]), float(m[3])))
    snaps, rec_items = [], []
    for line in open(glob.glob(os.path.join(folder, "matchrec_*.txt"))[0], encoding="utf8"):
        f = line.rstrip().split("\t")
        if f[0] == "S" and f[2] == "0":
            snaps.append((int(f[1]) / 1000, int(f[11]), float(f[7]), float(f[9])))     # time, level, Health, Rage
        elif f[0] == "E" and f[2] == "item" and f[3] == "0":
            rec_items.append(int(f[1]) / 1000)
    if len(log_items) != len(rec_items):
        sys.exit(f"the two files disagree on his purchases: {len(log_items)} in the log, {len(rec_items)} in the recorder")
    clock = [(a[0], a[0] - b) for a, b in zip(log_items, rec_items)]
    for h in hits:
        i = max(0, bisect.bisect_right([c[0] for c in clock], h["log"]) - 1)
        h["t"] = h["log"] - clock[i][1]
        h["sure"] = i + 1 >= len(clock) or abs(clock[i + 1][1] - clock[i][1]) < 0.5     # no pause between these two purchases
        s = snaps[max(0, bisect.bisect_right(snaps, (h["t"], 99)) - 1)]
        h["level"], h["hp"], h["rage"] = s[1], s[2], s[3]
        h["haste"] = log_items[i][2]
        h["hunter"] = HUNTER if "Creep" in h["who"] else 1.0
    return hits, snaps, [round(c[1], 1) for c in clock]


def main(folder):
    hits, snaps, clock = read(folder)
    own = [h for h in hits if not h["over"]]
    print(f"{len(hits)} hits of his; log ahead of the match by {sorted(set(round(c) for c in clock))} s (a jump = a pause)")

    print("\n== base damage: seen in the log | in the sim")
    for what, sim in (("Q", vr.Q_DMG), ("E", None), ("R", vr.R_DMG)):
        print(f"  {what} base {sorted({h['base'] for h in own if h['what'] == what})[:12]} coef {sorted({h['coef'] for h in own if h['what'] == what})} | sim {sim or [vr.E_DMG, vr.E_RAGE_BONUS]}")
    print(f"  basic with W: base {sorted({h['base'] - 59 for h in own if h['what'] == 'basic' and h['coef'] == 0.9})} coef 0.9 = 0.3 + 0.6 | sim {vr.W_BONUS} + {vr.W_RATIO}")
    ranks = {(b, r): b + e * r / 100 for b, e in zip(vr.E_DMG, vr.E_RAGE_BONUS) for r in range(0, 101)}
    bad = [h["base"] for h in own if h["what"] == "E" and min(abs(v - h["base"]) for v in ranks.values()) > 0.1]
    print(f"  E = base + Rage share in a straight line: {sum(h['what'] == 'E' for h in own) - len(bad)} fit, {len(bad)} don't {bad[:5]}")

    print("\n== basic damage by level (what is left after base 59 and Power)")
    power = [(h["log"], (h["init"] - h["base"]) / h["coef"]) for h in own if h["what"] in "QER" and h["coef"]]
    by = defaultdict(list)
    for h in own:
        if h["what"] == "basic" and h["coef"] in (0.3, 0.9) and h["sure"]:
            near = [p for t, p in power if abs(t - h["log"]) < 1.0]
            if near and max(near) - min(near) < 0.01:
                by[h["level"]].append(round(h["init"] - h["base"] - h["coef"] * near[0], 1))
    print("  " + " · ".join(f"L{L} {Counter(v).most_common(1)[0][0]} (sim {2.6 * (L - 1):.1f})" for L, v in sorted(by.items())))

    print("\n== seconds between two plain basics on one target (typical) | sim")
    gap = defaultdict(list)
    for a, b in zip(own, own[1:]):
        if a["what"] == b["what"] == "basic" and a["coef"] == b["coef"] == 0.3 and a["id"] == b["id"] and a["sure"] and b["log"] - a["log"] < 2:
            gap[(a["level"], a["haste"])].append(b["log"] - a["log"])
    ratio = []
    for (L, H), v in sorted(gap.items()):
        if len(v) >= 4:
            sim = 1.5 / (1 + 0.026 * (L - 1) + 0.003 * H)
            ratio.append(median(v) / sim)
            print(f"  L{L} Haste {H:.0f}: {median(v):.2f} | {sim:.2f}  ({len(v)})")
    print(f"  real / sim: middle {median(ratio):.3f}, from {min(ratio):.2f} to {max(ratio):.2f}")

    print("\n== crits: what a crit multiplies")
    basics = [h for h in own if h["what"] == "basic" and h["coef"] in (0.3, 0.9)]
    for name, coef in (("plain basic", 0.3), ("basic with W's bonus", 0.9)):
        m = [round((h["out"] / h["hunter"] - 20 / h["hunter"]) / h["init"], 2) for h in basics if h["crit"] and h["coef"] == coef]
        print(f"  {name}: {len(m)} crits, most common multiplier {Counter(m).most_common(4)}")
    print("  overload / its hit: " + str(sorted(Counter(round(o['init'] / p['init'], 3) for p, o in zip(hits, hits[1:]) if o["over"] and not p["over"] and p["what"] == o["what"] and o["log"] - p["log"] < 0.1).items())))

    print("\n== where his damage went")
    for name, pick in (("shapers", lambda h: "Creep" not in h["who"] and "Minion" not in h["who"] and "." in h["who"] and "nub" not in h["who"] and "Titan" not in h["who"] and "Objective" not in h["who"]),
                       ("creatures", lambda h: "Creep" in h["who"])):
        c = Counter()
        for h in hits:
            if pick(h):
                c[h["what"] + (" overload" if h["over"] else " with W" if h["what"] == "basic" and h["coef"] == 0.9 else "")] += h["dealt"]
        tot = sum(c.values())
        print(f"  {name} {tot:.0f}: " + ", ".join(f"{k} {v / tot:.0%}" for k, v in c.most_common()))


if __name__ == "__main__":
    main(sys.argv[1])
