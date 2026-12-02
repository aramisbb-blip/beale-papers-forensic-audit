
from pathlib import Path
import os

# Config matches the V10 architecture
base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1_marker_last_two_digits.txt")

# Target
target_key_word = "stopspade"
target_key_source = "KEY_GEOGRAPHIC_KEYS_GEOGRAPHIC_TARGETED_PART05:20684"
reset_threshold = 1320


print(f"--- 🔬 AUTOPSY OF HIT: {target_key_word} (Reset @ {reset_threshold}) ---")

# 1. Load Resources
print("Loading DOI...")
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

print(f"Loading Cipher: {cipher_path}...")
with open(cipher_path, 'r') as f:
    cipher_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

# 2. Decipher Logic (Standard V10 + Reset Support)
print(f"Deciphering with key: {target_key_word}...")
key_seq = [(ord(c.upper()) - ord('A') + 1) for c in target_key_word if 'A' <= c.upper() <= 'Z']
print(f"Key Sequence: {key_seq}")

decoded_chars = []
key_ptr = 0
for i, c_val in enumerate(cipher_nums):
    # Key Reset Logic
    if reset_threshold > 0 and c_val > reset_threshold:
        key_ptr = 0
        
    shift = key_seq[key_ptr % len(key_seq)]
    target_idx = (c_val - shift) - 1 # 0-based adjustment
    
    char = "_"
    if 0 <= target_idx < len(doi_words):
        char = doi_words[target_idx][0]
    decoded_chars.append(char)
    key_ptr += 1

plaintext = "".join(decoded_chars)
print(f"\nRAW TEXT:\n{plaintext}")

# 3. Linguistic Analysis
print("\n--- 🧠 LINGUISTIC ANALYSIS ---")
# Load DOI Words + Common Words
with open(doi_path, 'r') as f:
    valid_words = set([line.strip().lower() for line in f if line.strip()])

# Add common English words not in DOI
valid_words.update(["search", "for", "water", "gold", "silver", "beale", "iron", "treasure", "miles", "about", "found"])

found_words = []


current_word = ""
for i in range(len(plaintext)):
    # Check all substrings starting here
    for length in range(3, 12): # Words usually 3-12 chars
        if i + length > len(plaintext): break
        sub = plaintext[i : i+length]
        if sub in valid_words:
            found_words.append((sub, i))

if not found_words:
    print("NO valid English words found in the text.")
else:
    print(f"Found {len(found_words)} valid words candidates:")
    # Filter overlapping/spam
    # Simple semantic density check
    
    unique_found = sorted(list(set([w[0] for w in found_words])))
    print(f"Unique vocabulary: {unique_found}")
    
    print("\nWord Distribution:")
    for w, pos in found_words[:20]:
        print(f"  - '{w}' at pos {pos}")
        
    if len(found_words) > 20: print("  ... and more.")

# 4. Density Score Simulation
# V10 Score = (Word_Len^2) sum? Or similar.
score = 0
for w, _ in found_words:
    score += len(w) # Linear score for simplicity
print(f"\nEst. Raw Density: {score}")
