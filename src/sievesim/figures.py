"""
sieveevict.figures — consistent, publication-quality plots for the project.

Every figure is written as a PNG at 160 dpi with a title, labelled axes,
units, a legend and a caption-friendly docstring, as required by the project
brief.
"""

from __future__ import annotations

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# A small, colour-blind-safe palette used consistently everywhere.
PALETTE = {
    "FIFO": "#9aa0a6",
    "LRU": "#d1495b",
    "CLOCK": "#edae49",
    "SIEVE": "#00798c",
    "SIEVE-G": "#2e86ab",
    "SIEVE-F": "#5c946e",
    "SIEVE-Seg": "#8e6c88",
    "SIEVE-AR": "#b56576",
    "SIEVE-GAR": "#9d4edd",
    "ARC": "#6d597a",
    "LFU": "#355070",
    "S3-FIFO": "#4c956c",
}
MARKERS = {"FIFO": "s", "LRU": "o", "CLOCK": "^", "SIEVE": "D", "ARC": "v",
           "LFU": "P", "S3-FIFO": "X", "SIEVE-G": "o", "SIEVE-F": "^",
           "SIEVE-Seg": "s", "SIEVE-AR": "D"}

plt.rcParams.update({
    "figure.dpi": 160,
    "savefig.dpi": 160,
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": ":",
    "legend.frameon": False,
    "figure.autolayout": True,
})


def _style(ax, xlabel, ylabel, title):
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(loc="best", fontsize=8)


def _save(fig, path):
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def line_by_algo(df, x, y, xlabel, ylabel, title, path=None, logx=False):
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for algo, g in df.groupby("algo"):
        g = g.sort_values(x)
        ax.plot(g[x], g[y], marker=MARKERS.get(algo, "o"), ms=4, lw=1.6,
                label=algo, color=PALETTE.get(algo))
    if logx:
        ax.set_xscale("log")
    _style(ax, xlabel, ylabel, title)
    return _save(fig, path)


def bars_by_algo(df, xcol, ycol, xlabel, ylabel, title, path=None, ylim=None):
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    piv = df.pivot_table(index=xcol, columns="algo", values=ycol)
    piv.plot(kind="bar", ax=ax, color=[PALETTE.get(c, "#666") for c in piv.columns],
             width=0.8, edgecolor="none")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(fontsize=8, ncol=2)
    if ylim:
        ax.set_ylim(*ylim)
    plt.xticks(rotation=0)
    return _save(fig, path)


def grid_lines(df, x, y, row, col, xlabel, ylabel, title, path=None):
    """Small multiples: one panel per workload, lines per algorithm."""
    works = list(df[row].unique())
    ncol = min(3, len(works))
    nrow = (len(works) + ncol - 1) // ncol
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.0 * ncol, 3.1 * nrow),
                             squeeze=False)
    for ax, w in zip(axes.ravel(), works):
        sub = df[df[row] == w]
        for algo, g in sub.groupby("algo"):
            g = g.sort_values(x)
            ax.plot(g[x], g[y], marker=MARKERS.get(algo, "o"), ms=4, lw=1.5,
                    label=algo, color=PALETTE.get(algo))
        ax.set_title(f"workload: {w}", fontsize=9)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(alpha=0.3, ls=":")
    for ax in axes.ravel()[len(works):]:
        ax.axis("off")
    handles, labels = axes.ravel()[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=6, fontsize=8,
               frameon=False)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    return _save(fig, path)


def interval_miss_ratio(df, x, y, xlabel, ylabel, title, path=None, vline=None):
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for algo, g in df.groupby("algo"):
        g = g.sort_values(x)
        ax.plot(g[x], g[y], lw=1.6, label=algo, color=PALETTE.get(algo))
    if vline is not None:
        ax.axvline(vline, color="k", ls="--", lw=1, alpha=0.6)
    _style(ax, xlabel, ylabel, title)
    return _save(fig, path)


def grouped_bars_with_error(df, xcol, ycol, errcol, xlabel, ylabel, title, path=None):
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    piv = df.pivot_table(index=xcol, columns="algo", values=ycol)
    err = df.pivot_table(index=xcol, columns="algo", values=errcol).reindex_like(piv)
    piv.plot(kind="bar", yerr=err, ax=ax, capsize=2, width=0.8,
             color=[PALETTE.get(c, "#666") for c in piv.columns], edgecolor="none")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(fontsize=8, ncol=2)
    plt.xticks(rotation=0)
    return _save(fig, path)
