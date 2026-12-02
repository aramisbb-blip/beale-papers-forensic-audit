
from pathlib import Path
import os

def main():
    # 1. Load DOI
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    # 2. Load Cipher 1
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]
    
    # 3. Process with dual-char hypothesis and keep tracking of numbers
    valid_data = []
    for n in raw_nums:
        if n <= 1320:
            word = doi_words[n-1]
            chars = word[:2]
            if len(chars) < 2: chars += "?"
            valid_data.append({'n': n, 'word': word, 'chars': chars})

    # Full stream for searching
    full_text = "".join([d['chars'] for d in valid_data])
    
    # Find 'pot' (case insensitive)
    search_term = "pot"
    idx = full_text.lower().find(search_term)
    
    if idx != -1:
        print(f"--- Analytical Reconstruction around '{search_term.upper()}' ---")
        # Find which number index corresponds to the char index
        current_char_idx = 0
        target_num_idx = -1
        for i, d in enumerate(valid_data):
            if current_char_idx <= idx < current_char_idx + len(d['chars']):
                target_num_idx = i
                break
            current_char_idx += len(d['chars'])
            
        # Show window of numbers and words
        start_win = max(0, target_num_idx - 15)
        end_win = min(len(valid_data), target_num_idx + 15)
        
        print(f"Segment indices: {start_win} to {end_win}\n")
        print(f"{'Index':<6} | {'Num':<6} | {'Chars':<6} | {'DOI Word'}")
        print("-" * 40)
        
        for i in range(start_win, end_win):
            d = valid_data[i]
            prefix = ">>>" if i == target_num_idx else "   "
            print(f"{prefix} {i:03} | {d['n']:<6} | {d['chars']:<6} | {d['word']}")

        # Attempt to synthesize a sentence
        # Hyp: 'th' 'ac' 'le' 'po' 'to' ... -> 'the ... pot ...'
        print("\nReconstructed Sentence Fragment:")
        fragment = "".join([d['chars'] for d in valid_data[start_win:end_win]])
        print(fragment)
        
        # Human-like interpretation (Guessing full words from 2-char prefixes)
        print("\nInterpretive Reconstruction (Guess):")
        # th e ac ... le ... po t o ...
        # Let's see words: th(the) ac(account) le(legal?) po(pot) to(to)
        # Looking at indices:
        # 36: th (the)
        # 37: ac (accustomed)
        # 38: le (let)
        # 39: po (political) -> wait, maybe 'po' is part of a word?
        # 40: to (to)
    else:
        print(f"Search term '{search_term}' not found in the stream.")

if __name__ == "__main__":
    main()
