"""
Runs many sims at once on all CPU cores.

pmap(func, list_of_argument_tuples) -> list of results, in order.
`func` must be a plain top-level function. Each job carries a copy of the
knobs, so a knob changed for a "what if" run reaches every worker too.
"""
import os
from concurrent.futures import ProcessPoolExecutor

from knobs import KNOBS

_POOL = None


def _run(job):
    knobs, func, args = job
    KNOBS.clear()
    KNOBS.update(knobs)
    return func(*args)


def pool():
    global _POOL
    if _POOL is None:
        _POOL = ProcessPoolExecutor(max_workers=max(1, min(30, (os.cpu_count() or 2) - 2)))
    return _POOL


def pmap(func, arg_list, chunksize=1):
    snap = dict(KNOBS)
    jobs = [(snap, func, args) for args in arg_list]
    if len(jobs) <= 2:
        return [_run(j) for j in jobs]
    return list(pool().map(_run, jobs, chunksize=chunksize))


def shutdown():
    global _POOL
    if _POOL is not None:
        _POOL.shutdown()
        _POOL = None
