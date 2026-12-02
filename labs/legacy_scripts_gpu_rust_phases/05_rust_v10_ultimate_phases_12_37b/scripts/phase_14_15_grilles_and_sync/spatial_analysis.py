
from pathlib import Path
import os
import math

# PHASE 14-C: SPATIAL ANALYSIS OF FOUND KEYWORDS
# Calculates distances between discovered keywords to identify structural patterns (Grid/Multiples)

base_dir = str(Path(__file__).resolve().parents[2])
decrypted_path = os.path.join(base_dir, "results/REFINED_DECRYPTION_B1.txt")

# Keywords to track
KEYWORDS = ["iron", "pot", "gold", "silver", "north", "south", "east", "west", "found", "stone", "road", "creek", "miles", "feet", "point", "above", "below", "with", "from"]

def find_common_factors(nums):
    if not nums: return []
    # Find factors for the minimum number to test against others
    min_num = min(nums)
    factors = []
    for i in range(2, min_num + 1):
        if all(n % i == 0 for n in nums):
            factors.append(i)
    return factors

def main():
    if not os.path.exists(decrypted_path):
        print("Error: Decrypted file not found.")
        return

    with open(decrypted_path, 'r') as f:
        content = f.read()
        if "RECONSTRUCTED MESSAGE:" not in content:
            print("Error: File format invalid.")
            return
        # Extract the raw text stream
        text = content.split("RECONSTRUCTED MESSAGE:")[1].strip().lower()

    print(f"--- 📐 SPATIAL DISTANCE ANALYSIS ({len(text)} chars) ---")
    
    found_info = []
    for word in KEYWORDS:
        import re
        for match in re.finditer(word, text):
            found_info.append({
                "word": word.upper(),
                "pos": match.start()
            })
    
    # Sort by position
    found_info.sort(key=lambda x: x["pos"])
    
    if len(found_info) < 2:
        print("Not enough keywords found to calculate distances.")
        return

    print(f"\nDiscovered {len(found_info)} keywords in the stream:")
    for item in found_info:
        print(f"  - {item['word']} at index {item['pos']}")

    # Calculate Deltas
    deltas = []
    print("\n--- DISTANCE DELTAS (Intervals) ---")
    for i in range(len(found_info) - 1):
        d = found_info[i+1]["pos"] - found_info[i]["pos"]
        deltas.append(d)
        w1 = found_info[i]["word"]
        w2 = found_info[i+1]["word"]
        print(f"  Interval {i+1}: {w1} -> {w2} = {d} chars")

    # Pattern Analysis
    if deltas:
        print("\n--- MATHEMATICAL PATTERNS ---")
        avg_delta = sum(deltas) / len(deltas)
        print(f"  Average Distance: {avg_delta:.2f}")
        
        # Check for Grid Multiples (13 is our current hypothesis)
        for grid_w in [9, 11, 13, 15, 26, 39, 52]:
            multiples = [(d % grid_w == 0) for d in deltas]
            offs = [d % grid_w for d in deltas]
            hits = sum(multiples)
            print(f"  Alignment with Grid {grid_w}: {hits}/{len(deltas)} hits (Modulo residues: {offs})")

        # GCD of all deltas
        overall_gcd = deltas[0]
        for d in deltas[1:]:
            overall_gcd = math.gcd(overall_gcd, d)
        print(f"  Greatest Common Divisor (GCD) of all intervals: {overall_gcd}")

if __name__ == "__main__":
    main()
