
from pathlib import Path
import os
import itertools

# Paths
base_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
key_dir = str(Path(__file__).resolve().parents[2] / "data/keys/semantic_hybrid")
os.makedirs(key_dir, exist_ok=True)

# Sources
semantic_file = os.path.join(base_dir, "semantic_keywords.txt")
semantic_rev_file = os.path.join(base_dir, "semantic_keywords_reversed.txt")

# Read words
def load_words(filepath):
    with open(filepath, 'r') as f:
        return [line.strip() for line in f if line.strip()]

words_normal = load_words(semantic_file)
words_reversed = load_words(semantic_rev_file)

output_file = os.path.join(key_dir, "keys_massive_semantic_combos.txt")

print(f"Loaded {len(words_normal)} words.")
print("Generating combinatorial variants (N+N, N+R, R+N, R+R)...")

# Use a set to avoid duplicates
combos = set()

# 1. Normal + Normal (includes Name+Surname, Anchor+Name, etc.)
# 2. Normal + Reversed
# 3. Reversed + Normal
# 4. Reversed + Reversed

# We can simplify this by treating the pool as (Normal U Reversed) x (Normal U Reversed)
# But we need to track which is which to ensure we cover specific requirements like "Reversed as if read backwards"

# Let's iterate explicitly to be sure
# Mode A: Normal + Normal
for w1 in words_normal:
    for w2 in words_normal:
        combos.add(f"{w1}{w2}")

# Mode B: Normal + Reversed
for w1 in words_normal:
    for w2 in words_reversed:
        combos.add(f"{w1}{w2}")

# Mode C: Reversed + Normal
for w1 in words_reversed:
    for w2 in words_normal:
        combos.add(f"{w1}{w2}")

# Mode D: Reversed + Reversed
for w1 in words_reversed:
    for w2 in words_reversed:
        combos.add(f"{w1}{w2}")

# Write
sorted_combos = sorted(list(combos))
with open(output_file, 'w') as f:
    for c in sorted_combos:
        f.write(c + "\n")

print(f"Generated {len(sorted_combos)} massive combinations in {output_file}")
