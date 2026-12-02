from pathlib import Path
import os

def load_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        # Skip comment lines
        lines = f.readlines()
        return "".join([l.strip() for l in lines if not l.startswith("#")])

def find_words(text):
    # Context-specific buzzwords for Beale discovery
    keywords = [
        "GOLD", "SILVER", "PLAT", "IRON", "POT", "BED", "ROCK", "EAST", "WEST", 
        "SOUTH", "NORTH", "BEALE", "FEET", "RODS", "SAFE", "DIG", "STAY", "HILL",
        "ROAD", "TREE", "CAVE", "MINE", "IRON", "FORT", "BURIED", "VAULT", "POINT",
        "LEFT", "RIGHT", "FRONT", "BACK", "NEAR", "FAST", "SOON", "BIRD", "WING",
        "TRAP", "DOOR", "GATE", "PATH", "LAND", "MAP", "AREA", "SITE", "SPOT"
    ]
    
    # Also look for common English words (min length 3)
    common = ["THE", "AND", "FOR", "THAT", "THIS", "WITH", "FROM", "HAVE", "ARE"]
    
    all_words = keywords + common
    found = []
    
    print(f"Searching for {len(all_words)} target words in string of length {len(text)}...")
    
    for word in all_words:
        idx = text.find(word)
        while idx != -1:
            found.append({"word": word, "index": idx})
            idx = text.find(word, idx + 1)
            
    # Sort by index
    found.sort(key=lambda x: x['index'])
    return found

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    input_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_29_MARKER_KEY_DECRYPTION.txt")
    
    if not os.path.exists(input_path):
        print("Error: Input file not found.")
        return
        
    text = load_text(input_path)
    found = find_words(text)
    
    print("\n--- 🔍 WORD MATCHES FOUND IN PHASE 29 STRING ---")
    if not found:
        print("No matches for the selected keyword list.")
    else:
        print(f"{'INDEX':<7} | {'WORD':<10} | {'SURROUNDING CONTEXT'}")
        print("-" * 45)
        for item in found:
            start = max(0, item['index'] - 10)
            end = min(len(text), item['index'] + len(item['word']) + 10)
            context = text[start:end]
            # Highlight word
            context = context.replace(item['word'], f" **{item['word']}** ")
            print(f"{item['index']:<7} | {item['word']:<10} | ...{context}...")

    # Save to file
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_29_WORD_ANALYSIS.md")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# Phase 29: Semantic Analysis Results\n\n")
        f.write("| Index | Word | Context |\n")
        f.write("| :--- | :--- | :--- |\n")
        for item in found:
            start = max(0, item['index'] - 8)
            end = min(len(text), item['index'] + len(item['word']) + 8)
            f.write(f"| {item['index']} | **{item['word']}** | `{text[start:end]}` |\n")

if __name__ == "__main__":
    main()
