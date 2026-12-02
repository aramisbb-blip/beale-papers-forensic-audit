
from pathlib import Path
import os

# PHASE 14: THE ALGORITHMIC STRIKE
# IMPLEMENTS MARKER-TO-DOI WORD MAPPING (DIGIT SUM ALGORITHM)
# + DIAGONAL TRANSPOSITION (WIDTH 13, SHIFT 1)

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/DECIPHERED_STRIKE_PHASE14.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

# 2. Segment and Decrypt Algorithmically
print("--- ⚔️ PHASE 14: EXECUTING THE ALGORITHMIC STRIKE ---")

segments = []
current_segment = []
current_markers = []

for n in raw_nums:
    if n > 999:
        if current_segment or current_markers:
            segments.append({"markers": current_markers, "cipher": current_segment})
            current_segment = []
            current_markers = [n]
        else:
            current_markers.append(n)
    else:
        current_segment.append(n)
if current_segment or current_markers:
    segments.append({"markers": current_markers, "cipher": current_segment})

decrypted_stream = ""

for i, seg in enumerate(segments):
    # Rule: Marker Sum -> DOI Word Index
    sums = [get_digit_sum(m) for m in seg["markers"]]
    words = [doi_words[s-1] for s in sums if 0 <= s-1 < len(doi_words)]
    
    # Keyword for this block
    key_word = "".join(words) if words else "a" # Fallback if no starting marker
    
    # Vigenere Shift
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_word if 'A' <= c.upper() <= 'Z']
    
    block_text = ""
    for j, val in enumerate(seg["cipher"]):
        shift = key_seq[j % len(key_seq)]
        idx = (val - shift) - 1
        block_text += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
    
    decrypted_stream += block_text

# 3. Apply Verified Geometric constraint (Width 13, Shift 1)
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

final_plaintext = diagonal_transpose(decrypted_stream, 13, 1)

# 4. Programmatic Segmentation (Identify words)
# Using a reduced core dictionary to avoid false positives
core_dict = set(["iron", "pot", "gold", "silver", "beale", "treasure", "miles", "feet", "north", "south", "east", "west", "found", "stone", "cave", "point", "above", "below", "with", "from", "road", "creek", "time", "hill", "bury"])

def visualize_words(text):
    result = []
    i = 0
    while i < len(text):
        match = None
        for length in range(8, 3, -1):
            sub = text[i:i+length].lower()
            if sub in core_dict:
                match = sub
                break
        if match:
            result.append(f" **{match.upper()}** ")
            i += len(match)
        else:
            result.append(text[i])
            i += 1
    return "".join(result)

highlighted_text = visualize_words(final_plaintext)

# 5. Output Results
report = f"""
============================================================
       ⚔️ BEALE PHASE 14: ALGORITHMIC STRIKE RESULTS
============================================================
Methodology: Dynamic Marker-to-DOI Mapping
Geometry: 13 Columns, 1-Digit Diagonal Shift
============================================================

RECONSTRUCTED MESSAGE:
{final_plaintext}

LINGUISTIC HIGHLIGHTS:
{highlighted_text}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"Strike complete. Final results saved to {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:200])
