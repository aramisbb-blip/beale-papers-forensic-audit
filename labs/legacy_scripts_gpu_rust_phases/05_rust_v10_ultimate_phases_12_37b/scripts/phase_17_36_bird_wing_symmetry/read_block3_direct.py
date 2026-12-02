
from pathlib import Path
import os

def main():
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    target_block = [48, 94, 63, 132, 16, 111, 95, 84, 341, 975, 14, 40, 64, 27, 81, 139, 213, 63, 90, 1120, 8, 15, 3, 126]
    
    print("--- Reading Block 3 as Direct DOI Indices ---")
    result = []
    for idx in target_block:
        if 1 <= idx <= len(words):
            word = words[idx - 1] # 1-indexed
            result.append(word[0].upper())
        else:
            result.append("?")
            
    print("Result (First Letters):", "".join(result))
    
    words_res = []
    for idx in target_block:
        if 1 <= idx <= len(words):
            words_res.append(words[idx-1])
        else:
            words_res.append(f"[{idx}]")
    print("Result (Full Words):", " ".join(words_res))

if __name__ == "__main__":
    main()
