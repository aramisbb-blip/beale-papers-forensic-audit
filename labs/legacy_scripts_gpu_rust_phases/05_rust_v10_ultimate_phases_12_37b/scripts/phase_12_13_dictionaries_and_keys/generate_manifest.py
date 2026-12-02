from pathlib import Path
import json
import hashlib
import os
from datetime import datetime

def get_sha256(filepath):
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def get_markers(numbers):
    return [n for n in numbers if n > 1320]

base_dir = str(Path(__file__).resolve().parents[2] / "data")
manifest_path = os.path.join(base_dir, "manifest.json")
curated_dir = os.path.join(base_dir, "curated")

manifest = {
    "project": "Beale V10 Ultimate",
    "last_updated": datetime.now().isoformat(),
    "version": "10.0.0",
    "ciphers": [],
    "dictionaries": [],
    "keys": []
}

# 1. Standard Ciphers
ciphers_info = [
    {"id": "B1", "filename": "beale_cipher1.txt", "description": "Beale Cipher No. 1 - Treasure Location"},
    {"id": "B1_F999", "filename": "beale_cipher1_filtered_999.txt", "description": "Beale Cipher No. 1 - Filtered (Numbers > 999 removed)"},
    {"id": "B1_F1320", "filename": "beale_cipher1_filtered_1320.txt", "description": "Beale Cipher No. 1 - Filtered (Numbers > 1320 removed)"},
    {"id": "B1_EXPLODED", "filename": "beale_cipher1_exploded_markers.txt", "description": "Beale Cipher No. 1 - Markers exploded into digits"},
    {"id": "B1_EXPLODED_PAIRS", "filename": "beale_cipher1_exploded_pairs.txt", "description": "Beale Cipher No. 1 - Markers exploded into pairs of digits"},
    {"id": "B1_MARKER_FIRST", "filename": "beale_cipher1_marker_first_digit.txt", "description": "Beale Cipher No. 1 - Markers replaced by first digit"},
    {"id": "B1_MARKER_SECOND", "filename": "beale_cipher1_marker_second_digit.txt", "description": "Beale Cipher No. 1 - Markers replaced by second digit"},
    {"id": "B1_MARKER_THIRD", "filename": "beale_cipher1_marker_third_digit.txt", "description": "Beale Cipher No. 1 - Markers replaced by third digit"},
    {"id": "B1_MARKER_FOURTH", "filename": "beale_cipher1_marker_fourth_digit.txt", "description": "Beale Cipher No. 1 - Markers replaced by fourth digit"},
    {"id": "B1_MARKER_FIRST_TWO", "filename": "beale_cipher1_marker_first_two_digits.txt", "description": "Beale Cipher No. 1 - Markers replaced by first two digits"},
    {"id": "B1_MARKER_LAST_TWO", "filename": "beale_cipher1_marker_last_two_digits.txt", "description": "Beale Cipher No. 1 - Markers replaced by last two digits"},
    {"id": "B1_MARKER_MIDDLE_TWO", "filename": "beale_cipher1_marker_middle_two_digits.txt", "description": "Beale Cipher No. 1 - Markers replaced by middle two digits"},
    {"id": "B2", "filename": "beale_cipher2.txt", "description": "Beale Cipher No. 2 - Treasure Contents"},
    {"id": "B3", "filename": "beale_cipher3.txt", "description": "Beale Cipher No. 3 - Heirs List"}
]

for info in ciphers_info:
    path = os.path.join(curated_dir, info["filename"])
    if os.path.exists(path):
        manifest["ciphers"].append({
            "id": info["id"],
            "source_file": f"curated/{info['filename']}",
            "description": info["description"],
            "checksum": get_sha256(path),
            "size_bytes": os.path.getsize(path),
            "status": "ready"
        })

# 1.5 C1 Segmented Blocks
for i in range(10): # We know there were 9 blocks from the split script output
    filename = f"beale_cipher1_block_{i}.txt"
    path = os.path.join(curated_dir, filename)
    if os.path.exists(path):
        with open(path, 'r') as f:
            content = f.read()
        nums = [int(n.strip()) for n in content.split(',') if n.strip()]
        
        # Special case: Block 0 starting index is handled by the split script logic
        # We need to know where it starts in the original.
        # I'll manually map these from the split_c1_blocks.py result for precision
        starts = {0:0, 1:3, 2:8, 3:33, 4:170, 5:390, 6:442, 7:454, 8:495}
        
        manifest["ciphers"].append({
            "id": f"B1_BLOCK_{i}",
            "source_file": f"curated/{filename}",
            "description": f"Beale Cipher No. 1 - Segmented Block {i}",
            "checksum": get_sha256(path),
            "start_index_in_original": starts.get(i, -1),
            "start_markers": [n for n in nums if n > 1320],
            "size_bytes": os.path.getsize(path),
            "status": "ready"
        })

# 2. Dictionaries
dict_dir = os.path.join(base_dir, "dictionaries")
dicts_info = [
    {"id": "DOI_PLAIN", "filename": "declaration_of_independence_without_names.txt", "type": "book", "desc": "Declaration of Independence (standard)"},
    {"id": "DOI_HEADED", "filename": "doi_without_names_headed.txt", "type": "book", "desc": "DOI (standard) with 'declaration of independence' header"},
    {"id": "DOI_FULL", "filename": "declaration_of_independence_with_names.txt", "type": "book", "desc": "Declaration of Independence with Signers"},
    {"id": "DOI_FULL_HEADED", "filename": "doi_with_names_headed.txt", "type": "book", "desc": "DOI (Full) with 'declaration of independence' header"},
    {"id": "C2_DECIPHERED", "filename": "beale_cipher2_deciphered.txt", "type": "book", "desc": "Deciphered text from Cipher 2"},
    {"id": "SEMANTIC_CORE", "filename": "semantic_keywords.txt", "type": "keyword_list", "desc": "Merged semantic keywords from V5/V6"}
]

for info in dicts_info:
    path = os.path.join(dict_dir, info["filename"])
    if os.path.exists(path):
        manifest["dictionaries"].append({
            "id": info["id"],
            "source_file": f"dictionaries/{info['filename']}",
            "type": info["type"],
            "description": info["desc"],
            "checksum": get_sha256(path),
            "word_count": sum(1 for line in open(path)),
            "status": "ready"
        })

# 3. Process Keys
keys_dir = os.path.join(base_dir, "keys")
for root, dirs, files in os.walk(keys_dir):
    for filename in files:
        if filename.endswith(".txt"):
            path = os.path.join(root, filename)
            rel_path = os.path.relpath(path, base_dir)
            category = os.path.basename(root)
            
            manifest["keys"].append({
                "id": f"KEY_{category.upper()}_{filename.replace('.txt', '').upper()}",
                "source_file": rel_path,
                "category": category,
                "checksum": get_sha256(path),
                "key_count": sum(1 for line in open(path) if line.strip()),
                "status": "ready"
            })

with open(manifest_path, 'w') as f:
    json.dump(manifest, f, indent=4)

print(f"Manifest updated with blocks at {manifest_path}")
