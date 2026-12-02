
from pathlib import Path
import os

# PHASE 15-C: NUMERIC CYCLIC SHIFT STRIKE (71-194-38-Sum)
# Strategy: 
#   Use the numeric sequence [71, 194, 38, Sum(Marker)] as a 4-integer cyclic key.
#   Process each block by adding and subtracting these values from cipher numbers.
#   Decryption starts at the second number of each segment (Index 1).

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_sub = os.path.join(base_dir, "results/NUMERIC_CYCLIC_SUB.txt")
output_add = os.path.join(base_dir, "results/NUMERIC_CYCLIC_ADD.txt")

# 1. Load DOI
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# 2. Segmenting (Starting after the preamble 71, 194, 38)
payload_nums = raw_nums[3:]
segments = []
curr_c, curr_m = [], []
for n in payload_nums:
    if n > 999:
        if curr_c or curr_m:
            segments.append({"m": curr_m, "c": curr_c})
            curr_c, curr_m = [], [n]
        else: curr_m.append(n)
    else: curr_c.append(n)
if curr_c or curr_m:
    segments.append({"m": curr_m, "c": curr_c})

# 3. Execution Core
def execute_numeric_strike(mode="SUB"):
    print(f"--- ⚔️ EXECUTING NUMERIC CYCLIC {mode} STRIKE ---")
    full_stream = ""
    
    for i, seg in enumerate(segments):
        if not seg["m"]: continue
        
        # Define 4-integer key
        marker_sum = get_digit_sum(seg["m"][0])
        key = [71, 194, 38, marker_sum]
        
        # Payload starts at position 2 (Index 1)
        data = seg["c"][1:]
        
        decoded_block = ""
        for j, val in enumerate(data):
            offset = key[j % 4]
            # Calculate DOI Index
            if mode == "SUB":
                idx = (val - offset) - 1
            else:
                idx = (val + offset) - 1
                
            if 0 <= idx < len(doi_words):
                decoded_block += doi_words[idx][0]
            else:
                decoded_block += "_"
        
        full_stream += decoded_block
    return full_stream

sub_stream = execute_numeric_strike("SUB")
add_stream = execute_numeric_strike("ADD")

# 4. Transposition (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

final_sub = transpose(sub_stream)
final_add = transpose(add_stream)

# 5. Save Results
with open(output_sub, 'w') as f:
    f.write(f"=== PHASE 15-C: NUMERIC CYCLIC SUBTRACTION (71,194,38,SUM) ===\n\n{final_sub}")

with open(output_add, 'w') as f:
    f.write(f"=== PHASE 15-C: NUMERIC CYCLIC ADDITION (71,194,38,SUM) ===\n\n{final_add}")

print(f"\nNumeric strikes complete.")
print(f"SUB results: {output_sub}")
print(f"ADD results: {output_add}")

print("\nSUB PREVIEW:")
print(final_sub[:300])
print("\nADD PREVIEW:")
print(final_add[:300])
