# 💎 Beale V10 Ultimate

High-performance cryptographic research project designed for the definitive resolution of the Beale Papers.

## 🗺️ Project Map
- **[`data/`](../../data)**: Pentapartite storage system (`originals`, `curated`, `dictionaries`, plus runtime `keys` and `cache`).
- **[`docs/`](..)**: Technical specifications, historical archives, and success benchmarks.
- **[`src/`](../../src)**: Ultra-high-performance cryptographic engine in Rust (`results/` SQLite DB generated at runtime).

## 📄 Key Documentation
- [Global Investigation History](./GLOBAL_HISTORY.md): Summary of all previous versions (V1 to V10).
- [Experimental Archive](./EXPERIMENTAL_ARCHIVE.md): Detailed record of all tested cryptographic hypotheses.
- [Success Benchmarks](./SUCCESS_BENCHMARKS.md): Catalog of confirmed words found in previous phases.
- [V10 Ultimate Specification](./V10_ULTIMATE_SPEC.md): Technical roadmap for the current version.
- [Phase 13: Combinatorial Keys](../phases_13_16_ultra_and_c3_manifest/PHASE_13_COMBINATORIAL_KEYS.md): Key generation strategy (2M+ combinations).
- [Project Status](./PROJECT_STATUS.md): Project status and next steps.
- [Key Inventory](./KEY_INVENTORY.md): Complete inventory of all generated keys.
- [Optimization Log](./OPTIMIZATION_LOG.md): Technical details on memory and performance tuning (V10.1.2).
- [Phase 14 Strategic Report](../phases_13_16_ultra_and_c3_manifest/PHASE_14_STRATEGIC_REPORT.md): **Strategic outcomes, lead candidates, and phase transitions.**




## ⚙️ Data Architecture
This project utilizes an intelligent synchronization engine:
1.  **Input**: Raw source files in `data/originals/`.
2.  **Curation**: Sanitized and segmented blocks in `data/curated/`.
3.  **Process**: Automatic generation of high-speed binaries in `data/cache/` (Zero-Copy Ready).
4.  **Persistence**: High-fidelity detection with coordinate mapping stored in **SQLite**.
5.  **Execution**: Massive GPU sweeps using Rust and WGSL shaders.
