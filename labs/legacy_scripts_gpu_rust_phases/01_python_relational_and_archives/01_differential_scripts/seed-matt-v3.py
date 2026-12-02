import csv
import sys


def test_nulls(nums, letter_dict, keys):
    # Test removing one of the 3 key positions to see if the text clears up
    for null_idx in range(3):
        text = []
        for i, n in enumerate(nums[3:]):
            if i % 3 == null_idx:
                # Treat this position as a space or skip it
                text.append(" ")
                continue

            s = keys[i % 3]
            index = (n - s)

            while index > 1320: index -= 1320
            while index < 1: index += 1320

            text.append(letter_dict.get(index, "?"))

        print(f"--- Null at Position {null_idx + 1} (Key {keys[null_idx]}) ---")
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
    test_nulls(numbers, letter_dict, keys)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
