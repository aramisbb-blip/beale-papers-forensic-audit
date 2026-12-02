import csv
import sys


def apply_pointer_shift(nums, letter_dict, keys):
    # Test both index shift directions
    for direction in [1, -1]:
        result = []
        key_idx = 0

        for i, n in enumerate(nums[3:]):
            if n > 1320:
                result.append(" ")
                continue

            s = keys[key_idx % 3]

            # OPERATION: The index slides according to position i
            # Index = (Number - Key) + (Direction * Position)
            index = (n - s) + (direction * (i + 1))

            # Circular wrap 1-1320
            index = (index - 1) % 1320 + 1

            letter = letter_dict.get(index, "?")
            result.append(letter)
            key_idx += 1

        print(f"--- Pointer Shift (Direction {direction}) ---")
        print(f"{''.join(result)[:150]}...\n")


def run(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    keys = [71, 194, 38]
    apply_pointer_shift(numbers, letter_dict, keys)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
