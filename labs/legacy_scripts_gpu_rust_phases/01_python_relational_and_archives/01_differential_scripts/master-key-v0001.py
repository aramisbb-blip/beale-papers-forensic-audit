import csv
import os

def master_key_decipher(doc_file, dict_file):
    # 1. Load Dictionary (Declaration of Independence)
    letter_dict = {}
    if os.path.exists(dict_file):
        with open(dict_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                letter_dict[int(row['index'])] = row['init'].upper()
    else:
        print(f"Error: Dictionary not found at {dict_file}")
        return

    # 2. Read Document numbers
    if not os.path.exists(doc_file):
        print(f"Error: Document not found at {doc_file}")
        return
        
    with open(doc_file, 'r') as f:
        raw = f.read().replace(',', ' ').replace('\n', ' ')
        original_nums = [int(n) for n in raw.split() if n.strip().isdigit()]

    # 3. Identify and Extract the Master Key (> 1320)
    master_key = [n for n in original_nums if n > 1320]
    clean_nums = [n for n in original_nums if n <= 1320]
    
    print(f"[*] Master Key found (10 numbers): {master_key}")
    print(f"[*] Remaining message: {len(clean_nums)} numbers.")

    # 4. Decipher using the Master Key as Seeds
    # Apply (Clean_Number - Master_Key[i % 10])
    result = []
    for i, n in enumerate(clean_nums):
        seed = master_key[i % len(master_key)]
        
        # Apply subtraction (or addition, if testing)
        final_value = n - seed
        
        # Circular wrap so it falls within the 1-1320 dictionary range
        while final_value < 1:
            final_value += 1320
        while final_value > 1320:
            final_value -= 1320
            
        letter = letter_dict.get(final_value, "?")
        result.append(letter)

    final_message = "".join(result)
    
    print("\n--- RESULT WITH MASTER KEY ---")
    print(final_message)
    
    # Save for analysis
    with open("master_key_result.txt", "w") as f:
        f.write(final_message)

if __name__ == "__main__":
    # Parameters: 1. Document 1 File, 2. Dictionary CSV
    run_result = master_key_decipher("beale_cipher1.txt", "dictionary_words_v2.csv")
