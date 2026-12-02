
from pathlib import Path
import os
import math

# Config
base_dir = str(Path(__file__).resolve().parents[2] / "data/keys")
MAX_KEYS_PER_FILE = 200000

def split_file(filepath):
    with open(filepath, 'r') as f:
        lines = [l.strip() for l in f if l.strip()]
    
    total_lines = len(lines)
    if total_lines <= MAX_KEYS_PER_FILE:
        print(f"Skipping {os.path.basename(filepath)}: {total_lines} keys (Small enough)")
        return []

    print(f"Splitting {os.path.basename(filepath)}: {total_lines} keys...")
    
    parts_created = []
    num_parts = math.ceil(total_lines / MAX_KEYS_PER_FILE)
    base_name = os.path.splitext(filepath)[0]
    ext = os.path.splitext(filepath)[1]
    
    for i in range(num_parts):
        start = i * MAX_KEYS_PER_FILE
        end = start + MAX_KEYS_PER_FILE
        chunk = lines[start:end]
        
        part_filename = f"{base_name}_part{i+1:02d}{ext}"
        with open(part_filename, 'w') as f_out:
            f_out.write("\n".join(chunk))
        
        parts_created.append(part_filename)
        print(f"  Created {os.path.basename(part_filename)} ({len(chunk)} keys)")
        
    return parts_created

def main():
    generated_files = []
    
    # Walk through keys directory
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith(".txt") and "_part" not in file: # Avoid re-splitting parts
                full_path = os.path.join(root, file)
                new_files = split_file(full_path)
                if new_files:
                    generated_files.extend(new_files)
                    # Rename original to .bak so manifest generator ignores it?
                    # Or keep it as "master" and we explicitly update manifest to prefer parts.
                    # Best approach: We will rename original to .original_large to hide it from normal processing scripts
                    os.rename(full_path, full_path + ".large_source")
                    print(f"  Renamed original to {os.path.basename(full_path)}.large_source")

    print(f"\nDone. Total parts created: {len(generated_files)}")

if __name__ == "__main__":
    main()
