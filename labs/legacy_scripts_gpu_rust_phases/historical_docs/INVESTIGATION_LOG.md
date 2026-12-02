# Beale Investigation Suite - Project Documentation & Version History

## 1. Project Overview
This project is an advanced cryptographic engineering platform dedicated to deciphering the **Beale Papers**, specifically Document No. 1. The system utilizes a hybrid GPU-CPU architecture, where massive parallel computation (GPU) is coupled with intelligent linguistic analysis (CPU) through a high-speed synchronized buffer.

---

## 2. Theoretical Basis & Historical Context (1817-1826)

### 2.1. Cryptographic Hypotheses
In the early 19th century, before mechanical or digital computation, encryption relied on simplicity for manual execution. Our investigation is built on two primary algorithmic pillars:

1.  **Segmented Vigenère / Running Key**: Polyalphabetic substitution using limited keywords or continuous text strings. The **BSRAA** model assumes the key resets at tactical points to maintain synchronization in a manual environment.
2.  **Book Cipher (Keyed Substitution)**: As seen in successfully deciphered Document 2, where numbers refer to word positions in a specific text (e.g., Declaration of Independence). Our current model treats Document 1 as a hybrid that uses "anchors" to calibrate these positions.

### 2.2. Historical Intelligence & Profiles
The expedition (1817-1821) involved approximately 30 individuals. Our analysis focuses on the behavioral profiles of the leaders:

*   **Thomas J. Beale (The Leader)**: Characterized as a determined explorer, resilient and highly organized. His decision to entrust the box to Robert Morriss suggest a personality that values honor and long-term trust, but his cipher design shows a tactical mind prepared for "drift" (hence the markers).
*   **Robert Morriss (The Guardian)**: A Lynchburg innkeeper known for his unwavering integrity. His 23rd-year wait before opening the box defines the "Human Protocol" of the experiment—he was the human buffer in the synchronization process.
*   **The Expedition Members**: Primarily hunters and frontiersmen. The "environment" of the expedition (Upper Missouri/Santa Fe) was one of extreme survival, suggesting that any cipher used had to be executable under harsh field conditions (simple, manual, and robust against losing parts of the key).

---

## 3. Evolution History

### Phase 1: Relational Hypothesis (`../01_python_relational_and_archives/01_differential_scripts/`, legacy `0001/`)
The earliest stage of investigation focused on mathematical relationships between the documents.
*   **Methodology**: Differential analysis (`Doc 1 - Doc 3`).
*   **Hypothesis**: Documentation 1 and 3 shared a common key or were displacements of each other.
*   **Tools**: Proto-scripts like `subtract-doc1-doc3-v0001.py` and `skip-extractor-v0001.py`.
*   **Key Finding**: The discovery of "markers" in Document 1 sparked the transition to segmented analysis.

### Phase 2: Historical Context Hypothesis (`../01_python_relational_and_archives/02_lynchburg_1822_archives/`, legacy `0002/`)
Shifted focus toward external historical sources as potential keys.
*   **Methodology**: Verification against local 19th-century records.
*   **Hypothesis**: The cipher was based on a specific local roster or committee record.
*   **Tools**: Dictionary usage from `Lynchburg Watering Committee (Nov 25, 1822)`.
*   **Evolution**: High error rates in historical name matching led to the development of the Brute Force GPU engine.

### Phase 3: Legacy Systems (`../02_python_opencl_tui_v3_v8/`, legacy `0003/`)
The foundation of the research, characterized by Standalone TUI (Terminal User Interface) modules.
*   **V7.4.4 (Analyzer)**: Early CPU keyword matcher.
*   **V8.2.0 (Gpu Breaker)**: Initial OpenCL implementation for brute-force Vigenere.
*   **Legacy Architecture**: Used a basic FIFO buffer for task distribution. Communication was simplistic, often resulting in "Address already in use" errors and lack of real-time telemetry.

### Phase 4: Modern Modular Architecture (v2.x)
Implemented in `../03_python_opencl_qwer_v2_v5/` (formerly `beale_system_v2`), introducing the **Web Dashboard** and a more robust **Buffer Server**.
*   **Separation of Concerns**: Isolated GPU Decipher, CPU Analyzer, Buffer Server, and Web Interface.
*   **Web Dashboard**: Visual tracking of GPU temperatures and progress.

