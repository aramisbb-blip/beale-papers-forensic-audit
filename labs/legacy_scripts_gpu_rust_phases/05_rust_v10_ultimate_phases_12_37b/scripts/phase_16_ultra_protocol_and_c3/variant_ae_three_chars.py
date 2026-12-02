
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
        
    print(f"Original Cipher 1 length: {len(raw_nums)} items.")
    
    # 3. Filter Markers (Variant A logic: remove markers > 1320)
    valid_nums = [n for n in raw_nums if n <= 1320]
    print(f"Filtered Cipher 1 length (n <= 1320): {len(valid_nums)} items.")
    
    # 4. Decompress using Variant E rule (First 3 chars)
    result_fragments = []
    for n in valid_nums:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            # Take first three characters
            chars = word[:3]
            # If word is shorter than 3, take what's there (implicit in slicing)
            result_fragments.append(chars)
        else:
            result_fragments.append("???")
            
    full_text = "".join(result_fragments)
    
    print("\n--- Phase 15-V: Variant A-E (3-Char Prefix / Remove Markers) ---")
    print(f"Deciphered stream length: {len(full_text)} chars")
    
    print("\nDeciphered Stream (First 600 chars):")
    for i in range(0, min(len(full_text), 600), 100):
        print(full_text[i:i+100])
        
    # 5. Keywords Search
    keywords = ["gold", "iron", "pot", "feet", "yards", "cave", "station", "ground", "buried", "beale", "ironpot"]
    print("\nScanning for Keywords:")
    found_any = False
    for kw in keywords:
        if kw in full_text.lower():
            idx = full_text.lower().find(kw)
            context = full_text[max(0, idx-20):idx+len(kw)+20]
            print(f" - FOUND '{kw.upper()}' at position {idx}: ...{context}...")
            found_any = True
            
    if not found_any:
        print("No exact keywords found. Testing for trigram density (the, for, and, are)...")
        trigrams = ["the", "for", "and", "are", "pot", "iro"]
        for t in trigrams:
            count = full_text.lower().count(t)
            if count > 5:
                print(f" - High frequency of trigram '{t}': {count} occurrences.")

if __name__ == "__main__":
    main()
