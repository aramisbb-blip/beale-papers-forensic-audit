import csv
import sys
import os


def apply_skip_subtraction(nums, letter_dict, seed):
    # Test skipping every N positions to filter out noise
    for skip in [2, 3]:
        result = []
        current_key = seed

        for i, n in enumerate(nums[3:]):
            # If position does not match the skip rhythm, ignore it (null)
            if i % skip != 0:
                continue

            index = (n - current_key)
            while index > 1320: index -= 1320
            while index < 1: index += 1320

            letter = letter_dict.get(index, "?")
            result.append(letter)

            # The slide: the discovered letter is the key for the next skip
            alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            if letter in alphabet:
                current_key = alphabet.index(letter) + 1
            else:
                current_key = 1

        print(f"--- Skip {skip} Test (Seed {seed}) ---")
        print(f"{''.join(result)[:80]}\n")


def run_cleanup(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Use seed 71, which produced the cleanest "STLOU"
    apply_skip_subtraction(numbers, letter_dict, 71)


if __name__ == "__main__":
    run_cleanup(sys.argv[1], sys.argv[2])
