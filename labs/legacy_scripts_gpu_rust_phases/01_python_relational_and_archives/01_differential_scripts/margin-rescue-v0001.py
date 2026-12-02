import csv
import os

def load_dictionary(dict_path):
    letter_dict = {}
    with open(dict_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()
    return letter_dict

def correct_message(doc_nums, seeds, letter_dict):
    result = []
    # Possible human-error deviations
    error_margin = [0, 1, -1, 2, -2]
    
    print("[*] Starting proximal error correction...")
    
    for i, n in enumerate(doc_nums):
        s = seeds[i % len(seeds)]
        base_value = n - s
        
        # Try to find the "best" letter (preferring common letters if noisy)
        letter_options = []
        for error in error_margin:
            idx = base_value + error
            # Circular wrap 1-1320
            while idx < 1: idx += 1320
            while idx > 1320: idx -= 1320
            
            letter = letter_dict.get(idx, "?")
            letter_options.append(letter)
        
        # Decision logic: If the exact option (error 0) is a rare letter (X, Z, Q),
        # and a nearby option is a common letter (E, A, T), pick the common one.
        common_letters = "ETAOINSHRD"
        if letter_options[0] not in common_letters and any(l in common_letters for l in letter_options[1:]):
            # Pick the first common letter found within the error margin
            for l in letter_options:
                if l in common_letters:
                    result.append(l)
                    break
        else:
            result.append(letter_options[0])

    return "".join(result)

def run_rescue(doc1_file, dict_file, seeds):
    if not os.path.exists(doc1_file) or not os.path.exists(dict_file):
        print("Error: Base files are missing.")
        return

    # Read Document 1 numbers
    with open(doc1_file, 'r') as f:
        raw = f.read().replace(',', ' ').replace('\n', ' ')
        doc1_nums = [int(n) for n in raw.split() if n.strip().isdigit()]

    letter_dict = load_dictionary(dict_file)
    
    corrected_message = correct_message(doc1_nums, seeds, letter_dict)
    
    print("\n--- RESCUED MESSAGE (WITH ERROR MARGIN) ---")
    print(corrected_message)
    
    # Save result
    with open("rescued_proximal_error_message.txt", "w") as f:
        f.write(corrected_message)

if __name__ == "__main__":
    # Using saved seeds: 71, 194, 38
    my_seeds = [71, 194, 38]
    run_rescue("beale_cipher1.txt", "dictionary_words_v2.csv", my_seeds)
