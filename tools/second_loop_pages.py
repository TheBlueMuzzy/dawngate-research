"""Second loop (to 10:00) for each shaper on Muzzy's three built pages."""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import second_loop as sl  # noqa: E402
import three_loadouts as tl  # noqa: E402
import route_order as ro  # noqa: E402
from knobs import KNOBS  # noqa: E402

KNOBS["dt"] = 0.025
B = tl.bases()
_, builds = tl.suggested()
out = {}
for sh, base in B.items():
    for name, t, p in ro.PAGES:
        r = sl.run(dict(base, page=t, passive=p), builds[sh]["core"][0])
        out[f"{sh} | {name}"] = {k: v for k, v in r.items()}
        print(f"{sh:7s} {name:42s} lvl {r['level']} kills {r['kills']} vim {r['vim_total']:.0f} "
              f"camps2 {r['camps_loop2']} recalls {r['first_clear_recalls']}+{r['recalls_loop2']} "
              f"hp {r['hp']:.0f}/{r['max_hp']:.0f} items {r['items']}", flush=True)
json.dump(out, open(os.path.join(tl.RESULTS, "second_loop.json"), "w", encoding="utf-8"), indent=1, default=str)
