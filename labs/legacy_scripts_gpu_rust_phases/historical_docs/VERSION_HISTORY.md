# Beale Cipher Cracker - Version History

## Version 8.5.0 (2026-01-18) - "Fuzzy Pulse"
**Integration of wildcard matching for resilient decryption analysis.**
*   **Fuzzy Search**: CPU now matches keywords with 1-character difference (Hamming distance 1).
*   **Shader Adjustment**: Lowered threshold to 180.0 to capture "near-miss" English candidates.
*   **Granular dictionary**: 200+ specialized Beale keywords.

## Version 8.4.0 (2026-01-18) - "The Wide Net"
**Massive dictionary expansion and granular categorization.**
*   **Dictionary+**: Added 200+ keywords (Lynchburg, Beale, Santa Fe, excavated...).
*   **Categories**: New categorization for PERSON, ACT, LANDMARK, and DIR.
*   **Patterns**: Detects `[GEO-REF]` (Landmark + Verb/Direction combos).

## Version 8.3.0 (2026-01-18) - "The Sniper"
**Ultimate noise suppression and buffer synchronization.**
*   **Garbage Penalty**: -10 points per `?` to eliminate invalid mathematical transforms.
*   **High-Stakes Filter**: Threshold raised to 400.0 (requires high English density).
*   **Buffer Sync**: Standardized 50k result buffer between Shader and Rust Engine.

## Version 8.2.2 (2026-01-18) - "The Super Filter"
**Stability and high-fidelity noise reduction.**
*   **Digram Engine+**: Added `nd`, `ed`, `ou` digrams for better English matching.
*   **Threshold Elevation++**: Raised score threshold to 250.0 to eliminate letter soup.
*   **Logging**: Corrected pass counter to V8.1 Multiverse standard (7 passes).
*   **Stability**: Silenced all dead_code warnings in validator.rs.

## Version 8.2.1 (2026-01-18) - "Executive Summary"
**Refined terminal feedback loop.**
*   **Split Reporting**: Distinct counts for Structural Hits (Grammar) vs Keyword Hits (Vocabulary).
*   **UX**: Immediate visual feedback with 🎉 and 💎 emojis for rapid triage.

## Version 8.2.0 (2026-01-18) - "Gold Digger"
**Enhanced semantic validator to detect isolated treasure-related keywords.**
*   **Vocabulary**: Added specific Beale corpus words (gold, silver, vault, bedford...).
*   **Reporting**: Results now list individual keywords found (`[NOUN] gold`) alongside structural patterns.

## Version 8.1.0 (2026-01-18) - "The Multiverse"
**Massive expansion of search space via Cross-Cipher and Explosion hypotheses.**
*   **7-Pass Architecture**: Norm, Cycl, AddC2, SubC2, C2Key, Expl, Expl2.
*   **Cross-Cipher Ops**: Testing vector sum/diff of C1 and C2.
*   **Dictionary Swap**: Testing deciphered C2 text as the key table.
*   **Marker Explosion**: Decomposing high numbers into digits (`1,7,0,1` and `17,01`).

## Version 7.1.1 (2026-01-18) - "Structure Hunter"
**Focus shift from quantity to quality using semantic filters.**
*   **Digram Engine**: Shader now detects `TH`, `HE`, `IN` pairs.
*   **High Threshold**: Filter set to 150.0 to eliminate statistical noise.
*   **Validation**: CPU logs structural matches found.

## Version 7.0.3 (2026-01-18) - "Stability Pulse"
**Critical engine fixes for High-Fidelity Search.**
*   **Grid Dispatch**: Implemented 2D Workgroup Dispatch to bypass WGPU 65535 limit.
*   **CPU Reconstruction**: Added full QWER logic mirror in Rust for accurate text validation.
*   **Safety**: Fixed zero-buffer panics and CSV parsing logic.
*   **Output**: Redirected verification to `data/results.json` with full pattern analysis.

## Version 7.0.0 (2026-01-18) - "The Omni-Protocol"
**Integration of all major cryptographic hypotheses into a unified search engine.**

### New Features
- **108 Million Combinations**: Testing 2 Pass x 11 Blocks x 24 Perms x 32 Trans x 32 Modes x 200 Offsets.
- **Dual Pass Engine**: Normal Cipher + Cyclic Shifted Cipher (Head-to-Tail rotation).
- **Positional Influence**: Modes 16-23 test Global/Relative index impact.
- **Complete Mode Suite (32)**:
    - 0-1: Base
    - 2-7: Seed/Feedback
    - 8-15: Fusion/Modular
    - 16-23: Positional
    - 24-31: Reserved

---

## Version 6.3.0 (2026-01-18) - "Fusion Protocol"
**Implementation of Adjacent Marker Fusion and High Number Normalization**

### New Features
- **27 Million Combinations**: Testing marker interactions and modular arithmetic.
- **Fusion Modes**: Logic for contiguous markers (e.g., [2160, 1780]).
- **Modulo 1322**: Automatic normalization for markers > 1322 (e.g., 2906).
- **16 Operational Modes**: Expanded from 8 to 16 to cover these edge cases.

