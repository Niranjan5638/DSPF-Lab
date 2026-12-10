"""
sieveevict.core — reference-quality Python implementations of web-cache
eviction algorithms used in this project.

All caches implement the same tiny interface::

    c = SomeCache(capacity)
    hit = c.access(obj_id)     # returns True on a cache hit
    c.name, c.hits, c.misses, c.evictions

The implementations are deliberately object-oriented and readable rather
than maximally fast; a slot-array ("arena") representation is used where it
keeps the code faithful to the paper's linked-list description while still
being fast enough for traces of a few million requests.

Algorithms implemented
----------------------
FIFO, LRU, CLOCK, SIEVE (original), LFU, ARC, S3FIFO (reference baseline),
and the SIEVE variants evaluated in the improvement study (SIEVE-G,
SIEVE-F, SIEVE-Seg).
"""

from __future__ import annotations

from collections import OrderedDict
import heapq


# ---------------------------------------------------------------------------
# Base class
# ---------------------------------------------------------------------------
class Cache:
    """Common bookkeeping shared by every eviction policy."""

    name = "cache"

    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = int(capacity)
        self.hits = 0
        self.misses = 0
        self.evictions = 0
        self.hit_bytes = 0
        self.miss_bytes = 0
        self.bytes_requested = 0

    # -- public API ---------------------------------------------------------
    def access(self, obj, size: int = 1) -> bool:
        self.bytes_requested += size
        hit = self._access(obj, size)
        if hit:
            self.hits += 1
            self.hit_bytes += size
        else:
            self.misses += 1
            self.miss_bytes += size
        return hit

    # -- to be implemented --------------------------------------------------
    def _access(self, obj, size: int) -> bool:
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError

    # -- derived metrics ----------------------------------------------------
    @property
    def requests(self) -> int:
        return self.hits + self.misses

    @property
    def miss_ratio(self) -> float:
        r = self.requests
        return self.misses / r if r else 0.0

    @property
    def hit_ratio(self) -> float:
        r = self.requests
        return self.hits / r if r else 0.0

    @property
    def byte_miss_ratio(self) -> float:
        return self.miss_bytes / self.bytes_requested if self.bytes_requested else 0.0


# ---------------------------------------------------------------------------
# Arena: a doubly-linked list stored in parallel arrays (used by FIFO / SIEVE
# / CLOCK).  `prev` points toward the head (newer objects), `next` points
# toward the tail (older objects) — exactly the orientation used by Alg. 1 of
# the paper, where the hand walks `o.prev` from the tail toward the head.
# ---------------------------------------------------------------------------
class _Arena:
    __slots__ = ("prev", "next", "obj", "head", "tail", "n", "free")

    def __init__(self, capacity: int):
        self.prev = [-1] * capacity
        self.next = [-1] * capacity
        self.obj = [None] * capacity
        self.head = -1
        self.tail = -1
        self.n = 0
        self.free = list(range(capacity - 1, -1, -1))

    def alloc(self) -> int:
        s = self.free.pop()
        self.prev[s] = self.next[s] = -1
        return s

    def release(self, s: int) -> None:
        self.obj[s] = None
        self.free.append(s)

    def push_head(self, s: int) -> None:
        self.prev[s] = -1
        self.next[s] = self.head
        if self.head != -1:
            self.prev[self.head] = s
        self.head = s
        if self.tail == -1:
            self.tail = s
        self.n += 1

    def unlink(self, s: int) -> None:
        p, nx = self.prev[s], self.next[s]
        if p != -1:
            self.next[p] = nx
        else:
            self.head = nx
        if nx != -1:
            self.prev[nx] = p
        else:
            self.tail = p
        self.n -= 1


# ---------------------------------------------------------------------------
# FIFO
# ---------------------------------------------------------------------------
class FIFO(Cache):
    name = "FIFO"

    def __init__(self, capacity: int):
        super().__init__(capacity)
        self.q = OrderedDict()

    def _access(self, obj, size):
        if obj in self.q:
            return True
        if len(self.q) >= self.capacity:
            self.q.popitem(last=False)      # evict tail (oldest)
            self.evictions += 1
        self.q[obj] = True                  # insert at head (newest)
        return False

    def __len__(self):
        return len(self.q)

    def keys(self):
        return self.q.keys()


