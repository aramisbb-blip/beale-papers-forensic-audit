
from pathlib import Path
import os

def main():
    # Block 4
    block4_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1_block_4.txt")
    with open(block4_path, 'r') as f:
        all_nums = [int(n.strip()) for n in f.read().split(",") if n.strip()][2:]
        
    sums = [sum(int(d) for d in str(n)) for n in all_nums]
    
    with open(str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt"), 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    print("--- Block 4: Digit Sum -> DOI Word Mapping ---")
    result_words = []
    for s in sums:
        if 1 <= s <= len(words):
            result_words.append(words[s-1])
        else:
            result_words.append(f"[{s}]")
            
    print("Full Words (First 50):")
    print(" ".join(result_words[:50]))
    
    print("\nSearch for surveyor-like clusters in word list:")
    # Look for 'feet', 'iron', 'oak', etc.
    targets = ["feet", "iron", "pot", "gold", "silver", "north", "south", "marked"]
    for i, w in enumerate(result_words):
        if w.lower() in targets:
            context = " ".join(result_words[max(0, i-5):i+5])
            print(f" - Found '{w}' at pos {i}: ... {context} ...")

if __name__ == "__main__":
    main()
