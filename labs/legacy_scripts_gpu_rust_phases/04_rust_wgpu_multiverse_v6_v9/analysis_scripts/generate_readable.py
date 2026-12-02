
import json

def generate_readable_deciphered():
    # 1. Load the user keyword dictionary for highlighting
    keywords = ["gold", "silver", "treasure", "jewels", "deposit", "buried", "vault", "iron", "pot", "pots", "contents", "papers", "signed", "bedford", "county", "virginia", "lynchburg", "richmond", "missouri", "territory", "party", "fortune", "wealth", "safety", "secure", "hidden", "secret", "depth", "surface", "boxes", "casks", "value", "property", "owners", "letter", "document", "cipher", "key", "number", "statement", "point", "place", "large", "small", "very", "natural", "original", "origin", "search", "find", "discovery", "mining", "expedition", "remains", "coins", "bars", "bullion", "dust", "lid", "sealed", "tied", "canvas", "fine", "pure", "total", "heirs", "behalf", "trust", "friend", "location", "distance", "water", "marked", "placed", "moved", "carried", "contained", "consists", "filled", "covered", "concealed", "secured", "reached", "measured", "starting", "marking", "situated", "lies", "stands", "locked", "opened", "wrapped", "packed", "heaped", "beginning", "end", "final", "dig", "digging", "mark", "measure", "goto", "begin", "start", "transported", "traversed", "meandered", "follow", "stop", "pass", "see", "look", "notice", "appear", "dated", "date", "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "northern", "southern", "eastern", "western", "right", "left", "straight", "side", "beside", "opposite", "towards", "beyond", "under", "over", "next", "direction", "above", "below", "center", "middle", "corner", "turn", "oak", "hickory", "poplar", "chestnut", "cedar", "walnut", "pine", "ash", "elm", "maple", "beech", "whiteoak", "rock", "stone", "gap", "creek", "mountain", "ridge", "spring", "river", "road", "path", "trail", "buford", "cave", "excavation", "hill", "valley", "trees", "tree", "bluff", "branch", "run", "watercourse", "rivulet", "stream", "brook", "bed", "bank", "stump", "log", "fence", "clay", "sand", "mud", "flat", "summit", "base", "slope", "ground", "encampment", "wagon", "feet", "inches", "yards", "miles", "rods", "paces", "degrees", "chains", "poles", "links", "acres", "perch", "pounds", "weight", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "zero", "warter"]
    
    # 2. Load base data
    try:
        with open('data/beale_cipher1.txt', 'r') as f:
            cipher_vals = [int(n.strip()) for n in f.read().replace(',', ' ').split()]
        
        with open('data/declaration.txt', 'r') as f:
            content = f.read().lower().split()
            declaration = [word[0] for word in content if word]
    except Exception as e:
        print(f"Error loading files: {e}")
        return

    # 3. Apply CANDIDATE Key
    key = [96, 104, -94, 5]
    text = ""
    for i, val in enumerate(cipher_vals):
        shifted = val + key[i % 4]
        if 0 <= shifted < len(declaration):
            text += declaration[shifted]
        else:
            text += "?"

    # 4. Separation and Segmentation Logic
    # Attempt to insert spaces where text appears to break a pattern or after a vowel-consonant-vowel sequence,
    # or simply every N characters for inspection, searching for user keywords first.
    
    formatted_output = text
    # Insert ANSI color markers for terminal display
    # Green: \033[92m  Reset: \033[0m
    
    # Find keywords from the list in the continuous stream and highlight them
    # Doing full word separation on a raw character stream is complex, so we flag detected keywords
    found_keywords = []
    for kw in sorted(keywords, key=len, reverse=True):
        if kw in text:
            found_keywords.append(kw)
    
    # Attempt simple statistical segmentation:
    # Split around "the", "and", or keywords from the list.
    # For user readability, display 5-letter blocks with highlighting.
    
    print("\n" + "="*60)
    print(f" READABLE DECIPHERMENT - KEY: {key}")
    print("="*60 + "\n")
    
    # Block-of-10 segmentation with keyword highlighting
    # Use terminal colors for console output
    def segment_line(line):
        segments = []
        for i in range(0, len(line), 5):
            segments.append(line[i:i+5])
        return "  ".join(segments)

    # Search for full words within the character stream and list them at the top
    print(f"WORDS DETECTED IN THIS VERSION: {', '.join(set(found_keywords))}\n")

    # Display segmented text
    for i in range(0, len(text), 50):
        chunk = text[i:i+50]
        # Basic highlighting (when supported by environment)
        print(f"[{i:03}] {segment_line(chunk)}")

    # Save clean version to file
    with open('deciphered_beale_readable.txt', 'w') as f:
        f.write(f"KEY: {key}\n")
        f.write(f"WORDS FOUND: {', '.join(set(found_keywords))}\n\n")
        
        # Save in a 10x10 grid format for visual pattern inspection
        for i in range(0, len(text), 10):
            row = text[i:i+10]
            f.write(" ".join(list(row)) + "\n")

if __name__ == "__main__":
    generate_readable_deciphered()
