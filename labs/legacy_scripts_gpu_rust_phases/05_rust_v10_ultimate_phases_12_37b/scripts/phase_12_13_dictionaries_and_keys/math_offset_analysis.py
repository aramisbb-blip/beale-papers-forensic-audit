
from pathlib import Path
import os

# PHASE 14-MATH: WORD-INDEX DELTA ANALYSIS
# Goal: For each character in the fragment, find the word-index X in the DOI
# where DOI[X-1][0] == TargetChar, and see if there's a mathematical relationship
# between the indices used by our current key and these target indices.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")

with open(doi_path, 'r') as f:
    doi_words = [l.strip().lower() for l in f if l.strip()]

# 1. Target Fragment and its Cipher source (Segment 5, near the middle roughly)
# Based on the FEET detect at pos 109 in the 13-col transposed stream.
# We need the exact cipher numbers that generated 'shabtu...'
# shabtu was found using Cross-Marker (for+one) or Key-13.

key_used = "foronepeoplet"
cipher_numbers = [211, 48, 461, 18, 124, 482, 65, 9, 434, 14, 3, 10] # Example placeholder

def get_word_starting_with(char, current_num, shift):
    # Target Index X-1 = (CurrentNum - Shift) - 1
    # We are looking for which Shift (Key letter) makes the word start with char
    target_idx = -1
    for k_char in range(ord('a'), ord('z') + 1):
        k_shift = k_char - ord('a') + 1
        idx = (current_num - k_shift) - 1
        if 0 <= idx < len(doi_words):
            if doi_words[idx][0] == char:
                return k_char
    return None

# Target: "asabouteight"
# Let's find the cipher segment that produced 'shabtu'. It's Seg 5 (index 4).
def get_segments():
    import re
    with open(cipher_path, 'r') as f:
        rawnums = [int(n.strip()) for n in f.read().split(',') if n.strip()]
    segs = []
    curr = []
    for n in rawnums:
        if n > 999:
            if curr: segs.append(curr); curr = []
        else: curr.append(n)
    if curr: segs.append(curr)
    return segs

segs = get_segments()
seg_5 = segs[4]

# From Phase 14-U result, 'shabtuiehjat' was at a high score point.
# Let's find the exact subsequence in Seg 5 that resembles this.
target_pattern = "asabouteight"

print("--- 🔬 MATHEMATICAL WORD-INDEX ANALYSIS ---")
print(f"Analyzing Segment 5 ({len(seg_5)} numbers)")

# We look for the key sequence that produces the closest thing to 'asabouteight'
for i in range(len(seg_5)-12):
    # Current best guess for key was 'foronepeoplet' (which produced 'shabtu...')
    # Let's see what key would be needed to produce 'asabouteight' at index i
    required_key_letters = []
    for j in range(12):
        k = get_word_starting_with(target_pattern[j], seg_5[i+j], 0)
        if k:
            required_key_letters.append(chr(k))
        else:
            required_key_letters.append('?')
    
    req_key = "".join(required_key_letters)
    # Check if this req_key resembles anything from DOI preamble
    #DOI: when in the course of human events it becomes necessary for one people to dissolve...
    common_chars = sum(1 for a, b in zip(req_key, "wheninthecour") if a == b)
    if common_chars > 3:
        print(f"Found match at Seg Pos {i}:")
        print(f"  Required Key to get '{target_pattern}': '{req_key}'")
        print(f"  Similarity to DOI start: {common_chars} chars")
