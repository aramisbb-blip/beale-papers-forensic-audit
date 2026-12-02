import csv
import sys


def final_grille_decipher(nums, letter_dict, seed):
    # Test variations of Skip 2 with different offsets
    for alph_off in [0, 1]:
        result = []
        current_key = seed
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        # Filter: Take only every second number (Skip 2)
        message_nums = nums[3::2]

        for n in message_nums:
            if n > 1320:
                result.append(" ")
                continue

            # Apply Subtraction with the -1 dictionary adjustment that worked earlier
            index = (n - current_key) - 1

            while index > 1320: index -= 1320
            while index < 1: index += 1320

            letter = letter_dict.get(index, "?")
            result.append(letter)

            # Slide: Key for the NEXT message character is this letter
            if letter in alphabet:
                current_key = alphabet.index(letter) + alph_off
            else:
                current_key = 1

        print(f"--- Final Grille (Seed {seed}, Alph Offset {alph_off}) ---")
        print(f"{''.join(result)}\n")


def run(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Test the two seeds that gave the best results: 71 and 194
    for s in [71, 194]:
        final_grille_decipher(numbers, letter_dict, s)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
