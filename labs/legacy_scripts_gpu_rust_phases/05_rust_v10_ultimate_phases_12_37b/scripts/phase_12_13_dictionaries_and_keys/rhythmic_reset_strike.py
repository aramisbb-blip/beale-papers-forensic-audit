
from pathlib import Path
import os

# PHASE 14-L: RHYTHMIC 8-CHAR KEY RESET STRIKE
# Strategy: Cross-Marker Key (current+next) 
# PLUS: Force Key Pointer to 0 every 8 characters (to match the pot-to-pot distance).

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/RHYTHMIC_RESET_8_B1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

# 2. Segmenting
segments = []
current_segment, current_markers = [], []
for n in raw_nums:
    if n > 999:
        if current_segment:
            segments.append({"m": current_markers, "c": current_segment})
            current_segment, current_markers = [], [n]
        else: current_markers.append(n)
    else: current_segment.append(n)
if current_segment: segments.append({"m": current_markers, "c": current_segment})

# 3. Decryt with Cross-Marker + 8-Char Reset
def decrypt_rhythmic():
    decrypted_stream = ""
    print("--- ⚔️ EXECUTING RHYTHMIC 8-CHAR RESET STRIKE ---")
    
    for i, seg in enumerate(segments):
        # Build Key (Cross-Marker)
        curr_words = [doi_words[get_digit_sum(m)-1] for m in seg["m"]]
        next_words = []
        if i + 1 < len(segments):
            next_words = [doi_words[get_digit_sum(m)-1] for m in segments[i+1]["m"]]
        
        composite_key = "".join(curr_words + next_words)
        if not composite_key: composite_key = "a"
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in composite_key if 'A' <= c.upper() <= 'Z']
        
        block_text = ""
        key_ptr = 0
        for j, val in enumerate(seg["c"]):
            # RHYTHMIC RESET EVERY 8 CHARACTERS
            if j > 0 and j % 8 == 0:
                key_ptr = 0
            
            shift = key_seq[key_ptr % len(key_seq)]
            u_idx = (val - shift) - 1
            block_text += doi_words[u_idx][0] if 0 <= u_idx < len(doi_words) else "_"
            key_ptr += 1
            
        decrypted_stream += block_text
    return decrypted_stream

final_stream = decrypt_rhythmic()

# 4. Final Physical Alignment (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

final_plaintext = transpose(final_stream)

# 5. Output Results
report = f"=== PHASE 14-L: RHYTHMIC 8-CHAR RESET RECONSTRUCTION ===\n\n{final_plaintext}"
with open(output_path, 'w') as f:
    f.write(report)

print(f"\nDecryption complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:200])
