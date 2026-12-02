import csv
import sys
import os


def apply_method_1822(nums, letter_dict, keys):
    result = []
    # The 1822 method suggests the slide is the position of the number
    # in the cipher sequence, subtracted from the original value.

    for i, n in enumerate(nums[3:]):
        if n > 1320:
            result.append(" ")
            continue

        # CYCLIC KEY OF 3 (Your first 3 numbers)
        s = keys[i % 3]

        # OPERATION: (Number - Key) - Position (i)
        index = (n - s) - (i + 1)

        # Circular wrap
        while index > 1320: index -= 1320
        while index < 1: index += 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

    return "".join(result)


def run_diagnostic_1822(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Use your 3 magic numbers: 71, 194, 38
    keys = [71, 194, 38]
    text = apply_method_1822(numbers, letter_dict, keys)

    print("--- METHOD 1822 RESULT (Subtraction and Linear Slide) ---")
    print(text)


if __name__ == "__main__":
    run_diagnostic_1822(sys.argv[1], sys.argv[2])
