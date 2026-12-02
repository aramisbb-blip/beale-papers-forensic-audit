import csv
import sys
import os


def apply_triple_algorithm(numbers, dictionary, s1, s2, s3):
    result = []
    # Use a list of seeds for the first three positions
    seeds = [s1, s2, s3]

    # Inherited initial shift
    current_shift = s1

    for i, n in enumerate(numbers):
        if n > 1320:
            current_shift = n  # Reset on marker
            result.append(" ")
            continue

        # If within the initial key range (first 3)
        if i < 3:
            current_shift = seeds[i]

        index = (n + current_shift)
        while index > 1320: index -= 1320

        letter = dictionary.get(index, "?")
        result.append(letter)

        # Dynamic update: Previous seed + current value
        current_shift += n

    return "".join(result)


def triple_search(nums_file, dict_file, output_dir):
    # 1. Load Dictionary and Init
    dictionary = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            dictionary[int(row['index'])] = row['init'].upper()

    # 2. Read Numbers
    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 3. Smart Brute Force
    # To avoid millions of files, fix s2 and s3 based on
    # common shifts or search for specific patterns.
    print("Starting search for triple combinations...")

    # Example: Test variations where seeds are related to each other
    for s1 in range(1, 1321):
        # Here you can adjust the range for s2 and s3 if you have hypotheses
        # For now, test s1 with s2 and s3 at fixed steps to look for 'convergence'
        s2 = (s1 + numbers[0]) % 1320
        s3 = (s2 + numbers[1]) % 1320

        text = apply_triple_algorithm(numbers, dictionary, s1, s2, s3)

        # Quality filter (Search for 'BEALE', 'RICHMOND', 'STLOUIS', 'GOLD')
        if any(word in text for word in ["BEALE", "GOLD", "TREASURE", "LYNCHBURG", "RICHMOND"]):
            with open(os.path.join(output_dir, f"triple_{s1}.txt"), "w") as f:
                f.write(f"Seeds: {s1}, {s2}, {s3}\n{text}")
            print(f"[!] Keyword found with initial seed {s1}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python script.py [nums.txt] [dict.csv] [folder]")
    else:
        triple_search(sys.argv[1], sys.argv[2], sys.argv[3])
