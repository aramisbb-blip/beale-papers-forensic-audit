import csv
import sys
import os


def test_variants(nums, letter_dict, keys):
    variants = {
        "Sum (n + s)": lambda n, s: n + s,
        "Subtraction (n - s)": lambda n, s: n - s,
        "Inverse (s - n)": lambda n, s: s - n,
        "Sum with Offset (n + s - 1)": lambda n, s: n + s - 1,
    }

    results = {}

    for name, op in variants.items():
        text = []
        for i, n in enumerate(nums[3:]):
            s = keys[i % 3]
            # Apply operation
            index = op(n, s)

            # Circular wrap 1-1320
            while index > 1320: index -= 1320
            while index < 1: index += 1320

            text.append(letter_dict.get(index, "?"))
        results[name] = "".join(text)

    return results


def run_full_diagnostic(nums_file, dict_file):
    # Load Dictionary
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    # Read Numbers
    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    if len(numbers) < 10: return

    keys = [numbers[0], numbers[1], numbers[2]]
    print(f"Testing variants with keys: {keys}\n")

    results = test_variants(numbers, letter_dict, keys)

    for name, text in results.items():
        print(f"--- {name} ---")
        print(f"{text[:75]}...\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python script.py [numbers.txt] [dictionary.csv]")
    else:
        run_full_diagnostic(sys.argv[1], sys.argv[2])
