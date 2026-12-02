import csv
import sys


def apply_circular_slide(nums, letter_dict, keys):
    result = []
    key_idx = 0

    # Test whether the slide is position i,
    # bounded by the current key value (modulo s)
    for i, n in enumerate(nums[3:]):
        if n > 1320:
            result.append(" ")
            continue

        s = keys[key_idx % 3]

        # OPERATION: Key Subtraction and Slide (i)
        # Use % 1320 so it is instantaneous and avoids loops
        slide = i + 1
        index = (n - s - slide) % 1320
        if index == 0: index = 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)
        key_idx += 1

    return "".join(result)


def run_clean(nums_file, dict_file):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    # Test with the original keys
    keys = [71, 194, 38]
    text = apply_circular_slide(numbers, letter_dict, keys)

    print("--- OPTIMIZED RESULT: SUBTRACTION AND SLIDE ---")
    print(text)


if __name__ == "__main__":
    run_clean(sys.argv[1], sys.argv[2])
