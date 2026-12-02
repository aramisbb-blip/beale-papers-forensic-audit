
from pathlib import Path
import os
import json
import subprocess
import sqlite3

# Config
base_dir = str(Path(__file__).resolve().parents[2])
config_path = os.path.join(base_dir, "config.json")
db_path = os.path.join(base_dir, "results/beale_master_findings.db")
results_summary = os.path.join(base_dir, "docs/phases_13_16_ultra_and_c3_manifest/PHASE_13_SWEEP_RESETS.md")

# Thresholds to test
THRESHOLDS = [999, 1000, 1320, 1324]

def update_config(threshold):
    with open(config_path, 'r') as f:
        config = json.load(f)
    config["engine"]["reset_threshold"] = threshold
    # Lower threshold to catch more subtleties in this focused run
    config["engine"]["threshold"] = 500.0
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=4)

def run_engine():
    # Remove old DB for fresh run
    if os.path.exists(db_path):
        os.remove(db_path)
    
    # Run cargo
    print(f"  Executing engine run...")
    subprocess.run(["cargo", "run", "--release"], cwd=base_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_top_hit():
    if not os.path.exists(db_path):
        return None
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT key_id, cipher_block, score FROM hits ORDER BY score DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    return row

def main():
    print("--- 🔬 STARTING MULTI-THRESHOLD RESET SWEEP ---")
    summary = "# Reset Threshold Sweep Results\n\n| Reset Threshold | Best Key | Best Score | Cipher Variant |\n|---|---|---|---|\n"
    
    for t in THRESHOLDS:
        print(f"Testing Reset Threshold: {t}...")
        update_config(t)
        run_engine()
        top = get_top_hit()
        if top:
            key, cipher, score = top
            print(f"  Result: {score} with key {key}")
            summary += f"| {t} | {key} | {score} | {cipher} |\n"
        else:
            print(f"  No top hit found for threshold {t}")
            summary += f"| {t} | N/A | 0 | - |\n"
            
    with open(results_summary, 'w') as f:
        f.write(summary)
    
    print(f"--- SWEEP COMPLETE. Results in {results_summary} ---")

if __name__ == "__main__":
    main()
