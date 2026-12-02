import csv
import sys


def apply_index_sliding_subtraction(nums, letter_dict, keys):
    # Test subtracting the key and sliding the index by message position
    text = []
    # Use the first 3 as the key and start from the fourth
    for i, n in enumerate(nums[3:]):
        s = keys[i % 3]

        # OPERATION: (Number - Key) + Position
        # The '+ i' causes the lookup to "slide" through the dictionary
        index = (n - s) + i

        # Circular wrap 1-1320
        while index > 1320: index -= 1320
        while index < 1: index += 1320

        text.append(letter_dict.get(index, "?"))

    print(f"--- Subtraction with Index Slide (n - s + i) ---")
    print(f"{''.join(text)[:90]}...\n")

    # Variant 2: (Number - Key) - Position
    inv_text = []
    for i, n in enumerate(nums[3:]):
        s = keys[i % 3]
        index = (n - s) - i
        while index > 1320: index -= 1320
        while index < 1: index += 1320
        inv_text.append(letter_dict.get(index, "?"))

    print(f"--- Subtraction with Inverse Slide (n - s - i) ---")
    print(f"{''.join(inv_text)[:90]}...\n")


def run(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    if len(numbers) < 4: return
    keys = [numbers[0], numbers[1], numbers[2]]
    apply_index_sliding_subtraction(numbers, letter_dict, keys)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
