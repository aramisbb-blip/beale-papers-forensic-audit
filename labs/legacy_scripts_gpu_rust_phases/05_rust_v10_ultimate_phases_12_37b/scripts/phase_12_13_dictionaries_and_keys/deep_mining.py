
from pathlib import Path
import sqlite3
import os

db_path = str(Path(__file__).resolve().parents[2] / "results/beale_master_findings.db")

def deep_mine():
    if not os.path.exists(db_path):
        print("Database not found.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Search for High Witness Counts (Words found) for Cipher 1 variants
    print("\n--- 🕵️‍♂️ DEEP MINING CIPHER 1 VARIANTS ---")
    query = """
        SELECT key_id, cipher_block, score, witness_count, full_text
        FROM hits 
        WHERE cipher_block LIKE 'B1%' 
        AND witness_count >= 5
        ORDER BY witness_count DESC, score DESC
        LIMIT 20
    """
    
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if not rows:
            print("No significant findings with >5 words found yet.")
        
        for row in rows:
            key_id, cipher, score, count, text = row
            print(f"\nVariant: {cipher}")
            print(f"Key: {key_id}")
            print(f"Stats: Score {score:.1f} | Words Found: {count}")
            # Text is usually PENDING in large sweeps, need reconstruction if so.
            # But let's see if Evidence table has details.
            
    except Exception as e:
        print(f"Error: {e}")

    # 2. Search for specific Golden Words in Evidence
    # The 'Evidence' table stores the specific words found if the engine was configured to save them.
    # If not, we rely on reconstruction.
    
    print("\n--- 💎 SEARCHING FOR 'GOLD' AND 'TREASURE' ---")
    # Check if evidence table has data
    cursor.execute("SELECT count(*) FROM evidence")
    ev_count = cursor.fetchone()[0]
    print(f"Total Evidence Records: {ev_count} (Detailed word matches)")
    
    if ev_count > 0:
        target_words = ['gold', 'silver', 'treasure', 'deposit', 'vault', 'buried', 'miles']
        placeholders = ','.join('?' for _ in target_words)
        
        query_ev = f"""
            SELECT h.cipher_block, h.key_id, e.word, e.start_pos 
            FROM evidence e
            JOIN hits h ON e.hit_id = h.id
            WHERE e.word IN ({placeholders})
            AND h.cipher_block LIKE 'B1%'
            LIMIT 50
        """
        cursor.execute(query_ev, target_words)
        ev_rows = cursor.fetchall()
        
        if ev_rows:
            for r in ev_rows:
                print(f"MATCH: Found '{r[2]}' in {r[0]} using {r[1]} at pos {r[3]}")
        else:
            print("No direct matches for golden words in evidence table.")
            
    conn.close()

if __name__ == "__main__":
    deep_mine()
