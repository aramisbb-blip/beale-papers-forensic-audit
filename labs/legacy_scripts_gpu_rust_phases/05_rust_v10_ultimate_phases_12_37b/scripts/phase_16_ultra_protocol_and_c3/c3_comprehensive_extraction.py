
from pathlib import Path
import os

def main():
    # 1. Load DOI
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_with_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip() for w in f.readlines() if w.strip()]

    # 2. Load Cipher 3
    c3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    with open(c3_path, 'r') as f:
        c3_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    print("--- Comprehensive Cipher 3 Message Extraction ---")

    # ANALYSIS A: FIRST LETTER SEQUENCE (ACROSTIC)
    # The most common way to hide a list of names is the first letter of each book-cipher word.
    acrostic_full = "".join([doi_words[n-1][0].upper() for n in c3_nums if 1 <= n <= len(doi_words)])
    print("\n[Analysis A: First Letter Acrostic]")
    print(f"Stream: {acrostic_full[:200]}...")
    
    # Search for names within the acrostic (Sliding Window)
    names_to_find = ["ANDREW", "THOMAS", "ROBERT", "WILLIAM", "JAMES", "CHARLES", "HENRY", "DAVID"]
    for name in names_to_find:
        if name in acrostic_full:
            print(f" [+] FOUND NAME IN ACROSTIC: {name} at index {acrostic_full.find(name)}")

    # ANALYSIS B: WORD LENGTH A1Z26
    # (Length modulo 26) -> Character
    a1z26_stream = []
    for n in c3_nums:
        if 1 <= n <= len(doi_words):
            length = len(doi_words[n-1])
            char = chr(((length - 1) % 26) + ord('A'))
            a1z26_stream.append(char)
    print("\n[Analysis B: Word Length A1Z26 Mapping]")
    print("".join(a1z26_stream[:200]) + "...")

    # ANALYSIS C: 13-COLUMN GRID VISUALIZATION
    # Beale used a 13-column grid for C1. Let's see if names align in C3.
    print("\n[Analysis C: 13-Column Acrostic Grid]")
    for i in range(0, min(len(acrostic_full), 260), 13):
        row = acrostic_full[i:i+13]
        print(f"Row {i//13:02}: {row}")

    # ANALYSIS D: FREQUENCY OF DOI WORDS
    print("\n[Analysis D: High-Frequency DOI Words in C3]")
    word_freq = {}
    for n in c3_nums:
        if 1 <= n <= len(doi_words):
            w = doi_words[n-1].lower()
            word_freq[w] = word_freq.get(w, 0) + 1
    
    sorted_freq = sorted(word_freq.items(), key=lambda item: item[1], reverse=True)
    print("Top 10 words: " + ", ".join([f"{w}({c})" for w, c in sorted_freq[:10]]))

    # ANALYSIS E: MARKER ASYMMETRY REDIRECT (VARIANT H)
    # Testing the 1-2 split for the whole document, not just > 800
    print("\n[Analysis E: Full Document Split 1-2 Rehydration]")
    split_h_chars = []
    for n in c3_nums:
        s_n = str(n)
        if len(s_n) >= 2:
            idx1 = int(s_n[0])
            idx2 = int(s_n[1:])
            if idx1 <= len(doi_words) and idx2 <= len(doi_words):
                split_h_chars.append(doi_words[idx1-1][0].upper() + doi_words[idx2-1][0].lower())
    
    print("".join(split_h_chars[:100]) + "...")

if __name__ == "__main__":
    main()
