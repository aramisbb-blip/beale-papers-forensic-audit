import csv
import sys
import os

def calculate_shift(dict_letter, target_letter):
    """Calculates how many positions to shift the dictionary letter to reach the target."""
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if dict_letter not in alphabet or target_letter not in alphabet:
        return 0
    idx_dict = alphabet.index(dict_letter)
    idx_target = alphabet.index(target_letter)
    # Return the required distance (Shift)
    return (idx_dict - idx_target) % 26

def run_the_algorithm(nums_file, dict_file, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    letter_dict = {}
    
    # 1. Load Dictionary
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    # 2. Load Cipher Numbers
    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # 3. Calculate initial offsets for "THE"
    # Pos 71 (A) -> T | Pos 194 (P) -> H | Pos 38 (P) -> E
    base_letters = [letter_dict.get(71, ""), letter_dict.get(194, ""), letter_dict.get(38, "")]
    target = ["T", "H", "E"]
    
    # Compute the three shifts used by the author
    shift_keys = [calculate_shift(base_letters[i], target[i]) for i in range(3)]
    
    print(f"[*] Analyzing 'Crib': {base_letters} -> {target}")
    print(f"[*] Detected shifts: {shift_keys}\n")

    # 4. Decipher the rest using cyclic shifts
    result = []
    key_idx = 0
    
    for n in numbers:
        if n > 1320:
            result.append(" ")
            continue
            
        dict_letter = letter_dict.get(n, "?")
        
        if dict_letter in alphabet:
            orig_idx = alphabet.index(dict_letter)
            current_shift = shift_keys[key_idx % 3]
            # Apply shift subtraction
            final_idx = (orig_idx - current_shift) % 26
            result.append(alphabet[final_idx])
            key_idx += 1
        else:
            result.append(dict_letter)

    final_text = "".join(result)

    # 5. Display and Save
    print("--- DECIPHER RESULT ('THE' THEORY) ---")
    print(final_text)
    
    file_path = os.path.join(output_folder, "result_theory_THE.txt")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(final_text)
    
    print(f"\n[OK] Full result saved to: {file_path}")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python decipher-crib-the-v0001.py <cipher.txt> <dictionary.csv> <output_folder>")
    else:
        run_the_algorithm(sys.argv[1], sys.argv[2], sys.argv[3])
