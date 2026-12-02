import csv
import sys


def apply_progressive_shift(nums, letter_dict, keys):
    # Test two variants: progressive addition and progressive subtraction of the index
    for direction in [1, -1]:
        text = []
        # Skip the first 3 numbers, which are the key
        for i, n in enumerate(nums[3:]):
            s = keys[i % 3]

            # OPERATION: Key subtraction + Shift by position (i)
            # The shift is 'i' (0, 1, 2, 3...)
            index = (n - s) + (direction * i)

            # Circular wrap 1-1320
            while index > 1320: index -= 1320
            while index < 1: index += 1320

            text.append(letter_dict.get(index, "?"))

        kind = "Progressive Addition" if direction == 1 else "Progressive Subtraction"
        print(f"--- {kind} (+/- i) ---")
        print(f"{''.join(text)[:90]}...\n")


def run(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    keys = [numbers[0], numbers[1], numbers[2]]
    apply_progressive_shift(numbers, letter_dict, keys)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
