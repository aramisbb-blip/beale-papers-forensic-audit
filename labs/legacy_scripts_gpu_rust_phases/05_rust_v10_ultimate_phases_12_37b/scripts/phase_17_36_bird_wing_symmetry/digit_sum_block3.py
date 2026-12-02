
from pathlib import Path
import os

def main():
    target_block = [48, 94, 63, 132, 16, 111, 95, 84, 341, 975, 14, 40, 64, 27, 81, 139, 213, 63, 90, 1120, 8, 15, 3, 126]
    
    print("--- Block 3: Digit Sum Analysis ---")
    sums = []
    for n in target_block:
        s = sum(int(d) for d in str(n))
        sums.append(s)
        
    print("Digit Sums:", sums)
    
    # Check if these sums relate to A1Z26
    text = "".join([chr((s-1)%26 + ord('A')) if s > 0 else '?' for s in sums])
    print("A1Z26 Interpretation:", text)
    
    # Check if sums match common first letters (T, H, E, A, I...)
    # 12, 13, 9, 6, 7, 3, 14, 12, 8, 21, 5, 4, 10, 9, 9, 13, 6, 9, 9, 4, 8, 6, 3, 9
    # L, M, I, F, G, C, N, L, H, U, E, D, J, I, I, M, F, I, I, D, H, F, C, I
    
    # Let's check if these sums are indices into the DOI
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    res_words = []
    for s in sums:
        if 1 <= s <= len(words):
            res_words.append(words[s-1][0].upper())
        else:
            res_words.append("?")
    print("DOI[DigitSum] Initials:", "".join(res_words))

if __name__ == "__main__":
    main()
