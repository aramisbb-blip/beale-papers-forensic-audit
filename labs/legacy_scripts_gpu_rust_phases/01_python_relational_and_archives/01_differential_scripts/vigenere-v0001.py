import csv


def giant_vigenere(doc_file, dict_file, letter_key):
    # 1. Load Dictionary
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    # 2. Convert letter key to numeric values (A=1, B=2...)
    alphabet = " ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    key_values = [alphabet.find(ch) for ch in letter_key]

    # 3. Read numbers from Document 1 (only <= 1320)
    with open(doc_file, 'r') as f:
        raw = f.read().replace(',', ' ').replace('\n', ' ')
        doc_nums = [int(n) for n in raw.split() if n.strip().isdigit() and int(n) <= 1320]

    result = []
    print(f"[*] Applying Vigenere key: {letter_key} ({key_values})")

    for i, n in enumerate(doc_nums):
        # Take the corresponding key value
        shift = key_values[i % len(key_values)]

        # Apply shift to the document number
        # Test with subtraction (N - shift), which is standard
        final_val = n - shift

        while final_val < 1: final_val += 1320

        letter = letter_dict.get(final_val, "?")
        result.append(letter)

    message = "".join(result)
    print("\n--- GIANT KEY RESULT ---")
    print(message)


if __name__ == "__main__":
    master_key = "OIAUHLWTHA"
    giant_vigenere("beale_cipher1.txt", "dictionary_words_v2.csv", master_key)
