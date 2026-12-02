
from pathlib import Path
import os

# PHASE 14-AA: FIXED-LENGTH KEY + BOUSTROPHEDON HYBRID
# Strategy: 
#   1. Extract Key_8 and Key_13 from the DOI starting at the marker-sum word.
#   2. Apply Boustrophedon (alternating direction) to cipher segments.
#   3. Decipher and organize in a 13-column grid.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/HYBRID_FIXED_BOUSTRO_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
doi_full_stream = "".join(doi_words)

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

def decrypt_vigenere(cipher, key_str):
    seq = [(ord(c.upper()) - ord('A') + 1) for c in key_str if 'A' <= c.upper() <= 'Z']
    if not seq: seq = [1]
    return "".join([doi_words[(val - seq[j % len(seq)]) - 1][0] if 0 <= (val - seq[j % len(seq)]) - 1 < len(doi_words) else "_" for j, val in enumerate(cipher)])

# 3. Execute Hybrid Strike
def execute_hybrid(key_length):
    full_text = ""
    print(f"Executing Boustrophedon with Key-{key_length}...")
    for i, seg in enumerate(segments):
        # Extract Word Index from Marker Sum
        sum_val = get_digit_sum(seg["m"][0]) if seg["m"] else 1
        
        # Find char position in DOI stream
        char_pos = 0
        for w_idx in range(sum_val - 1):
            char_pos += len(doi_words[w_idx])
        
        # Extract fixed length key
        key = doi_full_stream[char_pos : char_pos + key_length].ljust(key_length, 'a')
        
        # Apply Boustrophedon direction
        cipher_data = seg["c"]
        if i % 2 != 0: # Reverse every odd segment index
            cipher_data = list(reversed(cipher_data))
        
        full_text += decrypt_vigenere(cipher_data, key)
    return full_text

results = {
    "BOUSTRO_KEY_8": execute_hybrid(8),
    "BOUSTRO_KEY_13": execute_hybrid(13)
}

# 4. Physical Layout (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows: res += row[col]
    return res

report = "=== PHASE 14-AA: BOUSTROPHEDON + FIXED-LENGTH KEYS REPORT ===\n\n"
for name, raw in results.items():
    t13 = transpose(raw)
    report += f"=== {name} ===\n{t13[:500]}\n\n"

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nHybrid reconstruction complete. Results: {output_path}")

# 5. Search for indicators
keywords = ["iron", "pot", "gold", "silver", "beale", "find", "rock", "stone", "feet", "miles"]
for name, raw in results.items():
    print(f"\nScanning {name}:")
    t13 = transpose(raw).lower()
    for kw in keywords:
        if kw in t13:
            pos = t13.find(kw)
            print(f"  [DETECTED] '{kw.upper()}' at position {pos}")
            print(f"  Context: ...{t13[max(0, pos-20):pos+20]}...")
