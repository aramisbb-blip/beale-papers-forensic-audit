
from pathlib import Path
import os

# PHASE 14-N: BOUSTROPHEDON & KEY REVERSAL
# Models alternating direction of cipher segments and key sequences.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/BOUSTROPHEDON_STRIKE.txt")

with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# Segmenting
segments = []
curr_c, curr_m = [], []
for n in raw_nums:
    if n > 999:
        if curr_c: segments.append({"m": curr_m, "c": curr_c}); curr_c, curr_m = [], [n]
        else: curr_m.append(n)
    else: curr_c.append(n)
if curr_c: segments.append({"m": curr_m, "c": curr_c})

def decrypt(cipher, key_str):
    seq = [(ord(c.upper()) - ord('A') + 1) for c in key_str if 'A' <= c.upper() <= 'Z']
    if not seq: seq = [1]
    return "".join([doi_words[(val - seq[j % len(seq)]) - 1][0] if 0 <= (val - seq[j % len(seq)]) - 1 < len(doi_words) else "_" for j, val in enumerate(cipher)])

def execute_boustrophedon():
    stream = ""
    for i, seg in enumerate(segments):
        key = "".join([doi_words[get_digit_sum(m)-1] for m in seg["m"]])
        if not key: key = "a"
        
        # Segment direction alternate
        cipher = seg["c"]
        if i % 2 != 0: # Odd segments are reversed
            cipher = list(reversed(cipher))
        
        stream += decrypt(cipher, key)
    return stream

def execute_reversed_keys():
    stream = ""
    for i, seg in enumerate(segments):
        key = "".join([doi_words[get_digit_sum(m)-1] for m in seg["m"]])
        if not key: key = "a"
        # KEY REVERSAL
        stream += decrypt(seg["c"], key[::-1])
    return stream

print("--- ⚔️ PHASE 14-N: BOUSTROPHEDON & KEY REVERSAL ---")
results = {
    "BOUSTROPHEDON_C1": execute_boustrophedon(),
    "REVERSED_KEYS": execute_reversed_keys()
}

# Transposition 13
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows: res += row[col]
    return res

report = "--- BOUSTROPHEDON & KEY REVERSAL REPORT ---\n\n"
for name, raw in results.items():
    res = transpose(raw)
    report += f"=== {name} ===\n{res[:500]}\n\n"

with open(output_path, 'w') as f:
    f.write(report)
print(f"Results saved to {output_path}")
