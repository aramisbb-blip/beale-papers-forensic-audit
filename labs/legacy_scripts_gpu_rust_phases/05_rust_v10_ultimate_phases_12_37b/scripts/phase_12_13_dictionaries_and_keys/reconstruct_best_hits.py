from pathlib import Path
import os
import sqlite3

def get_word_at_index(file_path, index):
    try:
        with open(file_path, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
            if index < len(lines):
                return lines[index]
    except Exception as e:
        return f"Error: {e}"
    return "Unknown"

def get_first_char_of_doi_word(doi_word_index):
    # This is a simplification. In the real engine, we use the DOI dictionary.
    # We'll need to load the DOI to reconstruct.
    return "?"

# Paths
base_dir = str(Path(__file__).resolve().parents[2])
keys_dir = os.path.join(base_dir, "data/keys/semantic")
db_path = os.path.join(base_dir, "results/beale_master_findings.db")
dicts_dir = os.path.join(base_dir, "data/dictionaries")

# 1. Resolve Top Key IDs
key_files = {
    "KEY_SEMANTIC_KEYS_FROM_DOI": os.path.join(keys_dir, "keys_from_doi.txt"),
    "KEY_SEMANTIC_KEYS_MASTER_UNIQUE": os.path.join(keys_dir, "keys_master_unique.txt"),
    "KEY_SEMANTIC_KEYS_FROM_SEMANTIC_CORE": os.path.join(keys_dir, "keys_from_semantic_core.txt")
}

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("--- REVEALING TOP CANDIDATES FOR CIPHER 1 ---")
cursor.execute("SELECT id, key_id, cipher_block, score FROM hits WHERE cipher_block LIKE 'B1%' ORDER BY score DESC LIMIT 5")
rows = cursor.fetchall()

for row in rows:
    hit_id, full_key_id, cipher_block, score = row
    source_tag, index_str = full_key_id.split(':')
    index = int(index_str)
    
    word = get_word_at_index(key_files.get(source_tag, ""), index)
    print(f"\n[HIT ID {hit_id}] Score: {score:.1f} | Block: {cipher_block}")
    print(f"KEY: {word} (Source: {source_tag})")

# 2. Text Reconstruction for the #1 Candidate
# We'll use the DOI standard for reconstruction as it's the most likely base.
doi_path = os.path.join(dicts_dir, "declaration_of_independence_without_names.txt")
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

top_hit = rows[0] # The 801.0 score one
h_id, fk_id, c_block, h_score = top_hit
source_tag, index_str = fk_id.split(':')
key_word = get_word_at_index(key_files.get(source_tag, ""), int(index_str))

# Convert keyword to numeric acrostic
key_seq = [(ord(c) - ord('A') + 1) for c in key_word.upper() if 'A' <= c <= 'Z']

# Load Cipher Variant B1_MARKER_FIRST_TWO
curated_path = os.path.join(base_dir, "data/curated/beale_cipher1_marker_first_two_digits.txt")
with open(curated_path, 'r') as f:
    cipher_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

result_text = ""
for i, c_val in enumerate(cipher_nums):
    shift = key_seq[i % len(key_seq)]
    word_idx = c_val - shift
    if 0 <= word_idx < len(doi_words):
        result_text += doi_words[word_idx][0] # First letter
    else:
        result_text += "?"

print(f"\n--- TEXT RECONSTRUCTION (Top 1 Candidate) ---")
print(result_text[:200] + "...")
conn.close()
