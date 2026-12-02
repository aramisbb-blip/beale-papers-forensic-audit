
from pathlib import Path
import os

def main():
    # 1. Load DOI Words
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        # We need the words exactly as they appear for length checks
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    # 2. Load Cipher 1
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]
        
    print(f"Original Cipher 1 length: {len(raw_nums)} numbers")
    
    # 3. Filter and Map
    # Rule: If len(word) <= 3: full word. Else: first 2 chars.
    # Exclude markers > 1320.
    
    result_fragments = []
    mapping_data = []
    
    for n in raw_nums:
        if n > 1320:
            continue # Skip markers
            
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            if len(word) <= 3:
                fragment = word
            else:
                fragment = word[:2]
            
            result_fragments.append(fragment)
            mapping_data.append({'n': n, 'word': word, 'frag': fragment})
        else:
            result_fragments.append("?")
            
    full_text = "".join(result_fragments)
    
    print("\n--- Phase 15-K: Refined Mapping Hypothesis (1-3 Full, >3 First 2) ---")
    print(f"Mapped characters/fragments: {len(result_fragments)}")
    
    print("\nDeciphered Stream (First 600 chars):")
    for i in range(0, min(len(full_text), 600), 100):
        print(full_text[i:i+100])
        
    # 4. Search for Keywords in this new stream
    keywords = ["gold", "silver", "iron", "pot", "feet", "yards", "north", "south", "hundred", "thousand", "buried", "vault", "oak", "stone"]
    print("\nScanning for Keywords:")
    for kw in keywords:
        if kw in full_text:
            idx = full_text.find(kw)
            context = full_text[max(0, idx-25):idx+len(kw)+25]
            print(f" - FOUND '{kw.upper()}' at position {idx}: ...{context}...")

    # 5. Let's look specifically at the 'POT' area again
    # In previous run, 'po' was at char index 76 approximately
    print("\n--- Deep Inspection of Potential Resonant Areas ---")
    # Finding clusters of interesting letters
    targets_near = ["po", "ir", "st", "fe", "ya"]
    for i in range(len(result_fragments) - 5):
        win = result_fragments[i:i+5]
        if any(t in win for t in targets_near):
            # If several are near, show it
            matches = sum(1 for t in targets_near if t in win)
            if matches >= 2:
                context = " ".join(result_fragments[max(0, i-3):i+8])
                print(f"Resonance at index {i:03}: {context}")

if __name__ == "__main__":
    main()
