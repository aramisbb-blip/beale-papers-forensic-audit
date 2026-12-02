from pathlib import Path
import os

def filter_cipher_1320(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"File not found: {input_path}")
        return
    
    with open(input_path, 'r') as f:
        content = f.read()
    
    # Numbers are separated by commas
    parts = [p.strip() for p in content.split(',') if p.strip()]
    
    filtered_parts = []
    removed_count = 0
    
    for part in parts:
        try:
            num = int(part)
            if num <= 1320:
                filtered_parts.append(str(num))
            else:
                removed_count += 1
        except ValueError:
            print(f"Warning: Non-numeric part found: {part}")
    
    new_content = ','.join(filtered_parts)
    
    with open(output_path, 'w') as f:
        f.write(new_content)
    
    print(f"Filtered {input_path} -> {output_path}")
    print(f"Removed {removed_count} numbers greater than 1320.")
    print(f"Original items: {len(parts)}, Final items: {len(filtered_parts)}")

base_dir = str(Path(__file__).resolve().parents[2] / "data/curated")
input_file = os.path.join(base_dir, "beale_cipher1.txt")
output_file = os.path.join(base_dir, "beale_cipher1_filtered_1320.txt")

filter_cipher_1320(input_file, output_file)
