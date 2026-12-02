
from pathlib import Path
import os

# PHASE 14-G: DOUBLE TRANSPOSITION STRIKE (8 -> 13)
# Sequence: Deciphered Stream -> Columnar(8) -> Columnar(13)

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1_marker_last_two_digits.txt")
output_path = os.path.join(base_dir, "results/DOUBLE_TRANSPOSITION_8x13.txt")

# Valid Offsets from earlier scan
OFFSETS = {5: -3, 8: 1, 10: 12, 11: 6, 17: -15}

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    cipher_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

# 2. Refined DOI Mapping Decryption
def get_stream():
    segments = []
    curr_seg, curr_markers = [], []
    for n in cipher_nums:
        if n > 999:
            if curr_seg:
                segments.append({"markers": curr_markers, "cipher": curr_seg})
                curr_seg, curr_markers = [], [n]
            else: curr_markers.append(n)
        else: curr_seg.append(n)
    if curr_seg: segments.append({"markers": curr_markers, "cipher": curr_seg})
    
    stream = ""
    for i, seg in enumerate(segments):
        off = OFFSETS.get(i+1, 0)
        sums = [max(1, get_digit_sum(m) + off) for m in seg["markers"]]
        words = [doi_words[s-1] for s in sums if 0 <= s-1 < len(doi_words)]
        key_word = "".join(words) if words else "a"
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_word if 'A' <= c.upper() <= 'Z']
        for j, val in enumerate(seg["cipher"]):
            shift = key_seq[j % len(key_seq)]
            idx = (val - shift) - 1
            stream += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
    return stream

# 3. Transposition Core function
def transpose(text, width):
    rows = [text[i:i+width] for i in range(0, len(text), width)]
    for i, row in enumerate(rows):
        if len(row) < width: rows[i] = row.ljust(width, '_')
    res = ""
    for col in range(width):
        for row in rows:
            res += row[col]
    return res

# 4. EXECUTE DOUBLE STRIKE
print(f"--- 🛡️ PHASE 14: DOUBLE TRANSPOSITION STRIKE ---")
raw_stream = get_stream()

# Layer 1: Width 8 (The Logical Spacing)
layer1 = transpose(raw_stream, 8)

# Layer 2: Width 13 (The Physical Grid)
layer2 = transpose(layer1, 13)

# 5. Analysis & Save
core_dict = ["iron", "pot", "gold", "silver", "north", "south", "road", "feet", "miles", "about"]

def highlight(text):
    import re
    res = text
    for w in core_dict:
        res = res.replace(w, f" **{w.upper()}** ")
    return res

report = f"""
============================================================
      🛡️ BEALE PHASE 14: DOUBLE TRANSPOSITION RESULTS
============================================================
Pipeline: Algorithmic DOI -> Transpose(8) -> Transpose(13)
============================================================

FINAL RECONSTRUCTION:
{layer2}

LITERARY HIGHLIGHTS:
{highlight(layer2)}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"Double Strike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(layer2[:300])
