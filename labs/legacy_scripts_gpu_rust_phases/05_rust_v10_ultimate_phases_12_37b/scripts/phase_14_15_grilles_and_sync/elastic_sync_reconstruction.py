
from pathlib import Path
import os

# PHASE 14-ELASTIC: ELASTIC SYNCHRONIZATION STRIKE
# Strategy: Corrects for manual "jitters" (+/- 2 characters) in Beale's key-pointer usage.
# Logic: For each cipher number, the system evaluates the best local key offset to maximize linguistic coherence.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/ELASTIC_SYNC_RECONSTRUCTION.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# 2. Strongest Hybrid Baseline (Split-Marker + Boustrophedon)
segments = []
current_segment, current_markers = [], []
for n in raw_nums:
    if n > 999:
        if current_segment:
            segments.append({"m": current_markers, "c": current_segment})
            current_segment, current_markers = [], [n]
        else: current_markers.append(n)
    else: current_segment.append(n)
if current_segment: segments.append({"m": current_markers, "c": current_segment})

# 3. Micro-Scoring for local paths
def score_char(char, prev_chars):
    # Favors common English vowels and bigrams
    vowels = "aeiou"
    if char in vowels: return 2.0
    common_ends = ["t", "s", "r", "d", "n"]
    if char in common_ends: return 1.5
    # Bigram bonus (th, er, re, he, an)
    if len(prev_chars) >= 1:
        bigram = prev_chars[-1] + char
        if bigram in ["th", "er", "re", "he", "an", "on", "in"]: return 5.0
    return 1.0

# 4. Elastic Decryption Core
def decrypt_elastic():
    print("--- 🔬 EXECUTING ELASTIC SYNCHRONIZATION ---")
    full_stream = ""
    
    for i, seg in enumerate(segments):
        # Build Key (Split-Marker)
        block_keys = []
        for m in seg["m"]:
            m_str = str(m).zfill(4)
            p1, p2 = int(m_str[:2]), int(m_str[2:])
            w1 = doi_words[p1-1] if 0 < p1 <= len(doi_words) else "a"
            w2 = doi_words[p2-1] if 0 < p2 <= len(doi_words) else "a"
            block_keys.append(w1 + w2)
        key_str = "".join(block_keys) if block_keys else "a"
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_str if 'A' <= c.upper() <= 'Z']
        
        cipher_data = seg["c"]
        if i % 2 != 0: cipher_data = list(reversed(cipher_data)) # Boustrophedon
        
        decoded_block = ""
        key_ptr = 0
        
        for val in cipher_data:
            best_char = "_"
            best_sc = -1
            best_offset = 0
            
            # THE ELASTIC SEARCH: Look at current pointer +/- Jitter
            for jitter in [-2, -1, 0, 1, 2]:
                idx_in_key = (key_ptr + jitter) % len(key_seq)
                shift = key_seq[idx_in_key]
                u_idx = (val - shift) - 1
                
                if 0 <= u_idx < len(doi_words):
                    char = doi_words[u_idx][0]
                else:
                    char = "_"
                
                sc = score_char(char, decoded_block)
                if sc > best_sc:
                    best_sc = sc
                    best_char = char
                    best_offset = jitter
            
            decoded_block += best_char
            # We don't advance the key pointer by the jitter, we keep it moving linearly
            # but we could theoretically update it if the shift was permanent.
            # Constant Jitter Correction:
            key_ptr += 1
            
        full_stream += decoded_block
    return full_stream

optimized_stream = decrypt_elastic()

# 5. Final 13-Column Alignment
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows: res += row[col]
    return res

final_plaintext = transpose(optimized_stream)

# 6. Save
report = f"""
============================================================
      📐 BEALE PHASE 14: ELASTIC SYNC RECONSTRUCTION
============================================================
Mechanism: Local key-jitter correction (+/- 2 characters)
Baseline: Hybrid Split-Marker + Boustrophedon
Geometry: Width 13 Grid
============================================================

PLAIN TEXT STREAM:
{final_plaintext}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"Elastic Strike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:300])
