
from pathlib import Path
import os
import struct

def main():
    dict_file = str(Path(__file__).resolve().parents[2] / "data/dictionaries/topography_1820.txt")
    target = str(Path(__file__).resolve().parents[2] / "data/cache/keys/semantic/keys_topography_1820_keys.bin")
    
    with open(dict_file, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    num_keys = len(words)
    blob = bytearray()
    metadata = []
    current_offset = 0
    
    for w in words:
        # Standard A=1 mapping for semantic keys
        nums = [(ord(c.lower()) - ord('a') + 1) for c in w if 'a' <= c.lower() <= 'z']
        k_len = len(nums)
        if k_len == 0:
            num_keys -= 1
            continue
        metadata.append((current_offset, k_len))
        for n in nums:
            blob.append(n % 256)
        current_offset += k_len
        
    with open(target, 'wb') as f:
        f.write(struct.pack("<I", num_keys))
        for off, length in metadata:
            f.write(struct.pack("<II", off, length))
        f.write(blob)
        
    print(f"Binarized {num_keys} topography words as keys to {target}")

if __name__ == "__main__":
    main()
