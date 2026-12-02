
from pathlib import Path
import os

def main():
    # 1. Configuration
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    output_path = str(Path(__file__).resolve().parents[2] / "docs/phases_13_16_ultra_and_c3_manifest/C1_FULL_WORD_LIST_D1.txt")

    # 2. Load DOI
    with open(doi_path, 'r') as f:
        doi_words = [w.strip() for w in f.readlines() if w.strip()]

    # 3. Load Cipher 1
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    # 4. Process Sequence (Dual-Digit Explosion - D1)
    expanded_seq = []
    for n in raw_nums:
        if n > 1320:
            s_n = str(n)
            # Ensure we treat markers as 4-digit strings for pair explosion
            if len(s_n) == 4:
                expanded_seq.append(int(s_n[0:2]))
                expanded_seq.append(int(s_n[2:4]))
            else:
                # Fallback if marker is not 4 digits (though they usually are)
                expanded_seq.append(n % 100)
        else:
            expanded_seq.append(n)

    # 5. Map to Full DOI Words
    word_list = []
    for n in expanded_seq:
        if 1 <= n <= len(doi_words):
            word_list.append(doi_words[n-1])
        elif n == 0:
            word_list.append("[ZERO]")
        else:
            word_list.append(f"[OUT_OF_RANGE_{n}]")

    # 6. Write Output
    with open(output_path, 'w') as f:
        for word in word_list:
            f.write(word + "\n")

    print(f"--- Document 1: Full Word Expansion (D1) ---")
    print(f"Original items: {len(raw_nums)}")
    print(f"Expanded items (D1): {len(expanded_seq)}")
    print(f"Results written to: {output_path}")
    
    # Preview top 20
    print("\nPreview (First 20 words):")
    for w in word_list[:20]:
        print(f" - {word}")

if __name__ == "__main__":
    main()
