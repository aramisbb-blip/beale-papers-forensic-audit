
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path):
        return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def process_markers_f(n):
    s_n = str(n)
    if '0' in s_n:
        # Rule 1: Remove zeros and use resulting number
        new_n_str = s_n.replace('0', '')
        return [int(new_n_str)]
    else:
        # Rule 2: Explode in pairs
        if len(s_n) == 4:
            return [int(s_n[0:2]), int(s_n[2:4])]
        else:
            return [n % 100] # Fallback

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

    # 2. Load Cipher 1
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]
        
    # 3. Apply Marker Processing F
    expanded_sequence = []
    for n in raw_nums:
        if n > 1320:
            expanded_sequence.extend(process_markers_f(n))
        else:
            expanded_sequence.append(n)
            
    print(f"--- Phase 15-Y: Variant F Marker Logic ---")
    print(f"Rule: 0->Remove, No-0->Pair Explosion. Expanded items: {len(expanded_sequence)}")

    variants = ["Variant B-F (Rule 3)", "Variant C-F (Priority)"]
    
    for var in variants:
        result_fragments = []
        for n in expanded_sequence:
            if 1 <= n <= len(doi_words):
                word = doi_words[n-1]
                is_prio = (var == "Variant C-F (Priority)" and word in priority_dicts)
                
                if is_prio or len(word) <= 3:
                    result_fragments.append(word.upper())
                else:
                    result_fragments.append(word[:2].lower())
            else:
                result_fragments.append("???")
        
        full_text = "".join(result_fragments)
        print(f"\n=== {var} ===")
        print("Preview (First 300 chars):")
        print(full_text[:300])
        
        # Keyword Search
        keywords = ["STATION", "POT", "GROUND", "CAVE", "FEET", "YARDS"]
        detected = [kw for kw in keywords if kw in full_text.upper()]
        print(f"Detected Keywords: {detected}")

    # Detailed synthesis of the first marker context
    print("\n--- Synthesis of the First Marker (1701 -> 171) ---")
    # Marker 1701 is at index 3 in raw. Expanded is also at index 3.
    # Words around it
    for i in range(0, 10):
        n = expanded_sequence[i]
        word = doi_words[n-1] if 1 <= n <= len(doi_words) else "???"
        print(f"{i:02}: Num {n:<5} -> {word}")

if __name__ == "__main__":
    main()