# ---------------------------------------------------------------------------
# LRU
# ---------------------------------------------------------------------------
class LRU(Cache):
    name = "LRU"

    def __init__(self, capacity: int):
        super().__init__(capacity)
        self.q = OrderedDict()

    def _access(self, obj, size):
        # OrderedDict order is LRU -> MRU: first key = least recent,
        # last key = most recent
        q = self.q
        if obj in q:
            q.move_to_end(obj)              # eager promotion on every hit
            return True
        if len(q) >= self.capacity:
            q.popitem(last=False)           # evict the least recently used
            self.evictions += 1
        q[obj] = True
        return False

    def __len__(self):
        return len(self.q)

    def keys(self):
        return self.q.keys()


# ---------------------------------------------------------------------------
# CLOCK / Second-chance / FIFO-Reinsertion (one algorithm, three names)
# ---------------------------------------------------------------------------
class CLOCK(Cache):
    name = "CLOCK"

    def __init__(self, capacity: int):
        super().__init__(capacity)
        self.a = _Arena(capacity)
        self.map = {}
        self.ref = bytearray(capacity)
        self.hand = -1

    def _access(self, obj, size):
        a = self.a
        s = self.map.get(obj)
        if s is not None:
            self.ref[s] = 1
            return True
        if a.n >= self.capacity:
            # find the first object, walking from the hand toward the head,
            # whose reference bit is clear; clear bits along the way
            h = self.hand if self.hand != -1 else a.tail
            while self.ref[h]:
                self.ref[h] = 0
                h = a.prev[h] if a.prev[h] != -1 else a.tail
            # CLOCK replaces in place: the new object takes the victim's slot,
            # so the queue order stays insertion order (== FIFO order)
            del self.map[a.obj[h]]
            a.obj[h] = obj
            self.ref[h] = 0
            self.map[obj] = h
            self.hand = a.prev[h] if a.prev[h] != -1 else a.tail
            self.evictions += 1
            return False
        s = a.alloc()
        a.obj[s] = obj
        self.ref[s] = 0
        self.map[obj] = s
        a.push_head(s)
        self.hand = a.tail
        return False

    def __len__(self):
        return self.a.n

    def keys(self):
        return self.map.keys()


# ---------------------------------------------------------------------------
# SIEVE — the algorithm of the paper (Algorithm 1), faithful port.
# ---------------------------------------------------------------------------
class SIEVE(Cache):
    """SIEVE: one FIFO queue, one hand, one visited bit per object.

    On a hit the visited bit is set to 1 (nothing else happens — lazy
    promotion).  On a miss, if the cache is full the hand walks from its
    current position toward the head (i.e. via ``prev``), clearing visited
    bits of objects that survived, and evicts the first object whose visited
    bit is 0.  Retained objects keep their position.  The new object is
    inserted at the head with visited = 0.
    """

    name = "SIEVE"

    def __init__(self, capacity: int, on_evict=None):
        super().__init__(capacity)
        self.a = _Arena(capacity)
        self.map = {}
        self.visited = bytearray(capacity)
        self.hand = -1                     # -1 == NULL in Alg. 1
        self._on_evict = on_evict
        self.hand_walks = 0                # instrumentation: objects examined

    # -- eviction candidate search (Alg. 1, lines 5-13) ---------------------
    def _find_victim(self) -> int:
        a = self.a
        o = self.hand if self.hand != -1 else a.tail
        while self.visited[o]:
            self.visited[o] = 0
            self.hand_walks += 1
            o = a.prev[o]
            if o == -1:                    # wrapped past the head
                o = a.tail
        self.hand_walks += 1
        self.hand = a.prev[o]              # hand moves to the next position
        return o

    def _access(self, obj, size):
        a = self.a
        s = self.map.get(obj)
        if s is not None:                  # cache hit
            self.visited[s] = 1
            return True

        if a.n >= self.capacity:           # cache full: evict one object
            v = self._find_victim()
            a.unlink(v)
            victim_obj = a.obj[v]
            del self.map[victim_obj]
            a.release(v)
            self.evictions += 1
            if self._on_evict is not None:
                self._on_evict(victim_obj)
            s = v
        else:
            s = a.alloc()

        a.obj[s] = obj                     # insert at head
        self.visited[s] = self._initial_visited(obj)
        self.map[obj] = s
        a.push_head(s)
        return False

    def _initial_visited(self, obj) -> int:
        """Initial value of the visited bit for a newly admitted object.

        The original algorithm always inserts with 0; variants (e.g. SIEVE-G)
        override this hook to admit re-referenced objects with a head start.
        """
        return 0

    def __len__(self):
        return self.a.n

    def keys(self):
        return self.map.keys()

    # -- helpers used by notebooks / diagrams -------------------------------
    def contents_from_head(self):
        """Return the cached objects in queue order, head (newest) first."""
        out, s = [], self.a.head
        while s != -1:
            out.append(self.a.obj[s])
            s = self.a.next[s]
        return out

    def hand_position_from_tail(self):
        """Position of the hand counted from the tail (0 = tail)."""
        if self.hand == -1:
            return 0
        pos, s = 0, self.a.tail
        while s != -1 and s != self.hand:
            s = self.a.prev[s]      # prev points toward the head
            pos += 1
        return pos


