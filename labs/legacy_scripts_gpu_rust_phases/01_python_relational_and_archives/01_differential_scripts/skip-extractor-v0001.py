import csv
import os


def load_dictionary(dict_path):
    letter_dict = {}
    with open(dict_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()
    return letter_dict


def skip_extraction(doc_file, dict_file):
    letter_dict = load_dictionary(dict_file)

    with open(doc_file, 'r') as f:
        raw = f.read().replace(',', ' ').replace('\n', ' ')
        original_nums = [int(n) for n in raw.split() if n.strip().isdigit()]

    # 1. Separate the "Key" from the "Data"
    key = [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906]
    data = [n for n in original_nums if n <= 1320]

    letter_result = []
    current_pos = 0

    print(f"[*] Starting skip extraction over {len(data)} numbers...")

    # 2. Execute 116 skips (the length of your saved remainder)
    for i in range(116):
        skip = key[i % len(key)]
        # The skip gives us the new position using modulo to wrap around the circle
        current_pos = (current_pos + skip) % len(data)

        extracted_num = data[current_pos]
        letter = letter_dict.get(extracted_num, "?")
        letter_result.append(letter)

    message = "".join(letter_result)
    print("\n--- MESSAGE EXTRACTED BY SKIPS ---")
    print(message)


if __name__ == "__main__":
    skip_extraction("beale_cipher1.txt", "dictionary_words_v2.csv")
