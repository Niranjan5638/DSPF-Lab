# SIEVE — Reproduction, Independent Evaluation and Improvement

A complete research project on the paper **“SIEVE is Simpler than LRU: an Efficient Turn-Key
Eviction Algorithm for Web Caches”** (Zhang, Yang, Yue, Vigfusson, Rashmi — USENIX NSDI 2024),
built for the *Data Structures and Programming Fundamentals* course, MTech in Artificial
Intelligence (first year).

The project reconstructs SIEVE in Python, proves the reconstruction faithful against the paper's
pseudocode, reproduces the experiments the environment allows, builds an independent simulation that
exposes a real weakness, and proposes, implements and evaluates an improvement (**SIEVE-G**, a
ghost-assisted admission filter).

---

## 1. Project overview

| Item | Detail |
|---|---|
| Paper reproduced | *SIEVE is Simpler than LRU*, NSDI '24 |
| Author | Niranjan Rao |
| Environment | Indus by Sarvam AI sandbox: Debian 12, Python 3.12, single CPU core, no GPU |
| Original artefacts used | `github.com/cacheMon/NSDI24-SIEVE` (Apache-2.0), read only for verification |
| Reproduction tier achieved | Tier 2 (close) for the paper's synthetic experiments, Tier 3 (approximation) for the workload grid; the production-trace experiments are **not** reproducible here (see §14) |

## 2. Research objectives

1. Understand the paper: motivation, algorithm, data structures, complexity, methodology, limits.
2. Reconstruct SIEVE faithfully in Python with an explicit pseudocode-to-code mapping.
3. Validate the reconstruction independently (request-by-request against a naive transcription).
4. Reproduce the paper's experiments at the highest tier the environment permits, and label the tier.
5. Build an independent simulation and identify a limitation from measured evidence.
6. Propose, implement and evaluate candidate improvements; select one on evidence.
7. Deliver a report, two executed notebooks, a slide deck, result files and documentation.

## 3. Directory structure

```
SIEVE_Research_Project/
├── SIEVE_Research_Report.pdf            37-page report
├── SIEVE_Research_Presentation.pptx     15-slide deck, DSPF 8-section format, IIIT Bhopal branding,
│                                        WCAG-AA contrast (lowest text/background ratio 6.1:1)
├── SIEVE_Original_Implementation.ipynb  reconstruction + validation + reproduction (E1–E6)
├── SIEVE_Improved_Implementation.ipynb  gap analysis + candidates + benchmarking (E7–E11)
├── SIEVE_Experimental_Results/
│   ├── exp1_miss_ratio_vs_size.csv
│   ├── exp2_skew_sensitivity.csv
│   ├── exp3_hand_movement.csv
│   ├── exp4_phase_change.csv
│   ├── exp5_scan_pollution.csv
│   ├── exp6_benchmark_grid_base.csv
│   ├── exp7_candidates.csv
│   ├── exp8_ablation_ghost.csv
│   ├── exp9_ablation_window.csv
│   ├── exp10_byte_miss_ratio.csv
│   ├── exp11_cost_per_request.csv
│   ├── cost_and_metadata.csv
│   ├── statistical_tests.csv
│   ├── published_vs_reproduced.csv
│   └── figures/                         nine PNG figures (fig_r1…fig_r8, fig_i1)
├── src/sievesim/                        the simulator package
│   ├── core.py                          FIFO, LRU, CLOCK, SIEVE, LFU, ARC, S3-FIFO
│   ├── variants.py                      SIEVE-G, SIEVE-F, SIEVE-Seg, SIEVE-AR, SIEVE-GAR
│   ├── workloads.py                     synthetic trace generators
│   ├── simulate.py                      replay driver and metrics
│   ├── experiments.py                   one function per experiment
│   └── figures.py                       plotting helpers
├── tests/test_algorithms.py             11 validation groups
├── build/                               the scripts that generate the notebooks, deck and report
├── README.md                            this file
├── REFERENCES.md                        full source register
└── requirements.txt
```

