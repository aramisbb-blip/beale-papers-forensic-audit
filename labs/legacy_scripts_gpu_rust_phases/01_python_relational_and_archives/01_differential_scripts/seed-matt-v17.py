import csv
import sys


def apply_beaufort_blocks_method(nums, letter_dict, keys):
    result = []
    block_pos = 0

    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            block_pos = 0  # Block reset
            continue

        s = keys[block_pos % 3]

        # BEAUFORT OPERATION: (Key - Number) - Position
        # This is the mathematical inverse of the previous method
        index = (s - n) - block_pos

        # Circular wrap 1-1320
        while index > 1320: index -= 1320
        while index < 1: index += 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

        block_pos += 1

    return "".join(result)


def run_beaufort(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    keys = [71, 194, 38]
    text = apply_beaufort_blocks_method(numbers, letter_dict, keys)

    print("--- RESULT: BEAUFORT METHOD WITH RESET ---")
    print(text)


if __name__ == "__main__":
    run_beaufort(sys.argv[1], sys.argv[2])
