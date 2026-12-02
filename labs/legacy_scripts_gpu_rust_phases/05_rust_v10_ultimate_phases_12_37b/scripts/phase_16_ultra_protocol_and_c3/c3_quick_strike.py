
from pathlib import Path
import os

# TEST CIPHER 3 WITH DYNAMIC KEY DERIVED FROM C1 LOGIC
KEY = "becomesbandscourseforone"

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
c3_path = os.path.join(base_dir, "data/curated/beale_cipher3.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(c3_path, 'r') as f:
    nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

# 2. Decipher
key_seq = [(ord(c.upper()) - ord('A') + 1) for c in KEY if 'A' <= c.upper() <= 'Z']
decoded = ""
for i, val in enumerate(nums):
    shift = key_seq[i % len(key_seq)]
    idx = (val - shift) - 1
    decoded += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"

print(f"--- 🕵️‍♂️ CIPHER 3 QUICK STRIKE (Key: {KEY}) ---")
print(f"RAW TEXT:\n{decoded[:200]}...")

# Simple Columnar Analysis for C3
def columnar(text, w):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    transposed = ""
    for col in range(w):
        for row in rows:
            if col < len(row): transposed += row[col]
    return transposed

print("\n--- 🔄 SIMPLE TRANSPOSITION ON C3 ---")
for w in [5, 7, 9, 11, 13]:
    t = columnar(decoded, w)
    print(f"Width {w}: {t[:100]}...")
