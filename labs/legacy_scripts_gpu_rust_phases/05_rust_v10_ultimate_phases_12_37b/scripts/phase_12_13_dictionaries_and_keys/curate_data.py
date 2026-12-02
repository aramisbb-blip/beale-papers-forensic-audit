from pathlib import Path
import os
import re

def curate_beale(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"File not found: {input_path}")
        return
    
    with open(input_path, 'r') as f:
        content = f.read()
    
    # 1. Remove newlines and carriage returns
    content = content.replace('\n', '').replace('\r', '')
    
    # 2. Remove spaces
    content = content.replace(' ', '')
    
    # 3. Remove periods
    content = content.replace('.', '')
    
    # 4. Remove double commas (,,)
    content = content.replace(',,', '')
    
    # Ensure there are no trailing/leading commas or other artifacts if necessary
    # But for now, just following the user's specific "remove" list.
    
    with open(output_path, 'w') as f:
        f.write(content)
    print(f"Curated {input_path} -> {output_path}")

base_dir = str(Path(__file__).resolve().parents[2])
originals_dir = os.path.join(base_dir, "data/originals")
curated_dir = os.path.join(base_dir, "data/curated")

files_to_curate = ["beale_cipher1.txt", "beale_cipher2.txt", "beale_cipher3.txt"]

for filename in files_to_curate:
    curate_beale(os.path.join(originals_dir, filename), os.path.join(curated_dir, filename))
