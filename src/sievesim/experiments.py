"""
sieveevict.experiments — every experiment of the project, as a function.

Each function returns a tidy ``pandas.DataFrame`` and optionally writes a CSV
and a PNG figure into the results directory.  The notebooks call these
functions, so every number in the report and in the slides can be traced back
to a CSV that a notebook produced.

Nothing in this module is hard-coded: all values come from running the
simulators defined in ``core``, ``variants`` and ``workloads``.
"""

from __future__ import annotations

import os
import numpy as np
import pandas as pd

from .core import FIFO, LRU, CLOCK, SIEVE, LFU, ARC, S3FIFO
from .variants import SIEVE_G, SIEVE_F, SIEVE_Seg, SIEVE_AR, SIEVE_GAR
from . import workloads as W
from .simulate import replay, hot_set, miss_ratio_reduction

# The standard algorithm set used for the paper-reproduction experiments.
BASE_ALGOS = [FIFO, LRU, CLOCK, SIEVE, ARC, LFU]


def _mk(cls, cap, **kw):
    return cls(cap, **kw)


def _ensure(d):
    os.makedirs(d, exist_ok=True)
    return d


# ---------------------------------------------------------------------------
# Experiment 1 — miss ratio over cache size (paper Fig. 8a analogue)
# ---------------------------------------------------------------------------
def miss_ratio_vs_size(n=200_000, m=20_000, alpha=1.0, seed=1,
                       fracs=(0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8),
                       algos=None, outdir=None):
    algos = algos or BASE_ALGOS
    trace = W.zipf_trace(n, m, alpha, seed)
    counts = pd.Series(trace).value_counts()
    rows = []
    for f in fracs:
        cap = max(1, int(m * f))
        hot = set(counts.head(cap).index)
        for cls in algos:
            c = _mk(cls, cap)
            r = replay(c, trace, sample_every=n // 20, hot=hot)
            rows.append(dict(workload=f"zipf{alpha}", alpha=alpha, frac=f,
                             capacity=cap, algo=c.name,
                             miss_ratio=r["miss_ratio"],
                             popular_ratio=float(np.mean(r["popular_ratio_samples"])),
                             evictions=r["evictions"],
                             ns_per_request=r["ns_per_request"]))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp1_miss_ratio_vs_size.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 2 — sensitivity to popularity skew (paper Fig. 9a/9b analogue)
# ---------------------------------------------------------------------------
def skew_sensitivity(n=200_000, m=20_000, frac=0.1, seed=2,
                     alphas=(0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6),
                     algos=None, outdir=None):
    algos = algos or BASE_ALGOS
    cap = max(1, int(m * frac))
    rows = []
    for a in alphas:
        trace = W.zipf_trace(n, m, a, seed)
        hot = hot_set(trace, cap)
        for cls in algos:
            c = _mk(cls, cap)
            r = replay(c, trace, sample_every=n // 20, hot=hot)
            rows.append(dict(alpha=a, frac=frac, capacity=cap, algo=c.name,
                             miss_ratio=r["miss_ratio"],
                             popular_ratio=float(np.mean(r["popular_ratio_samples"]))))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp2_skew_sensitivity.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 3 — hand movement over time (paper Fig. 9c analogue)
# ---------------------------------------------------------------------------
def hand_movement(n=150_000, m=20_000, alpha=1.0, frac=0.1, seed=3,
                  sample_every=1000, outdir=None):
    cap = max(1, int(m * frac))
    trace = W.zipf_trace(n, m, alpha, seed)
    c = SIEVE(cap)
    rows = []
    for i, o in enumerate(trace):
        c.access(int(o))
        if (i + 1) % sample_every == 0:
            rows.append(dict(request=i + 1,
                             hand_pos=c.hand_position_from_tail(),
                             capacity=cap,
                             cache_len=len(c)))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp3_hand_movement.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 4 — phase change (paper Fig. 10a analogue)
# ---------------------------------------------------------------------------
def phase_change(n=200_000, m=10_000, alpha=1.0, frac=0.1, seed=4,
                 algos=None, interval=2_000, outdir=None):
    algos = algos or BASE_ALGOS
    cap = max(1, int(m * frac))
    trace = W.phase_trace(n, m, alpha, seed)
    rows = []
    for cls in algos:
        c = _mk(cls, cap)
        r = replay(c, trace, collect_interval=interval)
        for k, mr in enumerate(r["interval_miss_ratio"]):
            rows.append(dict(algo=c.name, interval=k,
                             request=(k + 1) * interval,
                             interval_miss_ratio=float(mr)))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp4_phase_change.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 5 — scan pollution (§7.2 claim: SIEVE is not scan-resistant)
# ---------------------------------------------------------------------------
def scan_workload(n=200_000, m=20_000, alpha=1.0, frac=0.1, seed=5,
                  scan_fracs=(0.0, 0.1, 0.2, 0.35, 0.5),
                  algos=None, outdir=None):
    algos = algos or BASE_ALGOS
    cap = max(1, int(m * frac))
    rows = []
    for sf in scan_fracs:
        trace = W.scan_trace(n, m, alpha, seed, scan_frac=sf, scan_len=400)
        hot = hot_set(trace, cap)
        for cls in algos:
            c = _mk(cls, cap)
            r = replay(c, trace, sample_every=n // 10, hot=hot)
            rows.append(dict(scan_frac=sf, capacity=cap, algo=c.name,
                             miss_ratio=r["miss_ratio"],
                             popular_ratio=float(np.mean(r["popular_ratio_samples"]))))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp5_scan_pollution.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 6 — full benchmark grid across workloads and cache sizes
# ---------------------------------------------------------------------------
GRID_WORKLOADS = ["zipf0.6", "zipf0.8", "zipf1.0", "zipf1.2", "uniform",
                  "scan", "loop", "phase", "bursty"]
GRID_FRACS = (0.01, 0.1)


def benchmark_grid(n=100_000, m=20_000, seed=10, algos=None,
                   workload_names=None, fracs=GRID_FRACS,
                   outdir=None, tag="base"):
    algos = algos or BASE_ALGOS
    workload_names = workload_names or GRID_WORKLOADS
    rows = []
    for wname in workload_names:
        trace = W.build(wname, n, m, seed)
        for f in fracs:
            cap = max(1, int(m * f))
            hot = hot_set(trace, cap)
            for cls in algos:
                c = _mk(cls, cap)
                r = replay(c, trace, sample_every=n // 10, hot=hot)
                rows.append(dict(workload=wname, frac=f, capacity=cap,
                                 algo=c.name, miss_ratio=r["miss_ratio"],
                                 popular_ratio=float(np.mean(r["popular_ratio_samples"])),
                                 evictions=r["evictions"],
                                 ns_per_request=r["ns_per_request"]))
    df = pd.DataFrame(rows)
    # miss-ratio reduction from FIFO, computed per (workload, frac)
    fifo = df[df.algo == "FIFO"].set_index(["workload", "frac"])["miss_ratio"]
    df["mr_fifo"] = [fifo.loc[(w, f)] for w, f in zip(df.workload, df.frac)]
    df["mr_reduction_from_fifo"] = [miss_ratio_reduction(a, b) for a, b in
                                    zip(df.miss_ratio, df.mr_fifo)]
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp6_benchmark_grid_{tag}.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 7 — candidate improvement evaluation with repetitions
# ---------------------------------------------------------------------------
CANDIDATES = {
    "SIEVE": lambda cap: SIEVE(cap),
    "SIEVE-G": lambda cap: SIEVE_G(cap),
    "SIEVE-F": lambda cap: SIEVE_F(cap),
    "SIEVE-Seg": lambda cap: SIEVE_Seg(cap),
    "SIEVE-AR": lambda cap: SIEVE_AR(cap),
    "SIEVE-GAR": lambda cap: SIEVE_GAR(cap),
    "S3-FIFO": lambda cap: S3FIFO(cap),
    "LRU": lambda cap: LRU(cap),
    "ARC": lambda cap: ARC(cap),
}


def candidate_study(n=100_000, m=20_000, seeds=(11, 12, 13),
                    workload_names=None, fracs=(0.01, 0.1),
                    candidates=None, outdir=None):
    workload_names = workload_names or ["zipf0.8", "zipf1.0", "zipf1.2",
                                        "uniform", "scan", "loop", "phase",
                                        "bursty"]
    candidates = candidates or CANDIDATES
    rows = []
    for wname in workload_names:
        for seed in seeds:
            trace = W.build(wname, n, m, seed)
            for f in fracs:
                cap = max(1, int(m * f))
                for cname, factory in candidates.items():
                    c = factory(cap)
                    r = replay(c, trace)
                    rows.append(dict(workload=wname, seed=seed, frac=f,
                                     capacity=cap, algo=cname,
                                     miss_ratio=r["miss_ratio"],
                                     evictions=r["evictions"],
                                     ns_per_request=r["ns_per_request"]))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp7_candidates.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 8 — ablation of the selected variant's parameters
# ---------------------------------------------------------------------------
def ablation_ghost(n=100_000, m=20_000, seed=21, frac=0.01,
                   ratios=(0.25, 0.5, 1.0, 2.0, 4.0),
                   workload_names=("zipf1.0", "scan", "phase"), outdir=None):
    cap = max(1, int(m * frac))
    rows = []
    for wname in workload_names:
        trace = W.build(wname, n, m, seed)
        base = SIEVE(cap)
        r0 = replay(base, trace)
        rows.append(dict(workload=wname, ghost_ratio=0.0, algo="SIEVE",
                         miss_ratio=r0["miss_ratio"], evictions=r0["evictions"],
                         ns_per_request=r0["ns_per_request"]))
        for gr in ratios:
            c = SIEVE_G(cap, ghost_ratio=gr)
            r = replay(c, trace)
            rows.append(dict(workload=wname, ghost_ratio=gr, algo="SIEVE-G",
                             miss_ratio=r["miss_ratio"], evictions=r["evictions"],
                             ns_per_request=r["ns_per_request"]))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp8_ablation_ghost.csv", index=False)
    return df


def ablation_window(n=100_000, m=20_000, seed=22, frac=0.1,
                    betas=(1.15, 1.25, 1.35, 1.5, 2.0),
                    workload_names=("zipf1.0", "phase", "bursty"), outdir=None):
    cap = max(1, int(m * frac))
    rows = []
    for wname in workload_names:
        trace = W.build(wname, n, m, seed)
        base = SIEVE(cap)
        r0 = replay(base, trace)
        rows.append(dict(workload=wname, beta=0.0, algo="SIEVE",
                         miss_ratio=r0["miss_ratio"], resets=0))
        for b in betas:
            c = SIEVE_AR(cap, beta=b)
            r = replay(c, trace)
            rows.append(dict(workload=wname, beta=b, algo="SIEVE-AR",
                             miss_ratio=r["miss_ratio"], resets=c.resets))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp9_ablation_window.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 9 — byte miss ratio with per-object sizes
# ---------------------------------------------------------------------------
def byte_miss_ratio(n=150_000, m=20_000, seed=31, alpha=1.0,
                    fracs=(0.01, 0.1, 0.3), algos=None, outdir=None):
    algos = algos or [LRU, SIEVE, ARC, S3FIFO]
    trace = W.zipf_trace(n, m, alpha, seed)
    sizes = W.object_sizes(m, seed)
    rows = []
    for f in fracs:
        cap = max(1, int(m * f))
        for cls in algos:
            c = _mk(cls, cap)
            r = replay(c, trace, sizes=sizes)
            rows.append(dict(frac=f, capacity=cap, algo=c.name,
                             miss_ratio=r["miss_ratio"],
                             byte_miss_ratio=r["byte_miss_ratio"]))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp10_byte_miss_ratio.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Experiment 10 — cost per request (throughput proxy) and metadata overhead
# ---------------------------------------------------------------------------
def cost_per_request(n=200_000, m=20_000, seed=41, fracs=(0.01, 0.1),
                     algos=None, outdir=None):
    algos = algos or [FIFO, LRU, CLOCK, SIEVE, ARC, S3FIFO, SIEVE_G, SIEVE_AR]
    trace = W.zipf_trace(n, m, 1.0, seed)
    rows = []
    for f in fracs:
        cap = max(1, int(m * f))
        for cls in algos:
            c = _mk(cls, cap)
            r = replay(c, trace)
            rows.append(dict(frac=f, capacity=cap, algo=c.name,
                             ns_per_request=r["ns_per_request"],
                             miss_ratio=r["miss_ratio"],
                             evictions=r["evictions"],
                             evictions_per_request=r["evictions"] / r["requests"]))
    df = pd.DataFrame(rows)
    if outdir:
        _ensure(outdir)
        df.to_csv(f"{outdir}/exp11_cost_per_request.csv", index=False)
    return df


# ---------------------------------------------------------------------------
# Statistics helpers
# ---------------------------------------------------------------------------
def mean_ci(values, z=1.96):
    """Mean and 95% confidence half-width of the mean (normal approximation)."""
    v = np.asarray(values, dtype=float)
    if len(v) < 2:
        return float(v.mean()), 0.0
    return float(v.mean()), float(z * v.std(ddof=1) / np.sqrt(len(v)))


def paired_summary(df, a="SIEVE", b="LRU", key=("workload", "frac")):
    """Per-configuration comparison of two algorithms (relative mr change)."""
    p = df.pivot_table(index=list(key), columns="algo", values="miss_ratio")
    rel = (p[a] - p[b]) / p[b] * 100.0
    return rel.rename(f"pct_change_{a}_vs_{b}").reset_index()
