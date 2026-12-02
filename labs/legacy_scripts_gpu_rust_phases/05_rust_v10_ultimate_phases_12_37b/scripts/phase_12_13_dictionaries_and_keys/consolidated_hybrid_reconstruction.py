
from pathlib import Path
import os

# FINAL HYBRID DECRYPTION: PHASE 14 OPTIMIZED
# Methodology: Variant 2 (DOI Adjacency) with Per-Segment Best Offsets
# Geometry: Width 13 Columnar Transposition

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/HYBRID_CONSOLIDATED_RECONSTRUCTION.txt")

# 1. Best Offsets extracted from Variant 2 Brute Force Attack
BEST_OFFSETS = {
    2: -15, 3: -15, 4: -15, 5: -8, 6: 3, 7: -15, 8: -11, 9: 2, 10: 6,
    11: -15, 12: -15, 13: -15, 14: 3, 15: -15, 16: -15, 17: 14, 18: -15, 19: -15, 20: -15
}

# 2. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [l.strip().lower() for l in f if l.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

# 3. Assemble Optimized Stream
def build_optimized_stream():
    segments = []
    curr_seg, curr_markers = [], []
    for n in raw_nums:
        if n > 999:
            if curr_seg or curr_markers:
                segments.append({"m": curr_markers, "c": curr_seg})
                curr_seg, curr_markers = [], [n]
            else: curr_markers.append(n)
        else: curr_seg.append(n)
    if curr_seg or curr_markers:
        segments.append({"m": curr_markers, "c": curr_seg})

    stream = ""
    print("--- 🔬 ASSEMBLING OPTIMIZED HYBRID STREAM ---")
    for i, seg in enumerate(segments):
        idx_seg = i + 1
        off = BEST_OFFSETS.get(idx_seg, 0)
        
        # Build key using Variant 2 Adjacency + Best Offset
        words = []
        for m in seg["m"]:
            s = get_digit_sum(m)
            base_idx = s - 1
            adj_idx = s + off - 1
            if 0 <= base_idx < len(doi_words) and 0 <= adj_idx < len(doi_words):
                words.append(doi_words[base_idx] + doi_words[adj_idx])
            else: words.append("a")
        
        key = "".join(words) if words else "a"
        
        # Decrypt
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key if 'A' <= c.upper() <= 'Z']
        for j, val in enumerate(seg["c"]):
            shift = key_seq[j % len(key_seq)]
            u_idx = (val - shift) - 1
            stream += doi_words[u_idx][0] if 0 <= u_idx < len(doi_words) else "_"
    return stream

optimized_raw = build_optimized_stream()

# 4. Final Final Transposition (Width 13 - The Physical Grid)
def final_transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows):
        if len(r) < w: rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows:
            res += row[col]
    return res

final_result = final_transpose(optimized_raw)

# 5. Semantic Highlight
target_words = ["iron", "pot", "gold", "silver", "north", "south", "about", "feet", "miles", "found"]
highlighted = final_result
for w in target_words: highlighted = highlighted.replace(w, f" **{w.upper()}** ")

report = f"""
============================================================
      🏆 FINAL CONSOLIDATED HYBRID RECONSTRUCTION
============================================================
Methodology: Variant 2 (DOI Adjacency) + Per-Segment Offsets
Geometry: Columnar Width 13 (Physical Grid)
============================================================

OPTIMIZED PLAIN TEXT:
{final_result}

LINGUISTIC HIGHLIGHTS:
{highlighted}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nConsolidated reconstruction saved to {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_result[:300])
