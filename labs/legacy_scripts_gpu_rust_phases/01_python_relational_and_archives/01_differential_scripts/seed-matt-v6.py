import csv
import sys


def apply_autokey(nums, letter_dict, seed):
    result = []
    # The initial key is the seed we pass in
    current_key = seed

    for n in nums:
        if n > 1320:
            result.append(" ")
            continue

        # Subtraction and sliding operation based on the previous letter/number
        index = (n - current_key)

        while index > 1320: index -= 1320
        while index < 1: index += 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

        # THE SLIDE: The key for the next number is the value of the current number
        current_key = n

    return "".join(result)


def run_autokey_bruteforce(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    print("Testing Autokey with seeds 1 to 100...")
    for s in range(1, 101):
        text = apply_autokey(numbers, letter_dict, s)
        # Quick filter: if common words appear
        if any(word in text for word in ["THE", "THAT", "AND", "GOLD", "WAS"]):
            print(f"--- SEED {s} (Possible match) ---")
            print(f"{text[:100]}\n")
        elif s % 20 == 0:
            print(f"Seed {s} tested...")


if __name__ == "__main__":
    run_autokey_bruteforce(sys.argv[1], sys.argv[2])
