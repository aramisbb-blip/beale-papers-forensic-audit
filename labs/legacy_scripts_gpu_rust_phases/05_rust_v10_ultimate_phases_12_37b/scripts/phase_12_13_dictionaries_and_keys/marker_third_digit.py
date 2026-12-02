from pathlib import Path
import os

def process_markers_third_digit(input_path, output_path):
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
                # Keep only the third digit of the marker
                s_num = str(num_val)
                if len(s_num) >= 3:
                    third_digit = s_num[2]
                else:
                    # Fallback just in case, though markers are > 1320 (at least 4 digits)
                    third_digit = s_num[-1]
                processed_parts.append(third_digit)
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
    print(f"Markers reduced to third digit: {marker_count}")
    print(f"Original items: {len(parts)}, Final items: {len(processed_parts)}")

base_dir = str(Path(__file__).resolve().parents[2] / "data/curated")
input_file = os.path.join(base_dir, "beale_cipher1.txt")
output_file = os.path.join(base_dir, "beale_cipher1_marker_third_digit.txt")

process_markers_third_digit(input_file, output_file)
