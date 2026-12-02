import csv
import sys
import os


def apply_pro_autokey(nums, letter_dict, seed, alph_off, dict_off):
    result = []
    current_key = seed
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            # IMPORTANT: In some systems, a space does not change the key
            continue

        # 1. Subtraction Operation + Dictionary Adjustment (dict_off)
        index = (n - current_key) + dict_off

        while index > 1320: index -= 1320
        while index < 1: index += 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

        # 2. The Alphabetic Slide
        if letter in alphabet:
            current_key = alphabet.index(letter) + alph_off
        # If not a letter, keep previous key or use 0

    return "".join(result)


def process_final(nums_file, dict_file, folder):
    if not os.path.exists(folder): os.makedirs(folder)

    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Test the most successful range according to your results
    seeds = [194, 2, 71]
    # Test dictionary adjustments to clean repeated letters (T, B, etc.)
    for s in seeds:
        for d_off in [-1, 0, 1]:
            text = apply_pro_autokey(numbers, letter_dict, s, 1, d_off)
            filename = f"improved_s{s}_doff{d_off}.txt"
            with open(os.path.join(folder, filename), "w") as f:
                f.write(text)
            print(f"[*] Analyzed: {filename} | {text[:60]}...")


if __name__ == "__main__":
    process_final(sys.argv[1], sys.argv[2], sys.argv[3])
