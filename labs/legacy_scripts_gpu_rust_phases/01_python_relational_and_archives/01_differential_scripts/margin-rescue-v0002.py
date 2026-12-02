import csv
import os

def run_inverse_subtraction(doc1_file, dict_file, seeds):
    # 1. Load Dictionary
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    # 2. Read Document 1 numbers
    with open(doc1_file, 'r') as f:
        raw = f.read().replace(',', ' ').replace('\n', ' ')
        doc1_nums = [int(n) for n in raw.split() if n.strip().isdigit()]

    result = []
    
    print("[*] Applying Polarity Inversion: (Seed - Number)...")
    
    for i, n in enumerate(doc1_nums):
        s = seeds[i % len(seeds)]
        
        # INVERSE OPERATION: The seed is the pivot, the document is subtracted
        final_value = s - n
        
        # Circular wrap 1-1320
        while final_value < 1: 
            final_value += 1320
        
        letter = letter_dict.get(final_value, "?")
        result.append(letter)

    inverse_message = "".join(result)
    print("\n--- RESULT: INVERSE SUBTRACTION (S - N) ---")
    print(inverse_message)
    
    with open("inverse_subtraction_result.txt", "w") as f:
        f.write(inverse_message)

if __name__ == "__main__":
    my_seeds = [71, 194, 38]
    run_inverse_subtraction("beale_cipher1.txt", "dictionary_words_v2.csv", my_seeds)
