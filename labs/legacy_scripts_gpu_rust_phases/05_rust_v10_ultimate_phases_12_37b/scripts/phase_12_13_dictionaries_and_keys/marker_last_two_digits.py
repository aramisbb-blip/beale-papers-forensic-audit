import os
from pathlib import Path

def process_markers_last_two_digits(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"File not found: {input_path}")
        return
    
    with open(input_path, 'r') as f:
        content = f.read()
    
    parts = [p.strip() for p in content.split(',') if p.strip()]
    processed_parts = []
    marker_count = 0
    
    for part in parts:
        try:
            num_val = int(part)
            if num_val > 1320:
                # Keep only the last two digits of the marker
                s_num = str(num_val)
                last_two = s_num[-2:]
                # Convert to int then back to string to remove any leading zero if necessary,
                # though usually for ciphers like this we might want the literal "01".
                # Preserve exact two-digit suffix (e.g., "01").
                processed_parts.append(last_two)
                marker_count += 1
            else:
                processed_parts.append(str(num_val))
        except ValueError:
            print(f"Warning: Non-numeric part found: {part}")
            processed_parts.append(part)
            
    new_content = ','.join(processed_parts)
    
    with open(output_path, 'w') as f:
        f.write(new_content)
    
    print(f"Processed markers in {input_path} -> {output_path}")
    print(f"Markers reduced to last two digits: {marker_count}")
    print(f"Original items: {len(parts)}, Final items: {len(processed_parts)}")

base_dir = str(Path(__file__).resolve().parents[2] / "data/curated")
input_file = os.path.join(base_dir, "beale_cipher1.txt")
output_file = os.path.join(base_dir, "beale_cipher1_marker_last_two_digits.txt")

process_markers_last_two_digits(input_file, output_file)
