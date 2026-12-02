import csv

def decode_giants(giants_list, dict_file):
    # Load Dictionary
    letter_dict = {}
    try:
        with open(dict_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                letter_dict[int(row['index'])] = row['init'].upper()
    except FileNotFoundError:
        return "Error: Dictionary not found."

    result = []
    print(f"[*] Decoding the {len(giants_list)} markers...")
    
    for n in giants_list:
        # Wrap to the 1-1320 range (Modulo)
        # If n is 1701, the remainder of 1701/1320 is 381
        adjusted_pos = n % 1320
        if adjusted_pos == 0: adjusted_pos = 1320
        
        letter = letter_dict.get(adjusted_pos, "?")
        result.append(letter)
        print(f"Number {n} -> Position {adjusted_pos} -> Letter '{letter}'")

    return "".join(result)

if __name__ == "__main__":
    giants = [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906]
    hidden_message = decode_giants(giants, "dictionary_words_v2.csv")
    
    print("\n--- HIDDEN SIGNATURE / MARKER ---")
    print(hidden_message)
