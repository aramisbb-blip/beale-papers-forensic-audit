
from pathlib import Path
import os

def main():
    block4_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1_block_4.txt")
    with open(block4_path, 'r') as f:
        content = f.read().strip()
        all_nums = [int(n.strip()) for n in content.split(",") if n.strip()]
        
    msg_nums = all_nums[2:] 
    sums = [sum(int(d) for d in str(n)) for n in msg_nums]
    
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]
        
    doi_initials = []
    for s in sums:
        if 1 <= s <= len(words):
            doi_initials.append(words[s-1][0].upper())
        else:
            doi_initials.append("?")
            
    stream = "".join(doi_initials)
    print("--- Detailed DOI Initials for Block 4 ---")
    
    # 13x13 or other grid layout?
    cols = 13
    print(f"Mapping to {cols} columns:")
    for i in range(0, len(stream), cols):
        line = stream[i : i+cols]
        print(f"{i//cols:02}: {line}")

    # Check for Surveyor terms
    terms = ["NORTH", "SOUTH", "EAST", "WEST", "FEET", "YARDS", "MILES", "RODS", "OAK", "STONE", "ROCK", "HILL", "ROAD", "POT", "GOLD", "IRON"]
    print("\nScanning for Surveyor Terms:")
    for t in terms:
        if t in stream:
            idx = stream.find(t)
            print(f" - Found {t} at position {idx}")

if __name__ == "__main__":
    main()
