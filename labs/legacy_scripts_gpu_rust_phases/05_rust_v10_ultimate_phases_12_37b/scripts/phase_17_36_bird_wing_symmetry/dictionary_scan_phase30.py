from pathlib import Path
import os

def load_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        return "".join([l.strip() for l in lines if not l.startswith("#")])

def load_english_words(path):
    with open(path, 'r', encoding='utf-8') as f:
        words = set()
        for line in f:
            w = line.strip().upper()
            if len(w) >= 3:
                words.add(w)
        return sorted(list(words), key=len, reverse=True)

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    input_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_30_INVERTED_WING_FORMULA.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    
    text = load_text(input_path)
    eng_words = load_english_words(doi_path)
    
    found = []
    for word in eng_words:
        if word in text:
            idx = text.find(word)
            while idx != -1:
                found.append({"word": word, "index": idx})
                idx = text.find(word, idx + 1)
    
    found.sort(key=lambda x: (x['index'], -len(x['word'])))
    
    unique_found = []
    if found:
        unique_found.append(found[0])
        for i in range(1, len(found)):
            curr = found[i]
            prev = unique_found[-1]
            if curr['index'] == prev['index'] and len(curr['word']) <= len(prev['word']):
                continue
            unique_found.append(curr)

    print(f"\n--- 📖 DICTIONARY SCAN: PHASE 30 STRING (C - R + I) ---")
    print(f"Items found: {len(unique_found)}\n")
    print(f"{'INDEX':<7} | {'WORD':<12} | {'CONTEXT'}")
    print("-" * 50)
    for item in unique_found:
        start = max(0, item['index'] - 5)
        end = min(len(text), item['index'] + len(item['word']) + 5)
        print(f"{item['index']:<7} | {item['word']:<12} | ...{text[start:end]}...")

if __name__ == "__main__":
    main()
