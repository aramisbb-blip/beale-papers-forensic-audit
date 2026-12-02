"""
Script Name: decipher_beale_generic_v001.py
Description: 
    This script deciphers a comma-separated list of numbers using a Beale-style 
    substitution cipher based on a CSV dictionary. It supports custom column 
    selection, character positioning (specific index or last character), 
    and independent displacement offsets for odd and even positions in the 
    ciphertext sequence. Results include a detailed header and execution statistics.
"""

import sys
import os
import csv
from datetime import datetime

def decipher_beale_v002():
    # 1. Parameter Validation
    if len(sys.argv) != 9:
        print("Usage: python decipher_beale_generic_v002.py <dict_csv> <column> <char_pos> <offset_by> <odd_offset> <even_offset> <cipher_txt> <output_txt>\n Parameters Description:\n  <dict_csv>: dictionary\n  <column>: word column name within dict\n  <char_pos>: chas pos withing word (int >0 or L for last char)\n  <offset_by>: apply offset by index or value within <cipher_txt>\n  <odd_offset>: offset for <offset_by> odd value\n  <even_offset>: offset for <offset_by> even value\n  <cipher_txt>: cipher text\n  <output_txt>: result output file")
        return

    dict_path = sys.argv[1]
    target_col = sys.argv[2]
    char_selector = sys.argv[3].upper() # 'L' or index number
    offset_by = sys.argv[4].upper() # 'I' for offset by index or 'V' for offset by value
    
    # Validation for Parameter 3 character position
    if char_selector != 'L':
        try:
            char_pos_val = int(char_selector)
            if char_pos_val <= 0:
                print("Error: The character position must be an integer greater than zero (>0) or 'L'.")
                return
        except ValueError:
            print("Error: Parameter 3 must be an integer greater than zero (>0) or the letter 'L'.")
            return
    
    # Validation for "offset_by" parameter (must be "I" or "V")
    if offset_by not in ['I', 'V']:
        print("Error: The offset_by parameter must be 'I' (for Odd) or 'V' (for Even).")
        return
    
    try:
        odd_offset = int(sys.argv[5])
        even_offset = int(sys.argv[6])
    except ValueError:
        print("Error: Offsets must be integers.")
        return
        
    cipher_path = sys.argv[7]
    output_filename = sys.argv[8]

    # 2. Dictionary Loading
    word_map = {}
    try:
        with open(dict_path, mode='r', encoding='utf-8') as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                word_map[row['index'].strip()] = row[target_col].strip()
    except Exception as e:
        print(f"Error reading CSV dictionary: {e}")
        return

    # 3. Ciphertext Cleaning and Loading
    if not os.path.exists(cipher_path):
        print(f"Error: Cipher file '{cipher_path}' not found.")
        return

    with open(cipher_path, 'r', encoding='utf-8') as f:
        # Remove periods, spaces, and line breaks
        raw_data = f.read().replace(".", "").replace(" ", "").replace("\n", "").replace("\r", "")
    
    encoded_values = [n for n in raw_data.split(',') if n]
    
    # 4. Deciphering Logic
    decoded_message = []
    stats = {"total": len(encoded_values), "deciphered": 0, "unknown": 0}

    for i, val in enumerate(encoded_values, start=1):
        try:
            # Apply displacement: odd positions (1, 3, 5...) or even (2, 4, 6...)
            original_index = int(val)
            offset_by_data = i
            if offset_by == 'V':
               offset_by_data = original_index 
            
            if original_index % 2 != 0:
                modified_index = str(original_index + odd_offset)
            else:
                modified_index = str(original_index + even_offset)
            
            # Character Retrieval
            if modified_index in word_map:
                word = word_map[modified_index]
                if char_selector == 'L':
                    char = word[-1] if word else ""
                else:
                    pos = int(char_selector) - 1
                    char = word[pos] if 0 <= pos < len(word) else " [SHORT] "
                
                decoded_message.append(char)
                stats["deciphered"] += 1
            else:
                decoded_message.append(" [?] ")
                stats["unknown"] += 1
        except (ValueError, IndexError):
            decoded_message.append(" [?] ")
            stats["unknown"] += 1

    # 5. Output Management
    script_name = os.path.basename(sys.argv[0])
    folder_name = script_name.replace(".py", "")
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)

    output_path = os.path.join(folder_name, output_filename)
    current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(output_path, 'w', encoding='utf-8') as out_f:
        # Header Construction
        out_f.write(f"Script Name: {script_name}\n")
        out_f.write(f"Execution Date: {current_date}\n")
        out_f.write(f"Parameters: {', '.join(sys.argv[1:])}\n")
        out_f.write(f"Statistics:\n")
        out_f.write(f" - Total coded items: {stats['total']}\n")
        out_f.write(f" - Successfully deciphered: {stats['deciphered']}\n")
        out_f.write(f" - Unknown/Missing [?]: {stats['unknown']}\n")
        out_f.write("------------------------------------------------\n")
        out_f.write("".join(decoded_message))

    # Print statistics to console
    print(f"\nExecution Statistics:")
    print(f"Total processed: {stats['total']}")
    print(f"Deciphered: {stats['deciphered']}")
    print(f"Unknown: {stats['unknown']}")
    print(f"Result saved in: {output_path}")

if __name__ == "__main__":
    decipher_beale_v002()
