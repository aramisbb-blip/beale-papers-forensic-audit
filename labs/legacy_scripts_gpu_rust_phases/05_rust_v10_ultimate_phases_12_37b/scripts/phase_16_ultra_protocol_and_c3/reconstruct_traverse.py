
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def main():
    doi = load_dict(str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt"))
    nums = load_cipher(str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt"))
    
    # Key Mapping System (The "Compass Index")
    # First letter of word = Command
    
    traverse = []
    
    for n in nums:
        if n > 1320:
            s_n = str(n)
            if '0' in s_n:
                idx = int(s_n.replace('0', ''))
                dec = float(s_n.replace('0', '.'))
                if 1 <= idx <= len(doi):
                    word = doi[idx-1]
                    initial = word[0].upper()
                    traverse.append({
                        "type": "MOVE",
                        "dist": dec,
                        "cmd": initial,
                        "word": word
                    })
        elif n in [38, 44, 126, 219, 33]: # Station, Nature, Which, Right, Earth
            word = doi[n-1]
            traverse.append({
                "type": "ANCHOR",
                "cmd": word[0].upper(),
                "word": word
            })

    print("--- C1 FINAL RECONSTRUCTED TRAVERSE ---")
    print(f"{'Step':<5} | {'Command':<8} | {'Value':<10} | {'Word Ref'}")
    print("-" * 50)
    for i, t in enumerate(traverse):
        if t['type'] == "MOVE":
            print(f"{i+1:<5} | {t['cmd']:<8} | {t['dist']:<10} | {t['word']}")
        else:
            print(f"{i+1:<5} | {t['cmd']:<8} | {'ANCHOR':<10} | {t['word']} (!)")

if __name__ == "__main__":
    main()
