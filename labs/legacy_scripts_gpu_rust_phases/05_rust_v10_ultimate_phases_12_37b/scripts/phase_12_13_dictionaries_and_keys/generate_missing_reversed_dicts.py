
from pathlib import Path
import os

# Paths
base_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")

# Files that need reversed versions
source_files = [
    "declaration_of_independence_with_names.txt",
    "beale_cipher2_deciphered.txt",
    "doi_with_names_headed.txt",
    "doi_without_names_headed.txt"
]

def reverse_string(s):
    return s[::-1]

created_files = []

for filename in source_files:
    source_path = os.path.join(base_dir, filename)
    if not os.path.exists(source_path):
        print(f"Skipping {filename}: not found.")
        continue
        
    target_filename = filename.replace(".txt", "_reversed.txt")
    target_path = os.path.join(base_dir, target_filename)
    
    # Check if reversed version already exists
    if os.path.exists(target_path):
        print(f"Skipping {filename}: reversed version already exists.")
        continue
    
    with open(source_path, 'r') as f_in, open(target_path, 'w') as f_out:
        count = 0
        for line in f_in:
            word = line.strip()
            if word:
                reversed_word = reverse_string(word)
                f_out.write(reversed_word + "\n")
                count += 1
    
    created_files.append(target_filename)
    print(f"Created {target_filename} with {count} reversed words.")

print(f"\nTotal files created: {len(created_files)}")
for f in created_files:
    print(f"  - {f}")
