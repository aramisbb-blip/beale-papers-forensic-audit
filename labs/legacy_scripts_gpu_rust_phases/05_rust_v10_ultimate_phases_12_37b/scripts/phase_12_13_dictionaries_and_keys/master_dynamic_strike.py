
from pathlib import Path
import os

# PHASE 14-P: MASTER DYNAMIC KEY STRIKE
# Strategy: Combine ALL marker-derived words into one massive key string.
# Action: Decipher ONLY the numbers < 1000 from Cipher 1 using this key.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/MASTER_DYNAMIC_KEY_DECRYPTION.txt")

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
print(f"--- 🏺 MASTER DYNAMIC KEY GENERATED ---")
print(f"Key Length: {len(master_key)} characters")
print(f"Key Content: {master_key[:100]}...")

# 3. Extract Cipher Data (Numbers < 1000)
pure_cipher_stream = [n for n in raw_nums if n <= 999]
print(f"Pure Data Stream: {len(pure_cipher_stream)} numbers (Excluding {len(marker_vals)} markers)")

# 4. Decipher Vigenere (Linear)
def decipher_vigenere(stream, key):
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key if 'A' <= c.upper() <= 'Z']
    decoded = ""
    for i, val in enumerate(stream):
        shift = key_seq[i % len(key_seq)]
        u_idx = (val - shift) - 1
        if 0 <= u_idx < len(doi_words):
            decoded += doi_words[u_idx][0]
        else:
            decoded += "_"
    return decoded

final_plaintext = decipher_vigenere(pure_cipher_stream, master_key)

# 5. Save and Analyze
report = f"""
============================================================
      🏺 BEALE PHASE 14: MASTER DYNAMIC KEY RESULTS
============================================================
Logic: Concatenated words of all 19 markers as a single key.
Input: Cipher 1 excluding all values > 999.
Key: {master_key}
============================================================

FULL PLAIN TEXT:
{final_plaintext}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nMaster Strike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:400])

# 6. Quick Highlighting for core words
top_words = ["iron", "pot", "gold", "silver", "beale", "road", "stone", "found"]
for w in top_words:
    if w in final_plaintext.lower():
        print(f"🚨 [HIT] Word found in master stream: {w.upper()}")
