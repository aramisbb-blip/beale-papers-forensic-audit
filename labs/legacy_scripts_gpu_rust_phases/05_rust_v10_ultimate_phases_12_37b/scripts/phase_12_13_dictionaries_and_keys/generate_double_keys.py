from pathlib import Path
import os
import itertools

def load_words(filepath):
    if not os.path.exists(filepath):
        return []
    with open(filepath, 'r') as f:
        return [line.strip().upper() for line in f if line.strip()]

base_dir = str(Path(__file__).resolve().parents[2] / "data")
keys_dir = os.path.join(base_dir, "keys/semantic")
output_file = os.path.join(keys_dir, "keys_combined_double.txt")

# Load high-value source lists
core_words = load_words(os.path.join(keys_dir, "keys_from_semantic_core.txt"))
doi_words = load_words(os.path.join(keys_dir, "keys_from_doi.txt"))

# Prioritized Candidates based on recent findings
priority_seeds = ["WITHIN", "ALIGNED", "ADAMS", "BEALE", "DEPOSITED", "BURIED"]

combined_keys = set()

print(f"Generating combinations...")

# Strategy 1: Priority Seeds + Core Words (High Value)
for seed in priority_seeds:
    for word in core_words:
        if seed != word:
            combined_keys.add(f"{seed}{word}")
            combined_keys.add(f"{word}{seed}")

# Strategy 2: Priority Seeds + DOI Words (Contextual)
for seed in priority_seeds:
    for word in doi_words:
        if seed != word and len(word) > 3: # Filter short noise
            combined_keys.add(f"{seed}{word}")
            combined_keys.add(f"{word}{seed}")

# Strategy 3: Core + Core (Intensive)
# Only if the list isn't too huge. 343 * 343 = ~117,000 combinations.
# This fits easily in our new efficient engine.
for w1 in core_words:
    for w2 in core_words:
        if w1 != w2:
            combined_keys.add(f"{w1}{w2}")

print(f"Total Unique Double-Keys Generated: {len(combined_keys)}")

with open(output_file, 'w') as f:
    for k in sorted(list(combined_keys)):
        f.write(f"{k}\n")

print(f"Saved to: {output_file}")
