
from pathlib import Path
import os

# Paths
base_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
key_dir = str(Path(__file__).resolve().parents[2] / "data/keys/hybrid")
os.makedirs(key_dir, exist_ok=True)

def load_words(filepath):
    if not os.path.exists(filepath): return []
    with open(filepath, 'r') as f:
        return [line.strip() for line in f if line.strip()]

# Load all dictionaries (normal and reversed)
dictionaries = {
    "sem_n": load_words(os.path.join(base_dir, "semantic_keywords.txt")),
    "sem_r": load_words(os.path.join(base_dir, "semantic_keywords_reversed.txt")),
    "doi_plain_n": load_words(os.path.join(base_dir, "declaration_of_independence_without_names.txt")),
    "doi_plain_r": load_words(os.path.join(base_dir, "declaration_of_independence_without_names_reversed.txt")),
    "doi_full_n": load_words(os.path.join(base_dir, "declaration_of_independence_with_names.txt")),
    "doi_full_r": load_words(os.path.join(base_dir, "declaration_of_independence_with_names_reversed.txt")),
    "c2_n": load_words(os.path.join(base_dir, "beale_cipher2_deciphered.txt")),
    "c2_r": load_words(os.path.join(base_dir, "beale_cipher2_deciphered_reversed.txt")),
    "doi_headed_plain_n": load_words(os.path.join(base_dir, "doi_without_names_headed.txt")),
    "doi_headed_plain_r": load_words(os.path.join(base_dir, "doi_without_names_headed_reversed.txt")),
    "doi_headed_full_n": load_words(os.path.join(base_dir, "doi_with_names_headed.txt")),
    "doi_headed_full_r": load_words(os.path.join(base_dir, "doi_with_names_headed_reversed.txt"))
}

print("Loaded dictionaries:")
for name, words in dictionaries.items():
    print(f"  {name}: {len(words)} words")

# Generate additional cross combinations
# We'll create combinations between:
# 1. Semantic × DOI Full (with names) - both directions, both normal/reversed
# 2. Semantic × C2 Deciphered - both directions, both normal/reversed
# 3. DOI Full × C2 - both directions, both normal/reversed

output_file_1 = os.path.join(key_dir, "keys_cross_sem_doi_full.txt")
output_file_2 = os.path.join(key_dir, "keys_cross_sem_c2.txt")
output_file_3 = os.path.join(key_dir, "keys_cross_doi_c2.txt")

print("\nGenerating additional cross combinations...")

# 1. Semantic × DOI Full (with names)
combos_1 = set()
for s in dictionaries["sem_n"] + dictionaries["sem_r"]:
    for d in dictionaries["doi_full_n"] + dictionaries["doi_full_r"]:
        combos_1.add(f"{s}{d}")
        combos_1.add(f"{d}{s}")

sorted_combos_1 = sorted(list(combos_1))
with open(output_file_1, 'w') as f:
    for c in sorted_combos_1:
        f.write(c + "\n")
print(f"Created {output_file_1.split('/')[-1]} with {len(sorted_combos_1)} combinations")

# 2. Semantic × C2 Deciphered
combos_2 = set()
for s in dictionaries["sem_n"] + dictionaries["sem_r"]:
    for c in dictionaries["c2_n"] + dictionaries["c2_r"]:
        combos_2.add(f"{s}{c}")
        combos_2.add(f"{c}{s}")

sorted_combos_2 = sorted(list(combos_2))
with open(output_file_2, 'w') as f:
    for c in sorted_combos_2:
        f.write(c + "\n")
print(f"Created {output_file_2.split('/')[-1]} with {len(sorted_combos_2)} combinations")

# 3. DOI Full × C2
combos_3 = set()
for d in dictionaries["doi_full_n"] + dictionaries["doi_full_r"]:
    for c in dictionaries["c2_n"] + dictionaries["c2_r"]:
        combos_3.add(f"{d}{c}")
        combos_3.add(f"{c}{d}")

sorted_combos_3 = sorted(list(combos_3))
with open(output_file_3, 'w') as f:
    for c in sorted_combos_3:
        f.write(c + "\n")
print(f"Created {output_file_3.split('/')[-1]} with {len(sorted_combos_3)} combinations")

total_new = len(sorted_combos_1) + len(sorted_combos_2) + len(sorted_combos_3)
print(f"\nTotal new combinations generated: {total_new:,}")
