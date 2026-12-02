
from pathlib import Path
import os

# PHASE 14-H: EXTENDED DYNAMIC KEY STRIKE
# Tests two advanced variant theories for block-level keys derived from markers.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/EXTENDED_DYNAMIC_VARIANTS_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

# 2. Re-segment Cipher 1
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

def decrypt_block(cipher, key):
    if not key: return "_" * len(cipher)
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key if 'A' <= c.upper() <= 'Z']
    decoded = ""
    for j, val in enumerate(cipher):
        shift = key_seq[j % len(key_seq)]
        idx = (val - shift) - 1
        decoded += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
    return decoded

# 3. Test Variants
def execute_test(name, key_gen_fn):
    print(f"Executing: {name}...")
    full_text = ""
    for i, seg in enumerate(segments):
        if not seg["markers"]:
            full_text += decrypt_block(seg["cipher"], "a")
            continue
        
        # Get base words from marker sums
        sums = [get_digit_sum(m) for m in seg["markers"]]
        block_keys = []
        for s in sums:
            idx = s - 1
            if 0 <= idx < len(doi_words):
                w = doi_words[idx]
                k = key_gen_fn(w, idx)
                block_keys.append(k)
        
        composite_key = "".join(block_keys)
        full_text += decrypt_block(seg["cipher"], composite_key)
    return full_text

# Variant 1 Logic (Mirroring)
def gen_v1a(w, idx): return w + w[::-1]
def gen_v1b(w, idx): return w[::-1] + w

# Variant 2 Logic (DOI Sequence)
def gen_v2(w, idx):
    if idx + 1 < len(doi_words):
        return w + doi_words[idx + 1]
    return w

print("--- ⚔️ PHASE 14-H: EXTENDED DYNAMIC VARIANTS ---")

results = {
    "V1_MIRROR_NORMAL_FIRST": execute_test("Variant 1A (Word+Reverse)", gen_v1a),
    "V1_MIRROR_REVERSE_FIRST": execute_test("Variant 1B (Reverse+Word)", gen_v1b),
    "V2_DOI_ADJACENT": execute_test("Variant 2 (Adjacent DOI words)", gen_v2)
}

# 4. Transposition & Scoring (Width 13 Baseline)
def simple_transpose(text, w):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

report = "--- EXTENDED DYNAMIC VARIANTS DECRYPTION REPORT ---\n\n"
for name, text in results.items():
    t13 = simple_transpose(text, 13)
    report += f"=== {name} ===\n{t13[:500]}\n\n"

with open(output_path, 'w') as f:
    f.write(report)

print(f"Variant strike complete. Results in {output_path}")
