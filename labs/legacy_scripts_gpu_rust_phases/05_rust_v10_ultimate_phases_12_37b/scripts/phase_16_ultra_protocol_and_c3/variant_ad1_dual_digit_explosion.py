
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
    
    # 3. Explode Markers in Pairs (Variant D1)
    # Rule: 1701 -> [17, 01]
    expanded_sequence = []
    for n in raw_nums:
        if n > 1320:
            s_n = str(n)
            # Standard 4-digit marker handling
            if len(s_n) == 4:
                pair1 = int(s_n[0:2])
                pair2 = int(s_n[2:4])
                expanded_sequence.extend([pair1, pair2])
            else:
                # Fallback for unexpected length (unlikely with these markers)
                expanded_sequence.append(n % 100) 
        else:
            expanded_sequence.append(n)
            
    print(f"Expanded sequence length (with dual-digit markers): {len(expanded_sequence)} items.")
    
    # 4. Decompress using Variant A rule (First 2 chars)
    result_stream = []
    for n in expanded_sequence:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            chars = word[:2]
            if len(chars) < 2: chars += "?"
            result_stream.append(chars)
        elif n == 0:
            result_stream.append("00")
        else:
            result_stream.append("??")
            
    full_text = "".join(result_stream)
    
    print("\n--- Phase 15-S: Variant A-D1 (Dual-Digit Explosion + 2-Char Prefix) ---")
    print("Deciphered stream (First 600 chars):")
    for i in range(0, min(len(full_text), 600), 100):
        print(full_text[i:i+100])
        
    # 5. Keywords Search
    keywords = ["gold", "iron", "pot", "feet", "yards", "cave", "station", "ground", "buried"]
    print("\nScanning for Keywords:")
    found_any = False
    for kw in keywords:
        if kw in full_text.lower():
            idx = full_text.lower().find(kw)
            context = full_text[max(0, idx-20):idx+len(kw)+20]
            print(f" - FOUND '{kw.upper()}' at position {idx}: ...{context}...")
            found_any = True
            
    if not found_any:
        print("No exact keywords found. Testing for phonetic resonance...")

if __name__ == "__main__":
    main()
