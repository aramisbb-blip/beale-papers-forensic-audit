import sys
import os
import csv

def decipher_beale():
    # Validate parameters: script.py dictionary.csv cipher.txt output.txt
    if len(sys.argv) != 4:
        print("Usage: python script.py <dictionary.csv> <cipher_file.txt> <output_file.txt>")
        return

    dictionary_path = sys.argv[1]
    cipher_file_path = sys.argv[2]
    output_file_name = sys.argv[3]

    # 1. Load dictionary into memory for fast lookup
    # Expected structure: index, word, init
    dictionary = {}
    try:
        with open(dictionary_path, mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # Store the index as key and the first character as value
                dictionary[row['index'].strip()] = row['init'].strip()
    except Exception as e:
        print(f"Error reading dictionary: {e}")
        return

    # 2. Read and clean the cipher file
    if not os.path.exists(cipher_file_path):
        print(f"Error: Cipher file '{cipher_file_path}' does not exist.")
        return

    with open(cipher_file_path, 'r', encoding='utf-8') as f:
        # Cleanup: remove periods, spaces, newlines, and carriage returns
        content = f.read().replace(".", "").replace(" ", "").replace("\n", "").replace("\r", "")

    # 3. Process the comma-separated list of numbers
    cipher_numbers = [n for n in content.split(',') if n]
    deciphered_message = []

    for num in cipher_numbers:
        # Look up the number in our loaded dictionary
        if num in dictionary:
            deciphered_message.append(dictionary[num])
        else:
            # If the index does not exist, insert a placeholder
            deciphered_message.append("[?]")
            print(f"Warning: Index {num} was not found in the dictionary.")

    # 4. Create the output directory (script name without .py)
    folder_name = os.path.basename(sys.argv[0]).replace(".py", "")
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)

    # 5. Save the final result
    final_path = os.path.join(folder_name, output_file_name)
    with open(final_path, 'w', encoding='utf-8') as f_out:
        f_out.write("".join(deciphered_message))

    print("Deciphering completed successfully.")
    print(f"File saved at: {final_path}")

if __name__ == "__main__":
    decipher_beale()
