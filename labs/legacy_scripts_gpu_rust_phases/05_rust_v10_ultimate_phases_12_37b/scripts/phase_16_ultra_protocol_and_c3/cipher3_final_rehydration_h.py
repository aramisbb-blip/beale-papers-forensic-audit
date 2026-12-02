
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path): return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def main():
    # 1. Setup Resources
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_with_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    priority_dicts = set()
    priority_dicts.update(load_dict(os.path.join(dict_dir, "geographic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "semantic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "topography_1820.txt")))
    
    # Priority Names (Derived from previous Phase 15 findings)
    prio_names = ["beale", "thomas", "morriss", "robert", "william", "andrew", "nathaniel", "james", "charles", "henry", "george"]
    for name in prio_names: priority_dicts.add(name)

    # 2. Load Cipher 3
    c3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    with open(c3_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    print("--- Phase 15-Z5: The Unanimous Rehydration (Cipher 3 - Variant H) ---")
    print(f"Applying Split-Marker [1,2] + Priority Word Preservation.\n")

    # 3. Process Sequence with Variant H Logic
    expanded_seq = []
    for n in raw_nums:
        if n > 800:
            s_n = str(n)
            # Split 1-2: e.g., 975 -> [9, 75]
            expanded_seq.extend([int(s_n[0]), int(s_n[1:])])
        else:
            expanded_seq.append(n)

    final_translation = []
    log_data = []

    for i, n in enumerate(expanded_seq):
        tag = "PREF"
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            if word in priority_dicts or len(word) <= 3:
                fragment = word.upper()
                tag = "FULL"
            else:
                fragment = word[:3].lower()
            
            final_translation.append(fragment)
            log_data.append({'idx': i, 'n': n, 'word': word, 'frag': fragment, 'type': tag})
        else:
            final_translation.append("???")

    # 4. Output the Rehydrated List
    full_text = " ".join(final_translation)
    print("=== THE RECH-BEALE NAMES LOG: VER-H (THE UNANIMOUS) ===")
    
    # Prettier wrap for names/phrases
    words_wrap = 12
    text_list = full_text.split()
    for i in range(0, len(text_list), words_wrap):
        print(" ".join(text_list[i : i+words_wrap]))
        
    # 5. Extract Identity Clusters
    print("\n--- Identity Cluster Highlights ---")
    current_chain = []
    for entry in log_data:
        if entry['type'] == "FULL":
            current_chain.append(entry['frag'])
        else:
            if len(current_chain) >= 2:
                print(f" [+] {' '.join(current_chain)}")
            current_chain = []
            
    # Final search for 'UNANIMOUS' or similar confirmation
    if "UNANIMOUS" in full_text.upper() or "UNA" in full_text.upper():
        print("\n [!] COMPACTED OATH DETECTED: 'UNANIMOUS' phrase present.")

if __name__ == "__main__":
    main()
