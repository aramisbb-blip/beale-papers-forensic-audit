
from pathlib import Path
import os
import sqlite3

import json

# Config
base_dir = str(Path(__file__).resolve().parents[2])
db_path = os.path.join(base_dir, "results/beale_master_findings.db")
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
manifest_path = os.path.join(base_dir, "data/manifest.json")

# 0. Load Manifest to build dynamic maps
print("Loading Manifest to resolve paths...")
with open(manifest_path, 'r') as f:
    manifest = json.load(f)

key_files = {}
for k in manifest.get("keys", []):
    key_files[k["id"]] = k["source_file"]

cipher_files = {}
for c in manifest.get("ciphers", []):
    cipher_files[c["id"]] = c["source_file"]

print(f"Loaded {len(key_files)} keys and {len(cipher_files)} ciphers from manifest.")

# 1. Load DOI for Decryption (The "Book" in Book Cipher)
print("Loading Declaration of Independence...")
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

def get_key_word(key_root_id, index):
    rel_path = key_files.get(key_root_id)
    if not rel_path:
        return f"Unknown_Key_File_for_{key_root_id}"
    
    abs_path = os.path.join(base_dir, "data", rel_path)
    try:
        with open(abs_path, 'r') as f:
            for i, line in enumerate(f):
                if i == int(index):
                    return line.strip()
    except Exception as e:
        return f"Error reading key: {e}"
    return "Index_Out_Of_Bounds"

def decipher(cipher_nums, key_word):
    # Convert key to acrostic (A=1)
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_word if 'A' <= c.upper() <= 'Z']
    if not key_seq: return "[Empty Key Sequence]"
    
    decoded = ""
    for i, c_val in enumerate(cipher_nums):
        shift = key_seq[i % len(key_seq)]
        # Logic: Target Index = Cipher Value - Shift Key
        target_idx = (c_val - shift) # Keep it raw first
        
        # Adjust for 0-based list
        list_idx = target_idx - 1
        
        if 0 <= list_idx < len(doi_words):
            decoded += doi_words[list_idx][0]
        else:
            decoded += "_" # Placeholder for out of bounds
            
    return decoded

def load_cipher_variant(variant_id):
    rel_path = cipher_files.get(variant_id)
    if not rel_path:
        return []
    
    path = os.path.join(base_dir, "data", rel_path)
    if os.path.exists(path):
        try:
            with open(path, 'r') as f:
                return [int(n.strip()) for n in f.read().split(',') if n.strip()]
        except:
            return []
                
    return []

def main():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n--- 🔍 RECONSTRUCTING TOP PHASE 13 HITS (B2 & B3 ONLY) ---")
    query = "SELECT key_id, cipher_block, score FROM hits WHERE cipher_block IN ('B2', 'B3') ORDER BY score DESC LIMIT 10"


    
    cursor.execute(query)
    rows = cursor.fetchall()
    
    for row in rows:
        full_key_id, cipher_mode, score = row
        print(f"\n==================================================")
        print(f"SCORE: {score:.1f} | CIPHER: {cipher_mode}")
        
        # Parse Key ID
        if ":" in full_key_id:
            key_root, index = full_key_id.rsplit(":", 1)
        else:
            key_root, index = full_key_id, "0"
            
        # Get actual key content
        key_word = get_key_word(key_root, index)
        print(f"KEY: [{key_word}] (ID: {key_root}:{index})")
        
        # Decipher
        cipher_nums = load_cipher_variant(cipher_mode)
        if cipher_nums:
            plaintext = decipher(cipher_nums, key_word)
            print(f"TEXT: {plaintext[:100]}...")
        else:
            print("Could not load cipher variant numbers.")
            
    conn.close()

if __name__ == "__main__":
    main()
