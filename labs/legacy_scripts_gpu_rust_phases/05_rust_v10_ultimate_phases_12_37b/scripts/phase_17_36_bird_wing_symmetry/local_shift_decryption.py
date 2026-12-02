from pathlib import Path
import os

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def load_dictionary(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def get_digit_sum(num):
    return sum(int(d) for d in str(num))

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
    
    # 1. Variable Shifting of ALL numbers based on their local marker sum
    shifted_all = [0] * len(nums)
    current_offset = 0
    for i, val in enumerate(nums):
        if val > 1320:
            current_offset = get_digit_sum(val)
            # Markers aren't usually shifted in the data stream
            shifted_all[i] = val 
        else:
            shifted_all[i] = val - current_offset
            
    # 2. Extract shifted segments (excluding the markers themselves for the math)
    # Boundaries from analyze_bird_symmetry.py
    # Left Wing components (shifted): 0-2, 4-7, 9-32, 34-169
    left_shifted = shifted_all[0:3] + shifted_all[4:8] + shifted_all[9:33] + shifted_all[34:170]
    
    # Central Block (shifted): 172-389
    central_shifted = shifted_all[172:390]
    
    # Right Wing components (shifted): 392-441, 443-453, 455-494, 496-519
    right_shifted = shifted_all[392:442] + shifted_all[443:454] + shifted_all[455:495] + shifted_all[496:520]
    
    print(f"Executing Phase 35: Localized Marker-Sum Shifting")
    print(f"Lengths: Left={len(left_shifted)}, Central={len(central_shifted)}, Right={len(right_shifted)}")
    
    # 3. Decipher using Hybrid Pivot with Shifted Values
    pivot = 35
    decoded = []
    
    for i in range(len(central_shifted)):
        c = central_shifted[i]
        
        if i <= pivot:
            # LW Operation: C - L
            l = left_shifted[i % len(left_shifted)]
            target = c - l
        else:
            # RW Operation: C - R
            r = right_shifted[i % len(right_shifted)]
            target = c - r
            
        decoded.append(get_first_letter(doi_words, target))
        
    original_text = "".join(decoded)
    
    # Squeeze repetitions
    squeezed = [original_text[0]]
    for char in original_text[1:]:
        if char != squeezed[-1]:
            squeezed.append(char)
    final_text = "".join(squeezed)

    # Save
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_35_LOCAL_SHIFT_HYBRID_RESULT.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 35: LOCALIZED MARKER-SUM HYBRID DECRYPTION\n")
        f.write("# Rule: Each block shifted by its own marker's digit sum BEFORE wing operation.\n\n")
        f.write(final_text)
        
    print(f"\n--- LOCAL SHIFT RESULT ---\n")
    print(final_text)
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
