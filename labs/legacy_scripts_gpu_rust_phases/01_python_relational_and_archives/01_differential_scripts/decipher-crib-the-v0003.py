import csv
import sys
import os

def run_pointer_subtraction(nums_file, dict_file, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    keys = [71, 194, 38]
    result = []
    key_idx = 0
    base_shift = 0

    for n in numbers:
        if n > 1320:
            result.append(" ")
            # The shift changes with each garbage "block"
            base_shift += 1
            continue
            
        # 1. Seed SUBTRACTION
        subtracted_val = n - keys[key_idx % 3]
        
        # 2. Pointer SHIFT
        final_index = subtracted_val - base_shift
        
        # Circular wrap adjustment
        while final_index < 1: final_index += 1320
        
        letter = letter_dict.get(final_index, "?")
        result.append(letter)
        key_idx += 1

    final_text = "".join(result)
    print("--- RESULT: POINTER SUBTRACTION AND SHIFT ---")
    print(final_text[:500] + "...") # Display the beginning to verify 'THE'
    
    with open(os.path.join(output_folder, "result_pointer_subtraction.txt"), "w") as f:
        f.write(final_text)

if __name__ == "__main__":
    run_pointer_subtraction(sys.argv[1], sys.argv[2], sys.argv[3])