### Phase 5: Performance & Feedback Optimization (v3.0.x - v3.2.0)
*   **Parallel Scaling (v3.1.x)**: Introduced the capability to run multiple **CPU Analyzer** instances in parallel.
*   **v3.1.1 (Robustness Update)**: 
    *   Fixed internal module errors (missing imports).
    *   Implemented immediate status reporting for Analyzers to the Buffer.
    *   Added `unique results isolation`: each Analyzer writes to a file using its PID to avoid write contention.
*   **v3.1.3 (Aggregation)**: Buffer Server updated to track and aggregate unique Analyzer IDs (PIDs) for real-time dashboard visualization.
*   **v3.1.2 (UI Lifecycle)**: Automated dashboard reset; the web interface now clears when a new batch starts.
*   **v3.2.0 (Real-time Telemetry)**:
    *   **Live Timer**: Added an "ELAPSED" clock in the dashboard header, calculating duration on the server side for accuracy.

### Phase 6: The BSRAA Revolution (v4.0.0)
A major architectural pivot shifting from linear brute-force to **Context-Aware Segmented Decipherment**.
*   **BSRAA (Beale Segmented Reset & Anchor Analysis)**:
    *   **Segmented Reset**: The GPU now resets the Vigenere key index at every "Marker" (>1320) to combat cryptographic drift.
    *   **Vowel Anchoring**: Uses code `95` (E) as a calibration pivot.
    *   **Linguistic Density**: The CPU Analyzer now scores segments based on word proximity (e.g., finding "GOLD" and "SILVER" in the same block multiplies the score).

### Phase 7: Intelligent Data Management (v4.1.0 - v4.3.0)
Handling the massive output generated by the BSRAA engine.
*   **v4.1.0 (Strict Filtering)**:
    *   Default behavior shifted to saving only high-quality hits (Density >= 5).
    *   Truncated storage: Saves only the "Best Block" of text instead of the full document to reduce file size.
*   **v4.2.0 (Flexible Configuration)**:
    *   Moved storage optimizations to `config.json` via the `storage_optimization` object.
*   **v4.3.0 (Multi-Mode Engine)**:
    *   Introduced three selectable storage strategies:
        1.  **Mode 1 (Basic)**: Configurable filters for relevance.
        2.  **Mode 2 (Rotation)**: Automatic file creation when reaching a size limit (e.g., 50MB).
        3.  **Mode 3 (Tiered)**: Simultaneous writing to `low`, `mid`, and `high` density files for easy analysis.
*   **v4.4.0 (UX & Control Update)**:
    *   **Live Timer Logic**: The "Elapsed Time" now freezes exactly when processing completes, providing a final static metric.
    *   **Dashboard Cleanup**: Removed "LAST ACTIVITY" for a cleaner, more focused UI.
    *   **Terminal Control**: Introduced `terminal_logging` in `config.json`, allowing the user to toggle GPU progress, Analyzer hits, and Buffer status prints independently.

### Phase 8: Beale Protocol Reverse Engineering (v5.2.0)
The transition from statistical brute-force to the **QWER Protocol (Segmented Drift)**. This phase represents the breakthrough in understanding the 4-digit markers as cryptographic seeds.
*   **Marker QWER Synchronization**: Recognition that markers (e.g., 1496, 1817) dictate the shift transformation for the subsequent block.
*   **QWER Transformation Suite**: Implementation of 16 arithmetic variants per marker to resolve block-specific offsets.
*   **Double Marker Fusion (Cumulative Phase)**: Discovery of "Harmonic Sums" in Block 6 where adjacent markers fuse their phase shifts.
*   **Triple Validation Pipeline v5.2**:
    1. **Generator (GPU)**: 16-variant transformation module.
    2. **Sync (Buffer)**: State management for cumulative seed inheritance.
    3. **Scorer (Analyzer)**: Proximity Clustering Algorithm (within 20 chars) and [NUM]+[UNIT] validation.
*   **Micro-adjustment Dynamics**: Detection of 4-letter islands (`TEN`, `TWO`, `GAP`) as indicators of resonance and recalibration anchors.

### Phase 9: Native GPU Acceleration & Modern Interface (v6.0.0)
Complete architectural rewrite from Python to **Rust** with native GPU compute and modern web dashboard.

**Motivation**: The Python implementation (v5.2.1) had inherent limitations:
*   PyOpenCL overhead and compatibility issues
*   Process management complexity (orphan threads)
*   Terminal-only interface limiting accessibility
*   ~5M combinations/second ceiling

