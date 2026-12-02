
from pathlib import Path
import os

# PHASE 14-Z: FIXED-LENGTH KEY STRIKE (8 & 13 CHARS)
# Strategy: 
#   1. Sum Marker digits -> Index in DOI.
#   2. Start from that word in DOI char stream.
#   3. Extract Key_8 (8 chars) and Key_13 (13 chars).
#   4. Decipher block twice.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/FIXED_LENGTH_KEYS_8_13.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
    
# We need the full char stream of DOI words concatenated for offset extraction
doi_full_stream = "".join(doi_words)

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

def decrypt_vigenere(cipher_part, key_str):
    if not key_str: key_str = "a"
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_str if 'A' <= c.upper() <= 'Z']
    decoded = ""
    for j, val in enumerate(cipher_part):
        shift = key_seq[j % len(key_seq)]
        idx = (val - shift) - 1
        decoded += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
    return decoded

# 3. Execute Fixed-Length Key Test
print("--- ⚔️ EXECUTING FIXED-LENGTH KEY STRIKE (8 & 13) ---")
report = "=== PHASE 14-Z: FIXED-LENGTH KEYS (8 & 13) RESULTS ===\n\n"

for i, seg in enumerate(segments):
    if not seg["m"]: continue
    
    # Starting position in DOI from Marker Sum
    sum_marker = get_digit_sum(seg["m"][0])
    
    # Character position of the word at sum_marker index
    # (1-based index)
    char_pos = 0
    for w_idx in range(sum_marker - 1):
        char_pos += len(doi_words[w_idx])
    
    # Extract keys
    key_8 = doi_full_stream[char_pos : char_pos + 8]
    key_13 = doi_full_stream[char_pos : char_pos + 13]
    
    # Pad if DOI stream ends early (unlikely)
    key_8 = key_8.ljust(8, 'a')
    key_13 = key_13.ljust(13, 'a')
    
    # Decrypt
    dec_8 = decrypt_vigenere(seg["c"], key_8)
    dec_13 = decrypt_vigenere(seg["c"], key_13)
    
    report += f"SEGMENT {i+1} (Marker: {seg['m'][0]} | Sum: {sum_marker})\n"
    report += f"  Key-8:  '{key_8}'  -> Text: {dec_8}\n"
    report += f"  Key-13: '{key_13}' -> Text: {dec_13}\n\n"
    
    print(f"Segment {i+1} processed.")

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nStrike complete. Results: {output_path}")
