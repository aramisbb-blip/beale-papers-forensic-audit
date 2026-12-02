
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path): return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def main():
    # 1. Load DOI
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_with_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]

    # 2. Load Cipher 3
    c3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    with open(c3_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    print("--- Phase 15-Z4: Split-Marker Asymmetry Analysis (C3) ---")
    print(f"Threshold: > 800. Markers found: {len([n for n in raw_nums if n > 800])}\n")

    # HYPOTHESES
    # Variant G: [2, 1] split -> 975 -> [97, 5]
    # Variant H: [1, 2] split -> 975 -> [9, 75]
    
    hypotheses = {
        "Variant G (Split 2-1)": lambda n: [int(str(n)[:2]), int(str(n)[2:])] if n > 800 else [n],
        "Variant H (Split 1-2)": lambda n: [int(str(n)[0]), int(str(n)[1:])] if n > 800 else [n]
    }

    for name, split_fn in hypotheses.items():
        expanded_seq = []
        for n in raw_nums:
            expanded_seq.extend(split_fn(n))
            
        # Decipher using Variant E (3-Char Prefix)
        fragments = []
        for n in expanded_seq:
            if 1 <= n <= len(doi_words):
                word = doi_words[n-1]
                frag = word[:3].lower()
                fragments.append(frag)
            else:
                fragments.append("???")
                
        print(f"=== {name} ===")
        print(f"Expanded size: {len(expanded_seq)}")
        full_text = " ".join(fragments)
        print(f"Preview: {full_text[:400]}...")
        
        # Identity Scan
        found_names = ["wil", "tho", "and", "nat", "rob", "jam", "hen", "cha", "dav", "sam"]
        markers_found = []
        for i in range(len(fragments)):
            if fragments[i] in found_names:
                markers_found.append(f"{fragments[i].upper()}({i})")
        
        print(f"Detected Pointers: {', '.join(markers_found[:15])}...")
        
        # Look for the sequence 'BEALE' or 'MORRISS'
        for sur in ["bea", "mor"]:
            if sur in full_text:
                idx = full_text.find(sur)
                print(f" [!] POTENTIAL SURNAME '{sur.upper()}' at position {idx}: {full_text[max(0, idx-10):idx+20]}")
        print("-" * 50)

if __name__ == "__main__":
    main()
