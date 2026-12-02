
from pathlib import Path
import os

# PHASE 15-G: PREAMBLE SUM-OFFSET CYCLIC STRIKE
# Strategy: 
#   For each block (Marker M):
#   Key_ADD = [71+Sum(M), 194+Sum(M), 38+Sum(M)]
#   Key_SUB = [71-Sum(M), 194-Sum(M), 38-Sum(M)]
#   Decryption: Cyclic arithmetic (Val - Key_Offset) or (Val + Key_Offset).
#   Start: Position 2 of the block.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/PREAMBLE_SUM_OFFSET_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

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
def execute_strike(mode="ADD_KEY_SUB_DOI"):
    # mode: how the key is formed and how it's applied
    # We will test the most likely combination: [71+S, 194+S, 38+S] and (Cipher - Offset)
    full_stream = ""
    print(f"--- ⚔️ EXECUTING PREAMBLE OFFSET STRIKE ({mode}) ---")
    
    for i, seg in enumerate(segments):
        if not seg["m"]: continue
        
        m_sum = get_digit_sum(seg["m"][0])
        
        # Formulate Key based on user's two variants
        if "ADD_OFFSET" in mode:
            key = [71 + m_sum, 194 + m_sum, 38 + m_sum]
        else:
            key = [71 - m_sum, 194 - m_sum, 38 - m_sum]
            
        data = seg["c"][1:] # Start at pos 2
        
        decoded_block = ""
        for j, val in enumerate(data):
            offset = key[j % 3]
            # Standard index calculation: Index = Val - Offset
            idx = (val - offset) - 1
            if 0 <= idx < len(doi_words):
                decoded_block += doi_words[idx][0]
            else:
                decoded_block += "_"
        
        full_stream += decoded_block
    return full_stream

# We test the two key variants
# Key = [71+S, 194+S, 38+S] applied as Cipher - Key_Value
res_plus = execute_strike("ADD_OFFSET")
# Key = [71-S, 194-S, 38-S] applied as Cipher - Key_Value
res_minus = execute_strike("MINUS_OFFSET")

# 4. Transposition (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

final_plus = transpose(res_plus)
final_minus = transpose(res_minus)

# 5. Save and Analyze
report = "=== PHASE 15-G: PREAMBLE SUM-OFFSET RESULTS ===\n\n"
report += "--- VARIANT A: [71+S, 194+S, 38+S] ---\n"
report += final_plus + "\n\n"
report += "--- VARIANT B: [71-S, 194-S, 38-S] ---\n"
report += final_minus + "\n"

with open(output_path, 'w') as f:
    f.write(report)

print(f"Strikes complete. Results: {output_path}")
print("\nVARIANT A PREVIEW:")
print(final_plus[:200])
print("\nVARIANT B PREVIEW:")
print(final_minus[:200])
