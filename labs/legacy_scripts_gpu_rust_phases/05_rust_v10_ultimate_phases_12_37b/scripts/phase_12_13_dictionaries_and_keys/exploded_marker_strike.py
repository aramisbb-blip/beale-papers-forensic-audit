
from pathlib import Path
import os

# PHASE 15-D: EXPLODED MARKER DIGIT STRIKE (71-194-38-D1-D2-D3-D4)
# Strategy: 
#   Key = [71, 194, 38] + [individual digits of the marker]
#   Example: 1701 -> Key: [71, 194, 38, 1, 7, 0, 1]
#   Action: Process each segment with this variable-length arithmetic key.
#   Decryption starts at the second number of each segment (Index 1).

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_sub = os.path.join(base_dir, "results/EXPLODED_MARKER_SUB.txt")
output_add = os.path.join(base_dir, "results/EXPLODED_MARKER_ADD.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

# 2. Segmenting (After 71, 194, 38)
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
def execute_exploded_strike(mode="SUB"):
    print(f"--- ⚔️ EXECUTING EXPLODED MARKER {mode} STRIKE ---")
    full_stream = ""
    
    for i, seg in enumerate(segments):
        if not seg["m"]: continue
        
        # EXPLODE MARKER DIGITS
        marker_str = str(seg["m"][0])
        digits = [int(d) for d in marker_str]
        
        # Variable length key: [71, 194, 38] + [Individual Digits]
        key = [71, 194, 38] + digits
        
        # Payload starts at position 2 (Index 1)
        data = seg["c"][1:]
        
        decoded_block = ""
        for j, val in enumerate(data):
            offset = key[j % len(key)]
            if mode == "SUB":
                idx = (val - offset) - 1
            else:
                idx = (val + offset) - 1
                
            if 0 <= idx < len(doi_words):
                decoded_block += doi_words[idx][0]
            else:
                decoded_block += "_"
        
        full_stream += decoded_block
        if i < 5: # Debug first few
             print(f"Seg {i+1} | Marker: {seg['m'][0]} | Key Length: {len(key)} | Key: {key}")
             
    return full_stream

sub_stream = execute_exploded_strike("SUB")
add_stream = execute_exploded_strike("ADD")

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
    f.write(f"=== PHASE 15-D: EXPLODED MARKER SUBTRACTION ([71,194,38]+DIGITS) ===\n\n{final_sub}")

with open(output_add, 'w') as f:
    f.write(f"=== PHASE 15-D: EXPLODED MARKER ADDITION ([71,194,38]+DIGITS) ===\n\n{final_add}")

print(f"\nExploded strikes complete.")
print(f"SUB results: {output_sub}")
print(f"ADD results: {output_add}")

print("\nSUB PREVIEW:")
print(final_sub[:300])
print("\nADD PREVIEW:")
print(final_add[:300])
