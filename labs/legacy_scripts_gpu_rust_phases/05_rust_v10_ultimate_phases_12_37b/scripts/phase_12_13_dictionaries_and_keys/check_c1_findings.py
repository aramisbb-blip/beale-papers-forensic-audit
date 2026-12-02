from pathlib import Path
import sqlite3
import os

db_path = str(Path(__file__).resolve().parents[2] / "results/beale_master_findings.db")

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check only Cipher 1 blocks (excluding B2 and B3)
    print("--- Analysis of Cipher 1 Blocks ---")
    cursor.execute("SELECT id, key_id, cipher_block, score FROM hits WHERE cipher_block LIKE 'B1%' ORDER BY score DESC LIMIT 20")
    rows = cursor.fetchall()
    
    if not rows:
        print("No high-score hits found for Cipher 1.")
    else:
        print("ID | Key ID | Cipher Block | Score")
        print("-" * 60)
        for row in rows:
            # Resolve key name from index if possible
            print(f"{row[0]} | {row[1]} | {row[2]} | {row[3]:.1f}")
            
    conn.close()
