
from pathlib import Path
import sqlite3
import os

# Configuration
db_path = str(Path(__file__).resolve().parents[2] / "results/beale_master_findings.db")
base_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")

# Load dictionary sources for provenance reconstruction
dictionaries = {}
dict_files = [
    "semantic_keywords.txt", 
    "semantic_keywords_reversed.txt",
    "declaration_of_independence_without_names.txt",
    "beale_cipher2_deciphered.txt",
    "declaration_of_independence_with_names.txt"
]

print("Loading dictionaries for provenance tracing...")
for f in dict_files:
    path = os.path.join(base_dir, f)
    if os.path.exists(path):
        name = f.replace(".txt", "")
        with open(path, 'r') as file:
            dictionaries[name] = set([line.strip().lower() for line in file if line.strip()])
print("Dictionaries loaded.")

def reconstruct_provenance(key_text):
    """Attempt to find where this key came from."""
    # Heuristic: try to split the key into two parts that exist in our dictionaries
    key = key_text.lower()
    
    # Check 1: Is it a simple combination of two semantic words?
    sem = dictionaries.get("semantic_keywords", set())
    sem_r = dictionaries.get("semantic_keywords_reversed", set())
    doi = dictionaries.get("declaration_of_independence_without_names", set())
    
    # Brute force split point
    for i in range(2, len(key)-1):
        left = key[:i]
        right = key[i:]
        
        l_source = []
        r_source = []
        
        if left in sem: l_source.append("Semantic")
        if left in sem_r: l_source.append("Semantic(Rev)")
        if left in doi: l_source.append("DOI")
        
        if right in sem: r_source.append("Semantic")
        if right in sem_r: r_source.append("Semantic(Rev)")
        if right in doi: r_source.append("DOI")
        
        if l_source and r_source:
            return f"[{'|'.join(l_source)}] {left} + [{'|'.join(r_source)}] {right}"
            
    return "(Unknown Source Combination)"

def analyze_results():
    if not os.path.exists(db_path):
        print("Database not found yet.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n--- 🏆 TOP 20 FINDINGS ---")
    query = """
        SELECT key_id, score, cipher_block, full_text 
        FROM hits 
        ORDER BY score DESC 
        LIMIT 20
    """
    
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if not rows:
            print("No findings yet.")
        
        for row in rows:
            key_id, score, cipher, text = row
            # key_id usually looks like "KEY_HYBRID_KEYS_CROSS_SEM_DOI_COMBOS:123"
            # We assume the index is hidden or part of the ID logic in previous versions.
            # Actually, V10 might just store the ID string or Index.
            # If it's an index, we might need to map it back, but let's see what the DB has.
            
            print(f"\n🔹 SCORE: {score:.2f} | CIPHER: {cipher}")
            print(f"   KEY ID: {key_id}")
            
            # If key_id has info we can parse, use it. 
            # Otherwise we might need the actual key text which isn't stored in hits table by default in V10 spec (oops).
            # Wait, V10 spec says: "key_id TEXT NOT NULL". 
            # If the engine stored the actual key string in key_id (which some versions did), we are good.
            # If it stored "FILE_ID:INDEX", we need to look it up.
            
            print(f"   TEXT SNIPPET: {text[:100]}...")
            
    except Exception as e:
        print(f"Error querying DB: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    analyze_results()
