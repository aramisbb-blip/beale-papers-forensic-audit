import csv
import sys
import os


def apply_internal_key_algorithm(nums_file, dict_file, out_file):
    # 1. Load Dictionary
    dictionary = {}
    if not os.path.exists(dict_file):
        print(f"Error: {dict_file} not found")
        return

    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            dictionary[int(row['index'])] = row['init'].upper()

    # 2. Read Numbers
    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    if len(numbers) < 4:
        print("Error: File is too short to contain a triple key and message.")
        return

    # 3. EXTRACT THE KEY (The first 3 numbers)
    s1 = numbers[0]
    s2 = numbers[1]
    s3 = numbers[2]
    keys = [s1, s2, s3]

    print(f"Keys detected in header: s1={s1}, s2={s2}, s3={s3}")

    # 4. DECIPHER (Starting from the fourth number)
    result = []
    # Use enumerate starting from index 3 (the fourth number)
    for i, n in enumerate(numbers[3:]):
        if n > 1320:
            result.append(" ")  # Space marker
            continue

        # Apply the cyclic key based on relative position in the message
        shift = keys[i % 3]

        lookup_idx = n + shift

        # Circular wrap 1-1320
        while lookup_idx > 1320: lookup_idx -= 1320
        while lookup_idx < 1: lookup_idx += 1320

        letter = dictionary.get(lookup_idx, "?")
        result.append(letter)

    # 5. Output
    final_text = "".join(result)
    with open(out_file, mode='w', encoding='utf-8') as f:
        f.write(final_text)

    print(f"\n--- DECIPHERING COMPLETED ---")
    print(f"Extracted message: {final_text[:100]}...")
    print(f"File saved to: {out_file}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python script.py [numbers.txt] [dictionary.csv] [result.txt]")
    else:
        apply_internal_key_algorithm(sys.argv[1], sys.argv[2], sys.argv[3])
