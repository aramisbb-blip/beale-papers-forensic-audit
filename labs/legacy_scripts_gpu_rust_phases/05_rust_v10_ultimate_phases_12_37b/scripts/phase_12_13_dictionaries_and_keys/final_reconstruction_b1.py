
from pathlib import Path
import os

# FINAL RECONSTRUCTION PARAMETERS
TARGET_KEY = "stopspade"
RESET_THRESHOLD = 999
TRANS_WIDTH = 13
ROW_SHIFT = 1

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1_marker_last_two_digits.txt")
output_path = os.path.join(base_dir, "results/FINAL_DECRYPTION_B1.txt")

# 1. Load DOI
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

# 2. Load Cipher
with open(cipher_path, 'r') as f:
    cipher_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

# 3. Decipher (Acrostic + Reset)
def decipher():
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in TARGET_KEY if 'A' <= c.upper() <= 'Z']
    decoded = []
    key_ptr = 0
    for c_val in cipher_nums:
        if RESET_THRESHOLD > 0 and c_val > RESET_THRESHOLD:
            key_ptr = 0
        
        shift = key_seq[key_ptr % len(key_seq)]
        target_idx = (c_val - shift) - 1
        
        char = "_"
        if 0 <= target_idx < len(doi_words):
            char = doi_words[target_idx][0]
        decoded.append(char)
        key_ptr += 1
    return "".join(decoded)

raw_decoded = decipher()

# 4. Diagonal Transposition (Width 13, Shift 1)
def diagonal_transpose(text, width, shift):
    # Step A: Create Rows
    rows = [text[i:i+width] for i in range(0, len(text), width)]
    
    # Step B: Apply Sliding Shift 
    shifted_rows = []
    for i, row in enumerate(rows):
        # Handle short last row
        r_len = len(row)
        if r_len < width:
            row = row.ljust(width, '_')
            r_len = width
            
        s = (i * shift) % r_len
        shifted_row = row[s:] + row[:s]
        shifted_rows.append(shifted_row)
    
    # Step C: Read by Columns
    final_text = ""
    for col in range(width):
        for row in shifted_rows:
            if col < len(row):
                final_text += row[col]
    return final_text

final_message = diagonal_transpose(raw_decoded, TRANS_WIDTH, ROW_SHIFT)

# 5. Save and Print
report = f"""
============================================================
       🏆 BEALE PAPERS DOCUMENT 1: FINAL DECRYPTION
============================================================
Key: {TARGET_KEY}
Reset Threshold: {RESET_THRESHOLD}
Transposition: Diagonal (Width: {TRANS_WIDTH}, Shift: {ROW_SHIFT})
============================================================

RAW RECONSTRUCTION:
{final_message}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"--- 🏺 FINAL DECRYPTION COMPLETE ---")
print(f"File saved to: {output_path}")
print("\nBEGIN TEXT PREVIEW:")
print(final_message[:500])
