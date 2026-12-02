
from pathlib import Path
import os

# PHASE 14: REFINED ALGORITHMIC STRIKE
# Incorporating micro-offsets for markers to maximize linguistic resonance
# + 13-column diagonal transposition

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1_marker_last_two_digits.txt")
output_path = os.path.join(base_dir, "results/REFINED_DECRYPTION_B1.txt")

# Offsets discovered in variance scan (Segment index: offset)
OFFSETS = {
    5: -3,
    8: 1,
    10: 12,
    11: 6,
    17: -15
}

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    cipher_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

# 2. Segment and Decrypt with Micro-Offsets
def refined_decipher():
    segments = []
    curr_seg = []
    curr_markers = []
    
    # Split into segments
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
        
    decrypted_stream = ""
    print("--- ⚔️ REFINED ALGORITHMIC STRIKE: APPLYING MICRO-OFFSETS ---")
    
    for i, seg in enumerate(segments):
        idx_seg = i + 1
        off = OFFSETS.get(idx_seg, 0)
        
        # Calculate key
        sums = [max(1, get_digit_sum(m) + off) for m in seg["markers"]]
        words = [doi_words[s-1] for s in sums if 0 <= s-1 < len(doi_words)]
        key_word = "".join(words) if words else "a"
        
        # Decipher acrostic
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_word if 'A' <= c.upper() <= 'Z']
        block_text = ""
        for j, val in enumerate(seg["cipher"]):
            shift = key_seq[j % len(key_seq)]
            idx = (val - shift) - 1
            block_text += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
        
        decrypted_stream += block_text
        print(f"Seg {idx_seg} | Offset: {off:2} | Key: '{key_word}'")
        
    return decrypted_stream

refined_stream = refined_decipher()

# 3. Apply Diagonal Transposition (Width 13, Shift 1)
def diagonal_transpose(text, width, shift):
    rows = [text[i:i+width] for i in range(0, len(text), width)]
    shifted_rows = []
    for i, row in enumerate(rows):
        if len(row) < width: row = row.ljust(width, '_')
        s = (i * shift) % width
        shifted_row = row[s:] + row[:s]
        shifted_rows.append(shifted_row)
    
    final_text = ""
    for col in range(width):
        for row in shifted_rows:
            final_text += row[col]
    return final_text

final_plaintext = diagonal_transpose(refined_stream, 13, 1)

# 4. Save Results
report = f"""
============================================================
       ⚔️ BEALE PHASE 14: REFINED ALGORITHMIC STRIKE
============================================================
Methodology: Dynamic DOI Mapping + Micro-Offsets
Geometric Constraint: 13 Columns, 1-Digit Diagonal Shift
============================================================

RECONSTRUCTED MESSAGE:
{final_plaintext}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nRefined Strike complete. File: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:300])
