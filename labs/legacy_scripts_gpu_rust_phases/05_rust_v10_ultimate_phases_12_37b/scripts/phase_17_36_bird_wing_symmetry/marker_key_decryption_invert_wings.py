from pathlib import Path
import os

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def load_dictionary(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def split_marker(val):
    s = str(val)
    if len(s) == 4:
        return [int(s[0:2]), int(s[2:4])]
    elif len(s) == 3:
        return [int(s[0:1]), int(s[1:3])]
    else:
        return [int(s)]

def get_first_letter(dictionary, index):
    dict_len = len(dictionary)
    if index < 1 or index > dict_len:
        index = ((index - 1) % 1320) + 1
    word = dictionary[index-1]
    return word[0].upper() if word else "?"

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    
    nums = load_cipher_numbers(cipher_path)
    doi_words = load_dictionary(doi_path)
    
    # Pre-process using Phase 29 Marker-Key Subtraction logic
    # This step produces the same "transformed_nums" as Phase 29
    transformed_nums = []
    current_key = []
    i = 0
    while i < len(nums):
        val = nums[i]
        if val > 1320:
            if i + 1 < len(nums) and nums[i+1] > 1320:
                key1 = split_marker(nums[i])
                key2 = split_marker(nums[i+1])
                current_key = key1 + key2
                i += 2
            else:
                current_key = split_marker(val)
                i += 1
            block = []
            while i < len(nums) and nums[i] <= 1320:
                if current_key:
                    k_val = current_key[len(block) % len(current_key)]
                    block.append(nums[i] - k_val)
                else:
                    block.append(nums[i])
                i += 1
            transformed_nums.extend(block)
        else:
            transformed_nums.append(val)
            i += 1
            
    # Resegment into I (Left), C (Central), R (Right)
    # Left Wing numbers: 167
    # Central Block numbers: 218
    # Right Wing numbers: 125
    left = transformed_nums[0:167]
    central = transformed_nums[167:167+218]
    right = transformed_nums[167+218:]
    
    print(f"Applying Inverted Formula: (Central - Right) + Left")
    print(f"Segments: Left={len(left)}, Central={len(central)}, Right={len(right)}")
    
    final_letters = []
    for j in range(len(central)):
        c = central[j]
        l = left[j % len(left)] if left else 0
        r = right[j % len(right)] if right else 0
        
        # New Formula: (C - R) + I
        formula_val = (c - r) + l
        final_letters.append(get_first_letter(doi_words, formula_val))
    
    final_text = "".join(final_letters)
    
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_30_INVERTED_WING_FORMULA.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 30: INVERTED WING FORMULA (C1)\n")
        f.write("# Formula: (Central[i] - Right[i%125]) + Left[i%167]\n\n")
        f.write(final_text)
        
    print("\n--- DECRYPTION RESULT (C - R + I) ---")
    print(final_text[:300] + "...")
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
