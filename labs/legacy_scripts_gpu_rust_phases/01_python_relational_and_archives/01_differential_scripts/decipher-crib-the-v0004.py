import csv
import sys
import os

def run_mirror_subtraction(nums_file, dict_file, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    letter_dict = {}
    max_index = 0
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            idx = int(row['index'])
            letter_dict[idx] = row['init'].upper()
            if idx > max_index: max_index = idx

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    keys = [71, 194, 38]
    result = []
    key_idx = 0

    for n in numbers:
        if n > 1320:
            result.append(" ")
            continue
            
        # 1. Apply seed SUBTRACTION
        base_value = n - keys[key_idx % 3]
        
        # 2. INVERSE SHIFT:
        # Look up the position from the end of the book (mirror)
        mirror_index = (max_index - base_value) % max_index
        if mirror_index == 0: mirror_index = max_index
        
        letter = letter_dict.get(mirror_index, "?")
        result.append(letter)
        key_idx += 1

    final_text = "".join(result)
    print("--- RESULT: SUBTRACTION AND MIRROR INDEX ---")
    print(final_text)
    
    with open(os.path.join(output_folder, "result_mirror.txt"), "w") as f:
        f.write(final_text)

if __name__ == "__main__":
    run_mirror_subtraction(sys.argv[1], sys.argv[2], sys.argv[3])
