import csv
import sys
import os


def apply_second_letter_autokey(nums, full_dictionary, seed, alph_off):
    result = []
    current_key = seed
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            continue

        index = (n - current_key)
        while index > 1320: index -= 1320
        while index < 1: index += 1320

        # OBTAIN THE FULL WORD
        word = full_dictionary.get(index, "?")

        # BEALE RULE: If the word has more than one letter, use the SECOND
        if len(word) > 1:
            letter = word[1].upper()
        else:
            letter = word[0].upper()

        result.append(letter)

        # UPDATE KEY
        if letter in alphabet:
            current_key = alphabet.index(letter) + alph_off
        else:
            current_key = 0

    return "".join(result)


def run_final(nums_file, dict_file, folder):
    if not os.path.exists(folder): os.makedirs(folder)

    # LOAD FULL DICTIONARY (Not only the initial letter)
    word_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Assume your CSV has a column named 'word'
            word_dict[int(row['index'])] = row['word']

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Test seed 71, which produced "STLTOU" (St. Louis)
    for s in [71, 194, 2]:
        text = apply_second_letter_autokey(numbers, word_dict, s, 1)
        print(f"[*] Seed {s} (2nd Letter): {text[:80]}...")
        with open(os.path.join(folder, f"second_letter_s{s}.txt"), "w") as f:
            f.write(text)


if __name__ == "__main__":
    run_final(sys.argv[1], sys.argv[2], sys.argv[3])
