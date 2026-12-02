
from pathlib import Path
def digit_sum(n):
    return sum(int(d) for d in str(n))

def main():
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_with_names.txt")
    
    with open(cipher_path, 'r') as f:
        cipher = [int(x) for x in f.read().strip().split(',')]
    with open(doi_path, 'r') as f:
        doi = [line.strip().lower() for line in f if line.strip()]
    
    dict_len = len(doi)
    ms_1780 = digit_sum(1780)
    ms_1701 = digit_sum(1701)
    ms_1629 = digit_sum(1629)
    ms_2018 = digit_sum(2018)
    ms_2160 = digit_sum(2160)
    ms_1431 = digit_sum(1431)
    ms_1706 = digit_sum(1706)
    ms_2906 = digit_sum(2906)

    # Key from high_score_phase36.txt: [0,-23,-19,-13,-8,-25,-26,-26]
    k = [0, -23, -19, -13, -8, -25, -26, -26]
    
    print(f"Reconstructing Acrostic for key: {k}")
    print("-" * 50)
    
    acrostic = []
    full_words = []
    
    for i in range(218):
        ci = 172 + i
        li = i % 170
        ri = 392 + (i % 128)
        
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
        
        k_l = k[l_bid]
        k_r = k[r_bid]
        
        base = (cipher[ci] - ms_1780) - (cipher[ri] - r_ms) + (cipher[li] - l_ms)
        res = base + k_l - k_r
        
        word_id = (res - 1) % dict_len
        word = doi[word_id]
        
        acrostic.append(word[0])
        full_words.append(word)
            
    print("Acrostic (First 50 chars):")
    print("".join(acrostic[:50]))
    print("-" * 50)
    print("Full words (First 10):")
    print(", ".join(full_words[:10]))

if __name__ == "__main__":
    main()
