import csv
import sys
import os


def decipher_variants(nums, letter_dict, keys):
    methods = {
        "Linear+1": lambda p: p + 1,
        "Double": lambda p: 2 ** (p % 10),  # To avoid huge numbers
        "Fibonacci": lambda p: int(((1.618 ** p - (1 - 1.618) ** p) / 5 ** 0.5)),  # Approx
    }

    for name, func in methods.items():
        result = []
        block_pos = 0
        current_key_idx = 0

        for n in nums[3:]:
            if n > 1320:
                result.append(" ")
                block_pos = 0
                continue

            s = keys[current_key_idx % 3]

            # THE DYNAMIC SLIDE
            slide = func(block_pos)

            # Beaufort Operation: (Key - Number) - Slide
            index = (s - n) - slide

            while index > 1320: index -= 1320
            while index < 1: index += 1320

            result.append(letter_dict.get(index, "?"))
            block_pos += 1
            current_key_idx += 1

        print(f"--- VARIANT: {name} ---")
        print(f"{''.join(result)[:100]}...\n")


def run(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    decipher_variants(numbers, letter_dict, [71, 194, 38])


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
