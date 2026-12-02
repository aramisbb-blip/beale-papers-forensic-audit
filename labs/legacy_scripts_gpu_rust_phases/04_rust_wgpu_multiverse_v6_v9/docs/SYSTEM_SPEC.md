
# Decryption System Specifications v9.1.0

This document details the internal behavior of each algorithm (Pass) in the current GPU engine, its inputs, outputs, and the utility analysis conducted in January 2026.

## Pass Architecture

| ID | Algorithm | Input | Cryptographic Logic | Output | Utility |
|:---|:---|:---|:---|:---|:---|
| 0 | **Norm** | C1 + DOI | Standard Vigenere decryption using the Declaration of Independence as the base book. | Raw plaintext characters. | ★ |
| 1 | **Cycl** | C1 (Shift 3) | Rotation of Cipher 1 numbers prior to decryption (misalignment protocol). | Text with rotated offsets. | ★ |
| 2 | **AddC2** | C1 + C2 | Vector addition of Cipher 1 and Cipher 2 indices. | Secondary key hypothesis. | ✗ (Noise) |
| 3 | **SubC2** | C1 - C2 | Vector subtraction of indices. Searches for "distance" patterns between documents. | Secondary key hypothesis. | ✗ (Noise) |
| 4 | **C2Key** | C1 + C2 Text | Uses the decrypted text of C2 as the new "base book" for C1. | Cross-authorship hypothesis. | ★★ |
| 5 | **Expl** | Marker (1x1) | Splits markers (>1320) into single digits (e.g., 1701 -> 1, 7, 0, 1). | Length-4 key. | ★ |
| 6 | **Expl2** | Marker (2x2) | Splits markers into digit pairs (e.g., 1701 -> 17, 01). | Length-2 key. | ★ |
| 7 | **UserBrute** | List Search | 4-position brute force using a list of 35 historically tested offsets. | **"GOLD/TEN" detection**. | ★★★★ |
| 8 | **Neighbor** | High-Score | Exhaustive neighborhood search (+/- 11) around any milestone from Pass 7. | Grammar refinement. | ★★★ |
| 9 | **Sniper** | Top-Key | Ultra-precise search (+/- 15) around key [92, 95, -88, -1]. | **High-density phrases**. | ★★★★★ |
| 10 | **Lexicon** | Keywords | Uses words such as "OMAHA" or "CREEK" as the cyclic key pattern. | **Terrain instructions**. | ★★★★★ |
| 11 | **MarkerKey** | Markers Sum | Transforms the 10 internal markers into key seeds (Bigrams/Acrostic). | **Real geographic landmarks**. | ★★★★★ |

## Execution Configuration

The system now includes an execution filter in `gpu_engine.rs`:

```rust
// Only algorithms producing coherent results are executed
let active_passes = vec![7, 8, 9, 10, 11]; 
```

### Global Inputs
- **Cipher 1**: 520 numbers.
- **DOI Dictionary**: First letter of each word of the Declaration of Independence.
- **Semantic Dictionary**: 200+ keywords (Landmarks, Directions, Units).

### Global Outputs
- **JSON**: `data/results_TIMESTAMP.json`. Contains reconstructed text, fidelity score, and matched patterns.
- **Log**: Real-time telemetry of "diamond score" hits (>1000).

---
*Document updated: January 20, 2026 - Phase 12: Marker Keys*
