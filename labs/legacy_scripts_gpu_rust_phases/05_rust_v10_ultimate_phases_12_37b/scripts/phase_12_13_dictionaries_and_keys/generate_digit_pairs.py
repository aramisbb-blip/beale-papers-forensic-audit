from pathlib import Path
import os

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        # Extract raw digits only
        return [x.strip() for x in content.split() if x.strip().isdigit()]

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    input_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    output_path = os.path.join(base_dir, "data/curated/beale_cipher1_digit_pairs.txt")
    
    print(f"Reading from: {input_path}")
    raw_numbers = load_cipher_numbers(input_path)
    
    # Concatenate all numbers into a single string stream
    # e.g. ["71", "194", "38"] -> "7119438"
    full_stream = "".join(raw_numbers)
    print(f"Total Stream Length: {len(full_stream)} digits")
    
    # Split into pairs
    pairs = []
    for i in range(0, len(full_stream), 2):
        chunk = full_stream[i:i+2]
        if len(chunk) == 2:
            pairs.append(chunk)
        else:
            # Handle odd length (orphan digit)
            print(f"Warning: Orphan digit at end: {chunk}")
            pairs.append(chunk) # Keep it as single digit per user instruction to "group"
            
    # Save to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(", ".join(pairs))
        
    print(f"Saved {len(pairs)} pairs to: {output_path}")
    
    # Preview
    print("\nPreview (First 20 pairs):")
    print(", ".join(pairs[:20]))

if __name__ == "__main__":
    main()
