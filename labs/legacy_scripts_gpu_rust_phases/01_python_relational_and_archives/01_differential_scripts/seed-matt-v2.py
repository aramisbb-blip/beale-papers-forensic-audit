import csv
import sys


def refine_subtraction(nums, letter_dict, keys):
    # Test different constant "shifts" after subtraction
    offsets = [-2, -1, 0, 1, 2]

    for off in offsets:
        text = []
        for i, n in enumerate(nums[3:]):
            s = keys[i % 3]
            # OPERATION: Subtraction + Shift
            index = (n - s) + off

            # Circular wrap
            while index > 1320: index -= 1320
            while index < 1: index += 1320

            text.append(letter_dict.get(index, "?"))

        print(f"--- Subtraction with Shift ({off}) ---")
        print(f"{''.join(text)[:80]}...\n")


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
    refine_subtraction(numbers, letter_dict, keys)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
