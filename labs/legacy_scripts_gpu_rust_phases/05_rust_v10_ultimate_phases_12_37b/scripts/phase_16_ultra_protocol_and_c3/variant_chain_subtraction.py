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
    """A=1, B=2, ..., Z=26"""
    if char.lower() in string.ascii_lowercase:
        return ord(char.lower()) - ord('a') + 1
    return 0

def get_first_letter(dictionary, index):
    # Handle negative or zero indices safely
    if index < 1:
        # User said "subtract", if it goes negative, we might need to modulo
        # But for now let's just use abs or handle as invalid
        return "?"
    
    if index <= len(dictionary):
        word = dictionary[index-1]
        if word:
            return word[0].upper()
    return "?"

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    output_path = os.path.join(base_dir, "docs/phases_13_16_ultra_and_c3_manifest/VARIANT_CHAIN_SUBTRACTION_RESULT.txt")
    
    nums = load_cipher_numbers(cipher_path)
    doi_words = load_file_lines(doi_path)
    
    result_letters = []
    current_val_to_subtract = 0
    
    print(f"Executing Chain Subtraction on {len(nums)} numbers...")
    
    for i, n in enumerate(nums):
        # Calculate target index
        # For the first number, current_val_to_subtract is 0
        target_idx = n - current_val_to_subtract
        
        # Get word initial from the modified index
        letter = get_first_letter(doi_words, target_idx)
        result_letters.append(letter)
        
        # Update subtraction value for the next iteration
        current_val_to_subtract = get_letter_val(letter)
        
        # Debug first few
        if i < 5:
            print(f"Step {i+1}: Original={n}, Subtract={current_val_to_subtract - get_letter_val(letter)}, Target={target_idx} -> {letter} ({get_letter_val(letter)})")

    final_text = "".join(result_letters)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 23: CHAIN SUBTRACTION RESULT\n")
        f.write("# Logic: N[i] = Cipher[i] - AlphaPos(Letter[i-1])\n\n")
        f.write(final_text)
        
    print(f"\n--- RESULT PREVIEW ---\n")
    print(final_text[:200] + "...")
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
