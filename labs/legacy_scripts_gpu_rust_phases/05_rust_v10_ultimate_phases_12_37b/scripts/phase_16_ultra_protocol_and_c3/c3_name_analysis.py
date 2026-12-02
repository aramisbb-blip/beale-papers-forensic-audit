
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def main():
    doi = load_dict(str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_with_names.txt"))
    nums = load_cipher(str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt"))
    words = [doi[n-1] for n in nums if 1 <= n <= len(doi)]
    
    # 1. Phonetic Initials (Acrostic)
    initials = "".join([w[0].upper() for w in words])
    
    # 2. Syllabic Roots (3 chars)
    roots = [w[:3].upper() for w in words]
    
    # Target names to look for
    targets = {
        "ANDREW": "AND",
        "NATHANIEL": "NAT",
        "THOMAS": "THO",
        "WILLIAM": "WIL",
        "MORRIS": "MOR",
        "CARSON": "CAR",
        "TAYLOR": "TAY",
        "SMITH": "SMI"
    }

    print("--- C3 NAME ROOT ANALYSIS ---")
    for name, root in targets.items():
        indices = [i for i, r in enumerate(roots) if r == root]
        if indices:
            print(f"ROOT {root} ({name}): Found {len(indices)} times.")
            for idx in indices:
                # Look at the initials around this root
                sub_ints = initials[max(0, idx-5):min(len(initials), idx+10)]
                print(f"  Index {idx}: ...{sub_ints}...")
                print(f"  Context: {' '.join(words[idx:idx+3])}")

    # Search for surnames in initials again but with a wider window
    print("\n--- SEARCHING FOR SURNAMES IN INITIALS (SLIDING WINDOW) ---")
    common_surnames = ["CLARK", "WOOD", "BAKER", "BROWN", "JONES", "TAYLOR", "WILSON", "DAVIS", "LEE", "ROSS", "WARD", "COOK", "KING", "HILL"]
    for s in common_surnames:
        if s in initials:
            print(f"FOUND SURNAME: {s} at index {initials.index(s)}")

if __name__ == "__main__":
    main()
