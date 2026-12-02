import csv
import sys
import os


def apply_beale_rollback(nums, letter_dict, keys):
    result = []
    accumulator = 0
    key_idx = 0

    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            accumulator = 0  # Block reset
            continue

        current_s = keys[key_idx % 3]
        # The slide accumulates but stays within the book range
        accumulator = (accumulator + current_s) % 1320

        # OPERATION: Number - Current Key - Accumulated Rollback
        index = (n - current_s - accumulator)

        # Circular wrap
        while index < 1: index += 1320
        while index > 1320: index -= 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)
        key_idx += 1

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

    keys = [71, 194, 38]
    text = apply_beale_rollback(numbers, letter_dict, keys)

    print("--- RESULT: SUBTRACTION AND CUMULATIVE ROLLBACK ---")
    print(text)


if __name__ == "__main__":
    run_final(sys.argv[1], sys.argv[2])
