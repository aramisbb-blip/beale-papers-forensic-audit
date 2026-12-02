
from pathlib import Path
import os
import re

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip().lower() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def variant_d1(nums, doi_words):
    expanded = []
    for n in nums:
        if n > 1320:
            s_n = str(n)
            if len(s_n) == 4:
                expanded.append(int(s_n[0:2]))
                expanded.append(int(s_n[2:4]))
            else:
                expanded.append(n % 100)
        else:
            expanded.append(n)
    
    words = []
    for n in expanded:
        if 1 <= n <= len(doi_words):
            words.append(doi_words[n-1])
        else:
            words.append(f"[{n}]")
    return words

def main():
    cipher1_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    new_doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt")
    
    doi_words = load_dict(new_doi_path)
    nums = load_cipher(cipher1_path)
    
    words = variant_d1(nums, doi_words)
    text = " ".join(words)
    
    targets = ["station", "south", "right", "pot", "earth", "iron", "feet", "treasure"]
    
    print("--- Keyword Search in New Rehydration (Variant D1) ---")
    for t in targets:
        count = text.count(t)
        print(f"'{t}': {count} occurrences")
        # Find local context
        matches = [m.start() for m in re.finditer(t, text)]
        for m in matches[:3]:
            start = max(0, m - 30)
            end = min(len(text), m + 50)
            print(f"  Context: ...{text[start:end]}...")

if __name__ == "__main__":
    main()
