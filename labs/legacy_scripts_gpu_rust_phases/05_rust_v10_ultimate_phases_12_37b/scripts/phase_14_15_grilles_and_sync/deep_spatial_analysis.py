
from pathlib import Path
import os
import re
import math

# PHASE 14-D: DEEP MATHEMATICAL ANALYSIS OF KEYWORD SPACING
# Analyzing distances between found words in the Refined Decryption.

base_dir = str(Path(__file__).resolve().parents[2])
refined_path = os.path.join(base_dir, "results/REFINED_DECRYPTION_B1.txt")
final_path = os.path.join(base_dir, "results/FINAL_DECRYPTION_B1.txt")

KEYWORDS = ["iron", "pot", "gold", "silver", "north", "south", "east", "west", "found", "stone", "road", "creek", "miles", "feet", "time", "that"]

def analyze_text(label, file_path):
    if not os.path.exists(file_path):
        return None
    
    with open(file_path, 'r') as f:
        content = f.read()
        if "RECONSTRUCTED MESSAGE:" in content:
            text = content.split("RECONSTRUCTED MESSAGE:")[1].strip().lower()
        else:
            text = content.lower()

    found = []
    for kw in KEYWORDS:
        for m in re.finditer(kw, text):
            found.append({"word": kw.upper(), "pos": m.start()})
    
    found.sort(key=lambda x: x["pos"])
    
    if len(found) < 2:
        return {"label": label, "count": len(found)}

    deltas = []
    for i in range(len(found) - 1):
        deltas.append(found[i+1]["pos"] - found[i]["pos"])
    
    return {
        "label": label,
        "found": found,
        "deltas": deltas
    }

def main():
    print("--- 🔬 MATHEMATICAL ANALYSIS OF WORD SPACING ---")
    
    results = [
        analyze_text("Refined Decryption (v10.2.1)", refined_path),
        analyze_text("Initial Decryption (v10.1.7)", final_path)
    ]
    
    for res in results:
        if not res or "deltas" not in res:
            print(f"\n[!] Skipping {res['label']} - Insufficient data.")
            continue
            
        print(f"\n📊 DATASET: {res['label']}")
        for item in res["found"]:
            print(f"  - {item['word']} @ {item['pos']}")
            
        print("\n--- INTERVAL ANALYSIS ---")
        deltas = res["deltas"]
        for i, d in enumerate(deltas):
            w1 = res["found"][i]["word"]
            w2 = res["found"][i+1]["word"]
            print(f"  Gap {i+1}: {w1} -> {w2} = {d} characters")
            
        # Analysis of common factors
        for factor in [13, 26, 39, 5, 10, 20]:
            aligned = sum(1 for d in deltas if d % factor == 0)
            print(f"  Divisibility by {factor}: {aligned}/{len(deltas)} hits")

        # Looking for "Fixed Number" or "Similar"
        if len(deltas) > 1:
            diffs = [abs(deltas[i+1] - deltas[i]) for i in range(len(deltas)-1)]
            avg_diff = sum(diffs) / len(diffs)
            print(f"  Average Difference between Intervals: {avg_diff:.2f}")

if __name__ == "__main__":
    main()
