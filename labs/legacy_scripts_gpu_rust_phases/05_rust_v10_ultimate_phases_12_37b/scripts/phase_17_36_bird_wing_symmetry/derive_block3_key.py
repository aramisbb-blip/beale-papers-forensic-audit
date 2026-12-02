
from pathlib import Path
import os

def get_a1z26(word):
    if not word: return 0
    char = word[0].lower()
    if 'a' <= char <= 'z':
        return ord(char) - ord('a') + 1
    return 0

def analyze_key(key_seq):
    vowels = "aeiou"
    v_count = 0
    for n in key_seq:
        char = chr((abs(n) % 26) + ord('a'))
        if char in vowels: v_count += 1
    return v_count / len(key_seq) if key_seq else 0

def main():
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    indices = [i + 1 for i in range(len(words))]
    a1z26 = [get_a1z26(w) for w in words]
    
    target_block = [48, 94, 63, 132, 16, 111, 95, 84, 341, 975, 14, 40, 64, 27, 81, 139, 213, 63, 90, 1120, 8, 15, 3, 126]
    
    print("--- Extended Derivation Analysis for Block 3 ---")
    
    results = []
    
    for variant_name, source in [("INDEX", indices), ("A1Z26", a1z26)]:
        for offset in range(len(source) - 24):
            # Op 1: K = B - D
            k1 = [(target_block[i] - source[i + offset]) for i in range(24)]
            # Op 2: K = D - B
            k2 = [(source[i + offset] - target_block[i]) for i in range(24)]
            # Op 3: K = B ^ D
            k3 = [(target_block[i] ^ source[i + offset]) for i in range(24)]
            
            for op, k in [("B-D", k1), ("D-B", k2), ("B^D", k3)]:
                v_dens = analyze_key(k)
                text = "".join([chr((abs(x) % 26) + ord('A')) for x in k])
                results.append((v_dens, variant_name, offset, op, text))
                        
    results.sort(reverse=True, key=lambda x: x[0])
    
    for res in results[:20]:
        print(f"Vowels: {res[0]:.2f} | Var: {res[1]:<6} | Off: {res[2]:<4} | Op: {res[3]} | Key: {res[4]}")

if __name__ == "__main__":
    main()
