import os
import sys

def process_shift(input_file, shift=124):
    # 1. Configure folders and filenames
    script_name = os.path.basename(__file__).split('.')[0]
    output_dir = script_name
    output_file = os.path.join(output_dir, f"result_{os.path.basename(input_file)}")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Standard alphabet
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    
    try:
        with open(input_file, 'r') as f:
            content = f.read()
            # Extract numbers (assuming comma- or space-separated)
            numbers = content.replace(',', ' ').split()
            
        result = []
        
        for num_str in numbers:
            try:
                # Apply shift to the encrypted number
                original_num = int(num_str)
                # Apply shift of 124 and take modulo 26 to find the letter
                letter_index = (original_num + shift) % 26
                
                # In many older systems, 0 or 1 maps to 'A'
                # Adjust so the index falls within the alphabet range
                letter = alphabet[letter_index - 1]
                result.append(letter)
            except ValueError:
                continue # Ignore non-numeric tokens

        # Save result
        final_text = "".join(result)
        with open(output_file, 'w') as f_out:
            f_out.write(final_text)
            
        print("[✔] Processing completed.")
        print(f"[📂] Folder: {output_dir}")
        print(f"[📄] Result saved at: {output_file}")
        print(f"\nPreview (first 50 characters):\n{final_text[:50]}...")

    except FileNotFoundError:
        print(f"[✘] Error: File {input_file} not found")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cole_124_shift-v0001.py <document_3_file.txt>")
    else:
        process_shift(sys.argv[1])
