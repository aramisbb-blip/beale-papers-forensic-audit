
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
    
    # Also include names just in case
    priority_dicts.add("beale")
    priority_dicts.add("thomas")
    priority_dicts.add("morriss")
    
    # 2. Load Cipher 1 (Full)
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        cipher = [int(n.strip()) for n in f.read().split(",") if n.strip()]
    
    print(f"--- Phase 15-P: Final Rehydration Translation (Variant C) ---")
    print(f"Total numbers to process: {len(cipher)}\n")

    final_stream = []
    log_data = []

    for i, n in enumerate(cipher):
        if n > 1320:
            final_stream.append(f"\n[MARKER {n}]\n")
            continue
            
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            
            # Variant C Logic
            is_priority = word in priority_dicts
            is_short = len(word) <= 3
            
            if is_priority or is_short:
                fragment = word.upper()
                type_tag = "FULL"
            else:
                fragment = word[:2].lower()
                type_tag = "PREF"
                
            final_stream.append(fragment)
            log_data.append({'idx': i, 'n': n, 'word': word, 'frag': fragment, 'type': type_tag})
        else:
            final_stream.append("???")

    # 3. Output Translation
    full_text = " ".join(final_stream).replace(" \n", "\n").replace("\n ", "\n")
    
    print("=== THE RECH-BEALE LOG (REHYDRATED) ===")
    print(full_text)
    
    # 4. Extract and highlight "Action Phrases" (sequences of FULL words)
    print("\n\n--- Archaeological Instruction Highlights ---")
    current_phrase = []
    for entry in log_data:
        if entry['type'] == "FULL":
            current_phrase.append(entry['frag'])
        else:
            if len(current_phrase) >= 2:
                print(f" - {' '.join(current_phrase)}")
            current_phrase = []
            
    # Final check for specific treasure terms
    treasure_terms = ["STATION", "POT", "GROUND", "CAVE", "GOLD", "IRON", "BURIED", "FEET", "YARDS"]
    print("\n--- Technical Dictionary Presence ---")
    for term in treasure_terms:
        if term in full_text:
            print(f" [+] {term}: CONFIRMED in stream.")

if __name__ == "__main__":
    main()
