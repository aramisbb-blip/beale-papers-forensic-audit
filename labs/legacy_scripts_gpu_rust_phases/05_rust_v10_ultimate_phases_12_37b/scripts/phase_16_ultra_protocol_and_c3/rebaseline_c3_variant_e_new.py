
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
    
    # 3-char rehydration (Variant E)
    # No markers in C3 (>1320), so all are normal words
    e_words = [doi[n-1][:3].upper() for n in nums if 1 <= n <= len(doi)]
    
    print("--- C3 VARIANT E (3-CHAR) REBASELINE ---")
    print("".join(e_words[:200]))

if __name__ == "__main__":
    main()
