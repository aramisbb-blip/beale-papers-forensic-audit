import os
import sys

def decipher_autokey(blocks_path):
    # Original 10-number GIANT KEY
    MASTER_KEY = [7, 18, 5, 12, 1, 10, 20, 15, 9, 11]
    
    script_name = os.path.basename(__file__).replace('.py', '')
    output_dir = script_name
    output_file = os.path.join(output_dir, f"{script_name}.txt")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    blocks_data = []
    
    # 1. Load blocks
    with open(blocks_path, 'r') as f:
        for line in f:
            if "Block" in line and ":" in line:
                parts = line.split(":")
                nums = [int(n) for n in parts[2].strip().split()] if len(parts) > 2 else []
                blocks_data.append(nums)

    # 2. Process with Autokey on long blocks
    with open(output_file, 'w') as f_out:
        f_out.write("--- AUTOKEY ANALYSIS V3 ---\n\n")
        
        for i, block in enumerate(blocks_data, 1):
            if not block:
                f_out.write(f"Block {i:02d}: [SKIPPED - EMPTY]\n")
                continue
            
            # If the block is long (>100), apply Autokey (use the 1st number as offset)
            if len(block) > 100:
                auto_offset = block[0] % len(MASTER_KEY)
                data_to_decipher = block[1:] # Skip the first number (it is the key)
                f_out.write(f"Block {i:02d}: Applying Autokey Offset {auto_offset}\n")
            else:
                auto_offset = 0
                data_to_decipher = block
            
            # Rotate key according to the detected offset
            active_key = MASTER_KEY[auto_offset:] + MASTER_KEY[:auto_offset]
            
            letters = []
            for j, num in enumerate(data_to_decipher):
                # Subtraction and Modulo 26
                val = (num - active_key[j % len(active_key)]) % 26
                if val == 0: val = 26
                letters.append(chr(val + 64))
            
            f_out.write(f"RESULT: {''.join(letters)}\n\n")

    print(f"[+] Autokey analysis completed in {output_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python autokey_decipher_v3.py <segmenter-v0002.txt>")
    else:
        decipher_autokey(sys.argv[1])
