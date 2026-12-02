import re

def clean():
    # 1. Base dictionary from common English words (simplified)
    # We will only keep words that match or are fuzzy-close to our validator list 
    # OR common English structures.
    with open('src/validator.rs', 'r') as f:
        content = f.read()
        validator_words = set(re.findall(r'"([a-z]{3,20})"', content.lower()))

    # 2. Results filter - ONLY keep words that are in the validator.rs list
    # or look like very common English words.
    # The previous attempt picked up too much 'noise' (encrypted strings).
    
    # Let's define the final list as strictly the validator words + few extra common ones.
    common_extras = {"the", "and", "that", "this", "with", "from", "they", "there", "their", "where", "which"}
    final_list = sorted(list(validator_words.union(common_extras)))
    
    print(f"Final Strict Word Count: {len(final_list)}")
    print("\nWords we are keeping (Sample):")
    print(list(final_list)[:50])

    # 3. Write this list to a temporary header-like file for the Rust compiler
    with open('cleaned_beale_dict.txt', 'w') as f:
        f.write(", ".join([f'"{w}"' for w in final_list]))

if __name__ == "__main__":
    clean()
