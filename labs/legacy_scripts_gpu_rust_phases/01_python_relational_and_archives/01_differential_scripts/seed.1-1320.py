import csv
import sys
import os


def apply_algorithm(numbers, dictionary, initial_seed):
    result = []
    current_shift = initial_seed
    for n in numbers:
        if n > 1320:
            current_shift = n
            result.append(" ")
            continue
        index = (n + current_shift)
        while index > 1320: index -= 1320
        letter = dictionary.get(index, "?")
        result.append(letter)
        current_shift += n
    return "".join(result)


def beale_brute_force(nums_file, dict_file, output_dir):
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

    print(f"Starting search across 1320 seeds...")

    # 3. Iterate Seeds
    for seed in range(1, 1321):
        text = apply_algorithm(numbers, dictionary, seed)

        # SIMPLE READABILITY FILTER:
        # Count vowels. In English/Spanish they are typically around 35-45%
        vowels = sum(1 for c in text if c in "AEIOU")
        vowel_pct = (vowels / len(text)) * 100 if len(text) > 0 else 0

        # If the text appears to have language structure (logical vowel placement)
        if 30 < vowel_pct < 50:
            out_path = os.path.join(output_dir, f"seed_{seed}.txt")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(f"SEED: {seed}\n")
                f.write(f"VOWEL PERCENTAGE: {vowel_pct:.2f}%\n")
                f.write("-" * 20 + "\n")
                f.write(text)

            if "BEALE" in text or "GOLD" in text:
                print(f"[!] POTENTIAL FINDING! Seed {seed} saved (Keyword detected).")

    print(f"Analysis completed. Check folder '{output_dir}' to view readable results.")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python script.py [numbers.txt] [dict.csv] [results_folder]")
    else:
        beale_brute_force(sys.argv[1], sys.argv[2], sys.argv[3])
