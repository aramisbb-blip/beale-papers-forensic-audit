
from pathlib import Path
import os

# PHASE 14-M: REVERSAL SEGMENT STRIKE
# Logic: Reverse the order of cipher numbers WITHIN each segment BEFORE deciphering.
# Tests: Dynamic Key, Adjacent Key, and Running Key variants.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/SEGMENT_REVERSAL_STRIKE.txt")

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

def decrypt_running(cipher_part, start_idx):
    running_key_str = "".join(doi_words[start_idx:])
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in running_key_str if 'A' <= c.upper() <= 'Z']
    decoded = ""
    for j, val in enumerate(cipher_part):
        if j >= len(key_seq):
            decoded += "_"
            continue
        shift = key_seq[j]
        idx = (val - shift) - 1
        decoded += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
    return decoded

# 3. EXECUTE REVERSAL TESTS
def execute_reversal_strike(mode):
    full_text = ""
    for i, seg in enumerate(segments):
        # !! REVERSAL LOGIC !!
        reversed_cipher = list(reversed(seg["c"]))
        
        sums = [get_digit_sum(m) for m in seg["m"]]
        base_idx = sums[0] - 1 if sums else 0
        
        if mode == "DYNAMIC":
            key = "".join([doi_words[s-1] for s in sums if 0 <= s-1 < len(doi_words)])
            full_text += decrypt_vigenere(reversed_cipher, key)
        elif mode == "ADJACENT":
            # Word N + Word N+1
            key = ""
            for s in sums:
                idx = s-1
                w1 = doi_words[idx] if 0 <= idx < len(doi_words) else "a"
                w2 = doi_words[idx+1] if 0 <= idx+1 < len(doi_words) else "a"
                key += w1 + w2
            full_text += decrypt_vigenere(reversed_cipher, key)
        elif mode == "RUNNING":
            full_text += decrypt_running(reversed_cipher, base_idx)
            
    return full_text

print(f"--- ⚔️ PHASE 14-M: REVERSAL SEGMENT STRIKE ---")
results = {
    "REV_DYNAMIC_SUM": execute_reversal_strike("DYNAMIC"),
    "REV_ADJACENT_DOI": execute_reversal_strike("ADJACENT"),
    "REV_RUNNING_KEY": execute_reversal_strike("RUNNING")
}

# 4. Transposition & Scoring (Width 13 Baseline)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

report = "--- SEGMENT REVERSAL STRIKE REPORT ---\n\n"
for name, raw in results.items():
    t13 = transpose(raw)
    report += f"=== {name} ===\n{t13[:500]}\n\n"

with open(output_path, 'w') as f:
    f.write(report)

print(f"Reversal strike complete. Results: {output_path}")
