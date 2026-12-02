# 💎 Technical Specification: Beale V10 Ultimate

This document defines the architecture of the **Ultimate** version, a system designed for maximum computational efficiency and scientific traceability in the deciphering of the Beale Papers.

## 🏗️ Data and Memory Architecture

To eliminate CPU bottlenecks, V10 implements an **Intelligent Binary Synchronization** system.

### 1. Storage Structure
*   **`data/originals/`**: Master `.txt` files of the encrypted texts as found in historical sources. These are the raw, unedited evidence.
*   **`data/curated/`**: Sanitized and corrected `.txt` files. This is the primary source for the engine. Any manual corrections or reorganization of the cipher text happen here.
*   **`data/dictionaries/`**: Plain text dictionary repository (`.txt`), including DOI, topographic dictionaries, 1820s names, etc.
*   **`data/cache/`**: High-performance folder managed by the engine. Contains:
    *   `*.bin`: Binary representations of the ciphers generated from `data/curated/`.
    *   `*_blob.bin`: Concatenated character "Blob" of the dictionaries.
    *   `*_offsets.bin`: Position indices for ultra-fast random access on GPU.
    *   `*_keys.bin`: Binary numeric sequences (acrostics) generated from `data/keys/`.
*   **`data/keys/`**: Hypothesis repository for candidate keys.
    *   `semantic/`: Text-based keys (one word/phrase per line).
    *   `numeric/`: Number-based keys (comma-separated sequences per line).
    *   `hybrid/`: Complex structures or combination sequences.

### 2. Synchronization Protocol
The engine performs a timestamp check at startup:
`If mtime(TXT) > mtime(BIN) => Regenerate BIN`
This ensures that any changes in the text files are automatically propagated to the calculation hardware without manual intervention.

### 3. Automatic Key Transformation (Acrostic Generator)
To support the **Long Key Hypothesis** without manual overhead, the V10 engine includes a built-in transformer:
*   **Input**: `data/keys/semantic/*.txt` (one word/phrase per line).
*   **Process**: The engine maps each character to its alphabetical position (A=1 by default, configurable).
*   **Output**: `data/cache/*_keys.bin`.
*   **Advantage**: Allows the user to hypothesize with concepts (e.g., "Thomas Beale") while the hardware executes with optimized numeric offsets.

## 🖥️ Computing Engine (Rust + WebGPU)

### 1. Zero-Copy Loading
Data from `data/cache/*.bin` is mapped directly to video memory (VRAM) using `wgpu`. There are no string-to-int conversions during the critical calculation cycle.

### 2. GPU Dictionary Strategy
To process massive dictionaries:
*   Inject the **Blob Buffer** (characters) and the **Offset Buffer** (addresses).
*   Each GPU execution thread uses its `GlobalInvocationID` to query the corresponding offset, allowing thousands of words to be tested in parallel against the cipher.

### 3. Hardware-Level Key Reset (Aids Segment Theory)
Implemented in the WGSL compute kernel:
*   A dedicated `key_ptr` tracks acrostic alignment.
*   If a cipher value exceeds the `reset_threshold` (e.g., 999 or 1320), the `key_ptr` resets to 0.
*   This simulates Beale's hypothesized "segment" markers, where each block of text restarts the key sequence.

### 4. Transposition Layer Integration
Post-acrostic analysis now includes a mandatory **diffusion check**:
*   Automated scan for **Columnar Transposition** patterns.
*   Identified widths of 9, 13, and 38 as high-probability resonance points.

## 🧠 Advanced Linguistic Validation (The Overlap Logic)

To distinguish between statistical noise and real decryption, the engine implements a coordinate-aware validation system. All discovered words are registered with their `[start_idx, end_idx]`.

### 1. Handling Word Overlaps
*   **Scenario A: Linguistic Inclusion**: If a word is entirely contained within another (e.g., "THE" inside "THERE"), the engine prioritizes the longest word. The score for the shorter word is discarded to prevent artificial inflation.
*   **Scenario B: Resonance Drift (Noise)**: If words overlap incoherently (e.g., sharing 3 letters but forming no semantic sense), it indicates a "calibration error". This metric is used for micro-adjusting the key.
*   **Scenario C: Steganographic Layers**: In cases of coherent dual-meaning overlaps, the engine stores both for further human audit.

