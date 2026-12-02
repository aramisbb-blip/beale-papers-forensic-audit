
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def process_d1(nums, doi_words):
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
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    new_doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt")
    
    doi_words = load_dict(new_doi_path)
    raw_nums = load_cipher(cipher_path)
    
    words = process_d1(raw_nums, doi_words)
    
    print("--- C1 Rehydration (No Apostrophe DOI) ---")
    print("Top 50 words:")
    for i, w in enumerate(words[:50]):
        print(f"{i+1}: {w}")

if __name__ == "__main__":
    main()
