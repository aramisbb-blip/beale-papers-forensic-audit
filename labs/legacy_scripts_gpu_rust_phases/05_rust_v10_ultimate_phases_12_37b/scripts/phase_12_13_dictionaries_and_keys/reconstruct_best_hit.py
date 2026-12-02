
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
    
    # Key from high_score_global.txt: [14,-5,-13,-26,13,26,-26,-26]
    # k0..k7
    k = [14, -5, -13, -26, 13, 26, -26, -26]
    
    ms_1780 = digit_sum(1780)
    ms_1701 = digit_sum(1701)
    ms_1629 = digit_sum(1629)
    ms_2018 = digit_sum(2018)
    ms_2160 = digit_sum(2160)
    ms_1431 = digit_sum(1431)
    ms_1706 = digit_sum(1706)
    ms_2906 = digit_sum(2906)
    
    print(f"Reconstructing text for key: {k}")
    print("-" * 50)
    
    found_keywords = []
    full_text = []
    
    for i in range(218):
        ci = 172 + i
        li = i % 170
        ri = 392 + (i % 128)
        
        # Determine block IDs
        l_bid = 0
        if li <= 2: l_bid = 0
        elif li <= 7: l_bid = 1
        elif li <= 32: l_bid = 2
        else: l_bid = 3
        
        r_bid = 4
        if ri <= 441: r_bid = 4
        elif ri <= 453: r_bid = 5
        elif ri <= 494: r_bid = 6
        else: r_bid = 7
        
        l_ms = [ms_1701, ms_1629, ms_2018, ms_2160][l_bid]
        r_ms = [ms_1431, ms_1706, ms_2906, 0][r_bid - 4]
        
        base = (cipher[ci] - ms_1780) - (cipher[ri] - r_ms) + (cipher[li] - l_ms)
        res = base + k[l_bid] - k[r_bid]
        
        word_id = (res - 1) % dict_len
        word = doi[word_id]
        
        full_text.append(word)
        if word in keywords:
            found_keywords.append(word)
            
    print("Full Text Fragment:")
    print(" ".join(full_text[:50])) # Show first 50 words
    print("-" * 50)
    print(f"Keywords Found ({len(found_keywords)}):")
    print(", ".join(found_keywords))

if __name__ == "__main__":
    main()