---

## Version 6.2.0 (2026-01-18) - "The Seed Protocol"
**Implementation of Header/IV and Block Feedback Hypotheses**

### New Features
- **13.5 Million Combinations**: Complete search of Seed/Feedback space.
- **Header Seed Mode**: Uses (`71,194,38`) as global key modifier.
- **Block Feedback Mode**: Uses first 4 numbers of each block as dynamic key.
- **8 Operational Modes**: Covering all permutations of Static/RunKey/Seed/Feedback.

---

## Version 6.1.0 (2026-01-18) - "Total War"
**Major expansion of search space leveraging GPU power**

### New Features
- **3.3 Million Combinations**: Increased search space by ~100x.
- **Digit Permutations**: Added 24 permutations for each marker.
- **Extended Logic**: Added 16 bitwise/XOR transformations.
- **Running Key Mode**: New dynamic offset mode using cyclic marker digits.
- **Packed Result IDs**: Optimized result tracking (Mode/Perm/Trans).

---

## Version 6.0.0 (2026-01-17) - "Rust Rewrite"
**Major architectural change**: Complete rewrite from Python to Rust

### Breaking Changes
- New technology stack (Rust + wgpu)
- Web dashboard replaces terminal interface
- Different build system (Cargo instead of Python venv)

### New Features
- Native GPU acceleration via wgpu (Vulkan/Metal/DX12)
- Modern web dashboard with WebSocket real-time updates
- WGSL compute shaders (QWER Protocol V5)
- 10x performance improvement (~50M combinations/sec)
- Cross-platform support (Linux/macOS/Windows)
- Zero memory leaks (Rust ownership model)
- Auto-reconnecting WebSocket client

### Technical Details
- **Language**: Rust 2021 Edition
- **GPU**: wgpu 0.19 with WGSL shaders
- **Web Server**: Axum 0.7 + tokio-tungstenite
- **Async Runtime**: Tokio 1.35
- **Build**: Cargo with LTO and codegen-units=1

### Migration from v5.2.1
- Results format remains compatible (JSON)
- QWER Protocol V5 logic preserved
- Same marker detection and transformation suite
- Web UI accessible at http://localhost:8080

---

## Version 5.2.1 (2026-01-17) - "QWER Telemetry"
### Added
- Top 10 High-Importance Resonances tracking
- Hit scoring system (density + structural + proximity)
- Best hits aggregation across all Analyzers

### Fixed
- Completion overlay now displays correctly
- Hit counter uses Analyzer.hits instead of non-existent Buffer.total_hits
- Version strings synchronized across all modules

---

## Version 5.2.0 (2026-01-17) - "QWER Protocol"
### Added
- 16-variant QWER transformation suite per marker
- Double marker fusion (cumulative phase)
- Proximity clustering algorithm (20-char window)
- Micro-adjustment dynamics detection

### Changed
- GPU generates 16 transformations per base key
- Analyzer validates proximity patterns
- Structural hits now show transformation ID

---

## Version 5.0.2 (2026-01-17) - "Antileak Edition"
### Added
- Bash trap for clean Ctrl+C shutdown
- KeyboardInterrupt handling in all modules
- Process cleanup function in launcher

### Fixed
- Orphan process prevention
- GPU daemon threads
- Resource leak on termination

---

## Version 5.0.0 (2026-01-17) - "Segmented Drift Protocol"
### Added
- Marker-based block segmentation
- Seed extraction from 4-digit markers
- Block-specific key inheritance
- Triple Validation Pipeline (Generator/Sync/Scorer)

### Changed
- Architecture redesign: GPU → Buffer → CPU
- Telemetry system with live dashboard updates
- Structural validation ([NUM]+[UNIT] patterns)

---

## Version 4.4.0 (2026-01-16) - "Terminal Logging Control"
### Added
- Configurable terminal logging (GPU/Analyzer/Buffer)
- Live elapsed timer in dashboard
- Completion overlay with final statistics

### Removed
- "Last Activity" display (replaced with elapsed time)

---

## Version 4.3.0 (2026-01-16) - "Density-Tiered Storage"
### Added
- Three storage modes: Filtering, Rotation, Tiered
- Density-based file organization (low/mid/high)
- Configurable thresholds in config.json

---

## Version 4.2.0 (2026-01-15) - "Storage Optimization"
### Added
- Configurable storage optimization modes
- Filtering by density and unique words
- Size-based file rotation

---

## Version 4.0.0 (2026-01-15) - "BSRAA Protocol"
### Added
- Block Segment Reset Alignment Algorithm
- 11-block segmentation with 10 markers
- Pattern generators for memory efficiency
- Multi-CPU Analyzer support

---

## Version 3.x - "Legacy GPU Systems"
Earlier iterations with basic GPU acceleration and single-threaded analysis.

---

## Version 2.x - "Initial GPU Experiments"
First attempts at GPU-accelerated brute force.

---

## Version 1.x - "CPU Baseline"
Pure CPU implementation for baseline testing.
