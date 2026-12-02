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

# Paths
base_dir = str(Path(__file__).resolve().parents[2])
keys_dir = os.path.join(base_dir, "data/keys/semantic")
db_path = os.path.join(base_dir, "results/beale_master_findings.db")
dicts_dir = os.path.join(base_dir, "data/dictionaries")

# Key Files
key_files = {
    "KEY_DOUBLE_COMB": os.path.join(keys_dir, "keys_combined_double.txt")
}

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("--- REVEALING TOP DOUBLE-KEY CANDIDATES ---")
cursor.execute("SELECT id, key_id, cipher_block, score FROM hits WHERE cipher_block LIKE 'B1%' ORDER BY score DESC LIMIT 5")
rows = cursor.fetchall()

best_hit = None

for row in rows:
    hit_id, full_key_id, cipher_block, score = row
    source_tag, index_str = full_key_id.split(':')
    index = int(index_str)
    
    word = get_word_at_index(key_files.get(source_tag, ""), index)
    print(f"\n[HIT ID {hit_id}] Score: {score:.1f} | Block: {cipher_block}")
    print(f"KEY: {word}")
    
    if best_hit is None:
        best_hit = (word, cipher_block)

# Reconstruction
if best_hit:
    key_word, block_name = best_hit
    print(f"\n--- TEXT RECONSTRUCTION (Key: {key_word}) ---")
    
    # Load DOI
    doi_path = os.path.join(dicts_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [line.strip().lower() for line in f if line.strip()]

    # Load Cipher
    # Translate B1_EXPLODED_PAIRS to filename
    file_map = {
        "B1_EXPLODED_PAIRS": "beale_cipher1_exploded_pairs.txt",
        "B1_MARKER_LAST_TWO": "beale_cipher1_marker_last_two_digits.txt"
    }
    fname = file_map.get(block_name, "beale_cipher1_exploded_pairs.txt")
    
    curated_path = os.path.join(base_dir, "data/curated", fname)
    with open(curated_path, 'r') as f:
        cipher_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    # Decipher
    key_seq = [(ord(c) - ord('A') + 1) for c in key_word.upper() if 'A' <= c <= 'Z']
    result_text = ""
    
    for i, c_val in enumerate(cipher_nums):
        shift = key_seq[i % len(key_seq)]
        word_idx = c_val - shift
        if 0 <= word_idx < len(doi_words):
            result_text += doi_words[word_idx][0]
        else:
            result_text += "?"
            
    print(result_text[:300] + "...")

conn.close()
