
from pathlib import Path
import os

# PHASE 14-Q: MASTER KEY WITH MARKER RETENTION
# Strategy: Use the 93-char Master Key (concatenated marker words).
# Action: Decipher numbers, but KEEP markers in position as separators.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/MASTER_KEY_WITH_MARKERS.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

# 2. Extract Markers and Generate Master Key
marker_vals = [n for n in raw_nums if n > 999]
marker_words = []
for m in marker_vals:
    s = get_digit_sum(m)
    idx = s - 1
    if 0 <= idx < len(doi_words):
        marker_words.append(doi_words[idx])
    else:
        marker_words.append("a")

master_key = "".join(marker_words)
print(f"--- 🏺 MASTER KEY GENERATED: {master_key[:50]}... ---")

# 3. Decipher WITH Markers in place
def decipher_retaining_markers(stream, key):
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key if 'A' <= c.upper() <= 'Z']
    decoded = []
    key_ptr = 0
    
    for val in stream:
        if val > 999:
            # It's a marker. We keep it as a separator.
            # We DON'T advance the key pointer (theory: markers are non-consuming).
            decoded.append(f"[{val}]")
        else:
            # Standard number
            shift = key_seq[key_ptr % len(key_seq)]
            u_idx = (val - shift) - 1
            char = doi_words[u_idx][0] if 0 <= u_idx < len(doi_words) else "_"
            decoded.append(char)
            key_ptr += 1
            
    return "".join(decoded)

final_plaintext = decipher_retaining_markers(raw_nums, master_key)

# 4. Save and Analyze
report = f"""
============================================================
      🏺 BEALE PHASE 14: MASTER KEY + RETAINED MARKERS
============================================================
Logic: All 19 keywords concatenated into one master key.
Markers: Kept in sequence as [VALUE].
============================================================

FULL PLAIN TEXT:
{final_plaintext}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nReconstruction complete. Results: {output_path}")
print("\nMESSAGE PREVIEW (First 500 chars):")
print(final_plaintext[:500])

# 5. Quick Word Search
top_words = ["iron", "pot", "gold", "silver", "beale", "road", "stone", "found"]
for w in top_words:
    if w in final_plaintext.lower():
        print(f"🚨 [HIT] Detected: {w.upper()}")
