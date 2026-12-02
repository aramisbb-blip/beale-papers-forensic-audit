import os
from pathlib import Path

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def load_dictionary(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def split_marker(val):
    """Splits a marker (e.g., 1701) into 2-digit pairs (17, 01)."""
    s = str(val)
    # Ensure 4 digits if possible, or handle variable length
    if len(s) == 4:
        return [int(s[0:2]), int(s[2:4])]
    elif len(s) == 3:
        return [int(s[0:1]), int(s[1:3])] # e.g. 975 -> 9, 75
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
    
    # 1. Segment and Transform
    print("Segmenting Cipher 1 and applying Marker-Key Subtraction...")
    transformed_nums = []
    current_key = []
    
    i = 0
    while i < len(nums):
        val = nums[i]
        
        if val > 1320:
            # Check for double markers
            if i + 1 < len(nums) and nums[i+1] > 1320:
                # Double marker!
                key1 = split_marker(nums[i])
                key2 = split_marker(nums[i+1])
                current_key = key1 + key2
                print(f"Double Marker found at index {i}: {nums[i]}, {nums[i+1]} -> Key: {current_key}")
                # Subtract the marker pair key from the following block.
                # Markers themselves are usually not part of the 'block' content.
                i += 2
            else:
                # Single marker
                current_key = split_marker(val)
                print(f"Single Marker found at index {i}: {val} -> Key: {current_key}")
                i += 1
            
            # Now process the block until the next marker
            block = []
            while i < len(nums) and nums[i] <= 1320:
                # Apply subtraction based on current_key (cycling)
                if current_key:
                    k_val = current_key[len(block) % len(current_key)]
                    block.append(nums[i] - k_val)
                else:
                    block.append(nums[i])
                i += 1
            transformed_nums.extend(block)
        else:
            # Numbers before the first marker
            transformed_nums.append(val)
            i += 1

    print(f"Total Transformed Numbers: {len(transformed_nums)}")
    
    # 2. Apply (C - L) + R on the transformed data
    # We must re-segment the transformed_nums using the same 'anatomical' boundaries 
    # but adjusted for marker removal.
    # Original boundaries with markers:
    # Left Wing: 0-169 (inc markers 1701, 1629, 2018)
    # Central: 172-389 (after marker index 171)
    # Right: 392-519 (after marker index 391)
    
    # Let's recreate segments dynamically from the transformed output
    # Left: First 165ish numbers? Actually, let's just use the count of numbers in each original section.
    # Left Wing numbers (non-markers): (3+4+24+136) = 167
    # Central Block numbers (non-markers): 218
    # Right Wing numbers (non-markers): (50+11+40+24) = 125
    
    left = transformed_nums[0:167]
    central = transformed_nums[167:167+218]
    right = transformed_nums[167+218:]
    
    print(f"Segments: Left={len(left)}, Central={len(central)}, Right={len(right)}")
    
    final_letters = []
    for j in range(len(central)):
        c = central[j]
        l = left[j % len(left)] if left else 0
        r = right[j % len(right)] if right else 0
        
        formula_val = (c - l) + r
        final_letters.append(get_first_letter(doi_words, formula_val))
    
    final_text = "".join(final_letters)
    
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_29_MARKER_KEY_DECRYPTION.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 29: MARKER KEY DECRYPTION (C1)\n")
        f.write("# Rule: Markers explode into digit pairs. Applied as block subtraction.\n")
        f.write("# Final Formula: (Central - Left) + Right\n\n")
        f.write(final_text)
        
    print("\n--- DECRYPTION RESULT ---")
    print(final_text[:300] + "...")
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
