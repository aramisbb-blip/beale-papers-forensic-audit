
from pathlib import Path
import os

def load_dict(path):
    with open(path, 'r') as f:
        return [w.strip() for w in f.readlines() if w.strip()]

def load_cipher(path):
    with open(path, 'r') as f:
        return [int(n.strip()) for n in f.read().split(',') if n.strip()]

def main():
    # Use the DOI with names as it reflects the full vocabulary potentially used
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/doi_no_apostrophe_with_names.txt")
    cipher_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    
    doi = load_dict(doi_path)
    nums = load_cipher(cipher_path)
    
    # Hypothesis: 30 blocks. 
    # Let's try to find if there are specific numbers that act as separators.
    # We found 20 markers > 800. Maybe there are 10 more hidden?
    # Or maybe each block starts with a capitalized word in the DOI.
    
    words = []
    for n in nums:
        if 1 <= n <= len(doi):
            words.append(doi[n-1])
        else:
            words.append(f"[{n}]")

    # Segment into 30 blocks
    block_size = len(words) // 30
    remainder = len(words) % 30
    
    blocks = []
    curr = 0
    for i in range(30):
        size = block_size + (1 if i < remainder else 0)
        blocks.append(words[curr:curr+size])
        curr += size

    print(f"--- C3 SEGMENTATION: THE 30 EXPEDITION MEMBERS ---")
    print(f"Total words: {len(words)} | Avg words per member: {len(words)/30:.1f}\n")

    for i, block in enumerate(blocks):
        initials = "".join([w[0].upper() for w in block])
        full_text = " ".join(block)
        print(f"MEMBER #{i+1:02d}:")
        print(f" Initials: {initials}")
        print(f" Words:    {full_text[:100]}...")
        print("-" * 30)

    # Save detailed blocks
    output_path = str(Path(__file__).resolve().parents[2] / "docs/phases_13_16_ultra_and_c3_manifest/C3_30_MEMBERS_BLOCKS.txt")
    with open(output_path, 'w') as f:
        f.write("--- C3 IDENTITIES: THE 30 GUARDIANS ---\n\n")
        for i, block in enumerate(blocks):
            initials = "".join([w[0].upper() for w in block])
            f.write(f"MEMBER {i+1}:\n")
            f.write(f"SIGNATURE INTIALS: {initials}\n")
            f.write(f"OATH FRAGMENT: {' '.join(block)}\n\n")

    print(f"\nDetailed report created at: {output_path}")

if __name__ == "__main__":
    main()
