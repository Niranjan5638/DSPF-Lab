"""
sieveevict.simulate — trace replay driver and metric collection.

A single replay loop is used for every algorithm so that comparisons are
exactly fair: identical request sequence, identical cache capacity,
identical object sizes, identical seeds.
"""

from __future__ import annotations

import time
from collections import Counter

import numpy as np


def hot_set(trace, capacity: int) -> set:
    """The ``capacity`` most frequently requested objects in the whole trace.

    This is the "popular object set" H of the paper's popular-object-ratio
    metric (§5.3).  It is computed from the complete trace, i.e. with
    knowledge of the workload's static popularity, exactly as the paper does.
    """
    c = Counter(trace.tolist())
    return {o for o, _ in c.most_common(capacity)}


def replay(cache, trace, sizes=None, sample_every: int = 0,
           hot=None, collect_interval: int = 0):
    """Replay ``trace`` through ``cache`` and return a metrics dict.

    Parameters
    ----------
    cache : sievesim.core.Cache
    trace : sequence of object ids
    sizes : optional per-request byte sizes (same length as trace)
    sample_every : if > 0, record the popular-object ratio every N requests
    hot : the popular-object set used for that ratio
    collect_interval : if > 0, record the interval miss ratio every N requests
    """
    cap = cache.capacity
    pop_samples = []
    interval_miss = []
    t0 = time.perf_counter()
    if sizes is None:
        for i, obj in enumerate(trace):
            cache.access(int(obj), 1)
            if sample_every and (i + 1) % sample_every == 0 and hot:
                pop_samples.append(len(hot.intersection(cache.keys())) / cap)
            if collect_interval and (i + 1) % collect_interval == 0:
                interval_miss.append(cache.misses)
    else:
        for i, obj in enumerate(trace):
            o = int(obj)
            cache.access(o, int(sizes[o]))
            if sample_every and (i + 1) % sample_every == 0 and hot:
                pop_samples.append(len(hot.intersection(cache.keys())) / cap)
            if collect_interval and (i + 1) % collect_interval == 0:
                interval_miss.append(cache.misses)
    elapsed = time.perf_counter() - t0

    if collect_interval and interval_miss:
        arr = np.asarray(interval_miss, dtype=np.int64)
        per_interval = np.diff(np.concatenate([[0], arr]))
        interval_ratio = per_interval / collect_interval
    else:
        interval_ratio = None

    return {
        "algo": cache.name,
        "capacity": cap,
        "requests": cache.requests,
        "hits": cache.hits,
        "misses": cache.misses,
        "miss_ratio": cache.miss_ratio,
        "hit_ratio": cache.hit_ratio,
        "byte_miss_ratio": cache.byte_miss_ratio,
        "evictions": cache.evictions,
        "time_s": elapsed,
        "ns_per_request": elapsed / max(1, cache.requests) * 1e9,
        "popular_ratio_samples": pop_samples,
        "interval_miss_ratio": interval_ratio,
    }


def miss_ratio_reduction(mr_algo: float, mr_fifo: float) -> float:
    """The paper's efficiency metric (§4.1).

    (mr_fifo - mr_algo) / mr_fifo when the algorithm is better than FIFO,
    (mr_fifo - mr_algo) / mr_algo otherwise, so the value stays in [-1, 1].
    """
    if mr_fifo == 0:
        return 0.0
    if mr_algo <= mr_fifo:
        return (mr_fifo - mr_algo) / mr_fifo
    return (mr_fifo - mr_algo) / mr_algo
