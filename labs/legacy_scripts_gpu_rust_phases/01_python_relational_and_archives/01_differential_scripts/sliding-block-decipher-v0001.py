import os
import sys


def block_decipher(txt_path):
    # --- GIANT KEY CONFIGURATION (Based on your research) ---
    # Use the previously identified 10-number key
    MASTER_KEY = [7, 18, 5, 12, 1, 10, 20, 15, 9, 11]  # Example 10-number key

    script_name = os.path.basename(__file__).replace('.py', '')
    output_dir = script_name
    output_file = os.path.join(output_dir, f"{script_name}.txt")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    blocks_data = []

    # --- PARSE THE BLOCKS FILE ---
    try:
        with open(txt_path, 'r') as f:
            for line in f:
                if "Block" in line:
                    # Extract numbers after the colons
                    parts = line.split(":")
                    if len(parts) > 2:
                        numbers_str = parts[2].strip().split()
                        nums = [int(n) for n in numbers_str]
                        blocks_data.append(nums)
                    else:
                        # Empty block
                        blocks_data.append([])
    except Exception as e:
        print(f"Error reading blocks: {e}")
        return

    # --- SLIDING DECIPHERING PROCESS ---
    final_result = []
    total_shift = 0

    with open(output_file, 'w') as f_out:
        f_out.write(f"--- SLIDING DECIPHER RESULT ---\n")
        f_out.write(f"Original Key: {MASTER_KEY}\n\n")

        for i, block in enumerate(blocks_data, 1):
            if not block:
                total_shift += 1
                msg = f"Block {i:02d}: [EMPTY BLOCK] -> Applying Shift +1 (Total: {total_shift})\n"
                f_out.write(msg)
                continue

            # Adjust the key according to the accumulated shift
            # Rotate the key: move leading elements to the end
            active_key = MASTER_KEY[total_shift % len(MASTER_KEY):] + \
                         MASTER_KEY[:total_shift % len(MASTER_KEY)]

            # Apply Subtraction Method (Cipher Number - Key = Letter)
            block_letters = []
            for j, cipher_num in enumerate(block):
                key_val = active_key[j % len(active_key)]
                # Apply modulo 26 to get letter (A=1, B=2...)
                letter_code = (cipher_num - key_val) % 26
                if letter_code == 0: letter_code = 26
                block_letters.append(chr(letter_code + 64))  # Convert to ASCII

            word = "".join(block_letters)
            f_out.write(f"Block {i:02d} (Key Offset {total_shift}): {word}\n")
            print(f"Block {i:02d} processed: {word[:10]}...")

    print(f"\n[+] Deciphering completed in /{output_file}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python sliding-block-decipher-v0001.py <blocks_file.txt>")
    else:
        block_decipher(sys.argv[1])
