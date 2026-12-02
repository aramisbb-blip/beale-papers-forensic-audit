import csv
import sys


def apply_alphabetic_slide(nums, letter_dict, keys):
    result = []
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    message_pos = 0

    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            message_pos = 0  # Reset in each block
            continue

        # 1. Key Subtraction
        s = keys[message_pos % 3]
        index = (n - s)
        while index > 1320: index -= 1320
        while index < 1: index += 1320

        original_letter = letter_dict.get(index, "?")

        # 2. The Slide: Shift the letter in the alphabet
        if original_letter in alphabet:
            alph_idx = alphabet.index(original_letter)
            # Subtract current position to "slide" back
            new_idx = (alph_idx - message_pos) % 26
            final_letter = alphabet[new_idx]
        else:
            final_letter = original_letter

        result.append(final_letter)
        message_pos += 1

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

    keys = [71, 194, 38]
    text = apply_alphabetic_slide(numbers, letter_dict, keys)

    print("--- RESULT: ALPHABETIC SLIDE ---")
    print(text)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
