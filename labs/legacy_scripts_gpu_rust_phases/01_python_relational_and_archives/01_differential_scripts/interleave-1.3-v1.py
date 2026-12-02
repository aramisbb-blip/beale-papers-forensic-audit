import csv
import sys
import os

def interleave_and_decipher(doc1_file, doc3_file, dict_file, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # 1. Load the dictionary
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    # 2. Load numbers from both documents
    def read_numbers(filepath):
        with open(filepath, mode='r', encoding='utf-8') as f:
            raw = f.read().replace(',', ' ').replace('\n', ' ')
            return [int(n) for n in raw.split() if n.strip().isdigit()]

    nums1 = read_numbers(doc1_file)
    nums3 = read_numbers(doc3_file)

    # 3. Interleaving
    # Combine one from each until the shorter list is exhausted
    interleaved = []
    for n1, n3 in zip(nums1, nums3):
        interleaved.append(n1)
        interleaved.append(n3)

    # 4. Apply the Subtraction Method (Seeds 71, 194, 38)
    keys = [71, 194, 38]
    result = []
    
    for i, n in enumerate(interleaved):
        # Apply cyclic key subtraction
        final_index = n - keys[i % 3]
        
        # Circular wrap adjustment for dictionary (1-1320)
        while final_index < 1: final_index += 1320
        while final_index > 1320: final_index -= 1320
        
        letter = letter_dict.get(final_index, "?")
        result.append(letter)

    final_text = "".join(result)
    
    # 5. Output
    print("--- RESULT: INTERLEAVED DOC 1 + DOC 3 ---")
    print(final_text[:500] + "...") # Display the first 500 characters
    
    res_name = "result_interleaved_1_3.txt"
    with open(os.path.join(output_folder, res_name), "w", encoding="utf-8") as f:
        f.write(final_text)
    
    print(f"\n[OK] File saved at: {output_folder}/{res_name}")

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python interleave-1.3-v1.py <doc1.txt> <doc3.txt> <dict.csv> <folder>")
    else:
        interleave_and_decipher(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
