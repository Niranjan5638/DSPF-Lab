"""
sieveevict.variants — the candidate improvements evaluated in this project.

Every class here is a *proposed variant*, not the SIEVE algorithm of the
paper.  The original algorithm lives in ``core.SIEVE`` and is never modified
by these classes.

Candidates
----------
SIEVE_G   : SIEVE + ghost queue used as an admission filter (adds a second
            chance for objects that were evicted and then requested again).
SIEVE_F   : SIEVE with a 2-bit saturating visit counter instead of 1 bit.
SIEVE_Seg : SIEVE split into a small admission FIFO plus a main SIEVE queue,
            with a ghost queue deciding promotion (S3-FIFO-shaped control
            flow, SIEVE inside the main queue).
"""

from __future__ import annotations

from collections import OrderedDict, deque

from .core import SIEVE, Cache, _Arena


class SIEVE_G(SIEVE):
    """SIEVE-G: SIEVE with a ghost queue as an admission filter.

    Motivation.  The paper notes two weaknesses (§4.2, §7.2): at very small
    cache sizes a new object can be evicted before it has any chance to
    demonstrate popularity, and SIEVE is not scan-resistant because it keeps
    no memory of recently evicted objects.

    Idea.  Keep the ids of the most recently evicted objects in a bounded
    FIFO ghost queue of size ``ghost_cap``.  When a requested object misses in
    the cache but is present in the ghost queue, it has already been observed
    twice within the ghost window, so it is admitted with ``visited = 1``
    instead of 0.  That gives it exactly one extra sweep of protection, at the
    cost of one extra dictionary lookup on the miss path and one extra pointer
    per ghost entry (no per-cached-object metadata is added).
    """

    name = "SIEVE-G"

    def __init__(self, capacity: int, ghost_ratio: float = 0.25):
        super().__init__(capacity)
        self.ghost_cap = max(1, int(round(capacity * ghost_ratio)))
        # membership set + FIFO ring of ids: O(1), no ordering bookkeeping
        self.ghost = {}
        self.ghost_ring = deque()
        self.ghost_hits = 0
        self.ghost_misses = 0
        self._pending_visited = 0
        self._on_evict = self._on_evict_hook

    def _on_evict_hook(self, obj):
        g = self.ghost
        if obj in g:
            return                              # already remembered
        g[obj] = True
        ring = self.ghost_ring
        ring.append(obj)
        if len(ring) > self.ghost_cap:
            old = ring.popleft()
            g.pop(old, None)                    # may have been consumed already

    def _initial_visited(self, obj) -> int:
        return self._pending_visited

    def _access(self, obj, size):
        # Decide admission *before* the eviction runs, otherwise the object
        # being evicted is pushed into a full ghost queue first and can displace
        # the very id we are about to look up.
        if obj in self.map:
            self._pending_visited = 0
            return super()._access(obj, size)
        if obj in self.ghost:
            del self.ghost[obj]                 # stale ring entry is harmless
            self.ghost_hits += 1
            self._pending_visited = 1
        else:
            self.ghost_misses += 1
            self._pending_visited = 0
        return super()._access(obj, size)


class SIEVE_F(SIEVE):
    """SIEVE-F: 2-bit saturating visit counter.

    Instead of a single visited bit that is cleared on the first sweep, each
    object keeps a 2-bit counter.  A hit sets it to 2; each sweep that retains
    the object decrements it by one; the object is evicted when the counter
    reaches 0.  Objects that are hit repeatedly therefore survive several
    sweeps, which is a cheap approximation of frequency (no extra data
    structure, 1 extra bit per object over SIEVE).
    """

    name = "SIEVE-F"

    def __init__(self, capacity: int, max_count: int = 2):
        super().__init__(capacity)
        self.cnt = bytearray(capacity)
        self.max_count = max_count

    def _access(self, obj, size):
        a = self.a
        s = self.map.get(obj)
        if s is not None:
            self.cnt[s] = self.max_count
            return True
        if a.n >= self.capacity:
            o = self.hand if self.hand != -1 else a.tail
            while self.cnt[o] > 0:
                self.cnt[o] -= 1
                self.hand_walks += 1
                o = a.prev[o]
                if o == -1:
                    o = a.tail
            self.hand_walks += 1
            self.hand = a.prev[o]
            a.unlink(o)
            victim = a.obj[o]
            del self.map[victim]
            a.release(o)
            self.evictions += 1
            s = o
        else:
            s = a.alloc()
        a.obj[s] = obj
        self.cnt[s] = 0
        self.map[obj] = s
        a.push_head(s)
        return False