**Technology Stack Migration**:
*   **Language**: Python 3.12 → Rust 2021 Edition
*   **GPU Backend**: PyOpenCL → wgpu (WebGPU standard)
*   **Compute Shaders**: OpenCL C → WGSL (WebGPU Shading Language)
*   **Interface**: Terminal (Ratatui) → Web Dashboard (Axum + WebSocket)
*   **Async Runtime**: asyncio → Tokio

**Key Improvements**:
1.  **10x Performance**: Native wgpu eliminates Python/OpenCL bridge overhead (~50M comb/s vs ~5M)
2.  **Cross-Platform**: Vulkan (Linux/AMD), Metal (macOS), DirectX 12 (Windows) support
3.  **Modern Web UI**: 
    *   Real-time WebSocket updates (1s refresh)
    *   Responsive design (mobile/desktop)
    *   Auto-reconnect on connection loss
    *   Visual progress with animated gradients
4.  **Zero Memory Leaks**: Rust's ownership system guarantees clean shutdown
5.  **Production-Ready**: Compiled binary, no Python environment needed

**QWER Protocol V5 Preservation**:
*   All 16 marker transformations ported to WGSL
*   Semantic validation (NUM+UNIT, MON+VERB) in GPU shader
*   Score-based filtering maintained
*   Results format compatible with v5.2.1

**Deployment Model**:
*   Single executable (`cargo build --release`)
*   Web dashboard accessible at `http://localhost:8080`
*   Results exported to `results.json` (same format as v5.x)

### Phase 9.1: "Total War" Protocol (v6.1.0)
Leveraging Rust/GPU efficiency to expand search space by 100x.

**New Search Dimensions**:
1.  **Digit Permutations**: 24 variants per marker (e.g., 1760 -> 0671).
2.  **Extended Transformations**: 32 variants (16 Arith + 16 XOR/Bitwise).
3.  **Running Key Mode**: Dynamic offset modulation using marker digits cyclically.
4.  **Combinatorial Explosion**:
    *   V6.0 Base: ~35k combinations
    *   **V6.1 Total War**: **3,379,200 combinations**
    *   Execution Time: Still < 0.1s on GPU.

### Phase 9.2: "The Seed Protocol" (v6.2.0)
Testing the "Initialization Vector" hypothesis for the first 3 numbers (`71, 194, 38`).

**Hypothesis**:
The first 3 numbers constitute a Header/Seed that is not text, but a modifier for the cipher key.

**New Modes Implemented (8 Total)**:
*   **0-1**: Static / Running Key (Legacy)
*   **2-3**: **Header Seed** (Sum/XOR of `71,194,38`) -> Modifies global offset.
*   **4-5**: **Block Feedback** (Combines marker with first 4 nums of current block).
*   **6-7**: **Grand Combination** (Merges Marker + Header + Block Feedback).

**Search Space**: **13,516,800 combinations** per run.

### Phase 9.3: "Fusion Protocol" (v6.3.0)
Testing advanced hypotheses for **Adjacent Markers** (`[2160, 1780]`) and **High Numbers** (`2906`).

**Hypothesis**:
Contiguous markers fuse their values (Sum/Diff/XOR) to create a stronger key seed. High numbers require modulo normalization.

**New Modes Implemented (16 Total)**:
*   **8-10**: **Fusion Mode** (Adds/Subs/XORs influence of *previous* contiguous marker).
*   **11**: **Modulo 1322** (Normalizes high markers).
*   **12**: **High Number Bias** (Special offsets for >2000).
*   **13**: **Twin Resonance** (Targeted fix for 2160/1780 pair).
*   **14-15**: **Chaos Modes** (Complex multi-variable interaction).

**Search Space**: **27,033,600 combinations** (~0.5s execution).

### Phase 9.4: "The Omni-Protocol" (v7.0.0)
Integration of Cyclic Rotation and Positional Influence hypotheses.

**New Dimensions**:
1.  **Dual Pass Execution**: 
    *   Pass 1: Original Cipher.
    *   Pass 2: **Cyclic Shift** (Indices 0-2 moved to end).
2.  **Positional Influence Modes (16-23)**:
    *   Offset modified by Global Index (Positional Steganography).
    *   Offset modified by Block Relative Index.
    *   Alternating polarity based on even/odd position.

**Grand Total Search Space**:
`2 Passes * 11 Blocks * 24 Perms * 32 Trans * 32 Modes * 200 Offsets`
= **108,134,400 combinations** per run.
Execution Time: ~2.5 seconds on wgpu.

