import os

def extract_master_phrase(directory, filename, start_pos, end_pos):
    path = os.path.join(directory, filename)
    if not os.path.exists(path):
        return "File not found."

    with open(path, "r") as f:
        content = f.read().upper()
    
    # Extract the block with a 10-character safety margin
    block = content[max(0, start_pos - 10) : min(len(content), end_pos + 20)]
    
    print(f"\n--- MASTER BLOCK EXTRACTED FROM {filename} ---")
    print(block)
    return block

if __name__ == "__main__":
    # Based on results: BEA(162) to TWO(243) in VARIANT_3
    extract_master_phrase("remove-nulls-v0003", "VARIANT_3.txt", 162, 243)
