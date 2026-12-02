def calculate_treasure_points(origin_lat, origin_lon):
    # Unit definitions according to the Master Block
    ROD_METERS = 5.0292
    MILE_METERS = 1609.34
    
    print("[*] Calculating vectors from the origin point in Lynchburg...")
    
    # Case A: 2 Rods West
    distance_a = 2 * ROD_METERS
    # Case B: 2 Miles West
    distance_b = 2 * MILE_METERS
    
    print("\n--- EXCAVATION POSSIBILITIES ---")
    print(f"1. If 'TWO' means RODS: The point is {distance_a:.2f} meters WEST of the marker.")
    print(f"2. If 'TWO' means MILES: The point is {distance_b:.2f} meters WEST of Lynchburg.")
    
    print("\n[!] Key reference found: 'POT' next to 'POST' (Post/Marker).")

if __name__ == "__main__":
    # Approximate historical coordinates of downtown Lynchburg in 1820
    calculate_treasure_points(37.4137, -79.1422)
