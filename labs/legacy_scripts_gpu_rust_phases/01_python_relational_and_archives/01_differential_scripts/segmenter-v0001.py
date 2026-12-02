import os
import sys


def process_document(file_path):
    # Name and Folder Configuration
    script_name = os.path.basename(__file__).replace('.py', '')
    output_dir = script_name
    output_file = os.path.join(output_dir, f"{script_name}.txt")

    # Create output folder if it does not exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    try:
        with open(file_path, 'r') as f:
            # Read file and clean non-numeric characters
            content = f.read().replace(',', ' ').split()
            numbers = [int(n) for n in content if n.isdigit()]
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    # Segmentation Theory: Markers > 1320
    THRESHOLD = 1320
    blocks = []
    current_block = []

    for num in numbers:
        if num > THRESHOLD:
            if current_block:
                blocks.append(current_block)
                current_block = []
        else:
            current_block.append(num)

    if current_block:
        blocks.append(current_block)

    # Write results to the new .txt file
    with open(output_file, 'w') as f_out:
        f_out.write(f"--- SEGMENTATION RESULT: {script_name} ---\n")
        f_out.write(f"Analyzed file: {file_path}\n")
        f_out.write(f"Total blocks found: {len(blocks)}\n")
        f_out.write("-" * 50 + "\n")

        for i, block in enumerate(blocks, 1):
            line = f"Block {i:02d} ({len(block)} numbers): " + " ".join(map(str, block)) + "\n"
            f_out.write(line)

    # Console summary
    print(f"\n[+] Processing completed.")
    print(f"[+] Created folder: /{output_dir}")
    print(f"[+] Generated file: {output_file}")
    print(f"[+] Total blocks: {len(blocks)}")

    print("\n--- BLOCK DETAILS ---")
    for i, block in enumerate(blocks, 1):
        print(f"Block {i:02d}: {len(block)} numbers")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python segmenter-v0001.py <cipher_file.txt>")
    else:
        process_document(sys.argv[1])
