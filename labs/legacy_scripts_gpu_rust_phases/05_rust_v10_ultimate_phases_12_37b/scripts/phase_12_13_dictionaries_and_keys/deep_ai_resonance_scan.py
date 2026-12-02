
from pathlib import Path
import os

def main():
    # Load Resources
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]
    
    # Filter markers for baseline
    valid_nums = [n for n in raw_nums if n <= 1320]
    
    print("--- Phase 15-Z: AI Deep Resonance Scan (Hidden Instructions) ---")
    
    # HYPOTHESIS 1: WORD LENGTH TO A1Z26
    # Word Length -> Index in Alphabet (e.g., 'the'=3 -> C)
    h1_chars = []
    for n in valid_nums:
        if 1 <= n <= len(doi_words):
            length = len(doi_words[n-1])
            char = chr(((length - 1) % 26) + ord('a'))
            h1_chars.append(char)
    
    h1_text = "".join(h1_chars)
    print("\n[H1: Word Length A1Z26]")
    print(f"Stream: {h1_text[:100]}...")
    
    # HYPOTHESIS 2: MIDDLE CHARACTER
    # Pick the middle character of each DOI word
    h2_chars = []
    for n in valid_nums:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            mid_idx = len(word) // 2
            h2_chars.append(word[mid_idx])
            
    h2_text = "".join(h2_chars)
    print("\n[H2: Middle Character Mapping]")
    print(f"Stream: {h2_text[:100]}...")
    
    # HYPOTHESIS 3: DIGIT SUM MODULO 26 (Direct Math)
    # n -> sum of digits -> letter
    h3_chars = []
    for n in valid_nums:
        s = sum(int(d) for d in str(n))
        char = chr(((s - 1) % 26) + ord('a'))
        h3_chars.append(char)
        
    h3_text = "".join(h3_chars)
    print("\n[H3: Digit Sum Modulo 26]")
    print(f"Stream: {h3_text[:100]}...")

    # KEYWORD SCAN ON NEW STREAMS
    targets = ["north", "south", "east", "west", "feet", "yards", "miles", "left", "right", "oak"]
    streams = {"H1": h1_text, "H2": h2_text, "H3": h3_text}
    
    print("\n--- Cross-Hypothesis Keyword Detection ---")
    for name, stream in streams.items():
        found = [t for t in targets if t in stream]
        if found:
            print(f" [+] {name} has found potential keywords: {found}")
            # Locate first match context
            for f in found:
                idx = stream.find(f)
                print(f"  - '{f}' context: {stream[max(0, idx-10):idx+15]}")
        else:
            print(f" [ ] {name}: No direct matches.")

if __name__ == "__main__":
    main()
