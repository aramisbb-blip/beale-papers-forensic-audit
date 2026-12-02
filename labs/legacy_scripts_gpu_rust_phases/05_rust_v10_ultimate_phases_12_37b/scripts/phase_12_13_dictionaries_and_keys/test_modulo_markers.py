import os
from pathlib import Path

def load_file_lines(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def get_word(dictionary, index):
    if 1 <= index <= len(dictionary):
        return dictionary[index-1]
    return "[NULL]"

def test_modulo_hypothesis():
    base_dir = str(Path(__file__).resolve().parents[2])
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    doi_words = load_file_lines(doi_path)
    
    # Non-zero markers
    markers_no_zero = [1629, 1496, 1817, 1431, 2906]
    
    print("--- TESTING MODULO 1320 HYPOTHESIS ON NON-ZERO MARKERS ---\n")
    print(f"Dictionary Size: {len(doi_words)} words\n")
    
    print("| Marker | Modulo 1320 | Result Word | Context Prediction |")
    print("| :--- | :--- | :--- | :--- |")
    
    for m in markers_no_zero:
        mod_val = m % 1320
        # If modulo is 0, it corresponds to index 1320 (or handle as 1320)
        if mod_val == 0:
            mod_val = 1320
            
        word = get_word(doi_words, mod_val)
        print(f"| {m} | {mod_val} | **{word.upper()}** | ? |")

if __name__ == "__main__":
    test_modulo_hypothesis()
