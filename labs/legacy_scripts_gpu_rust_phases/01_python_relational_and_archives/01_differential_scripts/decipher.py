import csv
import sys
import os

def process_beale(nums_file, dict_file, out_file, offset):
    dictionary = {}
    
    # 1. Load the dictionary using the specific columns
    if not os.path.exists(dict_file):
        print(f"Error: Dictionary not found at '{dict_file}'")
        return

    try:
        with open(dict_file, mode='r', encoding='utf-8') as f:
            # Use DictReader to access by column name
            reader = csv.DictReader(f)
            for row in reader:
                # Map 'index' to the initial letter in 'init'
                idx = int(row['index'])
                letter = row['init'].upper()
                dictionary[idx] = letter
    except KeyError as e:
        print(f"Error: CSV must have 'index' and 'init' columns. Missing: {e}")
        return
    except Exception as e:
        print(f"Error processing dictionary: {e}")
        return

    # 2. Read and clean numbers from the cipher file
    if not os.path.exists(nums_file):
        print(f"Error: Numbers file not found at '{nums_file}'")
        return

    try:
        with open(nums_file, mode='r', encoding='utf-8') as f:
            # Replace commas and newlines to extract digits only
            raw_data = f.read().replace(',', ' ').replace('\n', ' ')
            numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]
    except Exception as e:
        print(f"Error reading numbers: {e}")
        return

    # 3. Apply the Subtraction and Shift algorithm
    result_letters = []
    for n in numbers:
        # Iterative Subtraction Algorithm (Base 1320)
        n_mod = n
        while n_mod > 1320:
            n_mod -= 1320
        
        # Apply the Shift (Offset) provided as parameter
        lookup_index = n_mod + offset
        
        # Extract the letter from the mapped 'init' column
        letter = dictionary.get(lookup_index, "?")
        result_letters.append(letter)

    # 4. Save the resulting raw text
    final_text = "".join(result_letters)
    try:
        with open(out_file, mode='w', encoding='utf-8') as f:
            f.write(final_text)
        
        print("\n" + "="*40)
        print("PROCESS COMPLETED SUCCESSFULLY")
        print("="*40)
        print(f"Cipher File:    {nums_file}")
        print(f"Dictionary:     {dict_file}")
        print(f"Shift:          {offset}")
        print(f"Output saved:   {out_file}")
        print(f"Initial sample: {final_text[:60]}")
        print("="*40)
    except Exception as e:
        print(f"Error saving output file: {e}")

if __name__ == "__main__":
    # Parameter check: script.py cipher dict offset output
    if len(sys.argv) != 5:
        print("\nCorrect usage:")
        print("python decipher.py [numbers.txt] [dictionary.csv] [shift] [output.txt]")
    else:
        try:
            process_beale(sys.argv[1], sys.argv[2], sys.argv[4], int(sys.argv[3]))
        except ValueError:
            print("Error: The shift parameter must be an integer.")
