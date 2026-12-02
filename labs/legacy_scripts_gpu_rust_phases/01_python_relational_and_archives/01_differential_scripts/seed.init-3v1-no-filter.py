import csv
import sys
import os


def apply_attenuated_algorithm(numbers, dictionary, s1, s2, s3):
    result = []
    seeds = [s1, s2, s3]
    current_shift = s1

    for i, n in enumerate(numbers):
        # Reset marker
        if n > 1320:
            current_shift = n
            result.append(" ")
            continue

        # Apply triple seeds at startup
        if i < 3:
            current_shift = seeds[i]

        lookup_idx = n + current_shift

        # Strict circular wrap
        while lookup_idx > 1320: lookup_idx -= 1320
        while lookup_idx < 1: lookup_idx += 1320

        letter = dictionary.get(lookup_idx, "?")
        result.append(letter)

        # Update: Use a small step so it does not converge too quickly
        current_shift += (n % 26) + 1

    return "".join(result)


def diagnostic_brute_force(nums_file, dict_file, output_dir):
    # 1. Load Dictionary
    dictionary = {}
    try:
        with open(dict_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                dictionary[int(row['index'])] = row['init'].upper()
    except Exception as e:
        print(f"Error loading dictionary: {e}")
        return

    # 2. Read Numbers
    try:
        with open(nums_file, mode='r', encoding='utf-8') as f:
            raw_data = f.read().replace(',', ' ').replace('\n', ' ')
            numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]
    except Exception as e:
        print(f"Error loading numbers: {e}")
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print(f"Starting diagnostic for {len(numbers)} numbers...")

    # 3. Brute Force (Reduced sample for quick validation)
    # Test the first 100 seeds to check file generation
    for s1 in range(1, 101):
        s2 = (s1 + 1) % 1320
        s3 = (s2 + 1) % 1320

        text = apply_attenuated_algorithm(numbers, dictionary, s1, s2, s3)

        # VOWEL AND KEYWORD FILTER REMOVED
        # Save EVERYTHING to see what is produced
        filename = os.path.join(output_dir, f"diag_seed_{s1}.txt")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"SEEDS: {s1}, {s2}, {s3}\n\n{text}")

        if s1 % 20 == 0:
            print(f"Processed {s1} seeds...")

    print(f"\n--- PROCESS FINISHED ---")
    print(f"Check folder '{output_dir}'. You should have 100 files now.")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python script.py [numbers.txt] [dict.csv] [output_folder]")
    else:
        diagnostic_brute_force(sys.argv[1], sys.argv[2], sys.argv[3])
