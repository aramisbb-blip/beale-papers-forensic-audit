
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
    
    # Fully rehydrate with the 0-removal rule
    full_rehydrated = []
    for n in nums:
        if n > 1320:
            s_n = str(n)
            if '0' in s_n:
                idx = int(s_n.replace('0', ''))
                decimal = s_n.replace('0', '.') # Keep as string for display
                word = doi[idx-1] if 1 <= idx <= len(doi) else f"[{idx}]"
                full_rehydrated.append({"word": word, "val": decimal, "type": "DECIMAL"})
            else:
                # Explosion D1
                idx1 = int(s_n[0:2])
                idx2 = int(s_n[2:4])
                w1 = doi[idx1-1] if 1 <= idx1 <= len(doi) else f"[{idx1}]"
                w2 = doi[idx2-1] if 1 <= idx2 <= len(doi) else f"[{idx2}]"
                full_rehydrated.append({"word": w1, "val": idx1, "type": "NORMAL"})
                full_rehydrated.append({"word": w2, "val": idx2, "type": "NORMAL"})
        else:
            word = doi[n-1] if 1 <= n <= len(doi) else f"[{n}]"
            full_rehydrated.append({"word": word, "val": n, "type": "NORMAL"})

    # Extract the "Surveyor's Thread"
    print("--- C1 SURVEYOR'S THREAD (Topographic Extraction) ---")
    for i in range(len(full_rehydrated)):
        item = full_rehydrated[i]
        
        # Look for keywords or decimals
        if item['type'] == "DECIMAL" or item['word'] in ["station", "right", "earth", "world", "frontiers"]:
            # Context: 2 words before, 2 after
            context_before = " ".join([f"{full_rehydrated[j]['word']}" for j in range(max(0, i-3), i)])
            context_after = " ".join([f"{full_rehydrated[j]['word']}" for j in range(i+1, min(len(full_rehydrated), i+4))])
            
            val_str = f"[{item['val']}]" if item['type'] == "DECIMAL" else ""
            print(f"{context_before:^30} >> {item['word'].upper()}{val_str} << {context_after:^30}")

if __name__ == "__main__":
    main()
