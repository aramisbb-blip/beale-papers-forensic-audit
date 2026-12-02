
from pathlib import Path
import os

# PHASE 15-A: CONSTANT MARKER OFFSET STRIKE
# Strategy: 
#   For each block, CipherNumber - DigitSum(Marker) = DOI_Word_Index.
#   Tests if the marker sum is not a Vigenere key, but a static bias.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/CONSTANT_MARKER_OFFSET_B1.txt")

with open(doi_path, 'r') as f:
    doi_words = [l.strip().lower() for l in f if l.strip()]

with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# Segmenting
segments = []
curr_c, curr_m = [], []
for n in raw_nums:
    if n > 999:
        if curr_c or curr_m:
            segments.append({"m": curr_m, "c": curr_c})
            curr_c, curr_m = [], [n]
        else: curr_m.append(n)
    else: curr_c.append(n)
if curr_c or curr_m:
    segments.append({"m": curr_m, "c": curr_c})

def decrypt_constant_offset():
    print("--- ⚔️ EXECUTING CONSTANT MARKER OFFSET STRIKE ---")
    full_stream = ""
    
    for i, seg in enumerate(segments):
        # Marker Bias
        sums = [get_digit_sum(m) for m in seg["m"]]
        bias = sum(sums) if sums else 0
        
        # Action: Index = CipherValue - Bias
        decoded_block = ""
        for val in seg["c"]:
            # Try both subtraction and addition as bias
            # Formula: (Val - Bias) or (Val + Bias)
            idx = (val - bias) - 1
            if 0 <= idx < len(doi_words):
                decoded_block += doi_words[idx][0]
            else:
                decoded_block += "_"
        
        full_stream += decoded_block
        print(f"Seg {i+1} | Bias: {bias} | Chars: {len(decoded_block)}")
        
    return full_stream

raw_result = decrypt_constant_offset()

# Physical Grid 13
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    width = w
    for col in range(width):
        for row in rows:
            if col < len(row): res += row[col]
    return res

final_plaintext = transpose(raw_result)

with open(output_path, 'w') as f:
    f.write("=== PHASE 15-A: CONSTANT MARKER OFFSET RESULTS ===\n\n")
    f.write(final_plaintext)

print(f"\nStrike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:300])
