
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def variant_h_c3(nums, doi_words):
    processed = []
    for n in nums:
        if n > 800:
            s_n = str(n)
            # Variant H: [1st digit, last 2 digits]
            processed.append(int(s_n[0]))
            processed.append(int(s_n[1:]))
        else:
            processed.append(n)
    
    words = []
    for n in processed:
        if 1 <= n <= len(doi_words):
            words.append(doi_words[n-1])
        else:
            words.append(f"[{n}]")
    return words

def main():
    cipher3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    doi_with_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_with_names.txt")
    
    doi_words = load_dict(doi_with_path)
    nums = load_cipher(cipher3_path)
    
    words = variant_h_c3(nums, doi_words)
    
    print("--- C3 Rebaseline (Variant H) ---")
    print("Rehydrated sequence (Oath/Names):")
    text = " ".join(words[:150])
    print(text)

if __name__ == "__main__":
    main()
