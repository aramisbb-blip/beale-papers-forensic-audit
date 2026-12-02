import csv
import sys
import os


def apply_master_autokey(nums, letter_dict, seed, alphabet_offset):
    result = []
    current_key = seed
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    # Process from the fourth number (assuming the first 3 are the key)
    # i is not needed because the key is dynamic based on the previous letter
    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            continue

        # OPERATION: Subtract the dynamic key
        index = (n - current_key)

        # Circular wrap 1-1320
        while index > 1320: index -= 1320
        while index < 1: index += 1320

        letter = letter_dict.get(index, "?")
        result.append(letter)

        # THE SLIDE: The current letter determines the next key
        if letter in alphabet:
            # Test whether A=0 (offset 0) or A=1 (offset 1)
            current_key = alphabet.index(letter) + alphabet_offset
        else:
            current_key = 0

    return "".join(result)


def process_all(nums_file, dict_file, output_dir):
    # 1. Create folder if it does not exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"[*] Folder '{output_dir}' created.")

    # 2. Load Dictionary
    letter_dict = {}
    try:
        with open(dict_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                letter_dict[int(row['index'])] = row['init'].upper()
    except Exception as e:
        print(f"[!] Error loading dictionary: {e}")
        return

    # 3. Read Numbers
    try:
        with open(nums_file, mode='r', encoding='utf-8') as f:
            raw_data = f.read().replace(',', ' ').replace('\n', ' ')
            numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]
    except Exception as e:
        print(f"[!] Error reading numbers: {e}")
        return

    if len(numbers) < 4:
        print("[!] Numbers file is too short.")
        return

    # Use the seeds detected in your previous analysis
    seeds_to_test = [71, 194, 38, 1, 2]
    offsets = [0, 1]

    print(f"[*] Processing {len(numbers)} numbers...")

    for s in seeds_to_test:
        for off in offsets:
            final_text = apply_master_autokey(numbers, letter_dict, s, off)

            filename = f"result_s{s}_off{off}.txt"
            full_path = os.path.join(output_dir, filename)

            with open(full_path, "w", encoding="utf-8") as f:
                f.write(f"CONFIGURATION\nInitial Seed: {s}\nAlphabet Offset: {off}\n")
                f.write("-" * 30 + "\n")
                f.write(final_text)

            print(f"[+] Generated: {filename} | Start: {final_text[:50]}...")

    print(f"\n[OK] Process finished. Check folder: {output_dir}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("\nCORRECT USAGE:")
        print("python script.py [numbers.txt] [dictionary.csv] [dest_folder]")
    else:
        process_all(sys.argv[1], sys.argv[2], sys.argv[3])
