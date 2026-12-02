
from pathlib import Path
import os

# PHASE 14-ALIGNED: REVERSE-ENGINEERING THE DOI OFFSET
# Target Plaintext: "asabouteightfeet"
# Source: Cipher 1, Segment 5 (the one where FEET was detected)
# Task: Find which DOI word index produces this plaintext exactly.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [l.strip().lower() for l in f if l.strip()]

with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

# 2. Extract Segment 5 Data
def get_segments():
    segs = []
    curr = []
    for n in raw_nums:
        if n > 999:
            if curr: segs.append(curr); curr = []
        else: curr.append(n)
    if curr: segs.append(curr)
    return segs

segments = get_segments()
target_cipher_block = segments[4] # Segment 5

# 3. Target Plaintext
target_plain = "asabouteightfeet"

def test_vigenere(cipher, key_str):
    k_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_str if 'A' <= c.upper() <= 'Z']
    if not k_seq: return ""
    res = ""
    for i, val in enumerate(cipher):
        shift = k_seq[i % len(k_seq)]
        u_idx = (val - shift) - 1
        if 0 <= u_idx < len(doi_words):
            res += doi_words[u_idx][0]
        else:
            res += "_"
    return res

print(f"--- 🔭 GENETIC ALIGNMENT SEARCH ---")
print(f"Targeting: '{target_plain}' in Segment 5 ({len(target_cipher_block)} nums)")

found_any = False
for start_word in range(len(doi_words)):
    # Key is the sequence of characters starting from this word
    key = "".join(doi_words[start_word : start_word + 20])
    
    # We also check if the block itself is reversed (Boustrophedon)
    for cipher_variant in [target_cipher_block, list(reversed(target_cipher_block))]:
        for block_pos in range(len(cipher_variant) - len(target_plain)):
            cipher_slice = cipher_variant[block_pos : block_pos + len(target_plain)]
            dec = test_vigenere(cipher_slice, key)
            
            match_count = sum(1 for a, b in zip(dec, target_plain) if a == b)
            if match_count >= 11:
                print(f"🚨 MATCH! Word {start_word+1} ('{doi_words[start_word]}') | Pos {block_pos} | Variant: {'REV' if cipher_variant != target_cipher_block else 'FWD'}")
                print(f"  Generated: {dec}")
                print(f"  Accuracy: {match_count}/{len(target_plain)}")
                found_any = True

if not found_any:
    print("\nNo direct DOI alignment found.")
