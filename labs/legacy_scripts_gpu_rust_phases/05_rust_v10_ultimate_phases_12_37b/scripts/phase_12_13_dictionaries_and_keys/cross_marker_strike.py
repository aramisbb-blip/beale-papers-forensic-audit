
from pathlib import Path
import os

# PHASE 14-K: CROSS-MARKER KEY STRIKE
# Key for Segment N = Word(Sum(Marker N)) + Word(Sum(Marker N+1))
# This models the "Overlapping Chain" encryption theory.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/CROSS_MARKER_KEY_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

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

# 3. Decrypt with Cross-Marker Key
def decrypt_cross():
    decrypted_stream = ""
    print("--- ⚔️ EXECUTING CROSS-MARKER KEY STRIKE ---")
    
    for i, seg in enumerate(segments):
        # Current Marker Words
        curr_sums = [get_digit_sum(m) for m in seg["m"]]
        curr_words = [doi_words[s-1] for s in curr_sums if 0 <= s-1 < len(doi_words)]
        
        # Next Marker Words
        next_words = []
        if i + 1 < len(segments):
            next_sums = [get_digit_sum(m) for m in segments[i+1]["m"]]
            next_words = [doi_words[s-1] for s in next_sums if 0 <= s-1 < len(doi_words)]
        
        # COMBINED KEY: Current + Next
        composite_key = "".join(curr_words + next_words)
        if not composite_key: composite_key = "a"
        
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in composite_key if 'A' <= c.upper() <= 'Z']
        
        block_text = ""
        for j, val in enumerate(seg["c"]):
            shift = key_seq[j % len(key_seq)]
            u_idx = (val - shift) - 1
            block_text += doi_words[u_idx][0] if 0 <= u_idx < len(doi_words) else "_"
        
        decrypted_stream += block_text
        print(f"Seg {i+1} | Key: '{composite_key}'")
        
    return decrypted_stream

final_stream = decrypt_cross()

# 4. Transposition check (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(width := w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

final_plaintext = transpose(final_stream)

# 5. Save and Analyze
report = f"=== PHASE 14-K: CROSS-MARKER KEY RECONSTRUCTION ===\n\n{final_plaintext}"
with open(output_path, 'w') as f:
    f.write(report)

print(f"\nStrike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:200])
