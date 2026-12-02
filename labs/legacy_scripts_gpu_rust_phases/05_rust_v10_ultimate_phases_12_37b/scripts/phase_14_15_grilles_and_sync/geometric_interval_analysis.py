
from pathlib import Path
import os

def main():
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    indices = [i + 1 for i in range(len(words))]
    
    # Block 3 (24 numbers)
    target_block = [48, 94, 63, 132, 16, 111, 95, 84, 341, 975, 14, 40, 64, 27, 81, 139, 213, 63, 90, 1120, 8, 15, 3, 126]
    
    print("--- Phase 15-H: Geometric Interval Analysis (Block 3) ---")
    print(f"Block Length: {len(target_block)}")
    
    intervals = [8, 13]
    
    for interval in intervals:
        print(f"\nScanning for Interval: {interval}")
        # We look for consistency: (Target[i] - DOI[i+offset]) == (Target[i+interval] - DOI[i+interval+offset])
        
        results = []
        for offset in range(len(indices) - 24):
            matches = 0
            const_shifts = []
            
            # Check all points that can be compared with the interval
            for i in range(len(target_block) - interval):
                shift1 = target_block[i] - indices[i + offset]
                shift2 = target_block[i + interval] - indices[i + interval + offset]
                
                if shift1 == shift2:
                    matches += 1
                    const_shifts.append(shift1)
            
            if matches >= 2: # Significant for such a small block
                results.append((matches, offset, const_shifts))
                
        results.sort(reverse=True, key=lambda x: x[0])
        
        if not results:
            print(f"No geometric resonance found for interval {interval}")
        else:
            for res in results[:10]:
                print(f"Resonance: {res[0]} matches | DOI Offset: {res[1]} | Shift Values: {res[2]}")

    # Theoretical Overlay: If interval is 8, maybe every 8th char is a specific marker
    print("\n--- Multi-Column Grid Mapping (13 Columns) ---")
    # 0 1 2 3 4 5 6 7 8 9 10 11 12
    # 13 14 15 ...
    for r in range(2):
        row = target_block[r*13 : min((r+1)*13, 24)]
        print(f"Row {r}: {row}")

if __name__ == "__main__":
    main()
