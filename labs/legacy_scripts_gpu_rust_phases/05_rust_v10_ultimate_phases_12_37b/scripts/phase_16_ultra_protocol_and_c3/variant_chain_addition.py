from pathlib import Path
import os
import string

def load_file_lines(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def get_letter_val(char):
    if char.lower() in string.ascii_lowercase:
        return ord(char.lower()) - ord('a') + 1
    return 0

def get_first_letter(dictionary, index):
    dict_len = len(dictionary)
    
    # Wrap index using standard modulo rule (1320 baseline)
    effective_idx = index
    if effective_idx > dict_len or effective_idx < 1:
        effective_idx = ((effective_idx - 1) % 1320) + 1
        
    word = dictionary[effective_idx-1]
    return word[0].upper() if word else "?"

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    output_path = os.path.join(base_dir, "docs/phases_13_16_ultra_and_c3_manifest/VARIANT_CHAIN_ADDITION_NO_MARKERS_RESULT.txt")
    
    raw_nums = load_cipher_numbers(cipher_path)
    doi_words = load_file_lines(doi_path)
    
    # Pre-process: Eliminate markers (>1320)
    filtered_nums = [n for n in raw_nums if n <= 1320]
    
    result_letters = []
    current_val_to_add = 0
    
    print(f"Executing Chain Addition without markers on {len(filtered_nums)} numbers (removed {len(raw_nums) - len(filtered_nums)} markers)...")
    
    for i, n in enumerate(filtered_nums):
        # Logic: Current Target = Number + AlphaValue of Previous Letter
        target_idx = n + current_val_to_add
        
        # Get letter
        letter = get_first_letter(doi_words, target_idx)
        result_letters.append(letter)
        
        # Update addition value for next iteration (Alpha position of current letter)
        current_val_to_add = get_letter_val(letter)

    final_text = "".join(result_letters)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 25: CHAIN ADDITION (MARKERS REMOVED)\n")
        f.write("# Logic: N[i] = Cipher[i] + AlphaPos(Letter[i-1]). No markers included.\n\n")
        f.write(final_text)
        
    print(f"\n--- RESULT PREVIEW ---\n")
    print(final_text[:200] + "...")
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
