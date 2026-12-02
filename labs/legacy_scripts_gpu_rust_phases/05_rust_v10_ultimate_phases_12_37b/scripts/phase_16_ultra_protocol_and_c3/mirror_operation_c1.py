from pathlib import Path
import os

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def load_dictionary(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def get_first_letter(dictionary, index):
    dict_len = len(dictionary)
    if index < 1:
        # Resolve negative via modulo 1320 wrapping
        index = (index % 1320)
        if index == 0: index = 1320
    
    effective_idx = ((index - 1) % 1320) + 1
    word = dictionary[effective_idx-1]
    return word[0].upper() if word else "?"

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    
    nums = load_cipher_numbers(cipher_path)
    doi_words = load_dictionary(doi_path)
    
    # Structural Split
    # Left Wing: 0-169 (170 numbers)
    # Double Marker 1: 170-171
    # Central Block: 172-389 (218 numbers)
    
    left_wing = nums[0:170]
    central_block = nums[172:390]
    
    print(f"Aligning Left Wing ({len(left_wing)}) to Central Block ({len(central_block)})...")
    
    results_sum = []
    results_sub = []
    
    # We iterate up to the length of the shorter one (left wing)
    limit = len(left_wing)
    
    for i in range(limit):
        k = left_wing[i]
        c = central_block[i]
        
        # Operation 1: Addition (C + K)
        letter_add = get_first_letter(doi_words, c + k)
        results_sum.append(letter_add)
        
        # Operation 2: Subtraction (C - K)
        letter_sub = get_first_letter(doi_words, c - k)
        results_sub.append(letter_sub)
        
    print("\n--- HYPOTHESIS: LEFT WING AS KEY FOR CENTRAL BLOCK ---")
    
    print("\n[V1: ADDITION (C + K)]")
    full_sum = "".join(results_sum)
    print(full_sum[:200] + "...")
    
    print("\n[V2: SUBTRACTION (C - K)]")
    full_sub = "".join(results_sub)
    print(full_sub[:200] + "...")

    # Write results to file
    output_path = os.path.join(base_dir, "docs/phases_13_16_ultra_and_c3_manifest/MIRROR_OPERATION_C1_RESULTS.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 27: MIRROR OPERATION RESULTS (C1)\n")
        f.write("# Using Left Wing (0-169) as keys for Central Block (172-389)\n\n")
        f.write("## ADDITION RESULT:\n")
        f.write(full_sum + "\n\n")
        f.write("## SUBTRACTION RESULT:\n")
        f.write(full_sub + "\n")

if __name__ == "__main__":
    main()
