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
    
    # User's Logic: Subtraction then Addition can lead to any value.
    # We apply the 1320 wrapping for consistency.
    effective_idx = index
    if effective_idx < 1 or effective_idx > dict_len:
        effective_idx = ((effective_idx - 1) % 1320) + 1
        
    word = dictionary[effective_idx-1]
    return word[0].upper() if word else "?"

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    
    nums = load_cipher_numbers(cipher_path)
    doi_words = load_dictionary(doi_path)
    
    # Anatomical Segmentation
    # Left Wing: Indices 0-169 (170 numbers)
    # Central Block: Indices 172-389 (218 numbers)
    # Right Wing: Indices 392-519 (128 numbers)
    
    left_wing = nums[0:170]
    central_block = nums[172:390]
    right_wing = nums[392:520]
    
    print(f"Applying Complex Formula: (Central - Left) + Right")
    print(f"Lengths: Central={len(central_block)}, Left={len(left_wing)}, Right={len(right_wing)}")
    
    decoded_letters = []
    
    # We process the full Central Block cycling the wings as keys
    for i in range(len(central_block)):
        c = central_block[i]
        l = left_wing[i % len(left_wing)]
        r = right_wing[i % len(right_wing)]
        
        # Calculation: (Central - Left) + Right
        final_val = (c - l) + r
        
        # Map to DOI
        letter = get_first_letter(doi_words, final_val)
        decoded_letters.append(letter)
        
    final_text = "".join(decoded_letters)
    
    # Save results
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_28_BIRD_FORMULA_RESULT.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 28: BIRD SYMMETRY FORMULA (C1)\n")
        f.write("# Formula: (Central[i] - Left[i%170]) + Right[i%128]\n\n")
        f.write(final_text)
        
    print(f"\n--- DECRYPTION RESULT (BIRD FORMULA) ---\n")
    print(final_text[:300] + "...")
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
