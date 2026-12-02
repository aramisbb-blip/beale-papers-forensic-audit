import os
from pathlib import Path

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
    # Wrap index using standard 1320 baseline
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
    
    # 1. Structural Constants
    left_wing = nums[0:170]
    central_block = nums[172:390]
    right_wing = nums[392:520]
    
    # Marker Sums for the blocks
    sum_lw_anchor = get_digit_sum(1701) # 9
    sum_cb_anchor = get_digit_sum(2160) # 9
    sum_rw_anchor = get_digit_sum(1431) # 9
    
    # Pivot from Phase 32
    pivot = 35
    
    print(f"Executing Super-Hybrid Decryption...")
    print(f"Anchors: LW_Sum={sum_lw_anchor}, CB_Sum={sum_cb_anchor}, RW_Sum={sum_rw_anchor}")
    
    decoded = []
    
    for i in range(len(central_block)):
        c = central_block[i]
        
        if i <= pivot:
            # Operation: (Central - Left) - AnchorOffset
            # Using 9 as the common anchor for LW/CB transition
            k = left_wing[i % len(left_wing)]
            target = (c - k) - sum_lw_anchor
        else:
            # Operation: (Central - Right) - AnchorOffset
            # Using 9 as the common anchor for RW transition
            k = right_wing[i % len(right_wing)]
            target = (c - k) - sum_rw_anchor
            
        decoded.append(get_first_letter(doi_words, target))
        
    original_text = "".join(decoded)
    
    # Squeeze repetitions
    squeezed = [original_text[0]]
    for char in original_text[1:]:
        if char != squeezed[-1]:
            squeezed.append(char)
    final_text = "".join(squeezed)

    # Save
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_34_SUPER_HYBRID_RESULT.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 34: SUPER-HYBRID DECRYPTION (C1)\n")
        f.write("# Logic: Wing-based decryption with Digit Sum offset from section anchors.\n")
        f.write(f"# Formula: (Central - WingKey) - 9\n\n")
        f.write(final_text)
        
    print(f"\n--- SUPER-HYBRID RESULT ---\n")
    print(final_text)
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
