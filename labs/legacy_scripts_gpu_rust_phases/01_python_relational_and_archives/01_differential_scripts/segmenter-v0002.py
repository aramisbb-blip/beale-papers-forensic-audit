import os
import sys


def process_document_v2(file_path):
    # Name and Folder Configuration
    script_name = os.path.basename(__file__).replace('.py', '')
    output_dir = script_name
    output_file = os.path.join(output_dir, f"{script_name}.txt")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    try:
        with open(file_path, 'r') as f:
            # Strip commas and newlines to extract numbers only
            content = f.read().replace(',', ' ').split()
            numbers = [int(n) for n in content if n.isdigit()]
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    THRESHOLD = 1320
    blocks = []
    current_block = []

    for num in numbers:
        if num > THRESHOLD:
            # Whenever a marker is found, save what we have so far
            # (even if empty, to preserve the 11-block structure)
            blocks.append(current_block)
            current_block = []
        else:
            current_block.append(num)

    # Always append the last block (the 5th finger of the hand)
    blocks.append(current_block)

    # Write results
    with open(output_file, 'w') as f_out:
        f_out.write(f"--- SEGMENTATION ANALYSIS V2: {script_name} ---\n")
        f_out.write(f"Based on the 10-marker theory (>1320)\n")
        f_out.write(f"Total blocks detected: {len(blocks)}\n")
        f_out.write("-" * 50 + "\n")

        for i, block in enumerate(blocks, 1):
            count = len(block)
            content_str = " ".join(map(str, block))
            f_out.write(f"Block {i:02d} (Count: {count}): {content_str}\n")

    print(f"\n[+] V2 processing completed.")
    print(f"[+] Generated file: {output_file}")
    print(f"[+] Total blocks found: {len(blocks)}")

    for i, block in enumerate(blocks, 1):
        print(f"Block {i:02d}: {len(block)} numbers")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python segmenter-v0002.py <file.txt>")
    else:
        process_document_v2(sys.argv[1])
