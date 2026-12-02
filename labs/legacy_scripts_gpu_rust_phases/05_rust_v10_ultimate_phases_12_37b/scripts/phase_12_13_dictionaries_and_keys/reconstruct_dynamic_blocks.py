
import os
from pathlib import Path

# Dynamic marker hypothesis parameters
base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")

# 1. Load DOI
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

# 2. Load Cipher and Segment Blocks
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

segments = []
current_segment = []
current_markers = []

for n in raw_nums:
    if n > 999:
        if current_segment or current_markers:
            segments.append({"markers": current_markers, "cipher": current_segment})
            current_segment = []
            current_markers = [n]
        else:
            current_markers.append(n)
    else:
        current_segment.append(n)
if current_segment or current_markers:
    segments.append({"markers": current_markers, "cipher": current_segment})

# 3. Decipher Block by Block
plaintext_parts = []

print("--- DYNAMIC BLOCK RECONSTRUCTION ---")
for i, seg in enumerate(segments):
    # Generate key for this block
    sums = [get_digit_sum(m) for m in seg["markers"]]
    words = []
    for s in sums:
        idx = s - 1 # 1-based to 0-based
        if 0 <= idx < len(doi_words):
            words.append(doi_words[idx])
    
    key_word = "".join(words)
    if not key_word: key_word = "a" # Fallback if no markers (first block)
    
    # Decipher Acrostic Vigenere
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_word if 'A' <= c.upper() <= 'Z']
    decoded = ""
    for j, val in enumerate(seg["cipher"]):
        shift = key_seq[j % len(key_seq)]
        idx = (val - shift) - 1
        if 0 <= idx < len(doi_words):
            decoded += doi_words[idx][0]
        else:
            decoded += "_"
    
    plaintext_parts.append(decoded)
    print(f"Block {i+1} | Key: '{key_word}' | Text: {decoded[:50]}...")

full_text = "".join(plaintext_parts)
print(f"\nRAW FULL TEXT:\n{full_text}")

# 4. Run simple transposition analysis to check readability
print("\n--- TRANSPOSITION ANALYSIS ON DYNAMIC BLOCKS ---")
def columnar_transpose(text, width):
    rows = [text[i:i+width] for i in range(0, len(text), width)]
    transposed = ""
    for col in range(width):
        for row in rows:
            if col < len(row): transposed += row[col]
    return transposed

for w in [9, 13, 38]:
    t = columnar_transpose(full_text, w)
    print(f"\nWIDTH {w}:")
    print(t[:200])
