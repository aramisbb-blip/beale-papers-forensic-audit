

import os


def generate_ascii_map():
    # Cumulative coordinates (x, y)
    # Starting at (0,0) - STATION
    path = [(0, 0)]
    
    # Steps extracted from analysis:
    # 1. 17.1 (Toward - assume initial direction North for reference)
    # 2. 2.18 (Adjustment)
    # 3. South 216.0
    # 4. East 178.0
    # 5. Left 17.6 (If heading East, Left is North)
    # 6. Forward 29.6 (Continue North)
    
    # Navigation Vector Simplification:
    moves = [
        (0, 17.1, "START (N)"),
        (0, -216.0, "SOUTH 216"),
        (178.0, 0, "EAST 178"),
        (0, 17.6, "LEFT (N) 17.6"),
        (0, 29.6, "FINAL 29.6")
    ]
    
    curr_x, curr_y = 0, 0
    labels = ["STATION"]
    for dx, dy, label in moves:
        curr_x += dx
        curr_y += dy
        path.append((curr_x, curr_y))
        labels.append(label)
    
    # Draw ASCII Map
    grid_size = 20
    max_x = max(p[0] for p in path)
    min_x = min(p[0] for p in path)
    max_y = max(p[1] for p in path)
    min_y = min(p[1] for p in path)
    
    print("--- BEALE TREASURE TRAVERSE MAP (ASCII) ---")
    print(f"Origin: STATION (0,0)")
    print(f"X range: {min_x} to {max_x} | Y range: {min_y} to {max_y}")
    print("-" * 40)
    
    # Normalize for a 40x20 grid
    def to_grid(x, y):
        gx = int((x - min_x) / (max_x - min_x + 1) * 39) if max_x != min_x else 0
        gy = int((y - min_y) / (max_y - min_y + 1) * 19) if max_y != min_y else 0
        return gx, gy

    grid = [[" " for _ in range(40)] for _ in range(20)]
    
    for i, (px, py) in enumerate(path):
        gx, gy = to_grid(px, py)
        char = "X" if i == len(path)-1 else "S" if i == 0 else "*"
        grid[19-gy][gx] = char # Invert Y for console display

    for row in grid:
        print("".join(row))
    print("-" * 40)
    print("S = Station | * = Path | X = Treasure (IRON POT)")
    
    # Print vertex coordinates
    print("\nCoordinates (in feet/units):")
    for i, p in enumerate(path):
        print(f" Point {i}: {p} -> {labels[i]}")

if __name__ == "__main__":
    generate_ascii_map()
