
from pathlib import Path
import os

def main():
    # 1. Setup Data
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]
        
    # 2. Decompress using Rule: <=3 full, >3 first 2
    fragments = []
    for n in raw_nums:
        if n > 1320: continue
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            frag = word if len(word) <= 3 else word[:2]
            fragments.append(frag)
            
    full_stream = "".join(fragments)
    
    print("--- Phase 15-L: Triple Analysis Execution ---")
    
    # --- TASK 1: COORDINATE & UNIT SCAN ---
    print("\n[Analysis 1: Coordinates and Units]")
    units = ["feet", "ya", "miles", "rods", "one", "two", "ten", "hundred", "thousand"]
    # We also look for fragments that could be units (e.g. 'fe' for feet)
    detected_units = []
    for u in units:
        if u in full_stream:
            idx = full_stream.find(u)
            context = full_stream[max(0, idx-15):idx+len(u)+15]
            detected_units.append(f" - FOUND '{u.upper()}' at {idx}: ...{context}...")
    
    if not detected_units:
        print("No units found as full words. Checking for syllable matches (fe, ya, ro, mi)...")
        syll_units = ["fe", "ya", "ro", "mi"]
        for s in syll_units:
            count = full_stream.count(s)
            if count > 5:
                print(f" - High frequency of syllable '{s}' ({count} times).")
    else:
        for d in detected_units: print(d)

    # --- TASK 2: PROPER NAME SCAN ---
    print("\n[Analysis 2: Proper Name Search]")
    names = ["beale", "thomas", "robert", "morriss", "virginia", "lynchburg", "bedford"]
    found_names = []
    for n in names:
        # Check for full name or first 4 chars
        if n in full_stream or n[:4] in full_stream:
            name_to_find = n if n in full_stream else n[:4]
            idx = full_stream.find(name_to_find)
            context = full_stream[max(0, idx-15):idx+len(name_to_find)+15]
            found_names.append(f" - FOUND Name/Root '{name_to_find.upper()}' at {idx}: ...{context}...")
    
    if not found_names: print("No direct matches for expedition names.")
    else:
        for fn in found_names: print(fn)

    # --- TASK 3: SYLLABIC REHYDRATION (The "Cleaning") ---
    print("\n[Analysis 3: Syllabic Rehydration - First Section]")
    # We take the first 40 fragments and attempt to guess the instruction
    first_frags = fragments[:50]
    
    print("Raw Fragments:", " ".join(first_frags))
    
    # Manual/Heuristic mapping
    rehydrated = []
    mapping = {
        "the": "THE", "be": "best", "st": "station", "ar": "are", "et": "entered", "rf": "recorded", 
        "or": "or", "me": "measures", "ns": "notes", "wi": "within", "sh": "short", "fo": "for", 
        "se": "secret", "ce": "center", "ca": "cave", "ou": "outside", "to": "to", "wh": "where",
        "de": "deposit", "as": "as", "th": "the", "en": "entrenched", "su": "sum", "co": "covered",
        "it": "it", "di": "distance", "of": "of", "wh": "which", "ho": "hollow", "us": "us",
        "fo": "for", "ac": "across", "le": "level", "po": "position", "un": "under", "gr": "ground",
        "bu": "buried"
    }
    
    for f in first_frags:
        if f in mapping:
            rehydrated.append(mapping[f])
        else:
            rehydrated.append(f"[{f}]")
            
    print("\nTentative English Translation:")
    print(" ".join(rehydrated))

if __name__ == "__main__":
    main()
