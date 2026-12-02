from pathlib import Path
import os

def load_all_words(base_dir):
    words = set()
    dicts_dir = os.path.join(base_dir, "data/dictionaries")
    
    # Load from all primary dictionaries
    for fname in os.listdir(dicts_dir):
        if fname.endswith(".txt"):
            path = os.path.join(dicts_dir, fname)
            with open(path, 'r') as f:
                for line in f:
                    w = line.strip().upper()
                    if len(w) > 2:
                        words.add(w)
    return sorted(list(words))

base_dir = str(Path(__file__).resolve().parents[2])
output_file = os.path.join(base_dir, "data/keys/semantic/keys_suffix_beale.txt")

words = load_all_words(base_dir)
generated_keys = []

suffixes = ["BEALE", "THOMASBEALE", "TBEALE", "TJBEALE", "JEFFERSON"]

for w in words:
    for s in suffixes:
        if w != s:
            generated_keys.append(f"{w}{s}")

print(f"Generated {len(generated_keys)} targeted keys with suffixes {suffixes}")

with open(output_file, 'w') as f:
    for k in generated_keys:
        f.write(f"{k}\n")
