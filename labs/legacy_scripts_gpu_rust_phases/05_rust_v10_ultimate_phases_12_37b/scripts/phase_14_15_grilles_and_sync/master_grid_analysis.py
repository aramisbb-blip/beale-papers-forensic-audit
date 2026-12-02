
from pathlib import Path
import os

# PHASE 14-R: GRID TRANSPOSITION ON ANCHORED STREAM
# Strategy: Take the output of the master key with retained markers and apply 13-col transposition.

base_dir = str(Path(__file__).resolve().parents[2])
input_path = os.path.join(base_dir, "results/MASTER_KEY_WITH_MARKERS.txt")
output_path = os.path.join(base_dir, "results/MASTER_GRID_TRANSPOSITION.txt")

# 1. Load the raw anchored stream
if not os.path.exists(input_path):
    print("Error: Input file missing.")
    exit()

with open(input_path, 'r') as f:
    # Extract only the text between the report headers
    content = f.read()
    raw_stream = content.split("FULL PLAIN TEXT:")[1].split("============================================================")[0].strip()

# 2. Transposition (Width 13)
# Note: Since the stream contains [MARKE] blocks, we'll treat each char/bracket as a grid unit.
# However, to be smart, we should probably treat [1701] as a single 'cell' if it was a single number.
# But for now, let's treat the string literal for a pure visual alignment.

def transpose_layout(text, w=13):
    # This is a simple visual grid to see if markers align in columns
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for r in rows:
        res += r + "\n"
    return res

grid_view = transpose_layout(raw_stream, 13)

# Also do a proper Columnar Transposition (reading down columns)
def columnar_transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    # Pad last row
    if rows and len(rows[-1]) < w:
        rows[-1] = rows[-1].ljust(w, '_')
    
    final = ""
    for col in range(w):
        for row in rows:
            if col < len(row): final += row[col]
    return final

columnar_res = columnar_transpose(raw_stream, 13)

# 3. Save
with open(output_path, 'w') as f:
    f.write("=== PHASE 14-R: MASTER GRID ANALYSIS ===\n\n")
    f.write("--- VISUAL GRID (13 COLUMNS) ---\n")
    f.write(grid_view)
    f.write("\n\n--- COLUMNAR READ RESULTS ---\n")
    f.write(columnar_res)

print(f"Grid analysis complete. Results: {output_path}")
print("\nVISUAL PREVIEW (Top Rows):")
print("\n".join(grid_view.split("\n")[:15]))