## 4. Software requirements

* Python 3.12 (3.10+ works)
* `numpy`, `pandas`, `matplotlib` — simulation and figures
* `nbformat`, `nbconvert`, `ipykernel` — to execute the notebooks
* `python-pptx` — only to rebuild the slide deck
* `pdflatex` (TeX Live) — only to rebuild the report

## 5. Python version

3.12. The versions actually used to produce the results:

```
numpy 2.5.5 | pandas 3.1.2 | matplotlib 3.11.2 | nbformat 7.17.2 | python-pptx 1.0.2
```

## 6. Installation

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
```

## 7. Dependency installation

```bash
pip install -r requirements.txt
```

No GPU, no external service and no network access are required to reproduce the results.

## 8. Notebook execution order

The two notebooks are independent (each embeds the full source), but the intended order is:

1. `SIEVE_Original_Implementation.ipynb` — reconstruction, tests, experiments E1–E6.
2. `SIEVE_Improved_Implementation.ipynb` — gap analysis, candidates, ablations, E7–E11.

```bash
jupyter nbconvert --to notebook --execute --inplace SIEVE_Original_Implementation.ipynb
jupyter nbconvert --to notebook --execute --inplace SIEVE_Improved_Implementation.ipynb
```

Each notebook takes about **2 minutes** on one core and writes its CSV and PNG outputs into
`SIEVE_Experimental_Results/`.

## 9. Dataset acquisition

**No external dataset is needed.** All traces are generated deterministically from the workload
generators in `src/sievesim/workloads.py` (Zipfian, uniform, scan, loop, phase change, bursty, plus
log-normal object sizes). Seeds are fixed in every experiment function and recorded in the CSVs.

The paper's own traces (1,559 traces, 247 billion requests, hundreds of GB to TB, two of them
proprietary) are **not** used: they cannot be downloaded into this environment. See §14.

## 10. Running the experiments without notebooks

```bash
python -c "
from sievesim import experiments as E
E.miss_ratio_vs_size(outdir='SIEVE_Experimental_Results')
"
```

Every experiment is a function in `src/sievesim/experiments.py` that returns a tidy DataFrame and
optionally writes a CSV. Add `src` to `PYTHONPATH` (or run from the project root, where the package is
importable as `sievesim` if `src` is on the path).

## 11. Reproducibility information

* All randomness comes from `numpy.random.default_rng(seed)` with explicit seeds per experiment.
* Trace lengths, object counts, cache sizes and algorithm parameters are arguments with defaults, all
  printed by the notebooks.
* Three seeds per configuration are used wherever a conclusion depends on a difference smaller than a
  few percent (E7 and the statistical tests).
* Each CSV row carries the workload, the capacity, the algorithm and the metric, so any figure can be
  regenerated from the CSV alone.

## 12. Regenerating graphs and tables

* Figures: the plotting functions live in `src/sievesim/figures.py`; the notebooks call them and save
  PNGs into `SIEVE_Experimental_Results/figures/`.
* Tables in the report are transcriptions of specific CSV files; the report states the source file in
  every table caption.
* To rebuild the deck: `python build/make_deck.py` (requires `python-pptx`). It needs the
  institute logo at `/scratch/work/logos/logo_b.png` — see §15 for its source.
* To rebuild the notebooks from the package sources: `python build/make_notebooks.py`, then execute
  them with the `nbconvert` commands above.
* To rebuild the report: `cd build/report && pdflatex main.tex` twice.

## 13. How to interpret the results

* **Miss ratio** — fraction of requests that miss. Lower is better. Only *relative* comparisons between
  algorithms on the *same* trace are meaningful; absolute values depend on the synthetic workload.
* **Popular-object ratio** — fraction of the cache holding the $C$ most requested objects of the trace.
  Measures whether a policy keeps the *right* objects.
* **Miss-ratio reduction from FIFO** — the paper's metric, `(mr_FIFO − mr_algo)/mr_FIFO` when the
  algorithm is better and `(mr_FIFO − mr_algo)/mr_algo` otherwise; range $[-1, 1]$.
* **ns/request** — Python wall-clock per request. A *relative* cost, not a throughput claim.
* **Tiers** — Tier 1 = same data and setup, Tier 2 = same method with a substitute trace,
  Tier 3 = controlled approximation of the claim.

Headline results (all measured, all reproducible from the CSVs):

| Result | Value |
|---|---|
| Faithfulness of the reconstruction | 35,000 requests identical to the naive transcription of Algorithm 1 |
| SIEVE vs FIFO, mean miss-ratio reduction (18 synthetic configs) | 14.3 % (CLOCK: 8.3 %) |
| SIEVE popular-object ratio vs LRU at a 10 % cache | 0.683 vs 0.481 |
| Hand in the top quarter of the queue | 76.7 % of sampled time |
| SIEVE losses vs LRU | bursty +15.9 %, phase +15.8 % (both at a 10 % cache) |
| SIEVE-G mean improvement over SIEVE (16 configs × 3 seeds) | −3.20 % (paired t = −4.92, p = 1.0e−5) |
| SIEVE-G on bursty / phase at a 10 % cache | −16.2 % / −17.4 % |
| SIEVE-G cost | +31–36 % Python CPU per request, zero extra per-object metadata |

## 14. Known limitations

1. **No production traces.** The paper's §4.2 results (1,559 traces) and §4.3 throughput results are not
   reproduced. All efficiency results here are on synthetic traces that follow the paper's description
   of web traffic.
2. **SIEVE did not beat ARC here.** On stationary synthetic Zipf, ARC is 0.3–1.8 % better on most
   configurations and SIEVE is best on 0 of 18 grid configurations (a perfect LFU wins 12, ARC 6). This
   is reported as a bounded disagreement, not as a refutation.
3. **The scan claim did not reproduce.** One-off scans did not hurt SIEVE relative to LRU; the paper's
   block-cache warning needs re-scanned ranges, which the `loop` workload approximates only roughly.
4. **Python timing only.** No throughput or scalability measurement; the paper's CacheLib numbers remain
   the authority on that axis.
5. **One ghost design.** FIFO, id-only ghosts were tested; counting or Bloom-filter ghosts were not.
6. **Two parameters in the family.** SIEVE-G has one (ghost size); SIEVE-AR/GAR add a second.

## 15. Attribution and licensing

* The SIEVE algorithm, its pseudocode, its datasets table and its reported numbers belong to the paper's
  authors (USENIX NSDI '24). They are quoted and cited, never presented as this project's results.
* The reference implementation `cacheMon/NSDI24-SIEVE` is Apache-2.0. It was **read** to verify the
  hand's initialisation and wrap-around; **no code was copied**. The Python implementation in
  `src/sievesim/` is original.
* S3-FIFO (SOSP '23), ARC (FAST '03), CLOCK/Second Chance and 2Q are implemented from their published
  descriptions for use as baselines; they are cited in `REFERENCES.md`.
* All synthetic traces are generated by this project's own code and are free to reuse with attribution.
* The IIIT Bhopal logo used in the deck was downloaded from the institute's own website
  (`iiitbhopal.ac.in/assets/images/logo.png`) on 11 December 2026 and is used only to identify the
  institute in a course presentation. It is the institute's mark, not this project's.
* The presentation follows the course format prescribed for DSPF: Introduction, Baseline Paper,
  Research Motivation, Proposed Methodology, Improvements, Experimental Results, Conclusion,
  Future Work. Every content slide carries the section number out of eight.
* See `REFERENCES.md` for the full register with URLs, dates and licences.
* **AI assistance** is disclosed: the implementation, experiments, figures, notebooks, slides and
  report were produced with an AI research assistant working inside the project environment, under the
  author's direction. Every number is generated by the submitted code.
