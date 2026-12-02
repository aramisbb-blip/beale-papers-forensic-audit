# Legacy Computational Laboratory (`0004`): GPU Engines, Rust/`wgpu`, Cloud `L40S`, and Phases 1–37b

This directory chronologically and modularly organizes the legacy computational laboratory (`0004`) whose empirical closure is summarized in **Section 2.2** of [`MANUSCRIPT_CRYPTOLOGIA_EN.md`](../../paper_cryptologia/MANUSCRIPT_CRYPTOLOGIA_EN.md). Across ten engine generations (`v1` through `v10`) and `37` investigative phases, this laboratory executed **over `50,430,000,000` (`50.43` billion) genuine GPU evaluations**, in addition to parameterizing a cloud quartic brute-force kernel for a one-trillion (`1.004 x 10^12`) key space.

---

## Chronological Laboratory Structure

```text
labs/legacy_scripts_gpu_rust_phases/
├── historical_docs/                              # Global project indices and evolution logs (v1–v9)
│   ├── PROJECT_INDEX.md
│   ├── VERSION_HISTORY.md
│   └── INVESTIGATION_LOG.md
├── 01_python_relational_and_archives/            # Phases 1–2: Algebraic differences and 1822 archives
│   ├── 01_differential_scripts/                  # 81 exploratory Python scripts & outputs (C1–C3, skips, sums)
│   └── 02_lynchburg_1822_archives/               # Lynchburg Watering Committee minutes & rolls (Nov. 1822)
├── 02_python_opencl_tui_v3_v8/                   # Phase 3: PyOpenCL Vigenère GPU brute-force with TUI
├── 03_python_opencl_qwer_v2_v5/                  # Phases 4–8: GPU-Buffer-CPU pipeline, BSRAA & QWER suite
├── 04_rust_wgpu_multiverse_v6_v9/                # Phases 9–11: Native rewrite in Rust + wgpu / WGSL
│   ├── src/                                      # 12-pass WebGPU engine (Multiverse / Fuzzy Pulse)
│   ├── docs/                                     # Architecture specifications v6–v8.5
│   └── analysis_scripts/                         # 17 auxiliary triage and lexicon scripts
└── 05_rust_v10_ultimate_phases_12_37b/           # Phases 12–37b: Cache-First architecture, Dual-GPU & Cloud L40S
    ├── src/                                      # WGSL shaders & binaries (dual_gpu_attack, cloud_attack, bruteforce_attack)
    ├── scripts/                                  # 199 scripts organized into 5 thematic phase subfolders
    │   ├── phase_12_13_dictionaries_and_keys/
    │   ├── phase_14_15_grilles_and_sync/
    │   ├── phase_16_ultra_protocol_and_c3/
    │   ├── phase_17_36_bird_wing_symmetry/
    │   └── phase_37_cloud_and_bruteforce/
    ├── docs/                                     # 57 technical reports organized by research stage
    │   ├── general_compendiums_and_reports/
    │   ├── phases_13_16_ultra_and_c3_manifest/
    │   ├── phases_28_36_bird_symmetry/
    │   ├── phase_37_cloud_l40s_and_bruteforce/
    │   └── beale_papers/
    └── data/                                     # Curated ciphers & apostrophe-free dictionaries (runtime .bin caches, logs/ & SQLite results/ are gitignored)
```

---

## Audited Volume of Evaluated Combinations

| Stage / Engine | Architecture | Executed Combinations / Space | Measured Throughput |
| :--- | :--- | :---: | :--- |
| **`V3` Brute Force ([`02_python_opencl_tui_v3_v8`](./02_python_opencl_tui_v3_v8/))** | Python + `PyOpenCL` (ranges `1..476`, key lengths `L=2..8`) | `~1,000,000,000` (`~55 h` cumulative) | `~5.0M comb/s` |
| **`V5` QWER / Segmented Drift ([`03_python_opencl_qwer_v2_v5`](./03_python_opencl_qwer_v2_v5/))** | `PyOpenCL` + `16` CPU analyzers (`124k x 16`) | `1,984,000` | `~5.0M comb/s` |
| **`V6.1 -> V7.0` ([`04_rust_wgpu_multiverse_v6_v9`](./04_rust_wgpu_multiverse_v6_v9/))** | Rust + `wgpu` (`Total War` `3.38M`, `Seed` `13.52M`, `Fusion` `27.03M`, `Omni` `108.13M`) | `152,064,000` per evolutionary cycle | `50M–100M comb/s` |
| **`V8.1 -> V8.6` Multiverse ([`04_rust_wgpu_multiverse_v6_v9`](./04_rust_wgpu_multiverse_v6_v9/))** | Rust + `wgpu` (`9` to `12` passes: `Norm, Cycl, AddC2, SubC2, C2Key, Expl, Expl2, UserBrute...`) | `386,585,481` to `~820,000,000` per sweep | `~55M comb/s` (`< 15 s`) |
| **`V10.1` Phase 13 ([`05_rust_v10_ultimate_phases_12_37b`](./05_rust_v10_ultimate_phases_12_37b/))** | Rust + `wgpu` Cache-First (`11` runs logged in `results/benchmark_*.json`) | **`3,801,529,665`** (`14,654,595` hits in SQLite) | `20.4M–79.3M comb/s` |
| **Phase 35 (`dual_gpu_attack.rs` — Direct Words)** | Dual-GPU AMD Navi 10 (`53^3` CPU dispatches × `53^3` GPU threads = `53^6`, `100%` completed) | **`22,164,361,129`** | Max. `29–30 / 218` words |
| **Phase 36 (`dual_gpu_attack.rs` — Acrostic Texture)** | Dual-GPU AMD Navi 10 (`53^6` space `[-26..+26]^6`, `100%` completed) | **`22,164,361,129`** (`14,923,000` hits `>= 12`) | Record `14` pts (structured noise) |
| **Phase 37 (`cloud_attack.rs` — Modal Cloud)** | `NVIDIA L40S` (`wgpu` OpenGL shim) | `100,000,000` test ops (`3.8 ms`) + `956` keys (`2.35 ms`) | `~26,000M ops/s` in kernel |
| **Phase 37b (`bruteforce_attack.rs` — Quartic `+-500`)** | Rust + WGSL (`100,401` batches × `10M` around `[99, 35, 18, 21]`) | `1,004,006,004,001` *(parameterized space; locally benchmarked at `100M/s`)* | `~100M comb/s` (RX 5700 XT) |
