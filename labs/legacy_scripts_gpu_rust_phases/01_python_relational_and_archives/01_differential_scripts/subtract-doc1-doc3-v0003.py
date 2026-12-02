import csv
import sys
import os


def run_interdocument_sliding(doc1_file, doc3_file, dict_file, output_dir):
    if not os.path.exists(output_dir): os.makedirs(output_dir)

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

    result = []
    # Use the 496 numbers of Document 1
    for i in range(len(nums1)):
        # THE METHOD: Book position is Doc1 minus Doc3
        # This is the literal "Sliding" between documents
        final_pos = (nums1[i] - nums3[i])

        # Wrap so it stays within the book range (1-1320)
        while final_pos < 1: final_pos += 1320

        letter = letter_dict.get(final_pos, "?")
        result.append(letter)

    final_text = "".join(result)
    print("--- RESULT: DYNAMIC SLIDING (DOC1 - DOC3) ---")
    print(final_text)

    out_path = os.path.join(output_dir, "result_sliding_1_3.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(final_text)


if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python script.py <doc1.txt> <doc3.txt> <dict.csv> <folder>")
    else:
        run_interdocument_sliding(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
