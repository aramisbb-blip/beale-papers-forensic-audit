
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path): return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def main():
    # 1. Setup Resources
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    priority_dicts = set()
    priority_dicts.update(load_dict(os.path.join(dict_dir, "geographic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "semantic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "topography_1820.txt")))
    # Add key figures to priority
    priority_dicts.add("beale")
    priority_dicts.add("thomas")
    priority_dicts.add("morriss")
    priority_dicts.add("robert")
    priority_dicts.add("virginia")

    # 2. Load Cipher 3
    c3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    with open(c3_path, 'r') as f:
        c3_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    print(f"--- Phase 15-Sweep-C3: Multi-Variant Rehydration on Cipher 3 ---")
    print(f"Targeting {len(c3_nums)} indices from Cipher 3.\n")

    variants = {
        "Variant A": lambda w, d: w[:2],
        "Variant B": lambda w, d: w if len(w) <= 3 else w[:2],
        "Variant C": lambda w, d: w if (w in priority_dicts or len(w) <= 3) else w[:2],
        "Variant E": lambda w, d: w[:3]
    }

    results = {}
    for name, rule in variants.items():
        stream = []
        for n in c3_nums:
            if 1 <= n <= len(doi_words):
                word = doi_words[n-1]
                stream.append(rule(word, priority_dicts))
            else:
                stream.append("?")
        results[name] = stream

    # 3. Comparative Output
    for name, stream in results.items():
        text = " ".join(stream)
        print(f"=== {name} ===")
        # Show first 40 fragments (names are likely separated or structural)
        preview = text[:400]
        print(preview + "...")
        
        # Look for potential Name Roots
        name_roots = ["THO", "ROB", "JAM", "WIL", "HEN", "BEA", "MOR", "CHA", "DAV"]
        found_roots = [r for r in name_roots if r in text.upper()]
        if found_roots:
            print(f" [!] Observed name fragments: {found_roots}")
        print("-" * 40)

if __name__ == "__main__":
    main()
