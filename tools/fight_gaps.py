# What Muzzy really does between two fights with enemy shapers, from his recorded matches.
# python tools/fight_gaps.py [match folders]      (no folder = every recording in results/live_feed/raw)
# For each gap: Health when the fight ended, camps cleared, recall or death, seconds, Health when the next fight began.
# Recordings are git-ignored (they can hold account numbers): this prints numbers only.
import os, sys, re, glob, bisect
from statistics import median
HIT = re.compile(r"^\s*(\d+) .*?damage: (\w+) (\S+) <- (\w+) (\S+) ability .* dealt ([\d.]+); hp ([\d.]+) -> ([\d.]+)")
CAMP = re.compile(r"^\s*(\d+) .*leash: fight: \w+ (Creep_Jungle_\S+) \(camp (\d+)\) fought (\w+) ([\d.]+) s .*ended: it died")
QUIET_S = 10          # this long without a hit = the fight is over
REAL = 0.25           # a fight counts once this share of his max Health was dealt and taken


def read(folder):
    seats, snaps, buys = {}, [], []
    for line in open(glob.glob(os.path.join(folder, "matchrec_*.txt"))[0], encoding="utf8"):
        f = line.rstrip("\n").split("\t")
        if f[0] == "P": seats[int(f[1])] = (int(f[2]), f[6])
        elif f[0] == "S" and f[2] == "0": snaps.append((int(f[1]) / 1000, f[3], float(f[7]), float(f[8])))
        elif f[0] == "E" and f[2] == "item" and f[3] == "0": buys.append(int(f[1]) / 1000)
    me, foes = seats[0][1], {n for t, n in seats.values() if t != seats[0][0]}
    hits, camps, logbuys = [], [], []
    for line in open(os.path.join(folder, "dgsim.log"), encoding="utf8", errors="replace"):
        if "damage: " in line and me in line:
            m = HIT.match(line)
            if m and ((m[3] == me and m[5] in foes) or (m[5] == me and m[3] in foes)):
                hits.append((int(m[1]) / 1000, m[3] == me, m[2] if m[3] == me else m[4], float(m[6])))
        elif "leash: fight" in line:
            m = CAMP.match(line)
            if m: camps.append((int(m[1]) / 1000, m[3], m[4]))
        elif "player 0: creature" in line and "attributes after the" in line:
            logbuys.append(int(line.split()[0]) / 1000)
    if len(logbuys) != len(buys): sys.exit(f"{folder}: {len(logbuys)} purchases in the log, {len(buys)} in the recorder")
    off = [a - b for a, b in zip(logbuys, buys)]                  # a pause moves the two clocks apart
    at = lambda t: t - off[max(0, bisect.bisect_right(logbuys, t) - 1)]
    ids = {i for _, mine, i, _ in hits if mine}                   # his id in the log (another player may use the same shaper)
    his = max(ids, key=lambda i: sum(h[2] == i for h in hits))
    return snaps, [(at(t), mine, d) for t, mine, i, d in hits if not mine or i == his], sorted((at(t), c) for t, c, i in camps if i == his)


def gaps(folder):
    snaps, hits, camps = read(folder)
    times = [s[0] for s in snaps]
    snap = lambda t: snaps[max(0, bisect.bisect_right(times, t) - 1)]
    fights = []
    for t, mine, d in hits:
        if fights and t - fights[-1][1] <= QUIET_S: fights[-1][1] = t; fights[-1][2] += d
        else: fights.append([t, t, d])
    fights = [f for f in fights if f[2] >= REAL * snap(f[0])[3]]
    out = []
    for a, b in zip(fights, fights[1:]):
        states = {s[1] for s in snaps[bisect.bisect_left(times, a[1] - 1):bisect.bisect_left(times, b[0])]}
        died = "D" in states
        # one camp = its creatures' deaths within 40 s of each other
        got, last = [], {}
        for t, c in camps:
            if a[1] < t < b[0]:
                if t - last.get(c, -99) > 40: got.append(t)
                last[c] = t
        e, s = snap(a[1] + 0.3), snap(b[0] - 0.3)
        # the lowest Health of the gap after a death is 0: his fight end counts as 0
        out.append({"at": a[1], "end": 0.0 if died else e[2] / e[3], "camps": len(got), "how": "died" if died else "recall" if "R" in states else "stayed",
                    "s": b[0] - a[1], "next": s[2] / s[3]})
    return out


if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "live_feed", "raw")
    every = []
    for d in sys.argv[1:] or sorted(glob.glob(os.path.join(root, "*"))):
        g = gaps(d); every += g
        print(f"\n{os.path.basename(d)}: {len(g)} gaps | " + "  ".join(f"{x['at'] / 60:.0f}m {x['end']:.0%}>{x['camps']}c{'R' if x['how'] == 'recall' else 'D' if x['how'] == 'died' else ''}>{x['next']:.0%}({x['s']:.0f}s)" for x in g))
    for late, label in ((None, "whole match"), (False, "8-18 min"), (True, "after 18 min")):
        w = [x for x in every if late is None or (x["at"] >= 1080 if late else 480 <= x["at"] < 1080)]
        print(f"\n== {label}: {len(w)} gaps")
        for how in ("stayed", "recall", "died"):
            g = [x for x in w if x["how"] == how]
            if g:
                n = [x["camps"] for x in g]
                print(f"  {how:7s} {len(g) / len(w):4.0%} | camps typical {median(n):.0f}, average {sum(n) / len(n):.1f}, spread {[n.count(k) for k in range(max(n) + 1)]}"
                      f" | Health after the fight {median(x['end'] for x in g):.0%} -> at the next {median(x['next'] for x in g):.0%} | {median(x['s'] for x in g):.0f} s")
