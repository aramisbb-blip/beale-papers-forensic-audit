
from pathlib import Path
import os

# PHASE 14-F: COMPOSITE GRID 8x13 ATTACK
# Uses the Algorithmic DOI Decryption + the nested 8x13 physical grid theory.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1_marker_last_two_digits.txt")
output_path = os.path.join(base_dir, "results/GRID_8X13_RECONSTRUCTION.txt")

# Offsets discovered in previous variance scan
OFFSETS = {5: -3, 8: 1, 10: 12, 11: 6, 17: -15}

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    cipher_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

# 2. Refined Algorithmic Decryption (DOI Mapping)
def get_decrypted_stream():
    segments = []
    curr_seg = []
    curr_markers = []
    for n in cipher_nums:
        if n > 999:
            if curr_seg or curr_markers:
                segments.append({"markers": curr_markers, "cipher": curr_seg})
                curr_seg = []
                curr_markers = [n]
            else:
                curr_markers.append(n)
        else:
            curr_seg.append(n)
    if curr_seg or curr_markers:
        segments.append({"markers": curr_markers, "cipher": curr_seg})
        
    stream = ""
    for i, seg in enumerate(segments):
        idx_seg = i + 1
        off = OFFSETS.get(idx_seg, 0)
        sums = [max(1, get_digit_sum(m) + off) for m in seg["markers"]]
        words = [doi_words[s-1] for s in sums if 0 <= s-1 < len(doi_words)]
        key_word = "".join(words) if words else "a"
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_word if 'A' <= c.upper() <= 'Z']
        
        for j, val in enumerate(seg["cipher"]):
            shift = key_seq[j % len(key_seq)]
            idx = (val - shift) - 1
            stream += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
    return stream

refined_stream = get_decrypted_stream()

# 3. 8X13 Composite Grid Reconstruction
# Theory: Word-blocks of 8 length inside a 13-column paper grid.
def composite_grid_transpose(text, inner=8, outer=13):
    print(f"Applying Composite Grid: {inner} blocks inside {outer} columns...")
    
    # Step 1: Re-align into the 8-char logical blocks
    blocks = [text[i:i+inner] for i in range(0, len(text), inner)]
    
    # Step 2: Transpose the outer physical grid (13 columns)
    # We treat each block as an atomic unit or read them in a 13-column pattern
    rows = [text[i:i+outer] for i in range(0, len(text), outer)]
    for i, row in enumerate(rows):
        if len(row) < outer: rows[i] = row.ljust(outer, '_')
    
    final_text = ""
    for col in range(outer):
        for row in rows:
            final_text += row[col]
            
    return final_text

# 4. Generate variants of the composite theory
results = []
results.append(("Standard 13/1", refined_stream)) # Baseline

# Try nested 8-in-13
# (Actually, let's test if the distance 8 means we should use width 8)
results.append(("Width 8", composite_grid_transpose(refined_stream, inner=8, outer=8)))

# Try the "Collision" width (GCD was 272, divisors 8, 17, 34)
results.append(("Width 17", composite_grid_transpose(refined_stream, inner=8, outer=17)))

with open(output_path, 'w') as f:
    f.write("--- 🛡️ COMPOSITE GRID RECONSTRUCTION REPORT ---\n\n")
    for name, text in results:
        f.write(f"=== {name} ===\n{text}\n\n")

print(f"Reconstruction complete. Results saved to {output_path}")
print("PREVIEW OF WIDTH 8 (THE DISTANCE 8 THEORY):")
# Highlight words in Width 8
core_dict = ["iron", "pot", "gold", "silver", "north", "south", "road", "point"]
w8_text = results[1][1]
for kw in core_dict:
    if kw in w8_text:
        print(f"  [FOUND '{kw.upper()}']")
print(w8_text[:200])
