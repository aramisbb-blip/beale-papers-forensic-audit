
from pathlib import Path
import os

def load_dict(path):
    if not os.path.exists(path): return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def process_markers_low_threshold(n):
    # Threshold for C3 markers is hypothesized at 800
    if n <= 800:
        return [n]
    
    s_n = str(n)
    if '0' in s_n:
        # Rule F: remove zeros
        new_n = s_n.replace('0', '')
        return [int(new_n)] if new_n else [1]
    else:
        # Rule D1: explode in pairs
        # 975 -> 09, 75 (assuming leading zero for 3-digit pairs or just split)
        if len(s_n) == 3:
             # split as 1 and 2 digits: 975 -> 9, 75
             return [int(s_n[0]), int(s_n[1:])]
        else:
             return [n]

def main():
    # 1. Load DOI
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_with_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]

    # 2. Load Cipher 3
    c3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    with open(c3_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    print("--- Phase 15-Z3: Low-Threshold Marker Analysis (C3) ---")
    print(f"Hypothesis: Numbers > 800 are functional markers. Total items: {len(raw_nums)}")

    # 3. Apply Threshold Processing
    expanded_seq = []
    marker_map = {}
    for n in raw_nums:
        res = process_markers_low_threshold(n)
        if len(res) > 1 or (n > 800 and res[0] != n):
            marker_map[n] = res
        expanded_seq.extend(res)

    print(f"Detected {len(marker_map)} markers > 800. Expanded sequence to {len(expanded_seq)} items.\n")

    # 4. Decipher using Variant E (3-Char Prefix)
    fragments = []
    for n in expanded_seq:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            frag = word[:3].lower()
            fragments.append(frag)
        else:
            fragments.append("???")

    # 5. Output Reconstruction
    print("=== THE RECH-BEALE NAMES LOG (THRESHOLD > 800) ===")
    words_wrap = 10
    for i in range(0, len(fragments), words_wrap):
        chunk = fragments[i:i+words_wrap]
        # Highlight markers in the output if we can
        line = " ".join(chunk)
        print(line)

    # 6. Name and Surname Search
    print("\n--- Analytical Scan for Full Identities ---")
    found_names = ["wil", "tho", "and", "nat", "rob", "jam", "hen", "ric", "cha", "dav", "sam"]
    for i in range(len(fragments) - 1):
        if fragments[i] in found_names:
            context = " ".join(fragments[max(0, i):i+3])
            print(f" [+] Name Pivot at {i:03}: {context}...")

if __name__ == "__main__":
    main()
