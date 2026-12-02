from pathlib import Path
import os

def explode_markers_pairs(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"File not found: {input_path}")
        return
    
    with open(input_path, 'r') as f:
        content = f.read()
    
    parts = [p.strip() for p in content.split(',') if p.strip()]
    exploded_parts = []
    exploded_count = 0
    
    for part in parts:
        try:
            num_val = int(part)
            if num_val > 1320:
                # Explode the 4-digit number into pairs of digits
                s_num = str(num_val)
                # Ensure it's treated as at least 4 digits if needed, 
                # but all C1 markers are 4 digits.
                pair1 = int(s_num[:2])
                pair2 = int(s_num[2:])
                exploded_parts.append(str(pair1))
                exploded_parts.append(str(pair2))
                exploded_count += 1
            else:
                exploded_parts.append(str(num_val))
        except ValueError:
            print(f"Warning: Non-numeric part found: {part}")
            exploded_parts.append(part)
            
    new_content = ','.join(exploded_parts)
    
    with open(output_path, 'w') as f:
        f.write(new_content)
    
    print(f"Exploded markers into pairs in {input_path} -> {output_path}")
    print(f"Number of markers exploded: {exploded_count}")
    print(f"Original items: {len(parts)}, Final items: {len(exploded_parts)}")

base_dir = str(Path(__file__).resolve().parents[2] / "data/curated")
input_file = os.path.join(base_dir, "beale_cipher1.txt")
output_file = os.path.join(base_dir, "beale_cipher1_exploded_pairs.txt")

explode_markers_pairs(input_file, output_file)
