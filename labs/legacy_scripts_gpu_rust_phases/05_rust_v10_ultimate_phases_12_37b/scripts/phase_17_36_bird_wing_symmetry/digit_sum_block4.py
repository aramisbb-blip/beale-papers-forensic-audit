
from pathlib import Path
import os

def main():
    # Load Block 4 data
    block4_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1_block_4.txt")
    with open(block4_path, 'r') as f:
        content = f.read().strip()
        # Numbers are comma separated. First two are markers 2160, 1780.
        all_nums = [int(n.strip()) for n in content.split(",") if n.strip()]
        
    # Beale's markers in Block 4 are 2160 and 1780. 
    # Usually we skip markers for the actual message.
    msg_nums = all_nums[2:] 
    
    print(f"--- Block 4: Digit Sum Analysis ({len(msg_nums)} numbers) ---")
    sums = [sum(int(d) for d in str(n)) for n in msg_nums]
    
    # Text A1Z26
    text_a1z26 = "".join([chr((s-1)%26 + ord('A')) if s > 0 else '?' for s in sums])
    
    # DOI mapping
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
            
    print("\n[A1Z26 Stream - First 60 chars]:")
    print(text_a1z26[:60])
    
    print("\n[DOI Initials Stream - First 60 chars]:")
    print("".join(doi_initials[:60]))
    
    # Check for keywords in the stream
    keywords = ["GOLD", "IRON", "POT", "FEET", "TEN", "BEALE", "DEPOSIT"]
    stream = "".join(doi_initials)
    print("\nSearching for Keywords in DOI Initials stream...")
    found = []
    for kw in keywords:
        if kw in stream:
            found.append(kw)
    print("Found:", found if found else "None")

if __name__ == "__main__":
    main()
