import csv
import sys
import os


def run_document_subtraction(doc1_file, doc3_file, dict_file, output_dir):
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
    # Use the length of the shorter list to avoid errors
    for n1, n3 in zip(nums1, nums3):
        # OPERATION: Doc3 is the "Subtrahend" and Doc1 is the "Message"
        final_idx = (n1 - n3)

        # Circular wrap (1-1320)
        while final_idx < 1: final_idx += 1320
        while final_idx > 1320: final_idx -= 1320

        letter = letter_dict.get(final_idx, "?")
        result.append(letter)

    final_text = "".join(result)
    print("--- RESULT: DIRECT SUBTRACTION (DOC 1 - DOC 3) ---")
    print(final_text[:600] + "...")

    with open(os.path.join(output_dir, "result_doc_to_doc_subtraction.txt"), "w", encoding="utf-8") as f:
        f.write(final_text)


if __name__ == "__main__":
    run_document_subtraction(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
