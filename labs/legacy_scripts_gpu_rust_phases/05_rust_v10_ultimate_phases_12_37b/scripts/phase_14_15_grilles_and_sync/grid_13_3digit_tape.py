
from pathlib import Path
import os

# PHASE 14-X: VISUAL 13-COLUMN GRID FOR 3-DIGIT TAPE
# Strategy: Re-parse Cipher 1 digit-by-digit into 3-digit groups.
# Action: Visualize the resulting letters in a 13-column physical layout to detect spatial orientation.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/GRID_13_3DIGIT_TAPE.txt")

# 1. Load DOI
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    raw_content = f.read()
    digit_string = "".join([c for c in raw_content if c.isdigit()])

# 2. Re-parse by 3s
new_numbers = [int(digit_string[i:i+3]) for i in range(0, len(digit_string), 3)]
plaintext_stream = ""
for n in new_numbers:
    idx = n - 1
    if 0 <= idx < len(doi_words):
        plaintext_stream += doi_words[idx][0]
    else:
        plaintext_stream += "_"

# 3. Create the 13-Column Grid Layout (Visual)
print("--- 📐 GENERATING 13-COLUMN GRID FOR 3-DIGIT TAPE ---")
width = 13
rows = [plaintext_stream[i:i+width] for i in range(0, len(plaintext_stream), width)]

grid_visual = ""
for r in rows:
    # Padding spaces for clarity
    grid_visual += " ".join(list(r.ljust(width, '.'))) + "\n"

# 4. Perform a Columnar Read (Traditional Transposition)
final_columnar = ""
for col in range(width):
    for row in rows:
        if col < len(row):
            final_columnar += row[col]

# 5. Save the report
report = f"""
============================================================
      📐 BEALE PHASE 14: 13-COLUMN GRID (3-DIGIT TAPE)
============================================================
Method: 3-Digit Reparsing -> 13-Column Physical Matrix
Total numbers: {len(new_numbers)}
============================================================

--- VISUAL GRID LAYOUT (13 COLUMNS) ---
{grid_visual}

--- COLUMNAR READ (FINAL DECRYPTION) ---
{final_columnar}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"Grid analysis complete. Results in {output_path}")
print("\nVISUAL PREVIEW (Top 10 rows):")
print("\n".join(grid_visual.split("\n")[:10]))