class SIEVE_Seg(Cache):
    """SIEVE-Seg: a small admission FIFO feeding a main SIEVE queue.

    The paper's quick-demotion argument says most new objects should leave
    fast, but the small-cache weakness says a few of them deserve a second
    chance.  SIEVE-Seg keeps the two concerns in separate structures:
    a small FIFO segment (``small_frac`` of the cache) absorbs every new
    object; an object that is requested again while in the small segment is
    promoted to the main SIEVE queue; an object that leaves the small segment
    unused goes to a ghost queue, and a later request for a ghosted object is
    admitted straight into the main queue.
    """

    name = "SIEVE-Seg"

    def __init__(self, capacity: int, small_frac: float = 0.1):
        super().__init__(capacity)
        self.small_cap = max(1, int(round(capacity * small_frac)))
        self.main_cap = max(1, capacity - self.small_cap)
        self.small = OrderedDict()          # obj -> hit flag (0/1)
        self.main = _Arena(self.main_cap)
        self.main_map = {}
        self.visited = bytearray(self.main_cap)
        self.hand = -1
        self.ghost = OrderedDict()
        self.ghost_cap = capacity

    # -- ghost ---------------------------------------------------------------
    def _ghost_add(self, obj):
        g = self.ghost
        if obj in g:
            g.move_to_end(obj)
        else:
            g[obj] = True
            if len(g) > self.ghost_cap:
                g.popitem(last=False)

    # -- main queue (SIEVE) --------------------------------------------------
    def _main_victim(self) -> int:
        a = self.main
        o = self.hand if self.hand != -1 else a.tail
        while self.visited[o]:
            self.visited[o] = 0
            o = a.prev[o]
            if o == -1:
                o = a.tail
        self.hand = a.prev[o]
        return o

    def _main_insert(self, obj):
        a = self.main
        if a.n >= self.main_cap:
            v = self._main_victim()
            a.unlink(v)
            victim = a.obj[v]
            del self.main_map[victim]
            a.release(v)
            self.evictions += 1
            self._ghost_add(victim)
            s = v
        else:
            s = a.alloc()
        a.obj[s] = obj
        self.visited[s] = 0
        self.main_map[obj] = s
        a.push_head(s)

    def _access(self, obj, size):
        if obj in self.small:
            self.small[obj] = 1
            return True
        if obj in self.main_map:
            self.visited[self.main_map[obj]] = 1
            return True
        # miss: admission
        if obj in self.ghost:
            del self.ghost[obj]
            self._main_insert(obj)
        else:
            self._small_insert(obj)
        return False

    def _small_insert(self, obj):
        while len(self.small) >= self.small_cap:
            o, hit = self.small.popitem(last=False)
            if hit:
                self._main_insert(o)
            else:
                self._ghost_add(o)
        self.small[obj] = 0
        # keep total occupancy bounded
        while len(self.small) + self.main.n > self.capacity:
            if self.small:
                o, hit = self.small.popitem(last=False)
                if hit:
                    self._main_insert(o)
                else:
                    self._ghost_add(o)
            else:
                v = self._main_victim()
                a = self.main
                a.unlink(v)
                victim = a.obj[v]
                del self.main_map[victim]
                a.release(v)
                self.evictions += 1
                self._ghost_add(victim)

    def __len__(self):
        return len(self.small) + self.main.n

    def keys(self):
        return list(self.small) + list(self.main_map)


class SIEVE_AR(SIEVE):
    """SIEVE-AR: SIEVE with an adaptive hand reset for phase changes.

    Motivation.  The paper's Fig. 10 shows that when the workload switches to
    a new population of objects, SIEVE's interval miss ratio spikes because
    the hand is parked near the head of the queue while all the stale objects
    sit near the tail; the hand has to travel the whole queue before the old
    objects can be replaced.

    Idea.  Watch the miss ratio in short windows.  When the current window's
    miss ratio rises well above the exponentially weighted long-run miss
    ratio, declare a phase change and move the hand back to the tail so the
    stale objects are examined immediately.  The check costs a handful of
    integer operations per request and no extra per-object metadata.

    Parameters
    ----------
    window : requests per detection window
    beta   : reset when window_miss_ratio > beta * ewma_miss_ratio
    floor  : ignore resets below this absolute miss ratio (avoids noise when
             the cache is comfortably large)
    """

    name = "SIEVE-AR"

    def __init__(self, capacity: int, window: int = 2000, beta: float = 1.25,
                 floor: float = 0.25, ewma_alpha: float = 0.2):
        super().__init__(capacity)
        self.window = window
        self.beta = beta
        self.floor = floor
        self.ewma_alpha = ewma_alpha
        self.ewma = None
        self.win_req = 0
        self.win_miss = 0
        self.resets = 0

    def access(self, obj, size: int = 1) -> bool:
        hit = super().access(obj, size)
        self.win_req += 1
        if not hit:
            self.win_miss += 1
        if self.win_req >= self.window:
            r = self.win_miss / self.win_req
            if self.ewma is None:
                self.ewma = r
            elif r > self.floor and r > self.beta * self.ewma:
                self.hand = -1            # restart the sweep from the tail
                self.resets += 1
                self.ewma = r
            else:
                self.ewma = (1 - self.ewma_alpha) * self.ewma + self.ewma_alpha * r
            self.win_req = 0
            self.win_miss = 0
        return hit


class SIEVE_GAR(SIEVE_G):
    """SIEVE-GAR: SIEVE-G plus the adaptive hand reset of SIEVE-AR.

    Evaluated as a combined candidate: the ghost queue addresses re-reference
    detection, the hand reset addresses phase changes.  Reported in the
    ablation of the improvement chapter to show whether the two mechanisms
    are complementary or redundant.
    """

    name = "SIEVE-GAR"

    def __init__(self, capacity: int, ghost_ratio: float = 0.25,
                 window: int = 2000, beta: float = 1.25, floor: float = 0.25,
                 ewma_alpha: float = 0.2):
        super().__init__(capacity, ghost_ratio=ghost_ratio)
        self.window = window
        self.beta = beta
        self.floor = floor
        self.ewma_alpha = ewma_alpha
        self.ewma = None
        self.win_req = 0
        self.win_miss = 0
        self.resets = 0

    def access(self, obj, size: int = 1) -> bool:
        hit = super().access(obj, size)
        self.win_req += 1
        if not hit:
            self.win_miss += 1
        if self.win_req >= self.window:
            r = self.win_miss / self.win_req
            if self.ewma is None:
                self.ewma = r
            elif r > self.floor and r > self.beta * self.ewma:
                self.hand = -1
                self.resets += 1
                self.ewma = r
            else:
                self.ewma = (1 - self.ewma_alpha) * self.ewma + self.ewma_alpha * r
            self.win_req = 0
            self.win_miss = 0
        return hit
