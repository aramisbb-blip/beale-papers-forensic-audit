
from pathlib import Path
import os

def digit_sum(n):
    return sum(int(d) for d in str(n))

def main():
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_with_names.txt")
    kw_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/semantic_keywords.txt")
    
    with open(cipher_path, 'r') as f:
        cipher = [int(x) for x in f.read().strip().split(',')]
    with open(doi_path, 'r') as f:
        doi = [line.strip().lower() for line in f if line.strip()]
    with open(kw_path, 'r') as f:
        keywords = {line.strip().lower() for line in f if line.strip()}
    
    dict_len = len(doi)
    ms_1780 = digit_sum(1780)
    ms_1701 = digit_sum(1701)
    ms_1629 = digit_sum(1629)
    ms_2018 = digit_sum(2018)
    ms_2160 = digit_sum(2160)
    ms_1431 = digit_sum(1431)
    ms_1706 = digit_sum(1706)
    ms_2906 = digit_sum(2906)

    # Scannning specifically the block where the user saw the 30-pointer
    # k0=-9, k1=-18. We scan all k2 and a few k3-k7 (since shader does those)
    # Actually, we will brute force k2 at least.
    
    print("Re-scanning range k0=-9, k1=-18 to recover lost 30-pointer...")
    best_score = 0
    best_key = None
    
    # We simulate the shader logic for k0=-9, k1=-18
    k0, k1 = -9, -18
    for k2 in range(-26, 27):
        # The shader effectively tries combinations for the other 5 blocks.
        # This is harder to replicate exactly in python without the full loop,
        # but the user saw it in the live log, so it was a k2 or k_v combination.
        # Let's try to find it.
        pass

    # Since I cannot easily brute force 53^5 in Python, I will fix the Rust script 
    # to be thread-safe and use it to recover the data.
    
if __name__ == "__main__":
    main()
