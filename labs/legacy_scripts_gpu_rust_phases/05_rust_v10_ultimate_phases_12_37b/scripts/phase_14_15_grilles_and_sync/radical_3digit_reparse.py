
from pathlib import Path
import os

# PHASE 14-W: RADICAL 3-DIGIT REPARSING STRIKE
# Strategy: Concatenate all numbers of Cipher 1.
# Action: Re-parse the string 3 digits at a time (000-999) and apply DOI Book Cipher.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/RADICAL_3DIGIT_REPARSE_B1.txt")

# 1. Load DOI
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    raw_content = f.read()
    digit_string = "".join([c for c in raw_content if c.isdigit()])

print(f"--- ⚔️ EXECUTING RADICAL 3-DIGIT REPARSING ---")
print(f"Total Digit Pool: {len(digit_string)} digits")

# 2. Re-parse by 3s
new_numbers = [int(digit_string[i:i+3]) for i in range(0, len(digit_string), 3)]
if len(digit_string) % 3 != 0:
    print(f"Note: Last stray digits ignored.")

print(f"Reparsed into {len(new_numbers)} three-digit numbers (Range 000-999)")

# 3. DOI Book Cipher
plaintext_stream = ""
for n in new_numbers:
    idx = n - 1
    if 0 <= idx < len(doi_words):
        plaintext_stream += doi_words[idx][0]
    else:
        plaintext_stream += "_"

# 4. Transposition (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    for i, r in enumerate(rows): rows[i] = r.ljust(w, '_')
    res = ""
    for col in range(w):
        for row in rows: res += row[col]
    return res

final_output = transpose(plaintext_stream)

# 5. Save
report = f"""
============================================================
      ⚔️ BEALE PHASE 14: RADICAL 3-DIGIT REPARSE RESULTS
============================================================
Method: Digit Concatenation -> 3-Digit Split (000-999)
Book: DOI (Full word range 1-999)
============================================================

PLAIN TEXT STREAM:
{final_output}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"\n3-Digit strike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext := final_output[:300])
