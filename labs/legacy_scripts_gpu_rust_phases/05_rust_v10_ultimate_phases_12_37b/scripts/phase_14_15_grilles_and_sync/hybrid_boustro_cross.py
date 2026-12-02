
from pathlib import Path
import os

# PHASE 14-O: HYBRID BOUSTROPHEDON + CROSS-MARKER STRIKE
# Strategy: 
# 1. Segments are decrypted in alternating directions (Normal, Reversed, Normal...).
# 2. Each segment uses a composite key: DOI Word(Marker N) + DOI Word(Marker N+1).
# 3. Final 13-column physical layout applied.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/HYBRID_BOUSTRO_CROSS_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# 2. Segmenting
segments = []
curr_c, curr_m = [], []
for n in raw_nums:
    if n > 999:
        if curr_c: segments.append({"m": curr_m, "c": curr_c}); curr_c, curr_m = [], [n]
        else: curr_m.append(n)
    else: curr_c.append(n)
if curr_c: segments.append({"m": curr_m, "c": curr_c})

# 3. Hybrid Decryption
def execute_hybrid():
    print("--- ⚔️ EXECUTING HYBRID BOUSTROPHEDON + CROSS-MARKER ---")
    stream = ""
    for i, seg in enumerate(segments):
        # CROSS-MARKER KEY
        curr_words = [doi_words[get_digit_sum(m)-1] for m in seg["m"]]
        next_words = []
        if i + 1 < len(segments):
            next_words = [doi_words[get_digit_sum(m)-1] for m in segments[i+1]["m"]]
        
        composite_key = "".join(curr_words + next_words)
        if not composite_key: composite_key = "a"
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in composite_key if 'A' <= c.upper() <= 'Z']
        
        # BOUSTROPHEDON (REVERSAL of cipher part)
        cipher_part = seg["c"]
        if i % 2 != 0: # Alternating
            cipher_part = list(reversed(cipher_part))
            
        # Vigenere Decrypt
        decoded = ""
        for j, val in enumerate(cipher_part):
            shift = key_seq[j % len(key_seq)]
            u_idx = (val - shift) - 1
            decoded += doi_words[u_idx][0] if 0 <= u_idx < len(doi_words) else "_"
        
        stream += decoded
        print(f"Seg {i+1} | Key: '{composite_key}' | Dir: {'REV' if i % 2 != 0 else 'FWD'}")
        
    return stream

final_raw = execute_hybrid()

# 4. Transposition Grid 13
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows: res += row[col]
    return res

final_plaintext = transpose(final_raw)

# 5. Semantic Highlight
target_words = ["iron", "pot", "gold", "silver", "beale", "road", "feet", "stone"]
highlighted = final_plaintext
for w in target_words: highlighted = highlighted.replace(w, f" **{w.upper()}** ")

# 6. Save Report
report = f"""
============================================================
      ⚔️ BEALE PHASE 14: HYBRID RECONSTRUCTION
============================================================
Pipeline: Boustrophedon (Alternating Segments)
Keys: Cross-Marker (Current + Next Word)
Geometry: 13-Column Grid
============================================================

PLAIN TEXT STREAM:
{final_plaintext}

HIGHLIGHTS:
{highlighted}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nHybrid reconstruction complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:300])
