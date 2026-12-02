
from pathlib import Path
import os

def get_a1z26(word):
    if not word: return 0
    char = word[0].lower()
    if 'a' <= char <= 'z':
        return ord(char) - ord('a') + 1
    return 0

def main():
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    cache_dir = str(Path(__file__).resolve().parents[2] / "data/cache")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    # Variant 1: Indices [1, 2, 3, ...]
    indices = [i + 1 for i in range(len(words))]
    # Variant 2: A1Z26 [23, 9, 20, ...]
    a1z26 = [get_a1z26(w) for w in words]
    
    # Save as binary u32 Little Endian
    import struct
    with open(os.path.join(cache_dir, "doi_sequence_indices.bin"), 'wb') as f:
        for idx in indices:
            f.write(struct.pack('<I', idx))
            
    with open(os.path.join(cache_dir, "doi_sequence_a1z26.bin"), 'wb') as f:
        for val in a1z26:
            f.write(struct.pack('<I', val))
            
    print(f"Generated DOI sequences: {len(words)} words.")

if __name__ == "__main__":
    main()
