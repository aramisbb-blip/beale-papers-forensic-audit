import sys
import os
import csv

def decipher_beale_generic():
    """
    Generic Beale Cipher Deciphering Tool.
    Usage: python scriptname.py <dictionary.csv> <column_name> <char_index> <cipher_file.txt> <output_file.txt>
    """
    
    # 1. Validate command line arguments
    if len(sys.argv) != 6:
        print("Usage: python scriptname.py <dictionary.csv> <target_column> <char_pos> <cipher_file> <output_name>")
        return

    dictionary_file = sys.argv[1]
    target_column = sys.argv[2]
    
    try:
        # User input is 1-based (1 for first char), Python index is 0-based
        char_pos = int(sys.argv[3]) - 1 
        if char_pos < 0:
            print("Error: Character position must be 1 or greater.")
            return
    except ValueError:
        print("Error: Character position must be an integer.")
        return

    cipher_file = sys.argv[4]
    output_filename = sys.argv[5]

    # 2. Load the dictionary CSV into memory
    # Structure: Dictionary mapping 'index' column to the target string column
    word_map = {}
    try:
        with open(dictionary_file, mode='r', encoding='utf-8') as csv_data:
            reader = csv.DictReader(csv_data)
            for row in reader:
                # Store the index and the specific word/string from the chosen column
                word_map[row['index'].strip()] = row[target_column].strip()
    except KeyError:
        print(f"Error: Column '{target_column}' or 'index' not found in CSV.")
        return
    except Exception as e:
        print(f"Error reading dictionary: {e}")
        return

    # 3. Read and clean the encrypted file
    if not os.path.exists(cipher_file):
        print(f"Error: Cipher file '{cipher_file}' not found.")
        return

    with open(cipher_file, 'r', encoding='utf-8') as f:
        # Clean periods, spaces, and all types of line breaks
        raw_content = f.read().replace(".", "").replace(" ", "").replace("\n", "").replace("\r", "")

    # 4. Process the comma-separated numbers
    cipher_numbers = [n for n in raw_content.split(',') if n]
    decoded_chars = []

    for num in cipher_numbers:
        if num in word_map:
            word = word_map[num]
            # Check if the word is long enough for the requested character position
            if len(word) > char_pos:
                decoded_chars.append(word[char_pos])
            else:
                decoded_chars.append(" [SHORT] ") # Word too short for index
        else:
            decoded_chars.append(" [?] ") # Index not in dictionary

    # 5. Handle output directory and file
    # Get script name without extension to create the folder
    script_folder = os.path.basename(sys.argv[0]).replace(".py", "")
    if not os.path.exists(script_folder):
        os.makedirs(script_folder)

    output_path = os.path.join(script_folder, output_filename)
    
    # 6. Save the final message
    with open(output_path, 'w', encoding='utf-8') as out_file:
        out_file.write("".join(decoded_chars))

    print(f"Decryption successful.")
    print(f"Output saved to: {output_path}")

if __name__ == "__main__":
    decipher_beale_generic()
