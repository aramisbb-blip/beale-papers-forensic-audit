
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip().lower() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def process_c1_topographic(nums, doi_words):
    results = []
    
    for n in nums:
        decimal = 0.0
        if n > 1320:
            s_n = str(n)
            if '0' in s_n:
                # Rule F: Remove 0 and extract decimal
                new_n_str = s_n.replace('0', '')
                idx = int(new_n_str)
                parts = s_n.split('0')
                decimal = float(parts[0] + "." + parts[1]) if len(parts) > 1 and parts[1] else float(parts[0])
                
                word = doi_words[idx-1] if 1 <= idx <= len(doi_words) else f"[{idx}]"
                results.append({
                    "orig": n,
                    "target_idx": idx,
                    "word": word,
                    "decimal": decimal,
                    "type": "MARKER_0"
                })
            else:
                # Explosion D1
                idx1 = int(s_n[0:2])
                idx2 = int(s_n[2:4])
                word1 = doi_words[idx1-1] if 1 <= idx1 <= len(doi_words) else f"[{idx1}]"
                word2 = doi_words[idx2-1] if 1 <= idx2 <= len(doi_words) else f"[{idx2}]"
                results.append({
                    "orig": n,
                    "target_idx": idx1,
                    "word": word1,
                    "decimal": 0.0,
                    "type": "MARKER_EXP_1"
                })
                results.append({
                    "orig": n,
                    "target_idx": idx2,
                    "word": word2,
                    "decimal": 0.0,
                    "type": "MARKER_EXP_2"
                })
        else:
            word = doi_words[n-1] if 1 <= n <= len(doi_words) else f"[{n}]"
            results.append({
                "orig": n,
                "target_idx": n,
                "word": word,
                "decimal": 0.0,
                "type": "NORMAL"
            })
            
    return results

def main():
    cipher1_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_without_names.txt")
    
    doi_words = load_dict(doi_path)
    nums = load_cipher(cipher1_path)
    
    processed = process_c1_topographic(nums, doi_words)
    
    # Analysis: Search for Action/Direction words combined with Decimals
    print(f"{'Orig':<6} | {'Word':<15} | {'Decimal':<8} | {'Type'}")
    print("-" * 50)
    
    # Common topographic keywords
    keywords = ["station", "right", "earth", "world", "frontiers", "nature", "ground", "south", "iron", "pot", "feet"]
    
    for item in processed:
        # Highlight if it's a keyword or has a decimal
        is_keyword = item['word'] in keywords
        has_decimal = item['decimal'] > 0
        
        if is_keyword or has_decimal:
            mark = "(!)" if is_keyword and has_decimal else " * " if is_keyword else " # "
            print(f"{item['orig']:<6} | {item['word']:<15} | {item['decimal']:<8} | {item['type']} {mark}")

    # Specific search for "Instructions" - Word + Near Decimal
    print("\n--- Potential Instruction Blocks (Word + Adjacent Decimal) ---")
    for i in range(len(processed)):
        if processed[i]['word'] in keywords:
            # Check range around it for decimals
            context = processed[max(0, i-3):min(len(processed), i+4)]
            has_near_decimal = any(c['decimal'] > 0 for c in context)
            if has_near_decimal:
                context_str = " ".join([f"{c['word']}({c['decimal'] if c['decimal']>0 else ''})" for c in context])
                print(f"Keyword '{processed[i]['word']}' with context: {context_str}")

if __name__ == "__main__":
    main()
