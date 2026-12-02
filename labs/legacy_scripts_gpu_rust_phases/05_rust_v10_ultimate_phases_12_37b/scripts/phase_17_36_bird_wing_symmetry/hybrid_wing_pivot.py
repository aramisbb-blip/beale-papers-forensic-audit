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
    # Apply standard 1320 wrapping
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
    
    # Structural Segments
    left_wing = nums[0:170]
    central_block = nums[172:390]
    right_wing = nums[392:520]
    
    # Pivot Definition (Based on Phase 31 Observation)
    # 0-35: Narrative/Identity (Unlocked by Left Wing)
    # 36-End: Instructions/Topography (Unlocked by Right Wing)
    pivot = 35 
    
    print(f"Executing Hybrid Wing Pivot (LW for 0-{pivot}, RW for {pivot+1}-End)")
    
    decoded = []
    
    for i in range(len(central_block)):
        c = central_block[i]
        
        if i <= pivot:
            # Use Left Wing Key
            l = left_wing[i % len(left_wing)]
            letter = get_first_letter(doi_words, c - l)
        else:
            # Use Right Wing Key
            r = right_wing[i % len(right_wing)]
            letter = get_first_letter(doi_words, c - r)
            
        decoded.append(letter)
        
    # Squeeze Repetitions
    original_text = "".join(decoded)
    squeezed = [original_text[0]]
    for char in original_text[1:]:
        if char != squeezed[-1]:
            squeezed.append(char)
    final_text = "".join(squeezed)

    # Save
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_32_HYBRID_PIVOT_RESULT.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 32: HYBRID WING PIVOT (C1)\n")
        f.write(f"# Logic: Left Wing Key for first {pivot} indices, Right Wing Key for remaining.\n")
        f.write(f"# Repetitive characters squeezed.\n\n")
        f.write(final_text)
        
    print(f"\n--- HYBRID DECRYPTION RESULT ---\n")
    print(final_text)
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
