
from pathlib import Path
import os

# PHASE 14-I: VARIANT 2 BRUTE FORCE (ADJACENCY OFFSET)
# Testing Key = DOI[Sum] + DOI[Sum + Offset] in range +/- 15
# No transposition, raw decipherment check.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/VARIANT2_ADJACENCY_BRUTE.txt")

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
            segments.append({"markers": current_markers, "cipher": current_segment})
            current_segment, current_markers = [], [n]
        else: current_markers.append(n)
    else: current_segment.append(n)
if current_segment or current_markers:
    segments.append({"markers": current_markers, "cipher": current_segment})

# 3. Micro-Dict for Scoring
core_words = set(["iron", "pot", "gold", "silver", "north", "south", "road", "feet", "miles", "about", "point", "above", "found", "stone", "cave", "creek", "bury"])
# Structure words
structure_words = set(["the", "and", "for", "with", "that", "this", "been", "from", "have", "not"])

def score_text(text):
    s = 0
    t = text.lower()
    for w in core_words:
        if w in t: s += 50 # High weight for treasure nouns
    for w in structure_words:
        s += t.count(w) * 5
    return s

# 4. Execute Brute Force
print("--- ⚔️ PHASE 14-I: VARIANT 2 BRUTE FORCE (+/- 15 DOI OFFSET) ---")
report = "=== VARIANT 2 ADJACENCY OFFSET SCAN ===\n\n"

for i, seg in enumerate(segments):
    if not seg["markers"]: continue
    
    idx_seg = i + 1
    best_offset = 0
    best_score = -1
    best_text = ""
    best_key = ""
    
    print(f"Scanning Segment {idx_seg}...")
    
    for off in range(-15, 16):
        # Generate composite key for this block
        block_keys = []
        for m in seg["markers"]:
            s = get_digit_sum(m)
            base_idx = s - 1
            adj_idx = s + off - 1
            
            if 0 <= base_idx < len(doi_words) and 0 <= adj_idx < len(doi_words):
                block_keys.append(doi_words[base_idx] + doi_words[adj_idx])
            else:
                block_keys.append("a") # Fallback
                
        composite_key = "".join(block_keys)
        # Decipher Vigenere Acrostic
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in composite_key if 'A' <= c.upper() <= 'Z']
        decoded = ""
        for j, val in enumerate(seg["cipher"]):
            shift = key_seq[j % len(key_seq)]
            idx = (val - shift) - 1
            decoded += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
        
        sc = score_text(decoded)
        if sc > best_score:
            best_score = sc
            best_offset = off
            best_text = decoded
            best_key = composite_key
            
    report += f"SEGMENT {idx_seg} | Best Offset: {best_offset} | Key: '{best_key}' | Score: {best_score}\n"
    report += f"TEXT: {best_text}\n\n"

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nBrute force completed. Results in {output_path}")
