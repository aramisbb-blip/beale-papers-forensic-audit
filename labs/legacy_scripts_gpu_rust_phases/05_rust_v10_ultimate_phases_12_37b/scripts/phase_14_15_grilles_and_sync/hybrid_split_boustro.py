
from pathlib import Path
import os

# PHASE 14-T: HYBRID SPLIT-MARKER + BOUSTROPHEDON
# Keys: Marker ABCD -> DOI[AB] + DOI[CD]
# Decryption: Alternating directions (FWD, REV, FWD...) per segment.
# Geometry: Width 13 physical grid.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/HYBRID_SPLIT_BOUSTRO_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

# 2. Segmenting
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

def decrypt_vigenere(cipher_part, key_str):
    if not key_str: key_str = "a"
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_str if 'A' <= c.upper() <= 'Z']
    decoded = ""
    for j, val in enumerate(cipher_part):
        shift = key_seq[j % len(key_seq)]
        idx = (val - shift) - 1
        decoded += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
    return decoded

# 3. Execute Hybrid Strike
print("--- ⚔️ EXECUTING HYBRID SPLIT-MARKER + BOUSTROPHEDON ---")
full_stream = ""

for i, seg in enumerate(segments):
    # KEY LOGIC: SPLIT-MARKER
    block_keys = []
    for m in seg["m"]:
        m_str = str(m).zfill(4)
        p1, p2 = int(m_str[:2]), int(m_str[2:])
        w1 = doi_words[p1-1] if 0 < p1 <= len(doi_words) else "a"
        w2 = doi_words[p2-1] if 0 < p2 <= len(doi_words) else "a"
        block_keys.append(w1 + w2)
    
    composite_key = "".join(block_keys) if block_keys else "a"
    
    # DIRECTION LOGIC: BOUSTROPHEDON
    cipher_data = seg["c"]
    direction = "FWD"
    if i % 2 != 0: # Alternating
        cipher_data = list(reversed(cipher_data))
        direction = "REV"
    
    decoded = decrypt_vigenere(cipher_data, composite_key)
    full_stream += decoded
    print(f"Seg {i+1} | Key: '{composite_key}' | Dir: {direction}")

# 4. Final Physical Alignment (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows: res += row[col]
    return res

final_plaintext = transpose(full_stream)

# 5. Analysis
report = f"""
============================================================
      ⚔️ BEALE PHASE 14: HYBRID SPLIT + BOUSTROPHEDON
============================================================
Logic 1: Split-Marker ABCD -> DOI[AB] + DOI[CD]
Logic 2: Boustrophedon Alternating Direction
Geometry: Width 13 Grid
============================================================

PLAIN TEXT STREAM:
{final_plaintext}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nHybrid strike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:300])
