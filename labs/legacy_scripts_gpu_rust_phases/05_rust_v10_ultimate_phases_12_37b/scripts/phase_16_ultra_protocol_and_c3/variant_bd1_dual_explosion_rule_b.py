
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
    # Rule: 1701 -> [17, 01]
    expanded_sequence = []
    for n in raw_nums:
        if n > 1320:
            s_n = str(n)
            if len(s_n) == 4:
                pair1 = int(s_n[0:2])
                pair2 = int(s_n[2:4])
                expanded_sequence.extend([pair1, pair2])
            else:
                expanded_sequence.append(n % 100) 
        else:
            expanded_sequence.append(n)
            
    # 4. Decompress using Variant B rule (<=3 Full, >3 Prefix)
    result_fragments = []
    for n in expanded_sequence:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            if len(word) <= 3:
                frag = word.upper()
            else:
                frag = word[:2].lower()
            result_fragments.append(frag)
        elif n == 0:
            result_fragments.append("[0]")
        else:
            result_fragments.append("?")
            
    full_text = "".join(result_fragments)
    
    print("\n--- Phase 15-T: Variant B-D1 (Dual-Digit Explosion + Rule 1-3 Full) ---")
    print(f"Total sequence items: {len(expanded_sequence)}")
    
    print("\nDeciphered Stream (First 600 chars):")
    for i in range(0, min(len(full_text), 600), 100):
        print(full_text[i:i+100])
        
    # 5. Keywords Search
    keywords = ["gold", "iron", "pot", "feet", "yards", "cave", "station", "ground", "buried"]
    print("\nScanning for Keywords:")
    for kw in keywords:
        if kw in full_text.lower():
            idx = full_text.lower().find(kw)
            context = full_text[max(0, idx-20):idx+len(kw)+20]
            print(f" - FOUND '{kw.upper()}' at position {idx}: ...{context}...")

    # Focus on the 'POT' area again
    if "pot" in full_text.lower():
        idx = full_text.lower().find("pot")
        print("\n--- Synthesis around POT (B-D1) ---")
        curr = 0
        for i, f in enumerate(result_fragments):
            if curr <= idx < curr + len(f):
                start_f = max(0, i-6)
                end_f = min(len(result_fragments), i+10)
                print("Context Fragments:", " ".join(result_fragments[start_f:end_f]))
                break
            curr += len(f)

if __name__ == "__main__":
    main()
