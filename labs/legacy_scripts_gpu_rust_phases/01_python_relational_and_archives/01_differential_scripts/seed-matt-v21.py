import csv
import sys


def apply_direct_key_slide(nums, letter_dict, keys):
    result = []
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    # Test both slide directions
    for direction in [1, -1]:
        text = []
        key_idx = 0

        for n in nums[3:]:
            if n > 1320:
                text.append(" ")
                continue

            # 1. Base subtraction
            s = keys[key_idx % 3]
            index = (n - s)
            while index > 1320: index -= 1320
            while index < 1: index += 1320

            base_letter = letter_dict.get(index, "?")

            # 2. Slide by the key value (modulo 26)
            if base_letter in alphabet:
                alph_idx = alphabet.index(base_letter)
                # The slide is the key value s
                new_idx = (alph_idx + (direction * s)) % 26
                text.append(alphabet[new_idx])
            else:
                text.append(base_letter)

            key_idx += 1

        print(f"--- Slide Direction: {direction} ---")
        print(f"{''.join(text)[:150]}...\n")


def run(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    run_with_keys = [71, 194, 38]
    apply_direct_key_slide(numbers, letter_dict, run_with_keys)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
