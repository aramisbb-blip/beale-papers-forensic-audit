
from pathlib import Path
import os

def main():
    # Key derived from Block 3
    key_text = "OPBHETTOICOCNBBPHBBCIHTB"
    key = [(ord(c) - ord('A') + 1) for c in key_text]
    
    # Load Block 4 data
    block4_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1_block_4.txt")
    with open(block4_path, 'r') as f:
        content = f.read().strip()
        # Numbers are comma separated. 
        # Note: 2160, 1780 are markers at the start of the block.
        all_nums = [int(n.strip()) for n in content.split(",") if n.strip()]
    
    # We perform the decipherment starting after the markers
    cipher_segment = all_nums[2:]
    
    # Load DOI for initials mapping
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    doi_path = os.path.join(dict_dir, "declaration_of_independence_without_names.txt")
    with open(doi_path, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]

    print(f"--- Deciphering Block 4 with Block 3 Key ({key_text}) ---")
    print(f"Block 4 Length: {len(cipher_segment)} numbers")
    
    deciphered_chars = []
    for i, c_val in enumerate(cipher_segment):
        k_val = key[i % len(key)]
        
        # Hypothesis: Result = Cipher - Key (Index into DOI)
        idx = c_val - k_val
        
        if 1 <= idx <= len(words):
            char = words[idx-1][0].lower()
            deciphered_chars.append(char)
        else:
            deciphered_chars.append("?")
            
    text = "".join(deciphered_chars)
    
    print("\nDeciphered Stream:")
    # Print in 60-char chunks for readability
    for i in range(0, len(text), 60):
        print(text[i:i+60])
        
    print("\n--- Word Search Analysis ---")
    targets = ["north", "south", "east", "west", "feet", "yards", "iron", "pot", "gold", "silver", "ten", "hundred"]
    for t in targets:
        if t in text:
            print(f"FOUND: '{t.upper()}' at index {text.find(t)}")
            
    # Visual Matrix (13 columns)
    print("\n--- 13-Column Geometric Matrix ---")
    cols = 13
    for i in range(0, len(text), cols):
        line = text[i : i+cols]
        print(f"{i//cols:02}: {line}")

if __name__ == "__main__":
    main()
