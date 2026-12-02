from pathlib import Path
import os

def load_file_lines(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def load_digit_pairs(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace('\n', ' ')
        # Format is "71, 19, 43..."
        return [int(x.strip()) for x in content.split(',') if x.strip().isdigit()]

def get_word(dictionary, index):
    if 1 <= index <= len(dictionary):
        return dictionary[index-1]
    return None

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    input_path = os.path.join(base_dir, "data/curated/beale_cipher1_digit_pairs.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    output_path = os.path.join(base_dir, "docs/phases_13_16_ultra_and_c3_manifest/DECRYPT_DIGIT_PAIRS_CONDITIONAL_RESULT.txt")
    
    print(f"Reading Digit Pairs from: {input_path}")
    pairs = load_digit_pairs(input_path)
    
    print(f"Loading DOI Dictionary from: {doi_path}")
    doi_words = load_file_lines(doi_path)
    
    decoded_fragments = []
    
    for p in pairs:
        word = get_word(doi_words, p)
        
        if word:
            # Rule: If word length is 1, take whole word. Else take 2 chars.
            if len(word) == 1:
                fragment = word # Keep original case? usually dict is lowercase.
            else:
                fragment = word[:2]
            
            decoded_fragments.append(fragment.lower())
        else:
            # Handle Out of Bounds (NULL) or Zero
            if p == 0:
                decoded_fragments.append("[?]")
            else:
                decoded_fragments.append("[NULL]")
                
    # Join into a single string
    result_text = "".join(decoded_fragments)
    
    # Save
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 19 RESULT: Conditional (1-Char) Decryption of Digit Pairs\n")
        f.write("# Rule: len=1 -> Full, len>1 -> Prefix-2.\n")
        f.write(f"# Input: {len(pairs)} pairs.\n\n")
        f.write(result_text)
        
    print(f"\n--- DECRYPTION RESULT (Conditional) ---\n")
    print(result_text[:500] + "...") # Preview
    print(f"\nSaved to: {output_path}")

if __name__ == "__main__":
    main()
