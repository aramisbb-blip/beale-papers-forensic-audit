from pathlib import Path
import os
import struct
import json

def text_to_bin_cipher(input_path, output_path):
    if not os.path.exists(input_path): return
    with open(input_path, 'r') as f:
        content = f.read()
    numbers = [int(n.strip()) for n in content.split(',') if n.strip()]
    with open(output_path, 'wb') as f:
        for n in numbers:
            f.write(struct.pack('I', n)) # 32-bit unsigned int
    print(f"Binarized cipher: {input_path} -> {output_path} ({len(numbers)} ints)")

def text_to_bin_dict(input_path, blob_path, offset_path):
    if not os.path.exists(input_path): return
    with open(input_path, 'r') as f:
        words = [line.strip().lower() for line in f if line.strip()]
    
    blob = ""
    offsets = []
    current_offset = 0
    
    for w in words:
        offsets.append(current_offset)
        blob += w
        current_offset += len(w)
    
    # Save Blob (ASCII chars)
    with open(blob_path, 'wb') as f:
        f.write(blob.encode('ascii'))
    
    # Save Offsets (32-bit ints) + Final offset for length of last word
    offsets.append(current_offset)
    with open(offset_path, 'wb') as f:
        for off in offsets:
            f.write(struct.pack('I', off))
            
    print(f"Binarized dictionary: {input_path} ({len(words)} words)")

def text_to_bin_keys(input_path, output_path):
    if not os.path.exists(input_path): return
    with open(input_path, 'r') as f:
        words = [line.strip().upper() for line in f if line.strip()]
    
    # For A=1 acrostic
    binary_data = []
    key_info = []
    current_pos = 0
    
    for w in words:
        numeric_sequence = [(ord(c) - ord('A') + 1) for c in w if 'A' <= c <= 'Z']
        if not numeric_sequence: continue
        
        binary_data.extend(numeric_sequence)
        key_info.append((current_pos, len(numeric_sequence)))
        current_pos += len(numeric_sequence)
        
    # We save a specific format for Keys: [count][len1, off1][len2, off2]...[actual_data]
    with open(output_path, 'wb') as f:
        # Header: Number of keys
        f.write(struct.pack('I', len(key_info)))
        # Metadata for each key: (offset, length)
        for off, length in key_info:
            f.write(struct.pack('II', off, length))
        # Cumulative data
        for val in binary_data:
            f.write(struct.pack('B', val)) # 1 byte per acrostic number
            
    print(f"Binarized keys: {input_path} ({len(key_info)} keys)")

# Execution
base_dir = str(Path(__file__).resolve().parents[2] / "data")
cache_dir = os.path.join(base_dir, "cache")
os.makedirs(cache_dir, exist_ok=True)

# 1. Ciphers
curated_dir = os.path.join(base_dir, "curated")
for f in os.listdir(curated_dir):
    if f.endswith(".txt"):
        text_to_bin_cipher(os.path.join(curated_dir, f), os.path.join(cache_dir, f.replace(".txt", ".bin")))

# 2. Dictionaries
dict_dir = os.path.join(base_dir, "dictionaries")
for f in os.listdir(dict_dir):
    if f.endswith(".txt"):
        name = f.replace(".txt", "")
        text_to_bin_dict(os.path.join(dict_dir, f), 
                         os.path.join(cache_dir, f"{name}_blob.bin"), 
                         os.path.join(cache_dir, f"{name}_offsets.bin"))

# 3. Keys
keys_base_dir = os.path.join(base_dir, "keys")
for root, dirs, files in os.walk(keys_base_dir):
    for f in files:
        if f.endswith(".txt"):
            rel_path = os.path.relpath(os.path.join(root, f), keys_base_dir)
            # Create subdirs in cache
            target_sub_dir = os.path.join(cache_dir, "keys", os.path.dirname(rel_path))
            os.makedirs(target_sub_dir, exist_ok=True)
            text_to_bin_keys(os.path.join(root, f), os.path.join(target_sub_dir, f.replace(".txt", "_keys.bin")))

