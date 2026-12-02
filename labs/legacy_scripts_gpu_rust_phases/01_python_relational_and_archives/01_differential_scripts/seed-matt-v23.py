import csv
import sys
import os


def apply_cumulative_slide(nums, letter_dict, keys, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    result = []
    accumulated_slide = 0
    key_idx = 0

    for n in nums[3:]:
        if n > 1320:
            result.append(" ")
            # In many systems, the space marker resets the accumulator
            accumulated_slide = 0
            continue

        # 1. Obtain the current key
        current_s = keys[key_idx % 3]

        # 2. The SLIDE is the sum of the keys so far
        accumulated_slide += current_s

        # 3. OPERATION: Number - Accumulated Slide
        index = (n - accumulated_slide)

        # Circular wrap 1-1320
        index = (index - 1) % 1320 + 1

        letter = letter_dict.get(index, "?")
        result.append(letter)
        key_idx += 1

    final_text = "".join(result)

    filename = "final_cumulative_result.txt"
    with open(os.path.join(output_dir, filename), "w", encoding="utf-8") as f:
        f.write(final_text)

    print("--- RESULT: CUMULATIVE SLIDE ---")
    print(f"{final_text[:200]}...")


def run_final(nums_file, dict_file, folder):
    letter_dict = {}
    with open(dict_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            letter_dict[int(row['index'])] = row['init'].upper()

    with open(nums_file, mode='r', encoding='utf-8') as f:
        raw_data = f.read().replace(',', ' ').replace('\n', ' ')
        numbers = [int(n) for n in raw_data.split() if n.strip().isdigit()]

    keys = [71, 194, 38]
    apply_cumulative_slide(numbers, letter_dict, keys, folder)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python script.py numbers.txt dictionary.csv output_folder")
    else:
        run_final(sys.argv[1], sys.argv[2], sys.argv[3])
