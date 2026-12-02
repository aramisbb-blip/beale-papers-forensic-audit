import csv
import sys
import os


def apply_autokey(nums, letter_dict, seed):
    result = []
    current_key = seed

    for n in nums:
        if n > 1320:
            result.append(" ")
            current_key = n
            continue

        # Subtraction Algorithm (Autokey)
        index = (n - current_key)

        # Circular wrap 1-1320
        while index > 1320: index -= 1320
        while index < 1: index += 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

        # Current number n is the key for the next n
        current_key = n

    return "".join(result)


def run_autokey_diagnostic(nums_file, dict_file):
    letter_dict = {}
    if not os.path.exists(dict_file):
        print(f"Error: File {dict_file} does not exist")
        return

    # Load Dictionary
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    # Read Numbers
    if not os.path.exists(nums_file):
        print(f"Error: File {nums_file} does not exist")
        return

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    print("--- STARTING AUTOKEY DIAGNOSTIC ---")
    print("Testing seeds 1 to 100...\n")

    for s in range(1, 101):
        text = apply_autokey(numbers, letter_dict, s)

        # Manual formatting to avoid f-string issues
        sample = text[:70]
        print("Seed " + str(s).zfill(3) + ": " + sample + "...")

        # Detection of common English patterns
        if "THE" in text or "AND" in text or "THAT" in text or "WAS" in text:
            print("   [!] Language structure detected at seed " + str(s) + "!")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python script.py [numbers.txt] [dictionary.csv]")
    else:
        run_autokey_diagnostic(sys.argv[1], sys.argv[2])
