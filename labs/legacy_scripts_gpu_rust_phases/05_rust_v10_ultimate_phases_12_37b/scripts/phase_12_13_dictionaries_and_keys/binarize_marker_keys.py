
from pathlib import Path
import os
import struct

def main():
    source = str(Path(__file__).resolve().parents[2] / "data/keys/numeric/keys_marker_explosions.txt")
    target = str(Path(__file__).resolve().parents[2] / "data/cache/keys/numeric/keys_marker_explosions_keys.bin")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    
    with open(source, "r") as f:
        keys = [line.strip() for line in f if line.strip()]
        
    num_keys = len(keys)
    
    # Header: key_count
    # Metadata: [offset: u32, len: u32] * num_keys
    # Blob: [byte]
    
    blob = bytearray()
    metadata = []
    
    current_offset = 0
    for k in keys:
        # Key is comma separated numbers
        nums = [int(n.strip()) for n in k.split(",") if n.strip()]
        k_len = len(nums)
        metadata.append((current_offset, k_len))
        for n in nums:
            blob.append(n % 256)
        current_offset += k_len
        
    with open(target, "wb") as f:
        f.write(struct.pack("<I", num_keys))
        for offset, length in metadata:
            f.write(struct.pack("<II", offset, length))
        f.write(blob)
        
    print(f"Binarized {num_keys} numeric keys to {target}")

if __name__ == "__main__":
    main()
