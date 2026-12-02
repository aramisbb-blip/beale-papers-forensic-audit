
from pathlib import Path
import os

# PHASE 14-U: SLIDING SHIFT SCAN ON HYBRID STREAM
# Strategy: Take the Hybrid Split-Marker + Boustrophedon stream and apply 
# a range of diagonal shifts (+/- 20) to find the optimal geometric alignment.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/SLIDING_SHIFT_SCAN_HYBRID.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# 2. Re-generate the Hybrid Stream (Split-Marker + Boustrophedon)
def get_hybrid_stream():
    segments = []
    curr_c, curr_m = [], []
    for n in raw_nums:
        if n > 999:
            if curr_c: segments.append({"m": curr_m, "c": curr_c}); curr_c, curr_m = [], [n]
            else: curr_m.append(n)
        else: curr_c.append(n)
    if curr_c: segments.append({"m": curr_m, "c": curr_c})
    
    stream = ""
    for i, seg in enumerate(segments):
        block_keys = []
        for m in seg["m"]:
            m_str = str(m).zfill(4)
            p1, p2 = int(m_str[:2]), int(m_str[2:])
            w1 = doi_words[p1-1] if 0 < p1 <= len(doi_words) else "a"
            w2 = doi_words[p2-1] if 0 < p2 <= len(doi_words) else "a"
            block_keys.append(w1 + w2)
        composite_key = "".join(block_keys) if block_keys else "a"
        
        cipher_data = seg["c"]
        if i % 2 != 0: cipher_data = list(reversed(cipher_data))
        
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in composite_key if 'A' <= c.upper() <= 'Z']
        for j, val in enumerate(cipher_data):
            shift = key_seq[j % len(key_seq)]
            u_idx = (val - shift) - 1
            stream += doi_words[u_idx][0] if 0 <= u_idx < len(doi_words) else "_"
    return stream

hybrid_stream = get_hybrid_stream()

# 3. Scoring Function (English Word Density)
core_words = ["iron", "pot", "gold", "silver", "north", "south", "about", "feet", "stone", "found", "road", "rock", "cave", "creek", "hill"]
structure_words = ["the", "and", "for", "with", "that", "this", "been", "from", "have"]

def score_text(text):
    s = 0
    t = text.lower()
    for w in core_words:
        if w in t: s += 50
    for w in structure_words:
        s += t.count(w) * 5
    return s

# 4. Sliding Shift Scan
def diagonal_transpose(text, width, shift):
    rows = [text[i:i+width] for i in range(0, len(text), width)]
    shifted_rows = []
    for i, row in enumerate(rows):
        r_len = len(row)
        if r_len < width: row = row.ljust(width, '_')
        s = (i * shift) % width
        shifted_row = row[s:] + row[:s]
        shifted_rows.append(shifted_row)
    
    final_text = ""
    for col in range(width):
        for row in shifted_rows:
            final_text += row[col]
    return final_text

print(f"--- ⚔️ PHASE 14-U: SLIDING SHIFT SCAN (+/- 20) ---")
best_score = -1
best_shift = 0
results_list = []

for s in range(-20, 21):
    candidate = diagonal_transpose(hybrid_stream, 13, s)
    score = score_text(candidate)
    results_list.append((s, score, candidate[:100]))
    if score > best_score:
        best_score = score
        best_shift = s

# 5. Output and Save
report = f"=== SLIDING SHIFT SCAN RESULTS (Width 13) ===\nBest Shift: {best_shift} | Best Score: {best_score}\n\n"
report += "| Shift | Score | Text Preview |\n|---|---|---|\n"
for s, sc, txt in sorted(results_list, key=lambda x: x[1], reverse=True):
    report += f"| {s} | {sc} | {txt}... |\n"

with open(output_path, 'w') as f:
    f.write(report)

print(f"Scan complete. Best Shift: {best_shift} (Score {best_score})")
print(f"Full report in {output_path}")
