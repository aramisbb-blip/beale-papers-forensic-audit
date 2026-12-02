
from pathlib import Path
import os
import re

def create_dictionaries():
    source_path = str(Path(__file__).resolve().parents[3] / "01_python_relational_and_archives/01_differential_scripts/declaration_of_independence.txt")
    output_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    with open(source_path, 'r') as f:
        lines = f.readlines()

    # Part 1: Without names (up to "sacred honor")
    # Finding the line with "sacred honor"
    honor_idx = -1
    for i, line in enumerate(lines):
        if "sacred honor" in line:
            honor_idx = i
            break
    
    if honor_idx == -1:
        print("Error: 'sacred honor' not found in source.")
        return

    text_without_names = "".join(lines[:honor_idx+1])
    text_with_names = "".join(lines)

    def process_text(text):
        # Remove apostrophes to join letters (e.g., nature's -> natures)
        text = text.replace("'", "")
        # Get all words (alphanumeric)
        words = re.findall(r"[A-Za-z0-9]+", text)
        return words

    words_without = process_text(text_without_names)
    words_with = process_text(text_with_names)

    # Save
    without_path = os.path.join(output_dir, "doi_no_apostrophe_without_names.txt")
    with_path = os.path.join(output_dir, "doi_no_apostrophe_with_names.txt")

    with open(without_path, 'w') as f:
        for w in words_without:
            f.write(w + "\n")

    with open(with_path, 'w') as f:
        for w in words_with:
            f.write(w + "\n")

    print(f"Created {without_path} ({len(words_without)} words)")
    print(f"Created {with_path} ({len(words_with)} words)")

if __name__ == "__main__":
    create_dictionaries()
