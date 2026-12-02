import json
import re

def is_garbage(word):
    # Rule 1: No vowels (very likely garbage in English)
    if not any(v in word for v in "aeiouy"):
        return True
    # Rule 2: Too many repeated characters (e.g., "llll", "ttttt")
    if any(re.search(r'([a-z])\1\1', word) for _ in [0]):
        return True
    # Rule 3: Length 3 is usually noise unless it's a common word
    common_short = {"the", "and", "for", "are", "but", "not", "you", "all", "any", "can", "had", "her", "was", "one", "two", "ten", "the", "old", "new", "get", "way", "did", "how", "man", "see", "off", "day"}
    if len(word) == 3 and word not in common_short:
        return True
    return False

def clean():
    # Load the base list from validator.rs (manually verified)
    with open('src/validator.rs', 'r') as f:
        content = f.read()
        base_words = set(re.findall(r'"([a-z]{3,20})"', content.lower()))

    # Load results to see what we picked up
    try:
        with open('data/results.json', 'r') as f:
            data = json.load(f)
        
        candidates = []
        for r in data:
            if r['score'] > 1100:
                words = re.findall(r'[a-z]{4,20}', r['text'].lower())
                candidates.extend(words)
        
        # Filter: Must have a reasonable vowel/consonant ratio and be in some English pattern
        # For a more thorough check, we'd use a real dictionary, but for now we filter garbage.
        filtered = []
        for word in set(candidates):
            if not is_garbage(word):
                # Simple check: does it look like English?
                filtered.append(word)
        
        final_list = sorted(list(base_words.union(set(filtered))))
        
        print(f"Original Count: {len(base_words) + len(set(candidates))}")
        print(f"Cleaned Count: {len(final_list)}")
        
        # Output the cleaned list for the user to see samples
        print("\nSamples of cleaned words added:")
        new_words = set(final_list) - base_words
        print(list(new_words)[:30])

        return final_list

    except Exception as e:
        print(f"Error: {e}")
        return list(base_words)

if __name__ == "__main__":
    clean()
