
from pathlib import Path
import os
import json

def get_a1z26(word):
    if not word: return 0
    char = word[0].lower()
    if 'a' <= char <= 'z':
        return ord(char) - ord('a') + 1
    return 0

def main():
    # Key 2: Block 4 Derived Initials
    key_text = "BIBTNPHNITCTICBOPDONOOHOITIHPFIECCOTOTIINWBTFFPIBPHPIFCDOFPB"
    key = [(ord(c) - ord('A') + 1) for c in key_text]
    
    # Load Cipher 1
    with open(str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt"), 'r') as f:
        cipher = [int(n.strip()) for n in f.read().split(',') if n.strip()]
        
    # Load DOI
    with open(str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt"), 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    print(f"--- Reconstruction with Derived Key: {key_text[:20]}... ---")
    
    # Simple Vigenere on DOI indices
    result = []
    for i, c_val in enumerate(cipher):
        # Skip markers? Let's just do raw for now
        k_val = key[i % len(key)]
        idx = c_val - k_val
        if 1 <= idx <= len(words):
            word = words[idx-1]
            result.append(word[0].lower())
        else:
            result.append("?")
            
    text = "".join(result)
    print("\nDeciphered Text (First Letters):")
    print(text[:100])
    
    # Check for words
    targets = ["gold", "silver", "iron", "pot", "feet", "yards", "north"]
    for t in targets:
        if t in text:
            print(f"FOUND TARGET WORD: {t}")

if __name__ == "__main__":
    main()
