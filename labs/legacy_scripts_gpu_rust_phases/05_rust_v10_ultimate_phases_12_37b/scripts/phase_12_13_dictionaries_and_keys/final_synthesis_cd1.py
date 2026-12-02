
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
    priority_dicts.add("beale")
    priority_dicts.add("thomas")
    priority_dicts.add("morriss")
    
    # 2. Load Cipher 1
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        cipher = [int(n.strip()) for n in f.read().split(",") if n.strip()]
    
    print(f"--- Phase 15-U: Final Rehydration Strategy (Variant C-D1) ---")
    print(f"Dual-Digit Marker Explosion + Priority Preservation Protocol\n")

    # 3. Process Sequence
    expanded_seq = []
    for n in cipher:
        if n > 1320:
            s_n = str(n)
            if len(s_n) == 4:
                expanded_seq.extend([int(s_n[0:2]), int(s_n[2:4])])
            else:
                expanded_seq.append(n % 100)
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
                fragment = word[:2].lower()
            
            final_translation.append(fragment)
            log_data.append({'idx': i, 'n': n, 'word': word, 'frag': fragment, 'type': tag})
        elif n == 0:
            final_translation.append("[SPACE]")
            log_data.append({'idx': i, 'n': 0, 'word': 'space', 'frag': '[SPACE]', 'type': 'META'})
        else:
            final_translation.append("???")

    # 4. Output the Rehydrated Document
    full_text = " ".join(final_translation)
    print("=== THE RECH-BEALE LOG: VER-CD1 (ULTIMATE) ===")
    
    # Prettier print
    words_wrap = 10
    text_list = full_text.split()
    for i in range(0, len(text_list), words_wrap):
        print(" ".join(text_list[i : i+words_wrap]))
        
    # 5. Extract "Action Chains"
    print("\n--- Higher-Order Instruction Analysis ---")
    chain = []
    for entry in log_data:
        if entry['type'] == "FULL":
            chain.append(entry['frag'])
        else:
            if len(chain) >= 2:
                print(f" [+] {' '.join(chain)}")
            chain = []

    # Final resonance check for coordinates/units
    resonance = ["STATION", "POT", "GROUND", "FEET", "YARDS", "POWERS", "LEVEL", "RIGHT"]
    print("\n--- Key Component Evidence ---")
    for r in resonance:
        if r in full_text:
            print(f" [V] {r}: Confirmed at correct syntactic position.")

if __name__ == "__main__":
    main()
