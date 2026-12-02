
from pathlib import Path
import os

def main():
    # 1. Load DOI including capitals (original text)
    doi_raw_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt")
    # We'll use a version that preserves case if possible, or simulate it.
    # The standard 'without_names' we have might be clean. Let's check for capitals.
    with open(doi_raw_path, 'r') as f:
        doi_words = [w.strip() for w in f.readlines() if w.strip()]

    # 2. Load Cipher 3
    c3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    with open(c3_path, 'r') as f:
        c3_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    print("--- Phase 15-Sweep-C3: Proper Name & Capital Mapping ---")
    
    # HYPOTHESIS 1: PROPER NAME LOOKUP (C-H)
    # Testing if numbers point to actual names in a version of DOI that HAS names
    doi_with_names_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_with_names.txt")
    with open(doi_with_names_path, 'r') as f:
        doi_named = [w.strip() for w in f.readlines() if w.strip()]
    
    print(f"\n[Hypothesis 1: Proper Name Redirection]")
    h1_results = []
    for n in c3_nums:
        if 1 <= n <= len(doi_named):
            word = doi_named[n-1]
            # If word is capitalized, it might be a name Beale is using
            if word[0].isupper():
                h1_results.append(word.upper())
            else:
                # Compression for non-names
                h1_results.append(word[:2].lower())
        else:
            h1_results.append("??")
            
    print("Stream snippet:")
    print(" ".join(h1_results[:60]))

    # HYPOTHESIS 2: CAPITALIZED WORDS AS MARKERS
    # Extract only the words that are capitalized in the DOI map
    print(f"\n[Hypothesis 2: Capitalized Pointers Only]")
    capital_indices = []
    for i, n in enumerate(c3_nums):
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            if any(c.isupper() for c in word):
                capital_indices.append((i, word))
    
    if capital_indices:
        print(f"Found {len(capital_indices)} capitalized words in the stream.")
        for idx, word in capital_indices[:20]:
            print(f" - Pos {idx:03}: {word}")
    else:
        print("No capitalized words found in the mapping using current DOI file (may be lowercase only).")

    # HYPOTHESIS 3: NAME ROOT FREQUENCY
    print(f"\n[Hypothesis 3: Name Root Reconstruction]")
    # Take the Variant E stream (3-char) and search for name patterns
    h3_stream = []
    for n in c3_nums:
        if 1 <= n <= len(doi_named):
            h3_stream.append(doi_named[n-1][:3].lower())
    
    full_h3 = "".join(h3_stream)
    names_to_check = ["tho", "jam", "wil", "rob", "cha", "hen", "ric", "geo", "dav", "sam"]
    for name in names_to_check:
        count = full_h3.count(name)
        if count > 2:
            print(f" - Root '{name.upper()}' appears {count} times.")

if __name__ == "__main__":
    main()
