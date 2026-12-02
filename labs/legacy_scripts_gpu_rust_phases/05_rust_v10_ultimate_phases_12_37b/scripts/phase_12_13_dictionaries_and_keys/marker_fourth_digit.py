from pathlib import Path
import os

def process_markers_fourth_digit(input_path, output_path):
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
                # Keep only the fourth digit (index 3) of the marker
                s_num = str(num_val)
                if len(s_num) >= 4:
                    fourth_digit = s_num[3]
                else:
                    # Fallback to last digit if marker has fewer than 4 digits (though B1 markers are 4)
                    fourth_digit = s_num[-1]
                processed_parts.append(fourth_digit)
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
    print(f"Markers reduced to fourth digit: {marker_count}")
    print(f"Original items: {len(parts)}, Final items: {len(processed_parts)}")

base_dir = str(Path(__file__).resolve().parents[2] / "data/curated")
input_file = os.path.join(base_dir, "beale_cipher1.txt")
output_file = os.path.join(base_dir, "beale_cipher1_marker_fourth_digit.txt")

process_markers_fourth_digit(input_file, output_file)
