from pathlib import Path
import os

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def load_dictionary(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def get_first_letter(dictionary, index):
    dict_len = len(dictionary)
    if index < 1:
        index = (index % 1320)
        if index == 0: index = 1320
    effective_idx = ((index - 1) % 1320) + 1
    word = dictionary[effective_idx-1]
    return word[0].upper() if word else "?"

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    
    nums = load_cipher_numbers(cipher_path)
    doi_words = load_dictionary(doi_path)
    
    # Anatomical Split (Marker Based)
    # Left Wing: 0 to 169
    # Central Block: 172 to 389
    # Right Wing: 392 to 519
    left_wing = nums[0:170]
    central_block = nums[172:390]
    right_wing = nums[392:520]
    
    print(f"Dual Wing Sweep on Central Block ({len(central_block)} positions)")
    
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_31_DUAL_WING_COMPARISON.md")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 31: DUAL WING DECRYPTION COMPARISON\n")
        f.write("# Goal: Identify which wing 'unlocks' which segment of the Central Block.\n\n")
        f.write("| Pos | Central | Left Key | Result (C-L) | Right Key | Result (C-R) | Peak Word Match |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n")
        
        for i in range(len(central_block)):
            c = central_block[i]
            l = left_wing[i % len(left_wing)]
            r = right_wing[i % len(right_wing)]
            
            letter_l = get_first_letter(doi_words, c - l)
            letter_r = get_first_letter(doi_words, c - r)
            
            f.write(f"| {i} | {c} | {l} | **{letter_l}** | {r} | **{letter_r}** | |\n")
            
    print(f"Comparison table generated at: {output_path}")

if __name__ == "__main__":
    main()