### 2. Decision Rule
`If overlap_incoherence_ratio > 30% => Mark as Statistical Noise (Low Priority)`

## 📊 Project Manifest & Findings Database

### 1. `data/manifest.json`
A centralized file that catalogs all project resources:
*   **Ciphers**: ID, source, version, checksum.
*   **Dictionaries**: Language, word count, type (alphabetical, frequency, names).
*   **Cache Status**: Status of the last binary compilation.

### 2. `config.json` (New in V10.1.2/4)
External configuration allowing runtime tuning without recompilation:
*   `threshold`: Minimum linguistic density score to save results (default: 300.0).
*   `batch_size`: Database transaction size (default: 5000).
*   `workgroup_size`: GPU thread block size.
*   `reset_threshold`: If > 0, the key sequence pointer resets to 0 whenever a cipher value exceeds this number (Aids segment-based theories).

### 3. `results/beale_master_findings.db` (SQLite Schema)
The terminal storage of the V10 Ultimate. No mass JSON files are kept on disk.
*   **Table `hits`**: `id`, `key_id`, `cipher_block`, `algorithm`, `score`, `witness_count`, `full_text`.
    *   **Constraint**: `UNIQUE(key_id, cipher_block, algorithm)` to ensure scientific integrity and enable safe batch re-runs.
*   **Table `evidence`**: `hit_id`, `word`, `start_pos`, `end_pos`, `is_overlap`.

### 4. Memory Optimization Strategy (On-Demand Loading)
To prevent OOM errors during massive sweeps:
*   **Dictionaries** are loaded into VRAM one at a time.
*   **Processing** occurs in a nested loop: `Cipher -> Dict -> Keys`.
*   **Resources** are explicitly dropped after each dictionary pass to maintain minimal memory footprint (<500MB).


## 📈 Current Data Assets (Status: Ready)

### Encrypted Texts (Curated)
- `beale_cipher1.txt`: Sanitized, 1,855 chars (520 numbers).
- `beale_cipher1_filtered_999.txt`: Numbers > 999 removed (501 numbers remaining).
- `beale_cipher1_filtered_1320.txt`: Numbers > 1320 removed (510 numbers remaining).
- `beale_cipher1_exploded_markers.txt`: Markers exploded into individual digits (550 numbers total).
- `beale_cipher1_exploded_pairs.txt`: Markers exploded into pairs of digits (530 numbers total).
- `beale_cipher1_marker_first_digit.txt`: Markers replaced by their first digit (520 numbers total).
- `beale_cipher1_marker_second_digit.txt`: Markers replaced by their second digit (520 numbers total).
- `beale_cipher1_marker_third_digit.txt`: Markers replaced by their third digit (520 numbers total).
- `beale_cipher1_marker_fourth_digit.txt`: Markers replaced by their fourth digit (520 numbers total).
- `beale_cipher1_marker_first_two_digits.txt`: Markers replaced by their first two digits (520 numbers total).
- `beale_cipher1_marker_last_two_digits.txt`: Markers replaced by their last two digits (520 numbers total).
- `beale_cipher1_marker_middle_two_digits.txt`: Markers replaced by their middle two digits (520 numbers total).
- `beale_cipher2.txt`: Sanitized, 2,646 chars.
- `beale_cipher3.txt`: Sanitized, 2,164 chars.

### Dictionaries (Word Lists)
- `declaration_of_independence_without_names.txt`: 1,321 primary words.
- `doi_without_names_headed.txt`: Includes "declaration of independence" header (1,324 words).
- `declaration_of_independence_with_names.txt`: 1,460 words (includes signers).
- `doi_with_names_headed.txt`: Full DOI with header (1,463 words).
- `beale_cipher2_deciphered.txt`: 163 words from the resolved C2.
- `semantic_keywords.txt`: 344 high-value keywords (V6+V5 Merge).

---
*Last update: January 24, 2026 - Key Reset & Transposition Layer Verified*
