
from pathlib import Path
import os

# PHASE 14-V: RADICAL DIGIT REPARSING STRIKE
# Strategy: Concatenate all numbers of Cipher 1 into a single digit string.
# Action: Re-parse the string 2 digits at a time and apply DOI Book Cipher.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/RADICAL_DIGIT_REPARSE_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    # Read as one raw string, strip everything but digits
    raw_content = f.read()
    digit_string = "".join([c for c in raw_content if c.isdigit()])

print(f"--- ⚔️ EXECUTING RADICAL DIGIT REPARSING ---")
print(f"Original sequence length: {len(raw_content.split(','))} numbers")
print(f"Total Digit Pool: {len(digit_string)} digits")

# 2. Re-parse by 2s
new_numbers = [int(digit_string[i:i+2]) for i in range(0, len(digit_string), 2)]
# Remove any remaining single digit at the end if odd
if len(digit_string) % 2 != 0:
    print(f"Note: Last stray digit '{digit_string[-1]}' ignored.")

print(f"Reparsed into {len(new_numbers)} two-digit numbers (Range 00-99)")

# 3. DOI Book Cipher (1st Letter)
# We treat the numbers as 1-based indices (01 = word 1). 00 handled as fallback.
plaintext_stream = ""
for n in new_numbers:
    idx = n - 1
    if 0 <= idx < len(doi_words):
        plaintext_stream += doi_words[idx][0]
    else:
        plaintext_stream += "_"

# 4. Apply Physical Grid (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows:
            res += row[col]
    return res

final_output = transpose(plaintext_stream)

# 5. Analysis & Save
report = f"""
============================================================
      ⚔️ BEALE PHASE 14: RADICAL DIGIT REPARSE RESULTS
============================================================
Method: Digit Concatenation -> 2-Digit Split (00-99)
Source: Cipher 1
Book: Declaration of Independence (Words 1-99)
Geometry: 13-Column Grid
============================================================

PLAIN TEXT STREAM:
{final_output}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"\nRadical strike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_output[:300])
