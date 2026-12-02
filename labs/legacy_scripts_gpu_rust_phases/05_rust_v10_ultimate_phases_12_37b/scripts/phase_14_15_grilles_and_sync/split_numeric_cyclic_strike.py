
from pathlib import Path
import os

# PHASE 15-E: SPLIT-NUMERIC CYCLIC STRIKE (71-194-38-AB-CD)
# Strategy: 
#   Use [71, 194, 38, AB, CD] as a 5-integer cyclic key.
#   Where AB and CD are the first and last two digits of the marker.
#   Action: Process each segment with this arithmetic key (ADD and SUB).
#   Decryption starts at the second number of each segment (Index 1).

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_sub = os.path.join(base_dir, "results/SPLIT_NUMERIC_SUB.txt")
output_add = os.path.join(base_dir, "results/SPLIT_NUMERIC_ADD.txt")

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
def execute_split_numeric_strike(mode="SUB"):
    print(f"--- ⚔️ EXECUTING SPLIT-NUMERIC CYCLIC {mode} STRIKE ---")
    full_stream = ""
    
    for i, seg in enumerate(segments):
        if not seg["m"]: continue
        
        # SPLIT MARKER
        m_str = str(seg["m"][0]).zfill(4)
        p1 = int(m_str[:2])
        p2 = int(m_str[2:])
        
        # 5-integer cyclic key
        key = [71, 194, 38, p1, p2]
        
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
        if i < 3:
             print(f"Seg {i+1} | Marker: {seg['m'][0]} | Key: {key}")
             
    return full_stream

sub_stream = execute_split_numeric_strike("SUB")
add_stream = execute_numeric_strike_add = execute_split_numeric_strike("ADD")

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

# 5. Save and Scrutinize
with open(output_sub, 'w') as f: f.write(final_sub)
with open(output_add, 'w') as f: f.write(final_add)

print(f"\nStrikes complete.")
print(f"ADD Preview: {final_add[:200]}")

# Keyword Highlight
keywords = ["iron", "pot", "gold", "silver", "find", "west", "road", "oak"]
for kw in keywords:
    if kw in final_add.lower():
        print(f"🚨 [DETECTION] '{kw.upper()}' found in ADD stream!")
