from pathlib import Path
import os

def process_markers_middle_two_digits(input_path, output_path):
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
                # Keep only the middle two digits of the marker
                s_num = str(num_val)
                if len(s_num) >= 4:
                    # For a 4-digit number like 1701, middle two are index 1 and 2
                    middle_two = s_num[1:3]
                elif len(s_num) == 3:
                    # Fallback for 3 digit numbers (should not happen for C1 markers > 1320)
                    middle_two = s_num[1:2] 
                else:
                    middle_two = s_num
                processed_parts.append(middle_two)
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
    print(f"Markers reduced to middle two digits: {marker_count}")
    print(f"Original items: {len(parts)}, Final items: {len(processed_parts)}")

base_dir = str(Path(__file__).resolve().parents[2] / "data/curated")
input_file = os.path.join(base_dir, "beale_cipher1.txt")
output_file = os.path.join(base_dir, "beale_cipher1_marker_middle_two_digits.txt")

process_markers_middle_two_digits(input_file, output_file)
