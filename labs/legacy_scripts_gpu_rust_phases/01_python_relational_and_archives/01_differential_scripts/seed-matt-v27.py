import csv
import sys
import os


def apply_ciphered_autokey(nums, letter_dict, seed, drift):
    result = []
    # The key is the previous number in the message (scaled to the alphabet)
    current_key = seed

    for i, n in enumerate(nums[3:]):
        if n > 1320:
            result.append(" ")
            continue

        # OPERATION: (Current Number - Previous Number Key) + Drift
        index = (n - current_key) + drift

        while index < 1: index += 1320
        while index > 1320: index -= 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

        # KEY FOR THE NEXT: The value of the current number (modulo 26 or 100)
        # Test the alphabetic value of the current number
        current_key = (n % 26) + 1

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

    # Test seeds with drift -1, which gave "GTLTOUHT" (St. Louis)
    for s in [194, 71, 38]:
        text = apply_ciphered_autokey(numbers, letter_dict, s, -1)
        print(f"--- SEED {s} | CIPHERED AUTOKEY ---")
        print(f"{text[:150]}\n")


if __name__ == "__main__":
    run_final(sys.argv[1], sys.argv[2])
