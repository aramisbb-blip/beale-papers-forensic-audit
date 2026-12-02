
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip().lower() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def main():
    doi = load_dict(str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt"))
    nums = load_cipher(str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt"))
    
    # We need to process the sequence to keep track of what follows a marker
    processed = []
    for i, n in enumerate(nums):
        if n > 1320:
            s_n = str(n)
            if '0' in s_n:
                # Marker with decimal
                parts = s_n.split('0')
                decimal = float(parts[0] + "." + parts[1]) if len(parts) > 1 and parts[1] else float(parts[0])
                idx = int(s_n.replace('0', ''))
                word = doi[idx-1] if 1 <= idx <= len(doi) else f"[{idx}]"
                
                # Peek next word
                next_word = ""
                if i + 1 < len(nums):
                    next_n = nums[i+1]
                    if next_n <= 1320:
                        next_word = doi[next_n-1]
                    else:
                        next_word = f"[MARKER_{next_n}]"
                
                processed.append({
                    "marker": n,
                    "decimal": decimal,
                    "word": word,
                    "next": next_word
                })
                
    print(f"{'Marker':<8} | {'Decimal':<10} | {'Word':<15} | {'Next Word'}")
    print("-" * 60)
    for p in processed:
        next_char = p['next'][0].upper() if p['next'] else "?"
        print(f"{p['marker']:<8} | {p['decimal']:<10} | {p['word']:<15} | {p['next']} (-> {next_char})")

if __name__ == "__main__":
    main()
