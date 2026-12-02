# The Beale Papers (`1885`) — GPU Supercomputing, Forensic Statistics & Geospatial Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24737168.svg)](https://doi.org/10.5281/zenodo.24737168)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B%20(Zero%20Deps)-blue.svg)](pyproject.toml)
[![GPU Engine](https://img.shields.io/badge/GPU-Rust%20%2B%20wgpu%20%7C%20PyOpenCL%20%7C%20NVIDIA%20L40S-orange.svg)](labs/legacy_scripts_gpu_rust_phases/README.md)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--7781--9018-brightgreen.svg)](https://orcid.org/0009-0009-7781-9018)
[![License: MIT](https://img.shields.io/badge/Code%20License-MIT-green.svg)](LICENSE)

> **Author:** Aramis Batista *(Computer Science Engineer · Independent Computational Researcher / Shelso Enterprises LLC · Miami, FL, USA)*  
> **ORCID:** [0009-0009-7781-9018](https://orcid.org/0009-0009-7781-9018) · **Zenodo DOI:** [10.5281/zenodo.24737168](https://doi.org/10.5281/zenodo.24737168) · **Contact:** `contact@shelso.com`  
> **Academic Preprint:** [`paper_cryptologia/MANUSCRIPT_CRYPTOLOGIA_EN.md`](paper_cryptologia/MANUSCRIPT_CRYPTOLOGIA_EN.md)

A self-contained, zero-dependency, end-to-end reproducible computational research platform auditing the **1885 Beale Papers** (*Lynchburg, Virginia*). This repository unifies:
1. **Primary-Source Reconstruction:** Page-by-page programmatic transcription of the original 23-page `1885` facsimile (`data/manuscripts/TheBealePapers_1885.pdf`), preserving every typesetting miscount and pagination boundary (`src/ward_1885_pamphlet.py`).
2. **High-Performance GPU Cryptanalysis (`> 50.43 Billion` Executed Configurations):** Ten engine generations (`PyOpenCL`, `Rust + wgpu/WGSL` compute shaders, Dual-GPU AMD Navi 10, and `Modal Cloud NVIDIA L40S`) alongside a calibrated historical NLP scorer (`456,976` `log10`-quadgrams + exact non-overlapping Dynamic Programming word segmentation in `src/english_fitness.py`).
3. **Rigorous Statistical QA & Null-Model Controls (`> 8.41 Million` Deterministic & Monte Carlo Evaluations):** Systematic elimination of algorithmic confirmation bias across `54` historical/Masonic/liturgical key texts, composite ciphers, grilles, and free-quadrant surveyor routes.
4. **Forensic Document Dating & Cartometric GIS Resection:** Reproducible empirical proofs establishing both **(a)** the post-`1885` typographical and ocular composition of the uncracked ciphers, and **(b)** the underlying surveying-pole cartometric construction of `CIPHER_1` on `1820–1864` *Bedford County* maps.

---

## Key Empirical Findings (100% Reproducible via CLI)

| Forensic / Geodesic Dimension | Quantitative Result | Null-Control Benchmark | Verification Script |
| :--- | :--- | :--- | :--- |
| **1. Causal Dating via `1885` Typesetting Miscounts** | `5` typesetting errors unique to Ward's `1885` print (`+1` at `#155`, duplicate `(480)`, `-1` at `250/640/680`) **simultaneously repair** `4` alphabetical runs in `CIPHER_1` (including the 17-char `ABCDEFGHIIJKLMMNO` run) that break on the authentic `1776` Declaration. | **`p < 0.00002`** (`0 / 50,000` MC permutations reach run `>= 17` or `>= 39` chars in runs `>= 10`) | `python3 experiments/07_forensics_and_stylometry/track7_forensic_synthesis.py` |
| **2. The `governments (816)` Pagination Cutoff** | Ward stopped printing parenthetical word markers right after word `(816)` (`max(CIPHER_2) = 811` except `1005` for `'X'`). Despite `817..1312` comprising `37.8%` of the Declaration, **`92.1%` of `CIPHER_1`** and **`96.9%` of `CIPHER_3`** halt at `<= 816`. | Same-page persistence **`z = +3.34`** (`C1`) and **`z = +12.58`** (`C3`) vs. **`z = +1.39`** in authentic `C2` (`5,000` MC) | `python3 experiments/04_composite_ciphers_and_grilles/front1_3_4_suite.py` |
| **3. Homophonic Singleton Bias (`C1`) & `31` Eye-Scan Cycles (`C3`)** | `CIPHER_1` inflates singletons to **`32.6%`** (`IC = 0.00323`, Pearson **`r = +0.962`** with raw DOI initials: `T = 19.0%`, `E = 3.9%`). `CIPHER_3` exhibits `61.3%` ascending steps (`Z = +9.68`) across `31` page scans, with `10/22` peaks bouncing off lines 1–2 of Page 18 (`307..328`). | Real homophonic `C2`-law English (`200x` MC): **`7.5%–10.0%`** singletons. Page-18 top-line bounce: **`p = 8.66e-8`** | `python3 experiments/07_forensics_and_stylometry/track8_blindspot_audit.py` & `python3 experiments/02_statistical_analysis/test_cipher3_cycles_vs_eyescan_simulator.py` |
| **4. Surveying-Pole Resection & `1820–1864` Map Projection (`C1`)** | The paragraph-boundary precursors `{70, 71, 72}` (*"the separation. We"*) exclusively precede `4` four-digit markers at offset `-2` (`[1701, 1317, 1164, 1300]`, **`p = 1.3e-8`**). Evaluated as Virginia surveying `poles` (`16.5 ft`), `6` primary Bedford landmarks converge within **`RMS_5 = 2.43 poles` (`40.1 ft`)** onto the **`Clayton`** mountain hollow (`37.41285° N, -79.66610° W`) on the `1820–1826` Wood/Böÿe and `1864` Confederate Gilmer maps (`CGB 9:678` / `1777` `William Buford` line). `USGS 3DEP` viewshed (`0/6` visible from hollow floor) proves divider-and-protractor map measurement. | Spatial MC (`20,000` trials across `160 sq mi`): **`p = 0.00335`**; combined positional + spatial **`p < 1e-9`** | `python3 experiments/06_cartography_and_routes/solve_enclave_a_short_range_and_1820_maps.py` & `python3 experiments/06_cartography_and_routes/test_geomagnetic_1820_1885_snellius.py` |
| **5. Stylometric & Lexicographic Attribution** | `Burrows's Delta` over the `40` top function words places the `1822` Beale letters closest to editor **J.B. Ward (`Delta = 0.8141`)** vs. `1800–1823` Virginia contemporaries (`1.155–1.286`), reinforced by the post-`1834` Mexican-Texan loanword `"stampeding"` in the `Jan 4, 1822` letter. | Closest match across 7-corpus attribution matrix | `python3 experiments/07_forensics_and_stylometry/track7_forensic_synthesis.py` |

---

## System & Engineering Architecture

```text
beale-papers-forensic-audit/
├── src/                                    # Core Canonical Data & Calibrated NLP Judge (Zero External Deps)
│   ├── data_beale.py                       # Verified C1 (520), C2 (761), C3 (618) & Standard DOI (1,320 words)
│   ├── ward_1885_pamphlet.py               # Exact 1885 pamphlet reconstruction, WARD_DOI (1,312) & 29 C1 lines
│   └── english_fitness.py                  # 456,976 log10-quadgrams + Exact DP Word-Segmentation Judge
├── data/                                   # Curated Primary Sources, Corpora & Geospatial Layers (~9.8 MB)
│   ├── manuscripts/TheBealePapers_1885.pdf # Original 23-page 1885 Lynchburg facsimile
│   ├── corpora/                            # 43 curated 18th–19th c. historical, Virginia Masonic & BCP texts
│   ├── models/quadgram_model_v1.json       # Precomputed historical English log10-quadgram table
│   └── processed/                          # USGS 3DEP 1m LiDAR, 1777–1855 Grant polygons, NOAA gufm1, SSURGO & maps
├── experiments/                            # 46 Reproducible Python Analytical & Forensic Suites
│   ├── 01_initial_prototype/               # Simulated Annealing transposition solver & initial heuristics
│   ├── 02_statistical_analysis/            # Cross-cipher correlations, Gillogly window & C3 eye-scan simulator
│   ├── 03_book_ciphers/                    # Multi-rule & sliding-window sweeps (>1.34M evaluations)
│   ├── 04_composite_ciphers_and_grilles/   # Two-stage ciphers, grilles, knight's tour, primes & (816) pagination
│   ├── 05_markers_blocks_and_runs/         # >1312 marker surgeries, block-parity keys & RLE runs (>5.28M tests)
│   ├── 06_cartography_and_routes/          # 19th-c. meridians, poles resection, 1820/1864 GIS, LiDAR & gufm1
│   └── 07_forensics_and_stylometry/        # 1885 typesetting causality, homophonic MC & Burrows's Delta
├── labs/legacy_scripts_gpu_rust_phases/    # High-Performance GPU Laboratory (Phases 1–37b, >50.4B configs)
│   ├── 02_python_opencl_tui_v3_v8/         # PyOpenCL Vigenère brute-force kernels (~1.0B combinations)
│   ├── 03_python_opencl_qwer_v2_v5/        # Async GPU-TCP-CPU pipeline & multi-process analyzers
│   ├── 04_rust_wgpu_multiverse_v6_v9/      # Rust 2021 + wgpu/WGSL compute shaders + Tokio/Axum (~79M comb/s)
│   └── 05_rust_v10_ultimate_phases_12_37b/ # Zero-copy binary cache, Dual-GPU Navi 10 (44.33B) & Modal L40S Cloud
└── paper_cryptologia/                      # Academic Preprint & Reproducibility Manifest
    └── MANUSCRIPT_CRYPTOLOGIA_EN.md        # Full English research article
```

---

## Quickstart (Zero Dependencies — Standard Python `>= 3.10`)

Every analytical, statistical, forensic, and geospatial suite in `src/` and `experiments/` runs out of the box using **only the Python Standard Library** (automatic path resolution via `experiments/_paths.py`):

```bash
# 1. Verify the NLP judge calibration (z = +30.0 on authentic Cipher 2) & 1885 pamphlet reconstruction
python3 src/english_fitness.py
python3 src/ward_1885_pamphlet.py

# 2. Run the 1885 typographical causality test, Burrows's Delta stylometry & homophonic singleton audit
python3 experiments/07_forensics_and_stylometry/track7_forensic_synthesis.py
python3 experiments/07_forensics_and_stylometry/track8_blindspot_audit.py

# 3. Run the (816) pagination boundary & Cipher 3 31-cycle eye-scan stochastic simulator
python3 experiments/04_composite_ciphers_and_grilles/front1_3_4_suite.py
python3 experiments/02_statistical_analysis/test_cipher3_cycles_vs_eyescan_simulator.py

# 4. Run the 6-landmark surveying-pole resection, 1820–1864 map projection & USGS 3DEP viewshed audit
python3 experiments/06_cartography_and_routes/solve_enclave_a_short_range_and_1820_maps.py
python3 experiments/06_cartography_and_routes/test_geomagnetic_1820_1885_snellius.py
```

---

## Citation, Disclosure & Contact

* **Author:** Aramis Batista — *B.S. in Computer Science Engineering · Independent Computational Researcher / Founder at Shelso Enterprises LLC (Miami, FL, USA)*
* **ORCID:** [https://orcid.org/0009-0009-7781-9018](https://orcid.org/0009-0009-7781-9018)
* **Zenodo Archival DOI:** [https://doi.org/10.5281/zenodo.24737168](https://doi.org/10.5281/zenodo.24737168) (`10.5281/zenodo.24737168`)
* **Correspondence:** `contact@shelso.com`
* **Funding & Disclosure:** Conducted independently with no external funding; neither the author nor Shelso Enterprises LLC holds any commercial or financial interest related to the subject matter or findings of this study.
* **Citation:** Please see [`CITATION.cff`](CITATION.cff) or cite the preprint in [`paper_cryptologia/MANUSCRIPT_CRYPTOLOGIA_EN.md`](paper_cryptologia/MANUSCRIPT_CRYPTOLOGIA_EN.md).
