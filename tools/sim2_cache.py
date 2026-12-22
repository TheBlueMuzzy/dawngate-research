"""Disk cache + time budget for sim2 runs (burst check 2026-12-22).

Every full-sim job of a sim2 run goes through search2.pmap. This wraps it:
  * each job's result is kept on disk (results/_cache/, not committed),
    keyed by the job's arguments + every knob + the code and data files
    (code_hash), so a re-run skips what is done and a change re-judges;
  * with a time budget (env SIM2_BUDGET_S, seconds), the run stops cleanly
    once the budget is spent (results so far saved) and says "re-run to
    continue": a long goal (Burst's wide stage 2) is split into foreground
    runs of under 10 minutes each.
Nothing random: the same inputs give the same results, cached or not.
"""
import hashlib
import json
import os
import time

import gamedata
from knobs import KNOBS
import parallel

CACHE_DIR = os.path.join(gamedata.ROOT, "results", "_cache")
CHUNK = 1500


def code_hash():
    """Every tools/*.py and data/*.json: any code or data change is a new
    key, so the cache never serves a result the current sim wouldn't give."""
    h = hashlib.sha1()
    for sub, ext in (("tools", ".py"), ("data", ".json")):
        d = os.path.join(gamedata.ROOT, sub)
        for n in sorted(os.listdir(d)):
            if n.endswith(ext):
                with open(os.path.join(d, n), "rb") as f:
                    h.update(n.encode("utf-8") + b"\0" + f.read())
    return h.hexdigest()


class BudgetSpent(Exception):
    """The run's time budget is spent; everything judged so far is cached."""


class Cache:
    def __init__(self, name, budget_s=None, path=None):
        self.path = path or os.path.join(CACHE_DIR, f"{name}.jsonl")
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self.data = {}
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                for line in f:
                    line = line.rstrip("\n")
                    if not line:
                        continue
                    k, _, v = line.partition("\t")
                    try:
                        self.data[k] = json.loads(v)
                    except ValueError:
                        pass        # a half-written last line (run stopped mid-write)
        self.t0 = time.time()
        self.budget_s = budget_s
        self.hits = self.misses = 0
        self.code = code_hash()

    @staticmethod
    def key(func, args, knobs, code=""):
        blob = json.dumps([func.__name__, args, knobs, code], sort_keys=True, default=str)
        return hashlib.sha1(blob.encode("utf-8")).hexdigest()

    def pmap(self, func, arg_list, chunksize=1):
        knobs = dict(KNOBS)
        keys = [self.key(func, a, knobs, self.code) for a in arg_list]
        todo = [q for q, k in enumerate(keys) if k not in self.data]
        self.hits += len(keys) - len(todo)
        self.misses += len(todo)
        for s in range(0, len(todo), CHUNK):
            if self.budget_s is not None and time.time() - self.t0 > self.budget_s:
                raise BudgetSpent(f"{len(todo) - s} jobs left")
            part = todo[s:s + CHUNK]
            res = parallel.pmap(func, [arg_list[q] for q in part], chunksize=chunksize)
            with open(self.path, "a", encoding="utf-8", newline="") as f:
                for q, r in zip(part, res):
                    blob = json.dumps(r, default=float)
                    self.data[keys[q]] = json.loads(blob)     # same types cached or fresh
                    f.write(keys[q] + "\t" + blob + "\n")
        return [self.data[k] for k in keys]
