
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip().lower() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def main():
    doi = load_dict(str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt"))
    nums = load_cipher(str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt"))
    
    words = [doi[n-1] if 1 <= n <= len(doi) else f"[{n}]" for n in nums]
    
    print("--- C3 NORMAL REHYDRATION (No Apostrophe) ---")
    print(" ".join(words[:100]))
    
    # Check for name patterns (Initial + Surname style)
    print("\nPotential Initials (First letters of words):")
    initials = "".join([w[0].upper() for w in words])
    print(initials[:200])

if __name__ == "__main__":
    main()
