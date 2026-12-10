"""
sieveevict.workloads — synthetic request-trace generators.

The paper's production traces (1559 traces, 247 billion requests, up to
hundreds of GB per trace) are not downloadable inside this environment, so
the project uses *synthetic* workloads whose statistical properties follow
the paper's own description of web-cache traffic (§2.1: generalised Zipf
popularity, α between 0.6 and 1.5, constantly growing object population) and
the workload families used in §5.3 (Zipfian, skew sweep, phase change).

Every trace produced here is clearly labelled synthetic.  The generators are
deterministic given a seed.
"""

from __future__ import annotations

import numpy as np


def _zipf_weights(m: int, alpha: float) -> np.ndarray:
    ranks = np.arange(1, m + 1, dtype=np.float64)
    w = ranks ** (-alpha)
    return w / w.sum()


def zipf_trace(n: int, m: int, alpha: float = 1.0, seed: int = 0) -> np.ndarray:
    """Static Zipfian popularity: object i has probability proportional to i^-alpha."""
    rng = np.random.default_rng(seed)
    cdf = np.cumsum(_zipf_weights(m, alpha))
    u = rng.random(n)
    return np.searchsorted(cdf, u, side="left").astype(np.int64)


def uniform_trace(n: int, m: int, seed: int = 0) -> np.ndarray:
    """Uniform random access — the 'no popularity structure' control."""
    rng = np.random.default_rng(seed)
    return rng.integers(0, m, size=n).astype(np.int64)


def scan_trace(n: int, m: int, alpha: float = 1.0, seed: int = 0,
               scan_frac: float = 0.2, scan_len: int = 500) -> np.ndarray:
    """Zipfian background traffic interleaved with sequential scans.

    Models the block/page-cache pattern that the paper identifies as SIEVE's
    weakness (§7.2): a burst of first-time sequential objects that pollute the
    cache between the popular ones.
    """
    rng = np.random.default_rng(seed)
    base = zipf_trace(n, m, alpha, seed=seed)
    out = base.copy()
    n_scan_req = int(n * scan_frac)
    n_scans = max(1, n_scan_req // scan_len)
    starts = rng.integers(0, max(1, n - scan_len), size=n_scans)
    positions = rng.integers(0, n - scan_len, size=n_scans)
    # scan objects live above the popular range so they never collide with them
    for st, pos in zip(starts, positions):
        seq = (m + st + np.arange(scan_len)) % (m * 4)
        out[pos:pos + scan_len] = seq
    return out


def phase_trace(n: int, m: int, alpha: float = 1.0, seed: int = 0) -> np.ndarray:
    """Two disjoint Zipfian populations joined at the halfway point.

    Reproduces the phase-change workload of the paper's Fig. 10: the first
    half requests objects 0..m-1, the second half requests m..2m-1.
    """
    half = n // 2
    a = zipf_trace(half, m, alpha, seed=seed)
    b = zipf_trace(n - half, m, alpha, seed=seed + 1) + m
    return np.concatenate([a, b])


def bursty_trace(n: int, m: int, alpha: float = 1.0, seed: int = 0,
                 n_windows: int = 10, shift_frac: float = 0.3) -> np.ndarray:
    """Zipfian popularity with a rotating hot set.

    Each window draws from the static Zipf distribution, but with probability
    ``shift_frac`` a request is redirected to a window-specific hot block,
    modelling the popularity churn that web caches see.
    """
    rng = np.random.default_rng(seed)
    base = zipf_trace(n, m, alpha, seed=seed)
    out = base.copy()
    w = n // n_windows
    hot_size = max(1, m // 50)
    for k in range(n_windows):
        lo, hi = k * w, min(n, (k + 1) * w)
        mask = rng.random(hi - lo) < shift_frac
        hot = (k * hot_size + rng.integers(0, hot_size, size=hi - lo)) % m
        seg = out[lo:hi]
        seg[mask] = hot[mask]
        out[lo:hi] = seg
    return out


def loop_trace(n: int, m: int, alpha: float = 1.0, seed: int = 0,
               loop_frac: float = 0.3, loop_len: int = 2000) -> np.ndarray:
    """Zipfian background traffic plus a cyclic sequential loop.

    Models the "loop" pattern of block workloads: the same sequential range is
    walked over and over.  Unlike one-off scans these objects *are* requested
    again, but they are worthless, so a policy that remembers recent evictions
    must not treat them as popular.
    """
    rng = np.random.default_rng(seed)
    base = zipf_trace(n, m, alpha, seed=seed)
    out = base.copy()
    pos = 0
    for i in range(n):
        if rng.random() < loop_frac:
            out[i] = m + (pos % loop_len)
            pos += 1
    return out


def object_sizes(m: int, seed: int = 0, mean: float = 10_000.0,
                 sigma: float = 1.2) -> np.ndarray:
    """Per-object byte sizes: log-normal, the usual shape for web objects."""
    rng = np.random.default_rng(seed + 991)
    s = rng.lognormal(mean=np.log(mean), sigma=sigma, size=m)
    return np.clip(s, 100, 50_000_000).astype(np.int64)


WORKLOADS = {
    "zipf0.6": dict(kind="zipf", alpha=0.6),
    "zipf0.8": dict(kind="zipf", alpha=0.8),
    "zipf1.0": dict(kind="zipf", alpha=1.0),
    "zipf1.2": dict(kind="zipf", alpha=1.2),
    "zipf1.4": dict(kind="zipf", alpha=1.4),
    "uniform": dict(kind="uniform"),
    "scan": dict(kind="scan", alpha=1.0),
    "phase": dict(kind="phase", alpha=1.0),
    "bursty": dict(kind="bursty", alpha=1.0),
    "loop": dict(kind="loop", alpha=1.0),
}


def build(name: str, n: int, m: int, seed: int = 0) -> np.ndarray:
    """Build a named workload from ``WORKLOADS``."""
    spec = WORKLOADS[name]
    kind = spec["kind"]
    if kind == "zipf":
        return zipf_trace(n, m, spec["alpha"], seed)
    if kind == "uniform":
        return uniform_trace(n, m, seed)
    if kind == "scan":
        return scan_trace(n, m, spec["alpha"], seed)
    if kind == "phase":
        return phase_trace(n, m, spec["alpha"], seed)
    if kind == "bursty":
        return bursty_trace(n, m, spec["alpha"], seed)
    if kind == "loop":
        return loop_trace(n, m, spec["alpha"], seed)
    raise ValueError(f"unknown workload {name}")
