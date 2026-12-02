
from pathlib import Path
import os

# Paths
base_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
source_files = [
    "semantic_keywords.txt",
    "declaration_of_independence_without_names.txt"
]

def reverse_string(s):
    return s[::-1]

for filename in source_files:
    source_path = os.path.join(base_dir, filename)
    if not os.path.exists(source_path):
        print(f"Skipping {filename}: not found.")
        continue
        
    target_filename = filename.replace(".txt", "_reversed.txt")
    target_path = os.path.join(base_dir, target_filename)
    
    with open(source_path, 'r') as f_in, open(target_path, 'w') as f_out:
        count = 0
        for line in f_in:
            word = line.strip()
            if word:
                reversed_word = reverse_string(word)
                f_out.write(reversed_word + "\n")
                count += 1
    
    print(f"Created {target_filename} with {count} reversed words.")
