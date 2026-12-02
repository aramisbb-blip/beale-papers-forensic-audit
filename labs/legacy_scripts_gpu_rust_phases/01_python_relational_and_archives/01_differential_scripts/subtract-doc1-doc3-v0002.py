import csv
import sys
import os


def run_interdocument_decipher(doc1_file, doc3_file, dict_file, output_dir):
    if not os.path.exists(output_dir): os.makedirs(output_dir)

    # 1. Load Dictionary
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    def read_numbers(filepath):
        with open(filepath, mode='r', encoding='utf-8') as f:
            raw = f.read().replace(',', ' ').replace('\n', ' ')
            return [int(n) for n in raw.split() if n.strip().isdigit()]

    nums1 = read_numbers(doc1_file)
    nums3 = read_numbers(doc3_file)

    # 2. Subtraction Operation (Up to Doc 1 limit: 496)
    message_result = []
    for i in range(len(nums1)):
        # Subtract Doc 3 value from Doc 1
        final_idx = (nums1[i] - nums3[i])

        # Circular wrap 1-1320
        while final_idx < 1: final_idx += 1320
        while final_idx > 1320: final_idx -= 1320

        message_result.append(letter_dict.get(final_idx, "?"))

    # 3. Remainder Analysis (The last 116 numbers of Doc 3)
    remainder = nums3[len(nums1):]

    # 4. Display Results
    final_text = "".join(message_result)
    print("--- RESULT: DOC 1 - DOC 3 SUBTRACTION (496 CHARACTERS) ---")
    print(final_text)
    print("\n--- REMAINDER ANALYSIS (116 LEFTOVER NUMBERS) ---")
    print(f"First numbers of remainder: {remainder[:10]}...")

    # Check if the seeds (71, 194, 38) appear in the remainder
    for seed in [71, 194, 38]:
        if seed in remainder:
            print(f"[!] ALERT: Seed {seed} is found in the remainder of Document 3.")

    # 5. Save
    out_path = os.path.join(output_dir, "interdocument_deciphered.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(final_text + "\n\nRemainder:\n" + str(remainder))


if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python script.py <doc1.txt> <doc3.txt> <dict.csv> <folder>")
    else:
        run_interdocument_decipher(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
