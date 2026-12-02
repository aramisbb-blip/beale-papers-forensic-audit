import csv
import sys


def apply_rollback_autokey(nums, letter_dict, seed):
    result = []
    # The first key is the seed (e.g., 71 or 194)
    current_key = seed
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            # In many cases, the space resets the key to the seed
            current_key = seed
            continue

        # 1. OPERATION: Number - Key
        index = (n - current_key)

        # Circular wrap 1-1320
        while index < 1: index += 1320
        while index > 1320: index -= 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

        # 2. THE SLIDE: The new key is the value of the obtained letter
        if letter in alphabet:
            # Use the alphabetic value (A=1, B=2...) as the slide
            current_key = alphabet.index(letter) + 1
        else:
            current_key = seed  # Default value

    return "".join(result)


def run_final(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Test the logical seeds from your results
    for s in [71, 194, 38]:
        text = apply_rollback_autokey(numbers, letter_dict, s)
        print(f"--- SEED {s}: ROLLBACK AUTOKEY ---")
        print(f"{text[:200]}\n")


if __name__ == "__main__":
    run_final(sys.argv[1], sys.argv[2])
