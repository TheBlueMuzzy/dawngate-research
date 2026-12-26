"""The item values per playstyle (tools/style_worth.py -> results/style_worth.json, read by the Live Coach)."""
import json
import os
import subprocess
import sys

import gamedata
import items as itm

ROOT = gamedata.ROOT
T = json.load(open(os.path.join(ROOT, "results", "style_worth.json"), encoding="utf-8"))["styles"]
STYLES = {f"{sh}:{s['id']}": s for sh, L in json.load(open(os.path.join(ROOT, "tools", "live_coach", "playstyles.json"), encoding="utf-8")).items()
          if isinstance(L, list) for s in L if s.get("full")}


def inside(code):
    """style_worth turns the real clock on when it is loaded, so it gets its own Python (the other tests run on the old clock)."""
    run = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'tools')\nimport style_worth as sw, json\n" + code], cwd=ROOT, capture_output=True, text=True, env=os.environ)
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout)


def test_every_style_is_rated_on_the_build_the_coach_shows():
    assert set(T) == set(STYLES)
    for which, d in T.items():
        assert d["build"] == STYLES[which]["full"], f"{which}: run tools/style_worth.py {which}, then table"
        assert d["anchors"] == [540, 900, 1500] and len(d["items"]) == 59
        for r in d["items"].values():
            assert all(0 <= x <= 2.6 for x in r["by_anchor"] + r["to_end"])
        for j in range(3):                                                    # his six set the level
            assert abs(sum(d["items"][n]["by_anchor"][j] for n in d["build"]) / 6 - 1) < 0.01, which


def test_a_style_values_its_own_items():
    mean = lambda which, n: sum(T[which]["items"][n]["by_anchor"]) / 3
    for which, d in T.items():
        others = [n for n in d["items"] if n not in d["build"]]
        assert sum(mean(which, n) for n in d["build"]) / 6 > sum(mean(which, n) for n in others) / len(others) + 0.1, which
    for tank in (w for w in T if w.endswith("speedy-cc-tank")):              # the reason for this table: a tank's coach liked Destruction as much as Defiance
        assert mean(tank, "Defiance") > mean(tank, "Destruction") + 0.5, tank


def test_what_he_holds_and_when_he_bought_it():
    got = inside("""
B = ["Decay", "Judgement", "Ambition", "Adamance", "Subjugation", "Defiance"]
c = {"vim": [(0, 0), (300, 1500), (900, 6000), (1500, 10500)], "kills": [(0, 0), (1500, 150)], "level": [(0, 1), (1500, 16)], "fb_t": 300}
a = {"t": 900, "level": 11, "kills": 90, "other_vim": 3000}
new, first = sw.setup_at({"page": {}}, c, a, [], 0, "Strife", 540), sw.setup_at({"page": {}}, c, a, ["Decay"], 300, "Judgement", 900)
print(json.dumps([sw.held(B, "Judgement", 3000), sw.held(B, "Decay", 3000), sw.held(B, "Faith", 7543), sw.held(B, "Preservation", 20000), sw.held(B, "Faith", 100),
                  new, first, len(sw.situations({"cc": 1, "live": 1})), sw.situations({"kill": 1}), sw.K["sim2_match_minutes"] is not None]))""")
    assert got[:5] == [["Decay"], ["Judgement"], ["Decay", "Judgement"], ["Decay", "Judgement", "Ambition", "Adamance", "Subjugation", "Defiance"], []]
    new, first = got[5], got[6]
    assert new["bought_at"] == {"Strife": 540.0} and new["soul_master_kills0"] == 54                 # Strife counts from the buy
    assert first["items"] == ["Decay", "Judgement"] and first["soul_kills0"] == 30                   # Decay grows since its part at the first shop (300 s)
    assert 300 < first["bought_at"]["Decay"] < 900 == first["bought_at"]["Judgement"]
    assert got[7] == 27 and got[9]
    assert [len(set(col)) for col in zip(*got[8])] == [3, 3, 3]                                      # 3 situations, every value of each once
