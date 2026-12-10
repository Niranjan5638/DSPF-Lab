"""
test_algorithms.py — validation of the SIEVE reconstruction and baselines.

Run with:  python -m pytest tests/ -q       (or: python tests/test_algorithms.py)

The centrepiece is ``test_sieve_matches_pseudocode_reference``: an independent,
deliberately naive implementation written straight from Algorithm 1 of the
paper is compared request-by-request with the optimised implementation in
``sievesim.core.SIEVE`` over thousands of random traces.
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sievesim.core import FIFO, LRU, CLOCK, SIEVE, LFU, ARC, S3FIFO
from sievesim.variants import SIEVE_G, SIEVE_F, SIEVE_Seg, SIEVE_AR


# ---------------------------------------------------------------------------
# Naive reference implementations, written for clarity, not speed
# ---------------------------------------------------------------------------
class NaiveSIEVE:
    """Direct transcription of Algorithm 1 (queue = python list, head first)."""

    def __init__(self, capacity):
        self.capacity = capacity
        self.queue = []            # index 0 = head (newest), last = tail
        self.visited = {}          # obj -> 0/1
        self.hand = None           # object id of the hand, or None
        self.hits = 0
        self.misses = 0
        self.evictions = 0
        self.log = []              # (evicted_obj or None, new_queue)

    def access(self, x):
        q = self.queue
        if x in self.visited:                       # line 1-2: cache hit
            self.visited[x] = 1
            self.hits += 1
            self.log.append((None, list(q)))
            return True
        self.misses += 1
        evicted = None
        if len(q) == self.capacity:                 # line 4: cache full
            # line 5-7
            if self.hand is None or self.hand not in self.visited:
                pos = len(q) - 1                    # tail
            else:
                pos = q.index(self.hand)
            while self.visited[q[pos]] == 1:        # line 8-10
                self.visited[q[pos]] = 0
                pos -= 1
                if pos < 0:                         # line 11-12: wrap to tail
                    pos = len(q) - 1
            victim = q[pos]
            # line 13: hand <- o.prev (the object towards the head)
            self.hand = q[pos - 1] if pos > 0 else None
            del q[pos]                              # line 14
            del self.visited[victim]
            self.evictions += 1
            evicted = victim
        q.insert(0, x)                              # line 15
        self.visited[x] = 0                         # line 16
        self.log.append((evicted, list(q)))
        return False


class NaiveLRU:
    def __init__(self, capacity):
        self.capacity = capacity
        self.order = []            # MRU first
        self.hits = self.misses = self.evictions = 0

    def access(self, x):
        if x in self.order:
            self.order.remove(x)
            self.order.insert(0, x)
            self.hits += 1
            return True
        if len(self.order) >= self.capacity:
            self.order.pop()
            self.evictions += 1
        self.order.insert(0, x)
        self.misses += 1
        return False


class NaiveFIFO:
    def __init__(self, capacity):
        self.capacity = capacity
        self.order = []            # oldest first
        self.hits = self.misses = self.evictions = 0

    def access(self, x):
        if x in self.order:
            self.hits += 1
            return True
        if len(self.order) >= self.capacity:
            self.order.pop(0)
            self.evictions += 1
        self.order.append(x)
        self.misses += 1
        return False


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------
def test_empty_cache_behaviour():
    for cls in (FIFO, LRU, CLOCK, SIEVE, LFU, ARC, S3FIFO, SIEVE_G, SIEVE_F,
                SIEVE_Seg, SIEVE_AR):
        c = cls(4)
        assert len(c) == 0
        assert c.requests == 0
        assert c.miss_ratio == 0.0
        assert c.access(1) is False          # first request is always a miss
        assert len(c) == 1 and c.misses == 1


def test_invalid_capacity():
    for cls in (FIFO, LRU, CLOCK, SIEVE, LFU, ARC, S3FIFO, SIEVE_G):
        try:
            cls(0)
        except ValueError:
            continue
        raise AssertionError(f"{cls.__name__} accepted capacity 0")


def test_capacity_one():
    for cls in (FIFO, LRU, CLOCK, SIEVE, LFU, ARC, S3FIFO, SIEVE_G, SIEVE_F,
                SIEVE_Seg, SIEVE_AR):
        c = cls(1)
        hits = 0
        for x in [1, 1, 2, 2, 2, 1, 3, 3]:
            hits += c.access(x)
        assert len(c) == 1, (cls.__name__, len(c))
        assert hits >= 1


def test_repeated_requests_are_hits():
    for cls in (FIFO, LRU, CLOCK, SIEVE, LFU, ARC, S3FIFO, SIEVE_G, SIEVE_F,
                SIEVE_Seg, SIEVE_AR):
        c = cls(8)
        for _ in range(50):
            c.access(7)
        assert c.hits == 49 and c.misses == 1, (cls.__name__, c.hits, c.misses)


def test_never_exceeds_capacity_random_traces():
    rng = random.Random(0)
    for cap in (1, 2, 3, 7, 50):
        for cls in (FIFO, LRU, CLOCK, SIEVE, LFU, ARC, S3FIFO, SIEVE_G,
                    SIEVE_F, SIEVE_Seg, SIEVE_AR):
            c = cls(cap)
            for _ in range(2000):
                c.access(rng.randrange(cap * 4))
                assert len(c) <= cap, (cls.__name__, cap, len(c))


def test_no_duplicate_entries():
    rng = random.Random(1)
    for cls in (SIEVE, LRU, CLOCK, SIEVE_G, SIEVE_F, SIEVE_Seg, ARC, S3FIFO):
        c = cls(20)
        for _ in range(3000):
            c.access(rng.randrange(60))
        keys = list(c.keys())
        assert len(keys) == len(set(keys)) == len(c), (cls.__name__, len(keys), len(c))


def test_sieve_matches_pseudocode_reference():
    """The optimised SIEVE must agree with Algorithm 1 on every request."""
    rng = random.Random(42)
    for cap in (1, 2, 3, 5, 8, 16, 32):
        for _ in range(12):
            n_objs = cap * rng.choice([1, 2, 4, 8])
            trace = [rng.randrange(n_objs) for _ in range(600)]
            fast = SIEVE(cap)
            ref = NaiveSIEVE(cap)
            for i, x in enumerate(trace):
                f = fast.access(x)
                r = ref.access(x)
                assert f == r, f"hit/miss mismatch at {i} cap={cap} obj={x}"
                assert fast.evictions == ref.evictions, (i, fast.evictions, ref.evictions)
                # same multiset of cached objects after every request
                assert set(fast.keys()) == set(ref.visited), (i, cap)
                # the hand must point at the same object (None == start at tail)
                fast_hand = None if fast.hand == -1 else fast.a.obj[fast.hand]
                assert fast_hand == ref.hand, (i, cap, fast_hand, ref.hand)


def test_lru_and_fifo_match_naive():
    rng = random.Random(7)
    for cap in (1, 3, 9, 40):
        trace = [rng.randrange(cap * 3) for _ in range(1500)]
        for cls, naive in ((LRU, NaiveLRU), (FIFO, NaiveFIFO)):
            a, b = cls(cap), naive(cap)
            for x in trace:
                assert a.access(x) == b.access(x)
            assert a.evictions == b.evictions
            assert set(a.keys()) == set(b.order)


def test_hand_trace_small_example():
    """Hand-computed trace used in the report's worked example.

    Capacity 3, requests 1,2,3,1,4,5.
    After 1,2,3 the queue (head first) is [3,2,1] with hand at the tail (1).
    Request 1 is a hit -> visited[1]=1.  Request 4 misses: hand at 1, which is
    visited, so the bit is cleared and the hand moves towards the head to 2,
    which is not visited -> 2 is evicted.  Queue becomes [4,3,1], hand = 3.
    Request 5 misses: hand at 3, unvisited -> 3 is evicted.  Queue [5,4,1].
    """
    c = SIEVE(3)
    for x in (1, 2, 3):
        assert c.access(x) is False
    assert c.contents_from_head() == [3, 2, 1]
    assert c.access(1) is True
    assert c.access(4) is False
    assert c.contents_from_head() == [4, 3, 1]
    assert c.access(5) is False
    assert c.contents_from_head() == [5, 4, 1]
    assert c.evictions == 2


def test_variants_do_not_leak_state():
    """Each variant must start clean and report consistent counters."""
    for cls in (SIEVE_G, SIEVE_F, SIEVE_Seg, SIEVE_AR):
        c = cls(10)
        rng = random.Random(3)
        for _ in range(500):
            c.access(rng.randrange(40))
        assert c.hits + c.misses == 500
        assert len(c) <= 10
        assert c.evictions >= 1


def test_arc_ghost_trimming():
    c = ARC(5)
    for i in range(200):
        c.access(i % 17)
    assert len(c) <= 5
    assert len(c.b1) <= 5 and len(c.b2) <= 5


if __name__ == "__main__":
    fns = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for name, fn in fns:
        try:
            fn()
            print(f"PASS {name}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL {name}: {e}")
    print(f"\n{len(fns) - failed}/{len(fns)} tests passed")
    sys.exit(1 if failed else 0)
