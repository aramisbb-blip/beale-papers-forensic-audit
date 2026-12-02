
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
        
    # 3. Explode Markers one by one (D/1 component)
    expanded_sequence = []
    for n in raw_nums:
        if n > 1320:
            digits = [int(d) for d in str(n)]
            expanded_sequence.extend(digits)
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
    
    print("\n--- Phase 15-W: Variant B-E1 (1-by-1 Explosion + Rule 3-Char) ---")
    print(f"Total sequence items: {len(expanded_sequence)}")
    
    # Prettier Output with line breaks
    print("\n=== THE RECH-BEALE LOG: VER-BE1 ===")
    words_wrap = 12
    for i in range(0, len(result_fragments), words_wrap):
        print(" ".join(result_fragments[i : i+words_wrap]))
        
    # 5. Keywords Search
    print("\n--- Structural Analysis ---")
    # Finding clusters of high-vowel words
    keywords = ["STATION", "POT", "GROUND", "CAVE", "FEET", "YARDS", "TRUE", "BEST"]
    for kw in keywords:
        if kw in full_text.upper():
            print(f" [+] Found Key Concept: {kw}")

    # Specific phrase reconstructions from the stream
    print("\n--- Phrase Rehydration ---")
    # THE BEST ARE TRUE
    if "THEBEStru" in full_text:
        print(" [!] Detected 'THE BEST ARE TRUE' logic in preamble.")
        
if __name__ == "__main__":
    main()
