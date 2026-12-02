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
    # Apply Modulo 1320 to avoid Out of Bounds (?)
    # Dictionary size is usually ~1459, but we stick to the 1320 rule if requested
    # or just use len(dictionary) to be safe
    dict_len = len(dictionary)
    
    # Wrap index
    effective_idx = index
    if effective_idx > dict_len or effective_idx < 1:
        # Wrap logic: 1320 is the historical baseline used by the user
        effective_idx = ((effective_idx - 1) % 1320) + 1
        
    word = dictionary[effective_idx-1]
    return word[0].upper() if word else "?"

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    output_path = os.path.join(base_dir, "docs/phases_13_16_ultra_and_c3_manifest/VARIANT_CHAIN_RESET_RESULT.txt")
    
    nums = load_cipher_numbers(cipher_path)
    doi_words = load_file_lines(doi_path)
    
    result_letters = []
    current_val_to_subtract = 0
    
    print(f"Executing Chain Subtraction with Reset on {len(nums)} numbers...")
    
    for i, n in enumerate(nums):
        target_idx = n - current_val_to_subtract
        
        # Get letter
        letter = get_first_letter(doi_words, target_idx)
        result_letters.append(letter)
        
        # LOGIC: If n is a marker (> 1320), reset the chain for the NEXT number
        if n > 1320:
            current_val_to_subtract = 0
            # print(f"Marker {n} found at index {i}. Resetting chain.")
        else:
            current_val_to_subtract = get_letter_val(letter)

    final_text = "".join(result_letters)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 24: CHAIN SUBTRACTION WITH MARKER RESET\n")
        f.write("# Logic: Reset subtraction to 0 if Cipher[i] > 1320\n\n")
        f.write(final_text)
        
    print(f"\n--- RESULT PREVIEW ---\n")
    print(final_text[:200] + "...")
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
