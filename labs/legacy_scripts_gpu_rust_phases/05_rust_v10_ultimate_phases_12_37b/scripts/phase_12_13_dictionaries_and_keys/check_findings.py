from pathlib import Path
import sqlite3
import os

db_path = str(Path(__file__).resolve().parents[2] / "results/beale_master_findings.db")

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM hits")
    hit_count = cursor.fetchone()[0]
    
    print(f"Total Hits Found: {hit_count}")
    
    if hit_count > 0:
        print("\nTop 10 High-Score Findings:")
        cursor.execute("SELECT id, key_id, cipher_block, score, witness_count FROM hits ORDER BY score DESC LIMIT 10")
        rows = cursor.fetchall()
        print("ID | Key ID | Cipher Block | Score | Witnesses")
        print("-" * 50)
        for row in rows:
            print(f"{row[0]} | {row[1]} | {row[2]} | {row[3]:.1f} | {row[4]}")
            
    conn.close()
