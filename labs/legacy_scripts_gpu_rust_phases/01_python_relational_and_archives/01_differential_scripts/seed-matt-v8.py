import csv
import sys


def apply_alphabetic_autokey(nums, letter_dict, seed):
    result = []
    # Initial key is the seed
    current_key = seed

    # Letter-to-value mapping (A=1, B=2...) for the "slide"
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for n in nums:
        if n > 1320:
            result.append(" ")
            continue

        # 1. Subtract key (Subtraction)
        index = (n - current_key)
        while index > 1320: index -= 1320
        while index < 1: index += 1320

        # 2. Obtain the letter
        letter = letter_dict.get(index, "?")
        result.append(letter)

        # 3. THE SLIDE: The new key is the value of the obtained letter
        if letter in alphabet:
            current_key = alphabet.index(letter) + 1
        else:
            current_key = 1  # Default value if not a letter

    return "".join(result)


def run(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Test a seed that looks logical (such as the first one in your file: 71)
    for s in [71, 194, 38, 1, 2]:
        text = apply_alphabetic_autokey(numbers, letter_dict, s)
        print(f"Seed {s}: {text[:80]}...")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
