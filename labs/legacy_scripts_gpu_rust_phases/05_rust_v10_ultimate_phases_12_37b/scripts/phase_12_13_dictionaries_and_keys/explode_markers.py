from pathlib import Path
import os

def explode_markers_cipher1(input_path, output_path):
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
                # Explode the number into its digits
                digits = [d for d in str(num_val)]
                exploded_parts.extend(digits)
                exploded_count += 1
            else:
                exploded_parts.append(str(num_val))
        except ValueError:
            print(f"Warning: Non-numeric part found: {part}")
            exploded_parts.append(part)
            
    new_content = ','.join(exploded_parts)
    
    with open(output_path, 'w') as f:
        f.write(new_content)
    
    print(f"Exploded markers in {input_path} -> {output_path}")
    print(f"Number of markers exploded: {exploded_count}")
    print(f"Original items: {len(parts)}, Final items: {len(exploded_parts)}")

base_dir = str(Path(__file__).resolve().parents[2] / "data/curated")
input_file = os.path.join(base_dir, "beale_cipher1.txt")
output_file = os.path.join(base_dir, "beale_cipher1_exploded_markers.txt")

explode_markers_cipher1(input_file, output_file)
