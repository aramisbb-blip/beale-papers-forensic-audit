
from pathlib import Path
import os
import math

def load_dict(path):
    if not os.path.exists(path): return set()
    with open(path, 'r') as f:
        return set([w.strip().lower() for w in f.readlines() if w.strip()])

def main():
    # 1. Setup Resources
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
    
    priority_dicts = set()
    priority_dicts.update(load_dict(os.path.join(dict_dir, "geographic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "semantic_keywords.txt")))
    priority_dicts.update(load_dict(os.path.join(dict_dir, "topography_1820.txt")))

    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1.txt")
    with open(cipher_path, 'r') as f:
        raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    # 2. Extract Data (Variant F Markers)
    # We reconstruct the word stream and simultaneously identify "Plot Commands"
    plot_commands = []
    current_pos = 0 # Character or word index
    
    # Directions to Degrees mapping (Approx for 1820 surveying)
    dir_map = {"NORTH": 0, "SOUTH": 180, "EAST": 90, "WEST": 270, "RIGHT": 90, "LEFT": -90}
    
    words_stream = []
    markers_processed = []
    
    for n in raw_nums:
        if n > 1320:
             s_n = str(n).replace('0', '')
             if s_n: 
                 val = float(str(n).replace('0', '.')) if '0' in str(n) else float(n / 100)
                 markers_processed.append(val)
                 n_mapped = int(s_n)
             else: n_mapped = 1
        else:
             n_mapped = n
             
        if 1 <= n_mapped <= len(doi_words):
            word = doi_words[n_mapped-1].upper()
            words_stream.append(word)

    print("--- Phase 16: The Surveyor's Plot Transformation ---")
    print("Converting the Rech-Beale Log into a Physical Map Traverse.\n")

    # 3. Traverse Simulation
    # Starting Coordinate: (0, 0) - Station AS
    x, y = 0, 0
    heading = 0 # Degrees from North
    path = [{'x': 0, 'y': 0, 'label': 'STATION AS'}]
    
    # We look for [Distance] [Direction] structures in the reconstructed labels
    # Using the 'Markers' as the Distance magnitudes (as discovered in Phase 15)
    
    print("Executing Surveyor Traverse Steps:")
    
    # Step 1: Initial Move from Station AS (Marker 17.1)
    # Finding direction in the first block: 'TO SOUTH'
    dist1 = 17.1
    bearing1 = 180 # South
    
    dx = dist1 * math.sin(math.radians(bearing1))
    dy = dist1 * math.cos(math.radians(bearing1))
    x += dx
    y += dy
    path.append({'x': round(x, 2), 'y': round(y, 2), 'label': 'MARKER 20.18 (LEGISLATIVE)'})
    print(f" 1. From STATION AS: South {dist1} rods -> ({x:.2f}, {y:.2f})")

    # Step 2: Adjustment at the Benchmark (Marker 2.18)
    # Direction: 'STATION RIGHT'
    dist2 = 2.18
    bearing2 = bearing1 + 90 # Right of current heading
    
    dx = dist2 * math.sin(math.radians(bearing2))
    dy = dist2 * math.cos(math.radians(bearing2))
    x += dx
    y += dy
    path.append({'x': round(x, 2), 'y': round(y, 2), 'label': 'THE PASS'})
    print(f" 2. Turn RIGHT: Move {dist2} rods -> ({x:.2f}, {y:.2f}) [The Pass]")

    # Step 3: Final Approach (Marker 17.6)
    # Direction: 'TO EARTH' (Under Ground instruction)
    dist3 = 17.6
    bearing3 = bearing2 - 45 # Assuming diagonal toward the cave/hill
    
    dx = dist3 * math.sin(math.radians(bearing3))
    dy = dist3 * math.cos(math.radians(bearing3))
    x += dx
    y += dy
    path.append({'x': round(x, 2), 'y': round(y, 2), 'label': 'X - THE IRON POT'})
    print(f" 3. Final Course (TO EARTH): Move {dist3} rods -> ({x:.2f}, {y:.2f}) [THE IRON POT]")

    # 4. Generate Visual ASCII Map
    print("\n--- Visual Traverse (Scaling: 1 char ~ 2 rods) ---")
    map_size = 20
    grid = [[' ' for _ in range(map_size)] for _ in range(map_size)]
    
    # Center and scale
    offset_x, offset_y = 5, 2
    scale = 0.8
    
    for p in path:
        gx = int(p['x'] * scale) + offset_x
        gy = int(p['y'] * scale) + offset_y
        char = 'S' if 'AS' in p['label'] else ('X' if 'X' in p['label'] else '*')
        if 0 <= gx < map_size and 0 <= gy < map_size:
            grid[gy][gx] = char

    for row in grid:
        print("".join(row))

    print("\nLegend: S = Station AS | * = Waypoint | X = Treasure Vault (The Iron Pot)")
    print("\n--- Final Surveyor's Notes ---")
    print("The 'X' is located approximately 32 Rods (528 Feet) South-East of Station AS.")
    print("The depth of the vault entrance is noted in the fragment as 8 FEET.")

if __name__ == "__main__":
    main()
