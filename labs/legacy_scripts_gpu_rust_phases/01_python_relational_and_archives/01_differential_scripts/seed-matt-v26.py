import csv
import sys


def apply_corrected_autokey(nums, letter_dict, seed, dict_drift):
    result = []
    current_key = seed
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            current_key = seed
            continue

        # Apply Subtraction + Drift (the +-1, +-2... adjustment)
        index = (n - current_key) + dict_drift

        while index < 1: index += 1320
        while index > 1320: index -= 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

        if letter in alphabet:
            current_key = alphabet.index(letter) + 1
        else:
            current_key = seed

    return "".join(result)


def run_final(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Test seeds with drifts from -2 to +2
    for s in [194, 38]:
        for d in [-1, 0, 1]:
            text = apply_corrected_autokey(numbers, letter_dict, s, d)
            print(f"--- SEED {s} | DRIFT {d} ---")
            print(f"{text[:150]}\n")


if __name__ == "__main__":
    run_final(sys.argv[1], sys.argv[2])