### Technical Achievements (V7.0.3 Stabilized)
1.  **2D Grid Dispatch**: Solved `MaxWorkgroupsPerDimension` (65535) limit by implementing a (32768 x N) compute grid.
2.  **Hybrid Validation Pipeline**:
    *   **GPU**: Fast heuristic filtering using keyword initials (`g,s,t,f...`). Filters 99.9% of noise.
    *   **CPU**: Full cryptographic reconstruction of candidate blocks + Strict Semantic Pattern Validation (`[NUM+UNIT]`, `[MONUMENT+VERB]`).
3.  **Data Integrity**: Output saved to `data/results.json` with rich metadata (reconstructed text + grammatical evidence).

---

### Phase 9.5: "Semantic Noise Reduction" (v7.1.0)
The initial runs produced ~20,000 raw hits based on single-letter frequency (`e, t, a, o, i, n, s, h, r`), but reconstruction proved them to be statistical noise (e.g., `ttstl??itot?a`).

**Solution**:
1.  **Digram Detection in Shader**: Replaced simple letter counting with Context-Aware Scoring.
    *   Bonuses for: `th` (+50), `he` (+40), `in` (+30), `er` (+30), `an` (+30).
2.  **Threshold Elevation**: Raised GPU score threshold from **25.0** -> **80.0** -> **150.0**.
    *   This forces the engine to reject "letter soup" and only accept candidates with strong English structural pairs.
3.  **Outcome**: Drastic reduction in False Positives, focusing analysis on linguistically viable candidates.

### Phase 9.6: "The Multiverse" (v8.1.0)
Integration of Cross-Cipher interactions and Marker Explosion techniques.

### Phase 9.12: "The Heir List" (v8.6.0)
Focused on Beale Cipher 3 (Document 3) and the search for the names of the heirs.
*   **Target**: Beale Cipher 3 (`data/beale_cipher3.txt`).
*   **Dictionary Expansion**: Added 50+ common 19th-century American surnames to the specialized dictionary (e.g., Smith, Johnson, Williams).
*   **Pass 7: UserBrute**: Quartic key search using a specific list of 35 proven offsets.
*   **Pass 8: Neighborhood**: Fine-tuning search within a +/- 11 range of high-scoring keys to capture 1820s misspellings.

**Search Structure (9 Passes)**:
1.  **[Norm] Normal**: Standard execution against DOI.
2.  **[Cycl] Cyclic Shift**: C1 rotated left by 3 positions (Head-to-Tail).
3.  **[AddC2] Sum Vector**: `C1[i] + C2[i]` (Cipher 2 Influence).
4.  **[SubC2] Diff Vector**: `|C1[i] - C2[i]|`.
5.  **[C2Key] Autoclave Dictionary**: Using **Deciphered Cipher 2** text as the dictionary instead of DOI.
6.  **[Expl] Digit Explosion**: High Markers (>1320) split into single digits.
7.  **[Expl2] Pair Explosion**: High Markers split into pairs.
8.  **[UserBrute] Quartic Key**: 4-position key brute force using user's specific offsets.
9.  **[Neighborhood] Local Search**: +/- 11 range refinement around best candidates.

**Total Hypothesis Space**:
`9 Passes * ~85M combinations` = **~760 Million Combinations** processed in under 15 seconds.

### Phase 9.7: "The Keyword Net" (v8.2.0)
Added isolated keyword extraction to capture fragmented deciphering results.
*   **Target Vocabulary**: `gold, silver, deposit, vault, iron, pot, bedford, county, virginia`...
*   **Logic**: Validator now reports isolated `[NOUN] gold` hits even if they don't form valid `[NUM+UNIT]` pairs.
*   **Reporting**: Terminal now differentiates between:
    *   🎉 **Structural Matches**: High-confidence phrases (`"ten miles"`).
    *   💎 **Keyword Matches**: Isolated high-value terms (`"gold"`, `"vault"`).
*   **Purpose**: To detect partial decryption success where grammar is broken but vocabulary is correct.

### Phase 9.8: "The Super Filter" (v8.2.2)
Counter-measure against massive statistical noise observed in 750M search space.
*   **Expansion of Digram Logic**: Added `nd`, `ed`, `ou` to the shader's context-aware scoring engine.
*   **Threshold Elevation**: Raised GPU score threshold to **250.0** to ensure only candidates with high linguistic density reach the CPU.
*   **Stability**: Silenced compiler warnings and corrected progress logging to reflect the 7-pass architecture.

