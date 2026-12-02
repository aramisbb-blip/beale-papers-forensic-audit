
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
    
    # 3. Explode Markers (Variant D)
    expanded_sequence = []
    for n in raw_nums:
        if n > 1320:
            # Explode digits: 1701 -> [1, 7, 0, 1]
            digits = [int(d) for d in str(n)]
            expanded_sequence.extend(digits)
        else:
            expanded_sequence.append(n)
            
    print(f"Expanded sequence length (with exploded markers): {len(expanded_sequence)} items.")
    
    # 4. Decompress using Variant A rule (First 2 chars)
    result_stream = []
    for n in expanded_sequence:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            chars = word[:2]
            if len(chars) < 2: chars += "?"
            result_stream.append(chars)
        elif n == 0:
            result_stream.append("00") # Special marker for digit 0
        else:
            result_stream.append("??")
            
    full_text = "".join(result_stream)
    
    print("\n--- Phase 15-Q: Variant A-D (Exploded Markers + 2-Char Prefix) ---")
    print("Deciphered stream (First 600 chars):")
    for i in range(0, min(len(full_text), 600), 100):
        print(full_text[i:i+100])
        
    # 5. Keywords Search
    keywords = ["gold", "iron", "pot", "feet", "yards", "cave", "station", "ground", "buried", "beale"]
    print("\nScanning for Keywords:")
    found_any = False
    for kw in keywords:
        if kw in full_text:
            idx = full_text.find(kw)
            context = full_text[max(0, idx-20):idx+len(kw)+20]
            print(f" - FOUND '{kw.upper()}' at position {idx}: ...{context}...")
            found_any = True
            
    if not found_any:
        print("No exact keywords found. Testing for phonetic clusters (ir, po, fe, st)...")
        clusters = ["ir", "po", "fe", "st"]
        for c in clusters:
            count = full_text.count(c)
            if count > 10:
                print(f" - High density of cluster '{c}': {count} occurrences.")

if __name__ == "__main__":
    main()