# ---------------------------------------------------------------------------
# LFU (perfect LFU, i.e. exact global frequency; the synthetic-workload
# "optimal" baseline used in §5.3 of the paper)
# ---------------------------------------------------------------------------
class LFU(Cache):
    name = "LFU"

    def __init__(self, capacity: int, persistent_freq: bool = True):
        super().__init__(capacity)
        self.persistent_freq = persistent_freq
        self.gfreq = {}                    # global request counter per object
        self.in_cache = set()
        self.heap = []                     # (freq, counter, obj) lazy heap
        self.tick = 0

    def _access(self, obj, size):
        self.tick += 1
        f = self.gfreq.get(obj, 0) + 1
        self.gfreq[obj] = f
        if obj in self.in_cache:
            heapq.heappush(self.heap, (f, self.tick, obj))
            return True
        if len(self.in_cache) >= self.capacity:
            while self.heap:
                cf, _, cand = heapq.heappop(self.heap)
                if cand in self.in_cache and self.gfreq[cand] == cf:
                    break
            self.in_cache.discard(cand)
            self.evictions += 1
        self.in_cache.add(obj)
        if not self.persistent_freq:
            # simulator-style LFU: the counter restarts when the object is
            # (re)inserted, so an object that is evicted loses its history
            f = 1
            self.gfreq[obj] = 1
        heapq.heappush(self.heap, (f, self.tick, obj))
        return False

    def __len__(self):
        return len(self.in_cache)

    def keys(self):
        return self.in_cache


