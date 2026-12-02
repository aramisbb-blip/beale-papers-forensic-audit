
from pathlib import Path
import os

def get_a1z26(word):
    if not word: return 0
    char = word[0].lower()
    if 'a' <= char <= 'z':
        return ord(char) - ord('a') + 1
    return 0

def main():
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    indices = [i + 1 for i in range(len(words))]
    a1z26 = [get_a1z26(w) for w in words]
    
    target_block = [48, 94, 63, 132, 16, 111, 95, 84, 341, 975, 14, 40, 64, 27, 81, 139, 213, 63, 90, 1120, 8, 15, 3, 126]
    
    print("--- Phase 15-G: Arithmetic Slide Attack (Block 3) ---")
    
    best_hits = []
    
    # Ranges
    # DOI Offset: 0 to end
    # Start Shift: -200 to 200
    # Step Shift: -10 to 10
    
    variants = [("INDEX", indices), ("A1Z26", a1z26)]
    
    for var_name, source in variants:
        for offset in range(len(source) - 24):
            for step in range(-10, 11):
                # We can derive the 'start' if we assume at least one position matches
                # But let's brute force a reasonable range for 'start'
                for start in range(-150, 151):
                    matches = 0
                    for i in range(24):
                        # Hypothesis: Target = DOI + (start + i*step)
                        # We use modulo 1322 if it's indexing, or just raw match
                        slide = start + (i * step)
                        pred = source[i + offset] + slide
                        
                        if pred == target_block[i]:
                            matches += 1
                            
                    if matches >= 5:
                        best_hits.append((matches, var_name, offset, start, step))

    best_hits.sort(reverse=True, key=lambda x: x[0])
    
    if not best_hits:
        print("No significant arithmetic slide detected (min threshold 5/24).")
    else:
        print(f"Found {len(best_hits)} potential alignment patterns:")
        for hit in best_hits[:20]:
            print(f"Matches: {hit[0]}/24 | Var: {hit[1]:<6} | Off: {hit[2]:<4} | Start: {hit[3]:<4} | Step: {hit[4]:<3}")

if __name__ == "__main__":
    main()
