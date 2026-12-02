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
    # Wrap index using standard 1320 baseline or dict len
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
    
    decoded_letters = []
    current_shift = 0
    
    print("--- 📑 VARIABLE SHIFT DECRYPTION (MARKER DIGIT SUM) ---")
    
    for val in nums:
        if val > 1320:
            # Update shift for the FOLLOWING block
            current_shift = get_digit_sum(val)
            # We don't decode the marker itself as a letter in this mode, or do we?
            # Typically markers are instructions. Let's skip them in the letter stream.
            continue
        
        # Apply shift to the index
        shifted_idx = val - current_shift
        letter = get_first_letter(doi_words, shifted_idx)
        decoded_letters.append(letter)
        
    final_text = "".join(decoded_letters)
    
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_33_VARIABLE_SHIFT_RESULT.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 33: VARIABLE SHIFT RESULT (C1)\n")
        f.write("# Logic: Index[i] = Cipher[i] - SumDigits(Marker_Previous)\n\n")
        f.write(final_text)
        
    print(f"\n--- DECRYPTION RESULT ---\n")
    print(final_text[:300] + "...")
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
