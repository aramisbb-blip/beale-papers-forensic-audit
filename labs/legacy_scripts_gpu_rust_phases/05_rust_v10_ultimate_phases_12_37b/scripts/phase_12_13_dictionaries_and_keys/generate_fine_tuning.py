from pathlib import Path
import os

# Best identified key
base_key = "BEECHBEALE"

# Generate variants
variants = []

# 1. Standard
variants.append(base_key)

# 2. Reverse Key
variants.append(base_key[::-1])

# 3. Offsets (+1, -1 to char codes)
# Handled in engine logic or we can simulate by shifting letters
# Let's generate shifted strings
def shift_str(s, n):
    res = ""
    for c in s:
        code = ord(c) - ord('A')
        new_code = (code + n) % 26
        res += chr(new_code + ord('A'))
    return res

variants.append(shift_str(base_key, 1))  # CFFDICFBMF
variants.append(shift_str(base_key, -1)) # ADDBGADBKD

# 4. Spaced variations (if spaces were counted)
# Simulating space as a 'skip' in sequence is complex for text key generation
# We will stick to dense variants for now.

# 5. Swap order
# BEALEBEECH
variants.append("BEALEBEECH")

# 6. Historic spelling variants
variants.append("BEACHBEALE") # Beach instead of Beech

# Save
base_dir = str(Path(__file__).resolve().parents[2])
output_file = os.path.join(base_dir, "data/keys/semantic/keys_fine_tuning.txt")

with open(output_file, 'w') as f:
    for v in variants:
        f.write(f"{v}\n")

print(f"Generated {len(variants)} fine-tuning variants for {base_key}")
