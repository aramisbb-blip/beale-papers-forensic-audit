from pathlib import Path
import os

def analyze_structure():
    path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(path, 'r') as f:
        nums = [int(x) for x in f.read().replace(',', ' ').split() if x.strip().isdigit()]
    
    markers = []
    for i, val in enumerate(nums):
        if val > 1320:
            markers.append({'index': i, 'value': val})
            
    print(f"Total numbers: {len(nums)}")
    print(f"Total markers (>1320): {len(markers)}")
    print("-" * 30)
    
    prev_idx = -1
    for i, m in enumerate(markers):
        block_size = m['index'] - prev_idx - 1
        print(f"Block {i}: Size {block_size} (Indices {prev_idx+1} to {m['index']-1})")
        print(f"MARKER {i+1}: Index {m['index']}, Value {m['value']}")
        prev_idx = m['index']
        
    last_block_size = len(nums) - prev_idx - 1
    print(f"Block {len(markers)}: Size {last_block_size} (Indices {prev_idx+1} to {len(nums)-1})")

if __name__ == "__main__":
    analyze_structure()
