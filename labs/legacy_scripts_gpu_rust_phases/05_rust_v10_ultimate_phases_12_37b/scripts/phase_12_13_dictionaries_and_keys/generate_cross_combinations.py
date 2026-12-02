
from pathlib import Path
import os

# Paths
base_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
key_dir = str(Path(__file__).resolve().parents[2] / "data/keys/hybrid")
os.makedirs(key_dir, exist_ok=True)

# Sources
semantic_norm = os.path.join(base_dir, "semantic_keywords.txt")
semantic_rev = os.path.join(base_dir, "semantic_keywords_reversed.txt")
doi_norm = os.path.join(base_dir, "declaration_of_independence_without_names.txt")
doi_rev = os.path.join(base_dir, "declaration_of_independence_without_names_reversed.txt")

def load_words(filepath):
    if not os.path.exists(filepath): return []
    with open(filepath, 'r') as f:
        return [line.strip() for line in f if line.strip()]

sem_n = load_words(semantic_norm)
sem_r = load_words(semantic_rev)
doi_n = load_words(doi_norm)
doi_r = load_words(doi_rev)

output_file = os.path.join(key_dir, "keys_cross_sem_doi_combos.txt")

print(f"Loaded: Sem={len(sem_n)}, DOI={len(doi_n)}")
print("Generating Cross Combinations (Sem x DOI)...")

combos = set()

# Semantic (Normal/Rev) x DOI (Normal/Rev)
# This covers "Keywords + Context" or "Context + Keywords"
for s in sem_n + sem_r:
    for d in doi_n + doi_r:
        combos.add(f"{s}{d}")
        combos.add(f"{d}{s}")

# Write to file
sorted_combos = sorted(list(combos))
with open(output_file, 'w') as f:
    for c in sorted_combos:
        f.write(c + "\n")

print(f"Generated {len(sorted_combos)} cross combinations in {output_file}")
