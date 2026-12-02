
from pathlib import Path
import os

def main():
    # 1. Load DOI
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    # 2. Load Cipher 1
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]
        
    # 3. Explode Markers in Pairs (D1 component)
    expanded_sequence = []
    for n in raw_nums:
        if n > 1320:
            s_n = str(n)
            if len(s_n) == 4:
                expanded_sequence.extend([int(s_n[0:2]), int(s_n[2:4])])
            else:
                expanded_sequence.append(n % 100) 
        else:
            expanded_sequence.append(n)
            
    # 4. Decompress using B-E logic (<=3 Full, >3 Take 3)
    result_fragments = []
    for n in expanded_sequence:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            if len(word) <= 3:
                frag = word.upper()
            else:
                frag = word[:3].lower()
            result_fragments.append(frag)
        elif n == 0:
            result_fragments.append("[0]")
        else:
            result_fragments.append("???")
            
    full_text = "".join(result_fragments)
    
    print("\n--- Phase 15-X: Variant B-E2 (Dual-Digit Explosion + Rule 3-Char) ---")
    print(f"Total sequence items: {len(expanded_sequence)}")
    
    # Prettier Output
    print("\n=== THE RECH-BEALE LOG: VER-BE2 (DUAL-DIGIT) ===")
    words_wrap = 12
    for i in range(0, len(result_fragments), words_wrap):
        print(" ".join(result_fragments[i : i+words_wrap]))
        
    # 5. Keywords Search
    print("\n--- Structural Analysis ---")
    keywords = ["STATION", "POT", "GROUND", "CAVE", "FEET", "YARDS", "TRUE", "BEST", "POWERS"]
    for kw in keywords:
        if kw in full_text.upper():
            print(f" [+] Found Key Concept: {kw}")

    # Specific phrase reconstructions
    if "THEBESpow" in full_text:
        print(" [!] Detected 'THE BEST POWERS' logic in preamble.")

if __name__ == "__main__":
    main()
