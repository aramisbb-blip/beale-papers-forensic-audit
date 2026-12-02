
from pathlib import Path
import os

def main():
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    lengths = [len(w) for w in words]
    target_block = [48, 94, 63, 132, 16, 111, 95, 84, 341, 975, 14, 40, 64, 27, 81, 139, 213, 63, 90, 1120, 8, 15, 3, 126]
    
    print("--- Length-Based Derivation Analysis ---")
    results = []
    for offset in range(len(lengths) - 24):
        k = [(target_block[i] - lengths[i + offset]) for i in range(24)]
        # Check vowel density in modulo 26
        vowels = "aeiou"
        v_count = 0
        for n in k:
            char = chr((abs(n) % 26) + ord('a'))
            if char in vowels: v_count += 1
        v_dens = v_count / 24
        text = "".join([chr((abs(x) % 26) + ord('A')) for x in k])
        results.append((v_dens, offset, text))
        
    results.sort(reverse=True, key=lambda x: x[0])
    for res in results[:10]:
        print(f"Density: {res[0]:.2f} | Off: {res[1]:<4} | Key: {res[2]}")

if __name__ == "__main__":
    main()