# ---------------------------------------------------------------------------
# ARC (Megiddo & Modha, 2003) — the main state-of-the-art baseline
# ---------------------------------------------------------------------------
class ARC(Cache):
    """ARC (Megiddo & Modha, FAST 2003).

    Two real lists T1 (recent, seen once) and T2 (frequent, seen at least
    twice) plus two ghost lists B1/B2 that remember recently evicted ids.
    ``p`` is ARC's adaptive target size for T1.  OrderedDict order is
    LRU -> MRU in every list, so the LRU key is ``next(iter(d))``.
    """

    name = "ARC"

    def __init__(self, capacity: int):
        super().__init__(capacity)
        self.c = capacity
        self.p = 0
        self.t1 = OrderedDict()
        self.t2 = OrderedDict()
        self.b1 = OrderedDict()
        self.b2 = OrderedDict()

    # -- helpers -----------------------------------------------------------
    @staticmethod
    def _lru(d):
        return next(iter(d))

    @staticmethod
    def _trim_ghost(g, c):
        while len(g) > c:
            g.popitem(last=False)

    def _replace(self, in_b2: bool):
        """Alg. 4 of Megiddo & Modha: move one object out of the cache."""
        if self.t1 and ((in_b2 and len(self.t1) == self.p) or len(self.t1) > self.p):
            old = self._lru(self.t1)
            del self.t1[old]
            self.b1[old] = True
            self._trim_ghost(self.b1, self.c)
        else:
            if not self.t2:                      # nothing in T2 to demote
                old = self._lru(self.t1)
                del self.t1[old]
                self.b1[old] = True
                self._trim_ghost(self.b1, self.c)
            else:
                old = self._lru(self.t2)
                del self.t2[old]
                self.b2[old] = True
                self._trim_ghost(self.b2, self.c)
        self.evictions += 1

    # -- main --------------------------------------------------------------
    def _access(self, obj, size):
        t1, t2, b1, b2 = self.t1, self.t2, self.b1, self.b2
        if obj in t1:                            # hit in T1
            del t1[obj]
            t2[obj] = True
            return True
        if obj in t2:                            # hit in T2
            t2.move_to_end(obj)
            return True
        if obj in b1:                            # ghost hit -> grow T1
            delta = max(1, len(b2) // len(b1)) if b1 else 1
            del b1[obj]                          # remove from ghost first
            self.p = min(self.c, self.p + delta)
            self._replace(False)
            t2[obj] = True
            return False
        if obj in b2:                            # ghost hit -> grow T2
            delta = max(1, len(b1) // len(b2)) if b2 else 1
            del b2[obj]
            self.p = max(0, self.p - delta)
            self._replace(True)
            t2[obj] = True
            return False
        # complete miss
        if len(t1) + len(b1) == self.c:
            if len(t1) < self.c:
                b1.popitem(last=False)
                self._replace(False)
            else:
                del t1[self._lru(t1)]
                self.evictions += 1
        elif len(t1) + len(b1) < self.c:
            total = len(t1) + len(t2) + len(b1) + len(b2)
            if total >= self.c:
                if total >= 2 * self.c and b2:
                    b2.popitem(last=False)
                self._replace(False)
        t1[obj] = True
        return False

    def __len__(self):
        return len(self.t1) + len(self.t2)

    def keys(self):
        return list(self.t1) + list(self.t2)


# ---------------------------------------------------------------------------
# S3-FIFO (Yang et al., SOSP 2023) — strong simple state-of-the-art baseline
# ---------------------------------------------------------------------------
class S3FIFO(Cache):
    """S3-FIFO (Yang et al., SOSP 2023) — the strongest simple baseline.

    A 10% FIFO "small" queue with quick demotion, a 90% FIFO "main" queue with
    a re-insertion counter, and a ghost queue that decides admission to main.
    """

    name = "S3-FIFO"

    def __init__(self, capacity: int, small_frac: float = 0.1):
        super().__init__(capacity)
        self.small_cap = max(1, int(round(capacity * small_frac)))
        self.main_cap = max(1, capacity - self.small_cap)
        self.ghost_cap = capacity
        self.small = OrderedDict()      # obj -> hit counter, oldest first
        self.main = OrderedDict()
        self.ghost = OrderedDict()

    def _ghost_add(self, obj):
        g = self.ghost
        if obj in g:
            g.move_to_end(obj)
        else:
            g[obj] = True
            while len(g) > self.ghost_cap:
                g.popitem(last=False)

    def _evict_main(self):
        while self.main:
            o, f = self.main.popitem(last=False)   # FIFO from the oldest end
            if f > 0:
                self.main[o] = f - 1               # re-insert at the MRU end
                self.evictions += 0
            else:
                self._ghost_add(o)
                self.evictions += 1
                return

    def _insert_main(self, obj):
        while len(self.main) >= self.main_cap:
            self._evict_main()
        self.main[obj] = 0
        self._trim_total()

    def _trim_total(self):
        """S3-FIFO keeps at most ``capacity`` objects overall."""
        while len(self.small) + len(self.main) > self.capacity:
            if self.main:
                self._evict_main()
            elif self.small:
                o, f = self.small.popitem(last=False)
                self._ghost_add(o)

    def _insert_small(self, obj):
        while len(self.small) >= self.small_cap:
            o, f = self.small.popitem(last=False)
            if f > 0:
                self._insert_main(o)
            else:
                self._ghost_add(o)
        self.small[obj] = 0
        self._trim_total()

    def _access(self, obj, size):
        if obj in self.small:
            self.small[obj] = min(3, self.small[obj] + 1)
            return True
        if obj in self.main:
            self.main[obj] = min(3, self.main[obj] + 1)
            self.main.move_to_end(obj)
            return True
        if obj in self.ghost:
            del self.ghost[obj]
            self._insert_main(obj)
        else:
            self._insert_small(obj)
        return False

    def __len__(self):
        return len(self.small) + len(self.main)

    def keys(self):
        return list(self.small) + list(self.main)
