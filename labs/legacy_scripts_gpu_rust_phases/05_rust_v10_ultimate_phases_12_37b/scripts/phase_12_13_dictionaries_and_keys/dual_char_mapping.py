
from pathlib import Path
import os

def main():
    # 1. Load DOI
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        # Standard cleaning: split into tokens
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    # 2. Load Cipher 1
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]
        
    print(f"Original Cipher 1 length: {len(raw_nums)} numbers")
    
    # 3. Filter out numbers > 1320
    valid_nums = [n for n in raw_nums if n <= 1320]
    print(f"Filtered Cipher 1 length (n <= 1320): {len(valid_nums)} numbers")
    
    # 4. Decipher Hypothesis: Each number = First 2 chars of DOI[num]
    result_stream = []
    for n in valid_nums:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            # Take first two characters, pad with '?' if word is only 1 char
            chars = word[:2]
            if len(chars) < 2:
                chars += "?"
            result_stream.append(chars)
        else:
            result_stream.append("??")
            
    full_text = "".join(result_stream)
    
    print("\n--- Phase 15-I: Dual-Character DOI Mapping Attack ---")
    print("Deciphered stream (First 500 chars):")
    for i in range(0, min(len(full_text), 500), 80):
        print(full_text[i:i+80])
        
    # 5. Search for Keywords
    keywords = ["gold", "silver", "iron", "pot", "feet", "yards", "north", "south", "hundred", "thousand", "buried", "vault"]
    print("\nScanning for Keywords:")
    found_any = False
    for kw in keywords:
        if kw in full_text:
            idx = full_text.find(kw)
            # Get some context
            context = full_text[max(0, idx-20):idx+len(kw)+20]
            print(f" - FOUND '{kw.upper()}' at position {idx}: ...{context}...")
            found_any = True
            
    if not found_any:
        print("No exact keywords found. Checking for phonetic or high-vowel density segments...")
        # Check vowel density in 20-char windows
        vowels = "aeiou"
        best_window = (0, 0.0)
        for i in range(len(full_text) - 20):
            window = full_text[i:i+20]
            v_count = sum(1 for c in window if c in vowels)
            density = v_count / 20
            if density > best_window[1]:
                best_window = (i, density)
        
        print(f"Best vowel density: {best_window[1]*100:.1f}% at index {best_window[0]}")
        print(f"Context: {full_text[best_window[0]:best_window[0]+40]}")

if __name__ == "__main__":
    main()
