
from pathlib import Path
import os

# PHASE 15-B: FIXED PREAMBLE KEY STRIKE (4-CHAR KEY)
# Strategy: 
#   1. Base Key (first 3 chars) = DOI[71], DOI[194], DOI[38] (t, b, s)
#   2. For each block, 4th Key Char = DOI[Sum(Marker)]
#   3. Decryption of each block starts at Position 2 (Index 1).

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/FIXED_PREAMBLE_4CHAR_KEY.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [l.strip().lower() for l in f if l.strip()]

with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# Get Base Key Preamble (Indices 71, 194, 38 are 1-based)
k1 = doi_words[71-1][0]   # 't' (the)
k2 = doi_words[194-1][0]  # 'b' (be)
k3 = doi_words[38-1][0]   # 's' (station)
base_preamble = k1 + k2 + k3
print(f"--- 🏺 BASE KEY PREAMBLE: '{base_preamble}' ---")

# 2. Segmenting
# We'll skip the first 3 numbers as they are the 'key preamble' per your idea.
data_after_preamble = raw_nums[3:]

segments = []
current_segment, current_markers = [], []
for n in data_after_preamble:
    if n > 999:
        if current_segment or current_markers:
            segments.append({"m": current_markers, "c": current_segment})
            current_segment, current_markers = [], [n]
        else: current_markers.append(n)
    else: current_segment.append(n)
if current_segment or current_markers:
    segments.append({"m": current_markers, "c": current_segment})

# 3. Decrypt with 4-char Fixed Preamble Key
def decrypt_fixed_preamble():
    print("--- ⚔️ EXECUTING FIXED PREAMBLE 4-CHAR KEY STRIKE ---")
    full_stream = ""
    
    for i, seg in enumerate(segments):
        if not seg["m"]: continue
        
        # 4th Char from Marker
        marker_sum = get_digit_sum(seg["m"][0])
        k4 = doi_words[marker_sum-1][0]
        
        composite_key = base_preamble + k4
        
        # Decryption starts at Pos 2 (Index 1) of the block payload
        payload = seg["c"][1:]
        
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in composite_key if 'A' <= c.upper() <= 'Z']
        
        decoded_block = ""
        for j, val in enumerate(payload):
            shift = key_seq[j % len(key_seq)]
            u_idx = (val - shift) - 1
            if 0 <= u_idx < len(doi_words):
                decoded_block += doi_words[u_idx][0]
            else:
                decoded_block += "_"
        
        full_stream += decoded_block
        print(f"Seg {i+1} | Marker: {seg['m'][0]} | Key: '{composite_key}' | Chars: {len(decoded_block)}")
        
    return full_stream

result_raw = decrypt_fixed_preamble()

# 4. Physical Alignment (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

final_plaintext = transpose(result_raw)

with open(output_path, 'w') as f:
    f.write("=== PHASE 15-B: FIXED PREAMBLE (T-B-S) + MARKER 4-CHAR KEY ===\n\n")
    f.write(final_plaintext)

print(f"\nStrike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:300])
