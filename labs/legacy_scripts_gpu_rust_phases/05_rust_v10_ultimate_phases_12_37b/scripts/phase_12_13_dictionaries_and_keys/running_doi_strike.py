
from pathlib import Path
import os

# PHASE 14-J: RUNNING DOI KEY STRIKE
# Logic: Key is the continuous stream of characters from DOI starting at word [Sum(Marker)].
# No repetition. Total book-cipher alignment.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/RUNNING_DOI_KEY_B1.txt")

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
        if current_segment or current_markers:
            segments.append({"m": current_markers, "c": current_segment})
            current_segment, current_markers = [], [n]
        else: current_markers.append(n)
    else: current_segment.append(n)
if current_segment or current_markers:
    segments.append({"m": current_markers, "c": current_segment})

# 3. Decrypt with Running Key
def decrypt_running():
    decrypted_stream = ""
    print("--- ⚔️ EXECUTING RUNNING DOI KEY STRIKE ---")
    
    for i, seg in enumerate(segments):
        if not seg["m"]:
            start_word_idx = 0
        else:
            # We take the FIRST marker of the block as the starting point
            start_word_idx = get_digit_sum(seg["m"][0]) - 1
            
        # Build the Running Key: Concatenate DOI words starting from index
        # until we have enough characters for the block
        running_key_str = "".join(doi_words[start_word_idx:])
        
        # Vigenere Shift
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in running_key_str if 'A' <= c.upper() <= 'Z']
        
        block_text = ""
        for j, val in enumerate(seg["c"]):
            if j >= len(key_seq):
                block_text += "_"
                continue
            shift = key_seq[j] # NO % modulo. It's a running key.
            u_idx = (val - shift) - 1
            block_text += doi_words[u_idx][0] if 0 <= u_idx < len(doi_words) else "_"
        
        decrypted_stream += block_text
        print(f"Seg {i+1} | Start Word: '{doi_words[start_word_idx]}' | Chars: {len(block_text)}")
        
    return decrypted_stream

final_stream = decrypt_running()

# 4. Transposition check (Width 13)
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

final_plaintext = transpose(final_stream)

# 5. Save Results
with open(output_path, 'w') as f:
    f.write("=== PHASE 14-J: RUNNING DOI KEY RECONSTRUCTION ===\n\n")
    f.write(final_plaintext)

print(f"\nStrike complete. Results: {output_path}")
print("\nMESSAGE PREVIEW:")
print(final_plaintext[:200])
