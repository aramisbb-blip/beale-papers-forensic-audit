
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def variant_e_rehydrate(nums, doi_words):
    # Rule E: Take first 3 characters of each DOI word
    # First, handle markers (Rule F logic for C1)
    processed_seq = []
    for n in nums:
        if n > 1320:
            s_n = str(n)
            if '0' in s_n:
                processed_seq.append(int(s_n.replace('0', '')))
            else:
                processed_seq.append(int(s_n[0:2]))
                processed_seq.append(int(s_n[2:4]))
        else:
            processed_seq.append(n)
    
    words = []
    for n in processed_seq:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            words.append(word[:3].upper())
        else:
            words.append(f"[{n}]")
    return words

def main():
    c1_nums = load_cipher(str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt"))
    doi_no = load_dict(str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt"))
    
    c1_e = variant_e_rehydrate(c1_nums, doi_no)
    
    print("--- C1 Variant E (3-Char) Rebaseline ---")
    print("".join(c1_e[:200]))

if __name__ == "__main__":
    main()
