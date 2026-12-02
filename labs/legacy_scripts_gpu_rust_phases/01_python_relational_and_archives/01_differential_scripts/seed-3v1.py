import csv
import sys
import os


def apply_cyclic_algorithm(numbers, dictionary, s1, s2, s3):
    result = []
    seeds = [s1, s2, s3]

    for i, n in enumerate(numbers):
        if n > 1320:
            result.append(" ")
            continue

        # CYCLIC KEY: The first number uses s1, the second s2, the third s3,
        # the fourth goes back to s1, and so on.
        shift = seeds[i % 3]

        lookup_idx = n + shift

        while lookup_idx > 1320: lookup_idx -= 1320
        while lookup_idx < 1: lookup_idx += 1320

        letter = dictionary.get(lookup_idx, "?")
        result.append(letter)

    return "".join(result)


def cyclic_brute_force(nums_file, dict_file, output_dir):
    # Load Dictionary
    dictionary = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            dictionary[int(row['index'])] = row['init'].upper()

    # Read Numbers
    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    if not os.path.exists(output_dir): os.makedirs(output_dir)

    # Test combinations where s1, s2, and s3 are different
    # For the initial test, vary s1 and keep s2, s3 fixed relative to it
    for s1 in range(1, 101):
        # Try a pattern: s1, s1+1, s1+2
        text = apply_cyclic_algorithm(numbers, dictionary, s1, s1 + 1, s1 + 2)

        filename = os.path.join(output_dir, f"seed_cycle_{s1}.txt")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    cyclic_brute_force(sys.argv[1], sys.argv[2], sys.argv[3])
