
from pathlib import Path
import os

# PHASE 14-Y: FIRST-NUM KEY COMBINATION STRIKE
# Strategy: 
#   1. Key = Word(Sum(Marker)) + Word(First Num of Block)
#   2. Decryption starts at Position 2 (Index 1) of the block data.
#   3. Geometry: Width 13 physical grid.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/FIRST_NUM_KEY_STRIKE_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# 2. Segmenting
segments = []
current_segment, current_markers = [], []
for n in raw_nums:
    if n > 999:
        if current_segment or current_markers:
            segments.append({"m": current_markers, "c": current_segment})
            current_segment, current_markers = [], [n]
        else: current_markers.append(n)
    else: current_segment.append(n)
if current_segment or current_markers:
    segments.append({"m": current_markers, "c": current_segment})

# 3. Decrypt with Marker Sum + First Num Theory
def execute_first_num_theory():
    print("--- ⚔️ EXECUTING FIRST-NUM KEY COMBINATION STRIKE ---")
    full_stream = ""
    
    for i, seg in enumerate(segments):
        # Marker Word (Digit Sum)
        sums = [get_digit_sum(m) for m in seg["m"]]
        marker_word = "".join([doi_words[s-1] for s in sums if 0 < s <= len(doi_words)])
        
        # First Num Word
        # If segment has no data numbers, skip
        if not seg["c"]: continue
        
        first_num = seg["c"][0]
        first_num_word = doi_words[first_num-1] if 0 < first_num <= len(doi_words) else "a"
        
        # COMBINED KEY
        composite_key = marker_word + first_num_word
        if not composite_key: composite_key = "a"
        
        # Decryption starts at index 1 (Position 2)
        decryption_data = seg["c"][1:]
        
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in composite_key if 'A' <= c.upper() <= 'Z']
        
        decoded = ""
        for j, val in enumerate(decryption_data):
            shift = key_seq[j % len(key_seq)]
            u_idx = (val - shift) - 1
            decoded += doi_words[u_idx][0] if 0 <= u_idx < len(doi_words) else "_"
        
        full_stream += decoded
        print(f"Seg {i+1} | Key: '{composite_key}' | Data Chars: {len(decoded)}")
        
    return full_stream

final_stream = execute_first_num_theory()

# 4. Physical Alignment (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows: res += row[col]
    return res

final_plaintext = transpose(final_stream)

# 5. Semantic Highlight
target_words = ["iron", "pot", "gold", "silver", "beale", "road", "feet", "stone", "found"]
highlighted = final_plaintext
for w in target_words: highlighted = highlighted.replace(w, f" **{w.upper()}** ")

# 6. Save Report
report = f"""
============================================================
      ⚔️ BEALE PHASE 14: FIRST-NUM KEY RECONSTRUCTION
============================================================
Logic: Key = DOI[Sum(Marker)] + DOI[First word of block]
Decryption start: Position 2 of the block
Geometry: Width 13 Grid
============================================================

PLAIN TEXT STREAM:
{final_plaintext}

HIGHLIGHTS:
{highlighted}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"Strike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:300])
