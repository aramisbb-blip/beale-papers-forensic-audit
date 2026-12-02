from pathlib import Path
import re

def get_rust_keywords(filepath):
    keywords = set()
    with open(filepath, 'r') as f:
        # We only want strings that are part of the vec! definitions (lines 20-80 roughly)
        lines = f.readlines()
        for i in range(19, 81): # Line numbers 20 to 81
            matches = re.findall(r'"([^"]+)"', lines[i])
            for m in matches:
                if len(m) > 1: # Ignore things like "." or "," or "~{}"
                    keywords.add(m.lower())
    return keywords

v6_validator_path = str(Path(__file__).resolve().parents[3] / "04_rust_wgpu_multiverse_v6_v9/src/validator.rs")
v6_keywords = get_rust_keywords(v6_validator_path)

v10_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/semantic_keywords.txt")
with open(v10_path, 'r') as f:
    v10_keywords = set(line.strip().lower() for line in f if line.strip())

# Merge both for the "Ultimate" list
ultimate_keywords = v10_keywords.union(v6_keywords)

# Sort and Save
with open(v10_path, 'w') as f:
    for word in sorted(list(ultimate_keywords)):
        f.write(f"{word}\n")

print(f"V6 Keywords found: {len(v6_keywords)}")
print(f"V10 Keywords before merge: {len(v10_keywords)}")
print(f"Ultimate Keywords total: {len(ultimate_keywords)}")

# Show what was missing from V10 that we just added
added = v6_keywords - v10_keywords
print(f"\nAdded {len(added)} words from V6 to V10:")
print(sorted(list(added)))
