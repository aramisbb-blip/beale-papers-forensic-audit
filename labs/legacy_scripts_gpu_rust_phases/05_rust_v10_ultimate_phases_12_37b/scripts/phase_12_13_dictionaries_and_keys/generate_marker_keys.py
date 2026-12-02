
from pathlib import Path
import os
import itertools

def main():
    keys_dir = str(Path(__file__).resolve().parents[2] / "data/keys/numeric")
    os.makedirs(keys_dir, exist_ok=True)
    
    # The 10 Markers in Cipher 1
    markers = [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906]
    
    filename = os.path.join(keys_dir, "keys_marker_explosions.txt")
    
    with open(filename, "w") as f:
        # Strategy 1: Literal Digits of each marker as a sequence
        for m in markers:
            digits = [int(d) for d in str(m)]
            f.write(",".join(map(str, digits)) + "\n")
            
        # Strategy 2: Cumulative digits (all markers combined)
        all_digits = []
        for m in markers:
            all_digits.extend([int(d) for d in str(m)])
        f.write(",".join(map(str, all_digits)) + "\n")
        
        # Strategy 3: Digit Permutations (for each marker)
        for m in markers:
            digits = [str(d) for d in str(m)]
            perms = set(itertools.permutations(digits))
            for p in perms:
                f.write(",".join(p) + "\n")
                
        # Strategy 4: Digit Dual-Pairs (17, 01, 16, 29...)
        for m in markers:
            s = str(m)
            pairs = [s[0:2], s[2:4]]
            f.write(",".join(pairs) + "\n")

    print(f"Generated {sum(1 for _ in open(filename))} marker-based numeric keys.")

if __name__ == "__main__":
    main()
