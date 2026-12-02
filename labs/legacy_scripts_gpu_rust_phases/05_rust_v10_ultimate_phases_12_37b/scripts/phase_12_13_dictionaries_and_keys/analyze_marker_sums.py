
from pathlib import Path
import os

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")

# 1. Load DOI words
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

# 2. Load Cipher 1
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

print("--- 🔬 ANALYZING MARKER-DERIVED DYNAMIC KEYS ---")

blocks = []
current_block_numbers = []
current_markers = []

# Identify segments divided by markers > 999
for n in raw_nums:
    if n > 999:
        # If we hit a marker, we close current block and start a new marker sequence
        if current_block_numbers:
             blocks.append({
                 "markers": current_markers,
                 "cipher": current_block_numbers
             })
             current_block_numbers = []
             current_markers = [n]
        else:
             # Just another marker in a sequence
             current_markers.append(n)
    else:
        current_block_numbers.append(n)

# Last block
if current_block_numbers:
    blocks.append({
        "markers": current_markers,
        "cipher": current_block_numbers
    })

print(f"Total Segments found: {len(blocks)}")

# Generate the specific phrases for each block
phrase_key = []
for i, b in enumerate(blocks):
    m_sums = [get_digit_sum(m) for m in b["markers"]]
    # DOI words at those indices (1-based usually)
    words = []
    for s in m_sums:
        idx = s - 1
        if 0 <= idx < len(doi_words):
            words.append(doi_words[idx])
        else:
            words.append(f"[OUT{s}]")
    
    block_key = "".join(words)
    phrase_key.append(block_key)
    print(f"Segment {i+1}: Markers {b['markers']} -> Sums {m_sums} -> Key: '{block_key}'")

# Create the full composite key
full_dynamic_key = "".join(phrase_key)
print(f"\n🔑 FULL COMPOSITE KEY: {full_dynamic_key}")

# Save to a new key file for the engine
output_key_path = os.path.join(base_dir, "data/keys/semantic/key_dynamic_marker_sums.txt")
with open(output_key_path, 'w') as f:
    # We'll save the individual block keys AND the composite one
    for p in phrase_key: f.write(p + "\n")
    f.write(full_dynamic_key + "\n")
    # Also variations (reversed)
    f.write(full_dynamic_key[::-1] + "\n")

print(f"Keys saved to {output_key_path}. Ready for V10 sweep.")
