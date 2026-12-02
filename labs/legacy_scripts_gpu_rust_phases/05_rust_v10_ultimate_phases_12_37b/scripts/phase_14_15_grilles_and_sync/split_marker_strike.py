
from pathlib import Path
import os

# PHASE 14-S: SPLIT-MARKER DIGIT KEY STRIKE
# Strategy: Marker (ABCD) -> Key = DOI[AB] + DOI[CD]
# Example: 1701 -> DOI[17] + DOI[01]

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/SPLIT_MARKER_KEY_DECRYPTION.txt")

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

# 3. Execute Split-Marker Logic
print("--- ⚔️ EXECUTING SPLIT-MARKER DIGIT KEY STRIKE (AB + CD) ---")
full_stream = ""
print(f"{'Segment':<10} | {'Marker':<10} | {'Split':<10} | {'Key Word'}")
print("-" * 50)

for i, seg in enumerate(segments):
    block_keys = []
    marker_desc = ""
    split_desc = ""
    
    if not seg["m"]:
        composite_key = "a"
    else:
        for m in seg["m"]:
            m_str = str(m).zfill(4) # Ensure 4 digits
            p1 = int(m_str[:2])
            p2 = int(m_str[2:])
            
            w1 = doi_words[p1-1] if 0 < p1 <= len(doi_words) else "a"
            w2 = doi_words[p2-1] if 0 < p2 <= len(doi_words) else "a"
            
            block_keys.append(w1 + w2)
            marker_desc += str(m) + " "
            split_desc += f"({p1},{p2}) "
            
        composite_key = "".join(block_keys)
        
    decoded = decrypt_vigenere(seg["c"], composite_key)
    full_stream += decoded
    
    print(f"{i+1:<10} | {marker_desc:<10} | {split_desc:<10} | '{composite_key}'")

# 4. Final Physical Alignment (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows: res += row[col]
    return res

final_plaintext = transpose(full_stream)

# 5. Semantic Highlight
target_words = ["iron", "pot", "gold", "silver", "beale", "road", "feet", "stone", "found", "miles"]
highlighted = final_plaintext
for w in target_words: highlighted = highlighted.replace(w, f" **{w.upper()}** ")

# 6. Save
report = f"""
============================================================
      ⚔️ BEALE PHASE 14: SPLIT-MARKER KEY RESULTS
============================================================
Logic: Marker ABCD -> Key(DOI[AB] + DOI[CD])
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

print(f"\nStrike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:300])
