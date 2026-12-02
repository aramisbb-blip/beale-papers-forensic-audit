
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path): return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def process_markers_f(n):
    s_n = str(n)
    if '0' in s_n:
        new_n_str = s_n.replace('0', '')
        return [int(new_n_str)]
    else:
        if len(s_n) == 4:
            return [int(s_n[0:2]), int(s_n[2:4])]
        else:
            return [n % 100]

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
    
    # 3. SEQUENCE RECONSTRUCTION (Variant F Markers)
    expanded_seq = []
    for n in raw_nums:
        if n > 1320:
            expanded_seq.extend(process_markers_f(n))
        else:
            expanded_seq.append(n)

    # --- SUGGESTION 1: VARIANT E-F (3-CHAR WINDOW) ---
    print("--- Suggestion 1: Variant E-F (3-Char Compression) ---")
    result_ef = []
    for n in expanded_seq:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            # Rule E: Priority Full, Short Full, else 3-char prefix
            if word in priority_dicts or len(word) <= 3:
                result_ef.append(word.upper())
            else:
                result_ef.append(word[:3].lower())
        else:
            result_ef.append("???")
    
    full_text_ef = " ".join(result_ef)
    print("\n=== THE RECH-BEALE LOG: VER-EF1 (PREMIUM) ===")
    words_wrap = 10
    for i in range(0, len(result_ef), words_wrap):
        print(" ".join(result_ef[i : i+words_wrap]))

    # --- SUGGESTION 2: MAPPING 'STATION AS' ---
    print("\n--- Suggestion 2: 'STATION AS' Mapping Analysis ---")
    if "STATION AS" in full_text_ef:
        idx = full_text_ef.find("STATION AS")
        print(f" [+] FOUND 'STATION AS' at index {idx}.")
        print(" Context:", full_text_ef[idx : idx + 100])
        # Find if numbers followed by 'AS' look like coords (e.g. 171)
        # Marker 1701 became 171 (AS)
        print(" Historical Note: Station AS likely refers to 'Ashton Station' or 'Station Associated'.")

    # --- SUGGESTION 3: ZERO REFINEMENT (DECIMAL HYPOTHESIS) ---
    print("\n--- Suggestion 3: Zero Refinement (Coordinate Extraction) ---")
    print("Testing if removed 0s were decimal separators or coordinate markers:")
    markers_with_zero = [n for n in raw_nums if n > 1320 and '0' in str(n)]
    for m in markers_with_zero:
        s = str(m)
        dec_form = s.replace('0', '.')
        print(f" Marker {m} -> Coordinate Potential: {dec_form}")
    
    # Check if these coordinates fall in Bedford (Latitude ~37, Longitude ~79)
    # 2018 -> 2.18? 2160 -> 216? 1701 -> 17.1?
    print("\nInterpretation: Markers like 1701 (17.1) and 1706 (17.6) could be distance multipliers.")

if __name__ == "__main__":
    main()
