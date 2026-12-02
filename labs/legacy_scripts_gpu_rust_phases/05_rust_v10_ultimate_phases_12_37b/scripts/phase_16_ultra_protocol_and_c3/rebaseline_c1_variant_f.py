
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def variant_f_rehydrate(nums, doi_words):
    processed_seq = []
    decimals = []
    for n in nums:
        if n > 1320:
            s_n = str(n)
            if '0' in s_n:
                # Rule F: remove 0
                new_n_str = s_n.replace('0', '')
                new_n = int(new_n_str)
                processed_seq.append(new_n)
                # Save the 0 position as a decimal multiplier (Hypothesis F)
                # e.g. 1701 -> 17.1
                parts = s_n.split('0')
                decimal_val = float(parts[0] + "." + parts[1]) if len(parts) > 1 and parts[1] else float(parts[0])
                decimals.append(decimal_val)
            else:
                # Explosion D1 (dual digits)
                processed_seq.append(int(s_n[0:2]))
                processed_seq.append(int(s_n[2:4]))
        else:
            processed_seq.append(n)
    
    words = []
    for n in processed_seq:
        if 1 <= n <= len(doi_words):
            words.append(doi_words[n-1])
        else:
            words.append(f"[{n}]")
    return words, decimals

def main():
    cipher1_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt")
    
    doi_words = load_dict(doi_path)
    nums = load_cipher(cipher1_path)
    
    words, decimals = variant_f_rehydrate(nums, doi_words)
    
    print("--- C1 Baseline Rebaseline (Variant F) ---")
    print(f"Top 100 Rehydrated words (describing the plot):")
    text = " ".join(words[:100])
    print(text)
    
    print("\nDecimals (potential coordinates/distances):")
    print(decimals[:10])

if __name__ == "__main__":
    main()
