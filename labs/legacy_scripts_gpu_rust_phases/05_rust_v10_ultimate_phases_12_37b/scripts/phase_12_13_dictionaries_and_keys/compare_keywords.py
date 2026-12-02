from pathlib import Path
import re

# Words from V10 semantic_keywords.txt
v10_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/semantic_keywords.txt")
with open(v10_path, 'r') as f:
    v10_words = set(line.strip().lower() for line in f if line.strip())

# Words from Rust V6 validator.rs
v6_validator_path = str(Path(__file__).resolve().parents[3] / "04_rust_wgpu_multiverse_v6_v9/src/validator.rs")
v6_words = set()

with open(v6_validator_path, 'r') as f:
    content = f.read()
    # Find all strings inside vec![ ... ] or similar
    matches = re.findall(r'"([^"]+)"', content)
    for m in matches:
        v6_words.add(m.lower())

# Comparison
missing_in_v10 = v6_words - v10_words
extra_in_v10 = v10_words - v6_words

print(f"V10 word count: {len(v10_words)}")
print(f"V6 word count (from validator.rs): {len(v6_words)}")
print(f"\nWords in V6 but missing in V10 ({len(missing_in_v10)}):")
print(sorted(list(missing_in_v10)))

print(f"\nWords in V10 but not in V6 validator ({len(extra_in_v10)}):")
print(sorted(list(extra_in_v10)))
