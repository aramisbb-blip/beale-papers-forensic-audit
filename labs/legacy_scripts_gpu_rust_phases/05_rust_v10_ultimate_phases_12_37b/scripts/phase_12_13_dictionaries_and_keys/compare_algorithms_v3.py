
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path):
        return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def main():
    # 1. Load Resources
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
        
    priority_dicts = set()
    priority_dicts.update(load_dict(os.path.join(dict_dir, "geographic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "semantic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "topography_1820.txt")))
    
    # 2. Load Block 4
    block4_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1_block_4.txt")
    with open(block4_path, 'r') as f:
        all_nums = [int(n.strip()) for n in f.read().split(",") if n.strip()]
    
    # Skip markers 2160, 1780
    cipher = all_nums[2:]
    
    print(f"--- Phase 15-O: Algorithm Comparison Strategy ---")
    print(f"Analyzing {len(cipher)} items from Block 4.\n")

    results = {
        "Variant A (Just 2 Chars)": [],
        "Variant B (Rule 1-3 Full)": [],
        "Variant C (Priority Dicts Full)": []
    }

    for n in cipher:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            
            # Variant A
            results["Variant A (Just 2 Chars)"].append(word[:2])
            
            # Variant B
            if len(word) <= 3:
                results["Variant B (Rule 1-3 Full)"].append(word)
            else:
                results["Variant B (Rule 1-3 Full)"].append(word[:2])
                
            # Variant C (The new proposal)
            if word in priority_dicts:
                results["Variant C (Priority Dicts Full)"].append(word)
            elif len(word) <= 3:
                results["Variant C (Priority Dicts Full)"].append(word)
            else:
                results["Variant C (Priority Dicts Full)"].append(word[:2])
        else:
            for k in results: results[k].append("??")

    # Display and Compare
    for label, frags in results.items():
        text = "".join(frags)
        print(f"=== {label} ===")
        print(f"Length: {len(text)} chars")
        # Show first 300 chars
        display_text = text[:300]
        print(f"Preview: {display_text}...")
        
        # Keyword consistency check
        keywords = ["gold", "iron", "pot", "feet", "yards", "cave", "station", "ground"]
        found = [k.upper() for k in keywords if k in text.lower()]
        print(f"Detected Keywords: {found if found else 'None'}\n")

    # Detailed Fragment Comparison for first 15 positions
    print("--- Item by Item Comparison (First 15 positions) ---")
    print(f"{'Idx':<4} | {'Num':<5} | {'DOI Word':<12} | {'Var A':<6} | {'Var B':<6} | {'Var C':<6}")
    print("-" * 60)
    for i in range(15):
        n = cipher[i]
        word = doi_words[n-1] if 1 <= n <= len(doi_words) else "???"
        print(f"{i:03}  | {n:<5} | {word:<12} | {results['Variant A (Just 2 Chars)'][i]:<6} | {results['Variant B (Rule 1-3 Full)'][i]:<6} | {results['Variant C (Priority Dicts Full)'][i]:<6}")

if __name__ == "__main__":
    main()
