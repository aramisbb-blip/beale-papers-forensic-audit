from pathlib import Path
import os
import re

def text_to_word_list(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"File not found: {input_path}")
        return
    
    with open(input_path, 'r') as f:
        content = f.read()
    
    # Extract only alphanumeric words, maintaining sequence
    # We remove punctuation but keep the words
    words = re.findall(r'\b\w+\b', content)
    
    with open(output_path, 'w') as f:
        for word in words:
            f.write(f"{word}\n")
    
    print(f"Created word list: {output_path} ({len(words)} words)")

base_dir = str(Path(__file__).resolve().parents[2] / "data")
originals_dir = os.path.join(base_dir, "originals")
dist_dir = os.path.join(base_dir, "dictionaries")

files_to_process = [
    "declaration_of_independence_without_names.txt",
    "declaration_of_independence_with_names.txt",
    "beale_cipher2_deciphered.txt"
]

for filename in files_to_process:
    input_p = os.path.join(originals_dir, filename)
    output_p = os.path.join(dist_dir, filename)
    text_to_word_list(input_p, output_p)
