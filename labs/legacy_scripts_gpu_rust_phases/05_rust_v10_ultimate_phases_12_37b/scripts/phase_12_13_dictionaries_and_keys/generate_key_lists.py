from pathlib import Path
import os

def collect_unique_words(filepath):
    if not os.path.exists(filepath):
        return set()
    with open(filepath, 'r') as f:
        # Assumes word-per-line or space separated
        content = f.read().lower()
        # Simple word extractor
        import re
        words = re.findall(r'\b\w{3,}\b', content) # Only words with at least 3 letters
        return set(words)

dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
keys_sem_dir = str(Path(__file__).resolve().parents[2] / "data/keys/semantic")
os.makedirs(keys_sem_dir, exist_ok=True)

# 1. DOI Words
doi_files = [
    "declaration_of_independence_with_names.txt",
    "declaration_of_independence_without_names.txt",
    "doi_with_names_headed.txt",
    "doi_without_names_headed.txt"
]
doi_words = set()
for f in doi_files:
    doi_words.update(collect_unique_words(os.path.join(dict_dir, f)))

# 2. C2 Words
c2_words = collect_unique_words(os.path.join(dict_dir, "beale_cipher2_deciphered.txt"))

# 3. Semantic Words
sem_words = collect_unique_words(os.path.join(dict_dir, "semantic_keywords.txt"))

# Save individual lists
def save_list(words, filename, desc):
    path = os.path.join(keys_sem_dir, filename)
    with open(path, 'w') as f:
        for w in sorted(list(words)):
            f.write(f"{w.upper()}\n")
    print(f"Created {filename}: {len(words)} unique {desc} keys.")

save_list(doi_words, "keys_from_doi.txt", "DOI-based")
save_list(c2_words, "keys_from_c2.txt", "Cipher 2-based")
save_list(sem_words, "keys_from_semantic_core.txt", "Semantic Core")

# Master list
master_words = doi_words.union(c2_words).union(sem_words)
save_list(master_words, "keys_master_unique.txt", "Master De-duplicated")
