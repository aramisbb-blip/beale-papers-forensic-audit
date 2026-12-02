
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def variant_f_rehydrate(nums, doi_words):
    processed_seq = []
    decimals = []
    for n in nums:
        if n > 1320:
            s_n = str(n)
            if '0' in s_n:
                new_n_str = s_n.replace('0', '')
                new_n = int(new_n_str)
                processed_seq.append(new_n)
                parts = s_n.split('0')
                decimal_val = float(parts[0] + "." + parts[1]) if len(parts) > 1 and parts[1] else float(parts[0])
                decimals.append(decimal_val)
            else:
                processed_seq.append(int(s_n[0:2]))
                processed_seq.append(int(s_n[2:4]))
        else:
            processed_seq.append(n)
    
    words = []
    for i, n in enumerate(processed_seq):
        if 1 <= n <= len(doi_words):
            words.append(doi_words[n-1])
        else:
            words.append(f"[{n}]")
    return words, decimals

def main():
    # C1 Analysis
    c1_nums = load_cipher(str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt"))
    doi_no = load_dict(str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt"))
    
    c1_words, c1_decimals = variant_f_rehydrate(c1_nums, doi_no)
    
    with open(str(Path(__file__).resolve().parents[2] / "docs/phases_13_16_ultra_and_c3_manifest/C1_REBASELINE_NO_APOS.txt"), 'w') as f:
        f.write("--- C1 Rehydration (No Apostrophe DOI) ---\n")
        f.write(" ".join(c1_words))
        f.write("\n\nDecimals:\n")
        f.write(", ".join(map(str, c1_decimals)))

    # C3 Analysis (Variant H)
    c3_nums = load_cipher(str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt"))
    doi_with = load_dict(str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_with_names.txt"))
    
    c3_processed = []
    for n in c3_nums:
        if n > 800:
            s_n = str(n)
            c3_processed.append(int(s_n[0]))
            c3_processed.append(int(s_n[1:]))
        else:
            c3_processed.append(n)
    
    c3_words = []
    for n in c3_processed:
        if 1 <= n <= len(doi_with):
            c3_words.append(doi_with[n-1])
        else:
            c3_words.append(f"[{n}]")
            
    with open(str(Path(__file__).resolve().parents[2] / "docs/phases_13_16_ultra_and_c3_manifest/C3_REBASELINE_NO_APOS.txt"), 'w') as f:
        f.write("--- C3 Rehydration (No Apostrophe DOI With Names) ---\n")
        f.write(" ".join(c3_words))

    print("Rebaseline complete. Files created in docs/")

if __name__ == "__main__":
    main()
