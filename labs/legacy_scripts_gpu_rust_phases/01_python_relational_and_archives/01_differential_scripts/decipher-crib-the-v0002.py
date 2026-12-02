import csv
import sys
import os

def run_progressive_the(nums_file, dict_file, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    letter_dict = {}
    
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Initial offsets for "THE"
    shift_keys = [7, 8, 11]
    
    result = []
    key_idx = 0
    
    for i, n in enumerate(numbers):
        if n > 1320:
            result.append(" ")
            continue
            
        dict_letter = letter_dict.get(n, "?")
        
        if dict_letter in alphabet:
            orig_idx = alphabet.index(dict_letter)
            
            # THE ADJUSTMENT: Apply the base shift + a position-based shift (i)
            # This corrects the drift that causes the text to break after 'THE'
            dynamic_shift = (shift_keys[key_idx % 3] + (key_idx // 3)) % 26
            
            final_idx = (orig_idx - dynamic_shift) % 26
            result.append(alphabet[final_idx])
            key_idx += 1
        else:
            result.append(dict_letter)

    final_text = "".join(result)
    print("--- RESULT: PROGRESSIVE SHIFT ---")
    print(final_text)
    
    with open(os.path.join(output_folder, "result_progressive_THE.txt"), "w") as f:
        f.write(final_text)

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python decipher-crib-the-v0002.py <cipher.txt> <dictionary.csv> <folder>")
    else:
        run_progressive_the(sys.argv[1], sys.argv[2], sys.argv[3])
