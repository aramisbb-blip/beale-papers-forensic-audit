import csv
import sys
import os


def process_running_key(nums_file, dict_file, out_file, initial_seed):
    dictionary = {}

    # 1. Load dictionary (index, word, init)
    if not os.path.exists(dict_file):
        print(f"Error: Dictionary '{dict_file}' not found")
        return

    try:
        with open(dict_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                dictionary[int(row['index'])] = row['init'].upper()
    except Exception as e:
        print(f"Error processing dictionary: {e}")
        return

    # 2. Read cipher numbers
    if not os.path.exists(nums_file):
        print(f"Error: File '{nums_file}' not found")
        return

    try:
        with open(nums_file, mode='r', encoding='utf-8') as f:
            raw_data = f.read().replace(',', ' ').replace('\n', ' ')
            numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]
    except Exception as e:
        print(f"Error reading numbers: {e}")
        return

    # 3. Running-Key Algorithm with Markers
    result = []
    current_shift = initial_seed

    for n in numbers:
        if n > 1320:
            # MARKER RESET: Number greater than 1320 becomes the new seed
            current_shift = n
            result.append(" ")  # Space to separate key blocks
            continue

        # Lookup logic: Current number + Accumulated shift
        lookup_idx = n + current_shift

        # Circular wrap within 1-1320 range
        while lookup_idx > 1320:
            lookup_idx -= 1320
        while lookup_idx < 1:
            lookup_idx += 1320

        letter = dictionary.get(lookup_idx, "?")
        result.append(letter)

        # Running key evolution (increment at each step)
        current_shift += 1

    # 4. Save result
    final_text = "".join(result)
    with open(out_file, mode='w', encoding='utf-8') as f:
        f.write(final_text)

    print(f"\n--- CONFIGURATION APPLIED ---")
    print(f"Cipher File:      {nums_file}")
    print(f"Initial Seed:     {initial_seed}")
    print(f"Output File:      {out_file}")
    print(f"\nSample: {final_text[:60]}...")


if __name__ == "__main__":
    # Parameter check: script.py cipher dict output seed
    if len(sys.argv) != 5:
        print("\nCorrect usage:")
        print("python script.py [cipher.txt] [dictionary.csv] [output_file.txt] [integer_seed]")
        print("\nExample:")
        print("python beale_tool.py numbers.txt dict.csv result.txt 115")
    else:
        try:
            in_file = sys.argv[1]
            dict_in = sys.argv[2]
            out_file = sys.argv[3]
            seed = int(sys.argv[4])

            process_running_key(in_file, dict_in, out_file, seed)
        except ValueError:
            print("Error: Seed value must be an integer.")