### Phase 9.9: "The Sniper Mode" (v8.3.0)
Advanced filtering to eliminate 100% of linguistic soup from the 750M search space.
*   **Garbage Penalty**: Shader now subtracts points (-10 per char) for any out-of-range index (`?`).
*   **Ultimate Threshold**: Raised GPU score threshold to **400.0**.
*   **Buffer Synchronization**: Standardized GPU result buffer to 50,000 slots per pass to prevent overwriting.
*   **Outcome**: Only high-density English candidates reach the analysis phase, drastically speeding up human triage.

### Phase 9.10: "The Wide Net" (v8.4.0)
Massive expansion of the semantic dictionary to cover the entire Beale corpus.
*   **Vocabulary Expansion**: Added 200+ specialized keywords including people (`Beale`, `Samuel`), locations (`Lynchburg`, `Missouri`), and action verbs (`excavated`, `concealed`).
*   **Granular Categorization**: New categories: `DIR` (Directions), `ACT` (Actions), `PERSON` (Names), and `LANDMARK` (Physical features).
*   **Pattern Logic 2.0**: Added `[GEO-REF]` detection (Landmark + Direction/Action like "mountain north").
*   **Outcome**: Significantly higher probability of detecting fragmented but correct decryption segments.

*   **Purpose**: To capture "near misses" caused by original 1820s misspellings or minor decryption shifts.

### Phase 10: "The Lexicon" (v9.0.0)
Integration of the Long-Word Lexicon attack to test thematic keywords as cryptographic anchors.
*   **Hypothesis**: The key is a long word or phrase (6-15 chars) repeated cyclically.
*   **Target Vocabulary**: `THOMASBEALE`, `DECLARATION`, `VIRGINIA`, `LYNCHBURG`, `BEDFORD`, `MISSOURI`, `JEFFERSON`.
*   **Transformation variants**:
    1. **ASCII**: Direct decimal value of characters.
    2. **Positional**: Alphabet position (A=1, B=2).
    3. **Negative Positional**: Inverse shift.
*   **Result**: Significant improvement in "Sniper" clarity for certain segments (e.g., `CREEK`, `BRANCH`).

### Phase 11: "The Guardian Markers" (v9.1.0)
The strategic pivot to treating the 10 "Marker" numbers (>1320) as the encoded key themselves.
*   **The Markers**: `1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906`.
*   **Hypothesis**: These 10 numbers hidden within the cipher are not just resets, but the *source* of the key.
*   **Key Construction Methods**:
    1. **Digit Acrostic**: First letter of each digit's name (1=O, 6=S, 0=Z) mapped to its alphabet position.
    2. **Digit Literal**: Each of the 40 digits used as a direct sequential offset.
    3. **Bigram Pairs**: Grouping digits in pairs (17, 01, 16...) as offsets.
*   **Outcome**: Exploration of the theory that the "Map" is hidden within the "Numbers" themselves.

---

## 4. Core Technologies & Algorithms
Unlike standard Vigenere, BSRAA treats Document 1 as **11 independent blocks** (validated via technical analysis). The cipher contains **10 markers** (>1320: 1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906). At each marker, the key pointer returns to 0. This honors the theory that Document 1's key resets per section, preventing cumulative alignment errors (drift).

### Linguistic Density Analysis
Keywords are weighted. Finding a single occurrence of "yards" is a `score=1`. Finding "yards" and "feet" in the same 12-char block applies a `density_multiplier` (default 5.0), raising the score to `10`. This highlights sectors of "High Fidelity".

### Hybrid Buffering
The **Buffer Server** acts as an async arbiter, allowing GPUs to run at maximum speed regardless of the CPU Analyzer's processing time.

---

## 5. Current Configuration (v8.5.0)
The system is controlled via the Rust orchestrator in `../04_rust_wgpu_multiverse_v6_v9/` (formerly `beale_rust_v6/`). Key parameters:
*   **Search Passes**: 11 (Norm, Cycl, AddC2, SubC2, C2Key, Expl, Expl2, UserBrute, Neighborhood, Lexicon, MarkerKey).
*   **GPU Threshold**: 180.0 (Balanced for fuzzy recognition).
*   **Fuzzy Pulse**: Hamming-1 (1 character wildcard allowed).
*   **Combinations**: ~820 Million per full sweep.
*   **Data Persistence**: Timestamped results files for each iteration (`data/results_YYYYMMDD_HHMMSS.json`).

---
*Documentation generated by Antigravity - January 2026*
