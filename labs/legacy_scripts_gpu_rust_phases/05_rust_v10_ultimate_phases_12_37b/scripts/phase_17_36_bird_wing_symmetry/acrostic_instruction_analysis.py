
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path): return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def main():
    # 1. Re-generate the best variant (C-F)
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    priority_dicts = set()
    priority_dicts.update(load_dict(os.path.join(dict_dir, "geographic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "semantic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "topography_1820.txt")))

    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    translated_words = []
    for n in raw_nums:
        if n > 1320: continue # Skip markers for the acrostic
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            if word in priority_dicts or len(word) <= 3:
                translated_words.append(word.upper())
            else:
                translated_words.append(word[:2].lower())

    # --- ANALYSIS 1: PRIMARY ACROSTIC ---
    acrostic = "".join([w[0] for w in translated_words])
    print("--- Phase 15-AI: Instruction Acrostic Analysis ---")
    print(f"Full Acrostic (First 200): {acrostic[:200]}")
    
    # --- ANALYSIS 2: RHYTHMIC SKIP (Every 8th word - Beale's constant) ---
    skip_8 = "".join([translated_words[i][0] for i in range(0, len(translated_words), 8)])
    print(f"\nSkip-8 Acrostic: {skip_8}")

    # --- ANALYSIS 3: SEARCHING FOR 'DIGIT WORDS' ---
    # Look for words like 'one', 'two', 'eight', 'ten' in the full translated list
    print("\n--- Numerical Instructions Detection ---")
    num_words = ["ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN", "TWENTY", "FORTY", "HUNDRED"]
    for i, w in enumerate(translated_words):
        if w in num_words:
            # Context window
            context = " ".join(translated_words[max(0, i-4):i+10])
            print(f" [+] Found Numeric: {w} at index {i}. Context: {context}")

    # --- ANALYSIS 4: SURVEYOR COORDINATE RECONSTRUCTION ---
    # Look for the pattern: [Direction] [Distance] [Unit]
    # e.g., RIGHT TEN FEET
    directions = ["RIGHT", "LEFT", "NORTH", "SOUTH", "EAST", "WEST"]
    print("\n--- Navigational Pattern Scan ---")
    for i, w in enumerate(translated_words):
        if w in directions:
            context = " ".join(translated_words[max(0, i-2):i+8])
            print(f" [!] Found Direction: {w} at index {i}. Sequence: {context}")

if __name__ == "__main__":
    main()
