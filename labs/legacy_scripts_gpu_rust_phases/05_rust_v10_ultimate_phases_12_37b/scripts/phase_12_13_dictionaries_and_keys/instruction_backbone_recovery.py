
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path): return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def main():
    # 1. Generate the Rehydrated Text (Base)
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    priority_dicts = set()
    priority_dicts.update(load_dict(os.path.join(dict_dir, "geographic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "semantic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "topography_1820.txt")))

    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    # Generate full rehydrated list of words
    master_log = []
    for n in raw_nums:
        # For this analysis, we process markers as part of the rhythmic count
        if n > 1320:
             # Rule F: 1701 -> 171
             s_n = str(n).replace('0', '')
             if s_n: n = int(s_n)
             else: n = 1 # Fallback
             
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            if word in priority_dicts or len(word) <= 3:
                master_log.append(word.upper())
            else:
                master_log.append(word[:3].lower())

    print("--- Phase 15-AI: Extraction of the Instructional Backbone ---")

    # --- THE 8-GAP COMMANDS (The X-AXIS) ---
    print("\n[The 8-Word Geometric Spine]")
    gap_8 = master_log[::8]
    print(" ".join(gap_8))

    # --- THE 13-COLUMN COMMANDS (The Y-AXIS) ---
    print("\n[The 13-Word Grid Spine]")
    gap_13 = master_log[::13]
    print(" ".join(gap_13))

    # --- COORDINATE MAPPING (Using Marker Decimals) ---
    # We use the decimal numbers 17.1, 17.6, 2.18 as indices into the MASTER_LOG
    print("\n--- Marker Index Redirection (The Pointers) ---")
    pointers = [17, 1, 17, 6, 2, 1, 18] # Derived from 1701, 1706, 2018
    target_msg = []
    for p in pointers:
        if p < len(master_log):
            target_msg.append(master_log[p])
    print(f"Instruction Pointer Result: {' '.join(target_msg)}")

    # --- AUTOMATED INSTRUCTION RECOVERY ---
    print("\n--- AI RECONSTRUCTION: THE NAVIGATIONAL X ---")
    combined = " ".join(gap_8)
    
    # Analyze if 'TWO' 'CHAINS' 'RIGHT' and 'STATION' align
    # Looking for: [DIRECTION] [DISTANCE] [MARKER]
    nav_found = []
    nav_keywords = ["RIGHT", "STATION", "ONE", "TWO", "FEET", "EARTH", "GROUND", "COURSE"]
    for i, w in enumerate(gap_8):
        if w in nav_keywords:
            nav_found.append(f"{w}({i})")
    
    print(f"Detected Navigational Anchors in Spine: {', '.join(nav_found)}")

if __name__ == "__main__":
    main()
