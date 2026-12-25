"""Muzzy, 2026-12-25: every time we add a shaper, its starting item is tested first."""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def test_every_shaper_has_a_tested_start():
    with open(os.path.join(ROOT, "data", "suggested_builds.json"), encoding="utf-8") as f:
        shapers = json.load(f)["shapers"]
    with open(os.path.join(ROOT, "results", "starting_items.txt"), encoding="utf-8") as f:
        blocks = [b.strip() for b in f.read().split("\n\n")]
    for sh, build in shapers.items():
        pick = build.get("picked_start")
        assert pick, f"{sh}: no picked_start. Run tools/starting_items.py, let Muzzy pick, add it"
        line = f"{pick['item']}+{pick['potions']} "
        assert any(b.startswith(f"{sh} guide 1 {{}}") and "\n" + line in b for b in blocks), (
            f"{sh}: {line.strip()} is not in results/starting_items.txt. Run tools/starting_items.py")
