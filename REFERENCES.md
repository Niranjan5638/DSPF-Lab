# Source register and attribution

Every external source used in this project, what it was used for, and what credit it requires.
Accessed December 2026.

---

## S1 — The paper (primary source)

| Field | Value |
|---|---|
| Title | SIEVE is Simpler than LRU: an Efficient Turn-Key Eviction Algorithm for Web Caches |
| Authors | Yazhuo Zhang (Emory), Juncheng Yang (CMU), Yao Yue (Pelikan Foundation), Ymir Vigfusson (Emory & Keystrike), K. V. Rashmi (CMU) |
| Venue | 21st USENIX Symposium on Networked Systems Design and Implementation (NSDI '24), 16–18 April 2024, Santa Clara |
| Type | Peer-reviewed conference paper (18 pages) |
| URL | https://www.usenix.org/system/files/nsdi24-zhang-yazhuo.pdf |
| Local copy | `SIEVE_is_Simpler_than_LRU_-_an_Efficient_Turn-Key_Eviction_Algorithm_for_Web_Caches.pdf` (supplied with the project) |
| Used for | The algorithm (Algorithm 1), the datasets table (Table 1), the code/metadata table (Table 3), the experimental methodology (§4), the mechanism analysis (§5), the scan warning (§7.2), and all paper-reported numbers quoted in the report and slides |
| Attribution | Quoted values are labelled "paper-reported" everywhere. The algorithm is re-implemented from the published pseudocode, not copied from code |
| Licence | © USENIX Association; the paper text is quoted for academic purposes only |

## S2 — Reference implementation (verification only)

| Field | Value |
|---|---|
| Title | NSDI24-SIEVE: the repository for the NSDI '24 paper (simulator snapshot of libCacheSim, traces, prototypes) |
| Author / organisation | cacheMon (Yazhuo Zhang, Juncheng Yang et al.) |
| Type | Source repository |
| URL | https://github.com/cacheMon/NSDI24-SIEVE |
| Version inspected | `main` branch, shallow clone, December 2026 |
| Licence | Apache License 2.0 |
| Used for | Reading `libCacheSim/libCacheSim/cache/eviction/Sieve.c` to confirm three details the paper leaves implicit: the hand starts at the tail when null, the search wraps to the tail past the head, and the hand is set to `obj->queue.prev` after an eviction |
| Attribution | **No code was copied.** The Python implementation is original and was validated against a transcription of the paper's pseudocode, not against this file |

## S3 — Project documentation site

| Field | Value |
|---|---|
| Title | SIEVE: an Efficient Turn-Key Eviction Algorithm for Web Caches (project website) |
| Author | cacheMon |
| Type | Documentation |
| URL | https://cachemon.github.io/SIEVE-website/ |
| Used for | Confirming the public description of the algorithm ("a hit sets one bit", "the hand sifts", "survivors stay put") |

## S4 — Simulator named by the paper

| Field | Value |
|---|---|
| Title | libCacheSim — a high-performance cache simulator and library |
| Author | cacheMon |
| Type | Software |
| URL | https://github.com/cacheMon/libCacheSim |
| Licence | Apache-2.0 |
| Used for | Named as the paper's simulation platform. **Not run** in this project: a C++ build with the production traces was out of scope for the environment |

## S5 — S3-FIFO (baseline)

| Field | Value |
|---|---|
| Title | FIFO Queues are All You Need for Cache Eviction |
| Authors | Juncheng Yang, Yazhuo Zhang, Ziyue Qiu, Yao Yue, K. V. Rashmi |
| Venue | ACM SOSP 2023 |
| Used for | Implemented as an external state-of-the-art baseline (`S3FIFO` in `core.py`); its small/main/ghost structure also informs the rejected candidate SIEVE-Seg |
| Attribution | Implemented from the published description; cited in the report and slides |

## S6 — ARC (baseline)

| Field | Value |
|---|---|
| Title | ARC: A Self-Tuning, Low Overhead Replacement Cache |
| Authors | Nimrod Megiddo, Dharmendra S. Modha |
| Venue | USENIX FAST 2003 |
| Used for | Implemented as the main state-of-the-art baseline (`ARC` in `core.py`), with full-size ghost lists and the published replace rule |

## S7 — CLOCK / Second Chance / FIFO-Reinsertion (baseline)

| Field | Value |
|---|---|
| Title | A Paging Experiment with the Multics System |
| Author | Fernando J. Corbato |
| Year | 1969 |
| Used for | Implemented as `CLOCK`; the paper treats CLOCK, Second Chance and FIFO-Reinsertion as one algorithm, which this project follows |

## S8 — 2Q and LIRS (discussed, not implemented)

| Field | Value |
|---|---|
| 2Q | T. Johnson, D. Shasha, *2Q: A Low Overhead High Performance Buffer Management Replacement Algorithm*, VLDB 1994 |
| LIRS | S. Jiang, X. Zhang, *LIRS: An Efficient Low Inter-reference Recency Set Replacement Policy*, ACM SIGMETRICS 2002 |
| Used for | Discussed as related work and as algorithms the paper compares against; not implemented, which is stated wherever a comparison with them would otherwise be implied |

## S9 — Belady's optimal algorithm (upper bound only)

| Field | Value |
|---|---|
| Title | A Study of Replacement Algorithms for a Virtual-Storage Computer |
| Author | L. A. Belady |
| Year | 1966 (IBM Systems Journal) |
| Used for | Discussed as the offline optimum. The paper's Belady experiment (its Fig. 12c) was **not** reproduced |

## S10 — Tooling documentation

| Tool | Used for | Reference |
|---|---|---|
| NumPy | trace generation, statistics | https://numpy.org/doc/ |
| pandas | tidy result tables, CSV output | https://pandas.pydata.org/docs/ |
| Matplotlib | all figures | https://matplotlib.org/stable/ |
| nbformat / nbconvert / ipykernel | notebook construction and execution | https://nbconvert.readthedocs.io/ |
| python-pptx | slide deck | https://python-pptx.readthedocs.io/ |
| TeX Live / pdfLaTeX | report typesetting | https://www.tug.org/texlive/ |

---

## Datasets: what was used and what was not

| Dataset | Status in this project |
|---|---|
| CDN 1 (1,273 traces, proprietary) | **Not used** — proprietary, not public |
| CDN 2 (219 traces, proprietary) | **Not used** — proprietary, not public |
| Tencent Photo (2 traces) | **Not used** — hundreds of GB, beyond the environment's disk and download budget |
| Wiki CDN (3 traces) | **Not used** — same reason |
| Twitter KV (54 traces) | **Not used** — same reason |
| Meta KV (5 traces), Meta CDN (3 traces) | **Not used** — same reason |
| Synthetic traces (this project) | **Used for every measurement** — generated by `src/sievesim/workloads.py`, deterministic from seeds, free to reuse with attribution |

## Statement on reused material

* No figure, table or paragraph of the paper is reproduced in this project's deliverables.
* No source code was copied from the reference repository or from libCacheSim.
* All figures in the report and deck were generated by this project's code from this project's data.
* The paper's reported numbers appear only as clearly labelled quotations for comparison.

## AI assistance

The implementation, experiments, figures, notebooks, presentation and report were produced with the
assistance of an AI research assistant operating inside the project environment, under the author's
direction, in line with the institutional disclosure requirement. All experimental numbers are
generated by the submitted code and archived as CSV files.
