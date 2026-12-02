import csv
import sys


def apply_final_autokey(nums, letter_dict, seed):
    # Test with two alphabets: A=1 and A=0
    for alphabet_offset in [0, 1]:
        result = []
        current_key = seed
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        for n in nums[3:]:  # Skip header
            if n > 1320:
                result.append(" ")
                continue

            # Subtraction Operation
            index = (n - current_key)
            while index > 1320: index -= 1320
            while index < 1: index += 1320

            letter = letter_dict.get(index, "?")
            result.append(letter)

            # THE SLIDE: Use current letter as key for the next
            if letter in alphabet:
                # Test alphabetic value with the offset
                current_key = alphabet.index(letter) + alphabet_offset
            else:
                current_key = 0

        print(f"--- Attempt with Alphabet Offset {alphabet_offset} ---")
        print("".join(result)[:100] + "\n")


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
        text = apply_final_autokey(numbers, letter_dict, s)
        print(f"Seed {s}: {text[:80]}...")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
