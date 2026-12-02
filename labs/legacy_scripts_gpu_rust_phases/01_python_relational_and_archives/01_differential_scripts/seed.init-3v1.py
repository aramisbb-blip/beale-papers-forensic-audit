import csv
import sys
import os


def apply_attenuated_algorithm(numbers, dictionary, s1, s2, s3):
    result = []
    seeds = [s1, s2, s3]
    # Start with the first seed
    current_shift = s1

    for i, n in enumerate(numbers):
        if n > 1320:
            current_shift = n  # Reset marker
            result.append(" ")
            continue

        # For the first 3 positions, use the parameter seeds
        if i < 3:
            current_shift = seeds[i]

        # Index calculation
        lookup_idx = n + current_shift
        while lookup_idx > 1320: lookup_idx -= 1320
        while lookup_idx < 1: lookup_idx += 1320

        letter = dictionary.get(lookup_idx, "?")
        result.append(letter)

        # ATTENUATED UPDATE:
        # Instead of adding the full 'n', add (n % 26) so the shift
        # moves alphabetically and does not break the sequence as quickly.
        current_shift += (n % 26) + 1

    return "".join(result)


def advanced_brute_force(nums_file, dict_file, output_dir):
    # 1. Load Dictionary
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

    print("Starting advanced search (Attenuation + Triple Seed)...")

    # 3. Combinatorial search of the first 3 seeds
    # To avoid generating billions of files, test s1 and related s2/s3
    for s1 in range(1, 1321):
        # Hypothesis: s2 and s3 derive from s1 (common linear relation in old ciphers)
        s2 = (s1 + 1) % 1320
        s3 = (s2 + 1) % 1320

        text = apply_attenuated_algorithm(numbers, dictionary, s1, s2, s3)

        # Improved language filter
        vowels = sum(1 for c in text if c in "AEIOU")
        if len(text) > 0 and 35 < (vowels / len(text) * 100) < 45:
            # Save only if research keywords are detected
            if any(w in text for w in ["GOLD", "BEALE", "SILVER", "COAST", "NORTH", "EAST", "SOUTH"]):
                filename = os.path.join(output_dir, f"success_seed_{s1}.txt")
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(f"SEEDS: {s1}, {s2}, {s3}\n\n{text}")
                print(f"[!] Potential finding at seed {s1}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python script.py [numbers.txt] [dict.csv] [output_folder]")
    else:
        advanced_brute_force(sys.argv[1], sys.argv[2], sys.argv[3])
